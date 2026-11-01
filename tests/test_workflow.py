import json, tempfile, unittest
from pathlib import Path
from src.workflow import validate_plan

class WorkflowTests(unittest.TestCase):
    def test_missing_plan_is_reported_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            ok, messages = validate_plan(root)
            self.assertFalse(ok)
            self.assertIn("MISSING", messages[0])

if __name__ == "__main__":
    unittest.main()
