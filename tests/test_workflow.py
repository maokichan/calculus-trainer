"""Regression checks for data preservation, publication gates and bulk generation."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import re
import runpy
import shutil
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import build_paper, doctor, init_profile

ROOT = Path(__file__).resolve().parents[1]
GENERATOR = runpy.run_path(str(ROOT / ".agents/skills/calculus-exam/examples/drill_generator_template.py"))


def drill_meta(count=3):
    return dict(id="DTEST", timestamp="20261206-0000", title="导数定义专项",
                paper_mode="drill", difficulty="L2", difficulty_label="考研基础巩固",
                duration_minutes=60, question_count=count)


class ProfileTests(unittest.TestCase):
    def test_reset_backs_up_all_records_and_default_preserves_them(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            profile = Path(tmp)
            records = {profile / name: "原有得分与错题\n" for name in
                       ("config.md", "学习记录.md", "错题与复盘.md", "试卷台账与母题蓝图.md")}
            for path, content in records.items():
                path.write_text(content, encoding="utf-8")
            blank = {path: "空白模板\n" for path in records}
            init_profile.write_profile_files(blank, profile)
            self.assertTrue(all(p.read_text(encoding="utf-8") == text for p, text in records.items()))
            init_profile.write_profile_files(blank, profile, force=True)
            backup = next((profile / "backups").iterdir())
            for path, content in records.items():
                self.assertEqual((backup / path.name).read_text(encoding="utf-8"), content)
                self.assertEqual(path.read_text(encoding="utf-8"), blank[path])
            init_profile.write_profile_files(blank, profile, force=True)
            self.assertEqual(len(list((profile / "backups").iterdir())), 2)

    def test_failed_backup_aborts_before_overwriting(self):
        with tempfile.TemporaryDirectory() as tmp:
            profile = Path(tmp)
            path = profile / "学习记录.md"
            path.write_text("已完成 20 套卷", encoding="utf-8")
            with patch.object(init_profile.shutil, "copy2", side_effect=PermissionError("blocked")):
                with self.assertRaises(PermissionError):
                    init_profile.write_profile_files({path: ""}, profile, force=True)
            self.assertEqual(path.read_text(encoding="utf-8"), "已完成 20 套卷")

    def test_refresh_preserves_results_notes_and_distinguishes_batches(self):
        paper = drill_meta()
        row = init_profile.build_paper_rows([paper]).replace("待作答 | —", "已批改 | 2/3")
        content = (ROOT / "references/blueprint_template.md").read_text(encoding="utf-8")
        content = content.replace("{{PAPER_ROWS}}", row).replace("`[ ]`", "`[x]`", 1)
        content += "\n自己的复盘备注\n"
        new = dict(paper, timestamp="20261206-0001")
        updated = init_profile.refresh_paper_ledger(content, [paper, new])
        self.assertIn(row, updated)
        self.assertIn("自己的复盘备注", updated)
        self.assertIn("`[x]`", updated)
        self.assertEqual(updated.count("| **DTEST** |"), 2)
        self.assertEqual(init_profile.refresh_paper_ledger(updated, [paper, new]), updated)
        with self.assertRaises(ValueError):
            init_profile.refresh_paper_ledger("不认识的表格", [paper])

    def test_refresh_command_does_not_reinitialize_personal_files(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root = Path(tmp)
            shutil.copytree(ROOT / "references", root / "references")
            with patch.object(init_profile, "REPO_ROOT", root), patch("sys.argv", ["init_profile.py"]):
                self.assertEqual(init_profile.main(), 0)
            records = {root / "profile" / name: "自己的学习记录与错题\n" for name in
                       ("config.md", "学习记录.md", "错题与复盘.md")}
            for path, content in records.items():
                path.write_text(content, encoding="utf-8")
            paper = root / "src/DTEST"
            paper.mkdir(parents=True)
            (paper / "meta.json").write_text(json.dumps(drill_meta()), encoding="utf-8")
            with patch.object(init_profile, "REPO_ROOT", root), patch("sys.argv", ["init_profile.py", "--refresh-papers"]):
                self.assertEqual(init_profile.main(), 0)
            for path, content in records.items():
                self.assertEqual(path.read_text(encoding="utf-8"), content)
            self.assertIn("| **DTEST** |", (root / "profile/试卷台账与母题蓝图.md").read_text(encoding="utf-8"))


class BuildGateTests(unittest.TestCase):
    def sources(self, directory, numbers, count=3):
        content = f"#show: exam_doc.with(question_count: {count},)\n"
        content += "\n".join(f"*{number}.* 计算题" for number in numbers)
        for name in ("试卷.typ", "答案与解析.typ"):
            (directory / name).write_text(content, encoding="utf-8")

    def test_missing_duplicate_skipped_and_extra_questions_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            for numbers in ([1, 2], [1, 2, 2], [1, 3, 4], [1, 2, 3, 4]):
                with self.subTest(numbers=numbers):
                    self.sources(directory, numbers)
                    with self.assertRaises(ValueError):
                        build_paper.validate_question_numbers(directory, drill_meta())
            self.sources(directory, [1, 2, 3])
            build_paper.validate_question_numbers(directory, drill_meta())

    def test_gate_cannot_be_bypassed_by_skip_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.sources(directory, [1, 2])
            (directory / "meta.json").write_text(json.dumps(drill_meta()), encoding="utf-8")
            with patch.object(build_paper.typst, "compile") as compile_pdf:
                with self.assertRaises(ValueError):
                    build_paper.build_one(directory, run_verify=False)
                compile_pdf.assert_not_called()

    def test_solution_and_header_mismatch_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            self.sources(directory, [1, 2, 3], count=100)
            with self.assertRaisesRegex(ValueError, "question_count"):
                build_paper.validate_question_numbers(directory, drill_meta())
            self.sources(directory, [1, 2, 3])
            (directory / "答案与解析.typ").write_text("*第 1 题*：答案", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "答案与解析"):
                build_paper.validate_question_numbers(directory, drill_meta())
            meta = drill_meta()
            meta.update(paper_mode="exam", question_scores=[1, 1], total_score=2)
            self.sources(directory, [1, 2, 3])
            with self.assertRaises(ValueError):
                build_paper.validate_question_numbers(directory, meta)

    def test_boolean_is_not_a_question_count(self):
        with self.assertRaises(ValueError):
            build_paper.validate_meta(drill_meta(True))

    def test_hung_and_failed_verifiers_stop_the_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "verify.py"
            script.write_text("import time\ntime.sleep(30)\n", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "timed out"):
                build_paper.run_verification(script, 0.2)
            script.write_text("raise SystemExit(7)\n", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "exit code 7"):
                build_paper.run_verification(script, 5)

    def test_existing_papers_and_markdown_links(self):
        for paper in (ROOT / "src").iterdir():
            if not paper.is_dir() or not (paper / "meta.json").exists():
                continue
            meta = json.loads((paper / "meta.json").read_text(encoding="utf-8"))
            build_paper.validate_meta(meta)
            build_paper.validate_question_numbers(paper, meta)
            for source in paper.glob("*.md"):
                for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", source.read_text(encoding="utf-8")):
                    if "://" not in target and not target.startswith("#"):
                        self.assertTrue((source.parent / target).exists(), (source.name, target))


class MathAndEnvironmentTests(unittest.TestCase):
    def test_asymptotically_duplicate_distractors_are_rejected(self):
        template = runpy.run_path(str(ROOT / ".agents/skills/calculus-exam/examples/verify_template.py"))
        sp, x = template["sp"], template["x"]
        template["verify_mcq_example"]()
        # C and D both have zero ratio to x^2, but have different principal parts.
        options = {"A": x**2 / 2, "B": x**2, "C": x**3, "D": x**4}
        template["assert_equivalent_options"](options, x**2, x, "B")
        options["D"] = sp.exp(x) - 1 - x
        with self.assertRaises(AssertionError):
            template["assert_equivalent_options"](options, x**2, x, "B")

    def test_hundred_questions_are_deterministic_without_general_limit_solver(self):
        with patch.object(GENERATOR["sp"], "limit", side_effect=AssertionError("general solver called")):
            first = GENERATOR["generate_derivative_def_drill"](100)
            second = GENERATOR["generate_derivative_def_drill"](100)
        self.assertEqual(first, second)
        self.assertEqual(len(first), 100)
        self.assertEqual(len({tuple(item[k] for k in ("a", "b", "c", "k")) for item in first}), 100)
        with self.assertRaises(ValueError):
            GENERATOR["generate_derivative_def_drill"](0)

    def test_hundred_question_export_verify_and_pdf_compilation(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root = Path(tmp)
            shutil.copytree(ROOT / "templates", root / "templates")
            paper = root / "src/DTEST"
            GENERATOR["write_drill"](paper, drill_meta(100))
            before = {p.name: p.read_bytes() for p in paper.iterdir()}
            GENERATOR["write_drill"](paper, drill_meta(100))
            self.assertEqual(before, {p.name: p.read_bytes() for p in paper.iterdir()})
            with patch.object(build_paper, "REPO_ROOT", root), patch.object(build_paper, "PAPERS_DIR", root / "papers"):
                build_paper.build_one(paper)
            pdfs = list((root / "papers").glob("*.pdf"))
            self.assertEqual(len(pdfs), 2)
            self.assertTrue(all(p.read_bytes().startswith(b"%PDF") for p in pdfs))

    def test_doctor_needs_no_temporary_directory_and_reports_compiler_failure(self):
        fake_typst = SimpleNamespace(compile=lambda *_a, **_k: b"%PDF-test")
        with patch.dict("sys.modules", {"typst": fake_typst}), \
             patch.object(doctor.importlib, "import_module", return_value=SimpleNamespace()), \
             patch.object(tempfile, "TemporaryDirectory", side_effect=PermissionError("read-only TEMP")), \
             redirect_stdout(StringIO()):
            self.assertEqual(doctor.main(), 0)
        def fail(*args, **kwargs):
            raise PermissionError("template not accessible")
        fake_typst.compile = fail
        output = StringIO()
        with patch.dict("sys.modules", {"typst": fake_typst}), \
             patch.object(doctor.importlib, "import_module", return_value=SimpleNamespace()), \
             redirect_stdout(output):
            self.assertEqual(doctor.main(), 2)
        self.assertIn("[FAIL]", output.getvalue())
        self.assertNotIn("Traceback", output.getvalue())


if __name__ == "__main__":
    unittest.main()
