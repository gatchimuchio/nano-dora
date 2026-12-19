"""Independent analytic and binding checks for trajectory models."""
import math
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'benchmarks/mmlu-pro'))
from mmlu_ode_model import Oscillator, infer


class TrajectoryModels(unittest.TestCase):
    def test_closed_solutions(self):
        for a, b, c in [(1, 2, 5), (1, 4, 4), (1, 5, 6), (2, -1, 3)]:
            model = Oscillator(a, b, c, 3, -2)
            self.assertEqual(model.solution(0), 3)
            h = 0.0001
            self.assertAlmostEqual((model.solution(h)-model.solution(-h))/(2*h), -2, places=6)
            for t in (0.3, 1.2):
                y = model.solution(t)
                v = (model.solution(t+h)-model.solution(t-h))/(2*h)
                acc = (model.solution(t+h)+model.solution(t-h)-2*y)/(h*h)
                self.assertAlmostEqual(a*acc+b*v+c*y, 0, places=5)

    def test_last_crossing(self):
        for b, c, initial, velocity, threshold in [(1, 3, 4, 1, .2), (3, 8, -2, 3, .05), (2, 5, .01, 0, .1)]:
            model = Oscillator(1, b, c, initial, velocity)
            t = model.last_crossing(threshold)
            if t:
                self.assertAlmostEqual(abs(model.solution(t)), threshold, places=8)
            for k in range(1, 1000):
                self.assertLessEqual(abs(model.solution(t + k/50)), threshold+1e-9)

    def test_first_crossing(self):
        for b, c in ((-1, 4), (-2, 5), (-.5, 3)):
            model = Oscillator(1, b, c, 1, 2)
            t = model.first_crossing(7)
            self.assertAlmostEqual(abs(model.solution(t)), 7, places=9)
            self.assertTrue(all(abs(model.solution(t*k/500)) < 7 for k in range(500)))

    def test_logistic_and_input_binding(self):
        q = "Consider the initial value problem y'=t y(6-y)/2, y(0)=y_0. Suppose that y_0=1. Find the time T at which the solution first reaches the value 3."
        answer = math.sqrt(4*math.log(5)/6)
        options = ["0.1", str(answer), "10", "12"]
        self.assertEqual(infer(q, options)[0], 1)
        self.assertEqual(infer(q, options[::-1])[0], 2)
        self.assertIsNone(infer(q, options+[str(answer)]))
        self.assertIsNone(infer(q.replace('/2', '/0'), options))
        self.assertIsNone(infer(q.replace("Find the time", "For negative t only find the time"), options))
        self.assertIsNone(infer(q+" except at t=0", options))

    def test_saddle_boundary(self):
        q = "Consider the initial value problem 1 y''+2 y'-3 y=0, y(0)=2, y'(0)=-b, where b>0. Find the smallest value of b for which the solution has no minimum point."
        self.assertEqual(infer(q, ["3","6","9"])[0], 1)
        self.assertIsNone(infer(q.replace("b>0", "b<0"), ["3","6","9"]))

    def test_boundaries(self):
        with self.assertRaises(ValueError):
            Oscillator(1, 1, 1, 1, 0).first_crossing(2)
        with self.assertRaises(ValueError):
            Oscillator(1, -1, 1, 1, 0).last_crossing(.1)
        q = "Consider the initial value problem y''+2 y'+4 y=0, y(0)=1, y'(0)=0. Find the smallest T such that |u(t)|<0.1 for t>T."
        self.assertIsNone(infer(q, ["1","2","3"]))
