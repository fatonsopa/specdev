import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import project_checks
from validate_document import prepare, state_for

CHECKS = {"checks": [
    {"id": "A", "name": "Schema", "how": "a live psql probe of every column the plan names", "kinds": ["plan"]},
    {"id": "E", "name": "Outside services", "how": "read the vendor's docs"},
]}
DISCOVERY = {"status": "ready", "source_ids": ["facts"], "decisions": []}


class ProjectChecksTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.project = Path(self.temp.name)
        (self.project / ".specdev").mkdir()
        (self.project / ".specdev" / "checks.json").write_text(json.dumps(CHECKS))
        self.work = self.project / "work"
        self.work.mkdir()
        self.cwd = os.getcwd()
        os.chdir(self.project)

    def tearDown(self):
        os.chdir(self.cwd)
        self.temp.cleanup()

    def request(self, kind="plan", checks=None, status="ready"):
        context = {"discovery": dict(DISCOVERY, status=status)}
        if checks is not None:
            context["checks"] = checks
        request = {"kind": kind, "sources": [{"id": "facts", "text": "The plan adds one column."}], "destination": "plan.md", "context": context}
        (self.work / "request.json").write_text(json.dumps(request))
        return self.work / "request.json"

    def test_finds_the_file_from_a_folder_inside_the_project(self):
        self.assertEqual(project_checks.find([self.work]), self.project / ".specdev" / "checks.json")

    def test_a_ready_plan_without_a_check_result_is_refused(self):
        with self.assertRaisesRegex(ValueError, "Project check A \\(Schema\\) has no recorded result"):
            prepare(self.request(), self.work / "session")

    def test_a_failed_check_is_refused_for_a_ready_plan(self):
        checks = [{"id": "A", "status": "failed", "evidence": "column missing"}, {"id": "E", "status": "passed", "evidence": "docs read"}]
        with self.assertRaisesRegex(ValueError, "Project check A \\(Schema\\) is failed"):
            prepare(self.request(checks=checks), self.work / "session")

    def test_a_settled_check_without_evidence_is_refused(self):
        checks = [{"id": "A", "status": "passed", "evidence": " "}, {"id": "E", "status": "not_applicable", "evidence": "no vendor"}]
        with self.assertRaisesRegex(ValueError, "needs the command and result"):
            prepare(self.request(checks=checks), self.work / "session")

    def test_every_settled_check_lets_the_plan_be_prepared_and_freezes_the_checklist(self):
        checks = [{"id": "A", "status": "passed", "evidence": "psql \\d t: column c int4"}, {"id": "E", "status": "not_applicable", "evidence": "no vendor"}]
        prepare(self.request(checks=checks), self.work / "session")
        frozen = state_for(self.work / "session")["frozen"]["request"]["project_checks"]
        self.assertEqual([row["id"] for row in frozen["checks"]], ["A", "E"])

    def test_a_draft_may_leave_checks_open(self):
        prepare(self.request(status="draft", checks=[{"id": "A", "status": "open", "evidence": ""}]), self.work / "session")

    def test_a_check_limited_to_plans_does_not_apply_to_a_high_level_document(self):
        checks = [{"id": "E", "status": "passed", "evidence": "docs read"}]
        prepare(self.request(kind="hld", checks=checks), self.work / "session")


if __name__ == "__main__":
    unittest.main()
