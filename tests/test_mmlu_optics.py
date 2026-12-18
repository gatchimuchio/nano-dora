# SPDX-License-Identifier: Apache-2.0
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_optics import infer


class OpticsTests(unittest.TestCase):
    def expect(self, q, answer, *others):
        evidence = None
        for options in permutations((answer,*others)):
            hit = infer(q,options)
            self.assertIsNotNone(hit,(q,options))
            self.assertEqual(options[hit[0]], answer)
            self.assertTrue(hit[1].startswith("optics_"))
            if evidence:
                self.assertEqual(hit[1:],evidence)
            evidence = hit[1:]

    def test_equivalent_length_proofs_agree_in_si(self):
        from mmlu_pro_proof import find_proof, infer_physics, verify_proof

        question = "Determine the de Broglie wavelength of an electron with a kinetic energy of 4 eV?"
        for options in permutations(("0.6132 nm", "1.23 nm", "3.7 nm")):
            a = infer_physics(question, options)
            b = infer(question, options)
            self.assertIsNotNone(a)
            self.assertIsNotNone(b)
            self.assertEqual((a[0], a[3]), (b[0], b[3]))
            proof = find_proof(question, options)
            self.assertIsNotNone(proof)
            self.assertTrue(verify_proof(question, options, proof))
            self.assertEqual(options[proof.index], "0.6132 nm")

    def test_plane_distance(self):
        q = "A statue is 1.2 m from a plane mirror. What is the distance between the object and its image?"
        self.expect(q,"240 cm","120 cm","240 mm")
        self.assertIsNone(infer(q,("240 cm","2.4 m")))
        self.assertIsNone(infer(q.replace("1.2", "-1.2"), ("240 cm","120 cm")))
        self.assertIsNone(infer(q.replace("plane","convex"), ("2.4 m","1 m")))

    def test_lens_sign(self):
        q = "The object is 30 cm from a lens and the virtual image is 12 cm away. Find the focal length and character."
        self.expect(q,"-20 cm, diverging","20 cm, converging","-20 cm, converging")
        self.assertIsNone(infer(q.replace("virtual","real"),("-20 cm, diverging","20 cm, converging")))

    def test_ordered_output(self):
        q = "A 3 cm object in diameter lies 25 cm from a converging lens of 8 diopters. Find position and size."
        self.expect(q,"25 cm, 30 mm","3 cm, 25 cm","25 cm, 3 mm")
        self.assertIsNone(infer(q.replace("25 cm","12.5 cm"), ("3 cm, 25 cm","25 cm, 3 cm")))

    def test_screen_magnification(self):
        q = "A projector of focal length 25 cm casts an object slide 2 cm long onto a screen 3 m away. Find image size."
        self.expect(q, "22 cm","24 cm","2.2 cm")
        self.assertIsNone(infer(q.replace("screen 3 m","screen 3 cm"), ("22 cm","2 cm")))

    def test_contact(self):
        q = "A concave lens of focal length 20 cm is in contact with a convex lens of focal length 10 cm. Find power."
        self.expect(q,"5 diopters","-5 diopters","15 diopters")
        self.assertIsNone(infer(q.replace("in contact with","separated from"),("5 diopters","15 diopters")))

    def test_wave(self):
        self.expect("A single slit with wavelength 500 nm has a first order minimum at 30°. How wide is the slit?",
                    "1 μm","1 mm","1 nm")
        self.expect("How fast does light travel at refractive index 1.20?",
                    "2.50 × 10^8 m/s","2.5 × 10^8 cm/s","2.5 × 10^8 Hz")
        self.expect("Standing waves at 50 Hz have adjacent nodes 6 cm apart. Find the velocity.",
                    "6 m/s","3 m/s","600 m/s")

    def test_refraction(self):
        q = "Light from n=1.0 to n=2.0, incidence 30 degrees. What is the angle of refraction?"
        self.expect(q,"14.5 degrees","30 degrees","60 degrees")
        self.assertIsNone(infer(q.replace("30","60").replace("1.0 to n=2.0","2.0 to n=1.0"),("30","60")))

    def test_blackbody(self):
        self.expect("A blackbody emits a maximum at 1200 K and 2400 nm. At 300 K what is the maximum wavelength?",
                    "9.6 um","9.6 mm","600 nm")
        self.expect("What is the maximum wavelength for a blackbody at 1000 K?",
                    "2.90 um","290 pm","2.90 mm")

    def test_electron(self):
        self.expect("Find the de Broglie wavelength of an electron with kinetic energy 4 eV.",
                    "0.613 nm","6.13 nm","0.613 pm")
        self.assertIsNone(infer("Find the de Broglie wavelength of an electron with kinetic energy 50000 eV.",
                                ("0.613 nm","0.0055 nm")))

    def test_photon(self):
        self.expect("Calculate the energy of a photon of wavelength 620 nm.", "2 eV", "2 J", "0.5 eV")
        self.expect("Calculate the energy of a photon of wavelength 310 nm.", "4 eV", "4 J", "2 eV")
        self.assertIsNone(infer("Energy of a photon of wavelength 0 nm.", ("1 eV","0 eV")))

    def test_motion(self):
        self.expect("A car accelerating uniformly from rest at 4 m/s^2 covers 50 m. How long?",
                    "5 sec","10 sec","5 m/s")
        self.expect("A wheel speeds up from rest to 60 rpm in 4 s. Find the angular acceleration.",
                    "1.571 rad/s^2","15 rad/s^2","1.571 m/s^2")
        self.assertIsNone(infer("A car accelerating uniformly from rest at 4 m/s^2 covers 50 m. How long?",
                                ("5 s","5.00 sec")))


if __name__=="__main__":
    unittest.main()
