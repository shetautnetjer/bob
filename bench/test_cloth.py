"""Native Bob cloth operator. BOB=/path/to/bob python3 bench/test_cloth.py"""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

BOB = os.environ.get("BOB", Path(__file__).resolve().parents[1] / "bazel-bin" / "bob")


class Cloth(unittest.TestCase):
    def evaluate(self, source, error=None, scene=False):
        with TemporaryDirectory() as d:
            out = Path(d) / "out.obj"
            r = subprocess.run([BOB, "eval", "--no-strict", *(["--scene"] if scene else []), "--out", out, "-"],
                               input=source + "\n", text=True, capture_output=True, timeout=15)
            if error:
                self.assertNotEqual(r.returncode, 0)
                self.assertIn(error, r.stderr + r.stdout)
                return
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            points = [tuple(map(float, l.split()[1:])) for l in out.read_text().splitlines()
                      if l.startswith("v ")]
            self.assertTrue(points)
            return points

    def test_both_sides_and_replay(self):
        for sign in (-1, 1):
            code = f'p = plane(1,1,at=(0,0,{.995*sign})) | cloth(box(2),gap=.01)'
            pts = self.evaluate(code)
            self.assertEqual(pts, self.evaluate(code))
            for _, _, z in pts:
                self.assertAlmostEqual(z, sign * 1.01)

    def test_far_and_existing_clearance(self):
        for z in (1.02, 2.0, .8):
            code = f'p = plane(1,1,at=(0,0,{z}))'
            self.assertEqual(self.evaluate(code), self.evaluate(code+' | cloth(box(2),gap=.01)'))

    def test_damping_drift_and_tether(self):
        # Translate by .5, retain half the velocity, then tether halfway to rest.
        code = """_p = box(1,1,.2)
p = _p | move(0,0,.5) | cloth(box(1,at=(4,0,0)), previous=_p, rest=_p,
    damping=.5, drift=(0,0,-.05), tether=.5, steps=1)"""
        z = [pt[2] for pt in self.evaluate(code)]
        self.assertAlmostEqual(min(z), .25)
        self.assertAlmostEqual(max(z), .45)

    def test_edge_recovery(self):
        prefix = '_p = box(1)\np = _p | scale(2) | cloth(box(1,at=(6,0,0)),rest=_p,'
        span = lambda s: max(x for x, _, _ in self.evaluate(prefix + s + ')'))
        self.assertAlmostEqual(span("stiffness=0"), 1)
        self.assertLess(span("stiffness=1"), 1)
        self.assertGreaterEqual(span("stiffness=1"), .5)

    def test_named_collider_remains_visible(self):
        for arg in ('body', 'body=body'):
            pts = self.evaluate('body = box(2)\np = plane(1,1,at=(0,0,.995)) | cloth('
                                + arg + ',gap=.01)', scene=True)
            self.assertAlmostEqual(min(p[2] for p in pts), -1)
            self.assertAlmostEqual(max(p[2] for p in pts), 1.01)

    def test_invalid_inputs(self):
        for arg in ('gap=0', 'gap=.01,reach=.001', 'stiffness=-1', 'tether=1.1', 'damping=2'):
            self.evaluate('p=box(1) | cloth(box(2),'+arg+')', 'cloth needs')
        self.evaluate('p=box(1) | cloth(box(2),rest=sphere(.4))', 'matching vertex')
        self.evaluate('p=box(1) | cloth()', 'missing mesh')
        self.evaluate('p=box(1) | cloth(box(2),gapp=.02)', 'unknown keyword')


if __name__ == "__main__":
    unittest.main()
