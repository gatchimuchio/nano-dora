"""Independent numerical and ambiguity checks of the thermal/flow extension."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_thermofluid import infer

class ThermofluidTests(unittest.TestCase):
    def check(self,q,c,expected):
        c=tuple(c)
        a=infer(q,c)
        b=infer(q,c[::-1])
        if expected is None:
            self.assertIsNone(a)
            self.assertIsNone(b)
        else:
            self.assertIsNotNone(a)
            self.assertIsNotNone(b)
            self.assertEqual(c[a[0]], expected)
            self.assertEqual(c[::-1][b[0]], expected)
            self.assertEqual(a[1:],b[1:])
    def test_pump(self):
        q=("A heat pump is to extract heat from an outdoor environment at 0°C and heat the environment indoors to 20°C. "
           "For each 2931.5 J of heat delivered indoors, the smallest amount of work that must be supplied to the heat pump is approximately.")
        self.check(q,["180 J","200 J","220 J"],"200 J")
        self.check(q.replace("2931.5","5863"),["380 J","400 J","440 J"],"400 J")
        self.check(q.replace("0°C","30°C"),["180 J","200 J"],None)
        self.check(q,["200 J","0.2 kJ","400 J"],None)
        self.check(q,["200 W","400 W"],None)
    def test_capillary(self):
        q="Given that the surface tension of water is 98.1 dyn/cm at 20°C, how high should water rise in a capillary that is 2 mm in diameter?"
        self.check(q,["1 cm","2 cm","4 cm"],"2 cm")
        self.check(q.replace("2 mm","4 mm"),["1 cm","2 cm","4 cm"],"1 cm")
        self.check(q.replace("water","oil"),["1 cm","2 cm","4 cm"],None)
    def test_density(self):
        q="The mass of a rectangular block of copper is 36 grams. It is 2 × 2 × 3 centimeters^3. What is its specific gravity?"
        self.check(q,["1.5","3","9"],"3")
        self.check(q.replace("36 grams","72 grams"),["3","6","12"],"6")
        self.check(q.replace("3 centimeters^3","0 centimeters^3"),["0","3"],None)
    def test_tension(self):
        q="A string under a tension of 25 newtons has a frequency of 100 vibrations per second. What is its frequency when the tension is changed to 100 newtons?"
        self.check(q,["100 Hz","200 Hz","400 Hz"],"200 Hz")
        self.check(q.replace("100 newtons","0 newtons"),["0 Hz","200 Hz"],None)
        self.check(q,["200 Hz","0.2 kHz","400 Hz"],None)
    def test_radial(self):
        q=("A 10 ft. long 2 in. diameter steel tube is insulated with 1 in. thick layer of an insulating material whose thermal conductivity is 0.1 Btu/hr-ft-°F. "
           "If the inner and outer surface temperatures of the insulating layer are 100°F and 50°F respectively, "
           "determine the radial rate of heat loss over the total length of the tube.")
        self.check(q,["200 Btu/hr","453 Btu/hr","900 Btu/hr"],"453 Btu/hr")
        self.check(q.replace("50°F","100°F"),["0 Btu/hr","453 Btu/hr"],None)
    def test_annulus(self):
        q=("A liquid of specific gravity 1 and viscosity 10 cp flows through the annulus formed by two concentric pipes at a rate of 1 ft/sec. "
           "If the inner diameter of the larger pipe is 2 ft and the outer diameter of the smaller pipe is 1 ft, what is the Reynolds number corresponding to the flow?")
        self.check(q,["9290","18600","4645"],"9290")
        self.check(q.replace("2 ft","0.5 ft"),["9290","4645"],None)
    def test_scope(self):
        self.check("What is the frequency of a string?", ["1 Hz","2 Hz"],None)
        self.check("A heat pump works at a coefficient of performance of 3. What is its power?",["300 W","100 W"],None)

if __name__ == "__main__":
    unittest.main()
