import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from f05 import analysis
from f05.readback import greedy, inspect


class Offline(unittest.TestCase):
    def test_absence_and_old_only_block(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            out = root / "out"
            for name in ("projects.json", "adapter.json", "pairs.json"):
                shutil.copyfile(Path("results/F05") / name, root / name)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(analysis.run(root, out), "BLOCKED_INPUT")
                shutil.copyfile("results/F04_D/runs.json.gz", root / "runs.json.gz")
                self.assertEqual(analysis.run(root, out), "BLOCKED_INPUT")
            self.assertEqual(
                json.loads((out / "gate.json").read_text())["historical"], 0
            )
            adapter = json.loads((root / "adapter.json").read_text())
            adapter["budgets"][0]["witnesses"][0][0].append(0)
            (root / "adapter.json").write_text(json.dumps(adapter))
            code = subprocess.run(
                [sys.executable, "-S", "-B", "-m", "f05.analysis", str(root), str(out)],
                capture_output=True,
            )
            self.assertNotEqual(code.returncode, 0)
            self.assertEqual(
                json.loads((out / "gate.json").read_text())["GateB"],
                "FAIL_VERIFICATION",
            )

    def test_independent_partition_readback(self):
        r = dict(
            case="example",
            project="example",
            provenance="historical",
            ids=["aa", "bb", "cc", "dd"],
            coverage=[[0, 1], [0], [], [1, 2]],
            runs={},
        )
        for mode, failed in (
            ("fixed", []),
            ("A", [0, 1]),
            ("B", [3]),
            ("AB", [0, 1, 3]),
        ):
            r["runs"][mode] = [dict(ns=[12, 1, 9, 3], fail=failed)] * 2
        order = list(greedy(r["coverage"]))
        rows, trace = analysis.evaluate(r, order, 0)
        trace = json.loads(json.dumps(trace))

        def check():
            inspect(r, trace, {("example", 0, z["budget"]): z for z in rows}, order)

        check()
        trace["steps"][2]["witnesses"][1] = ((0, 1, 1),)
        with self.assertRaisesRegex(ValueError, "original partition"):
            check()
