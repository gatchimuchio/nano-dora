import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_waves import infer


class WavesProofs(unittest.TestCase):
    def check(self,q,c,expected,rule):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual((p[0],p[1]),(expected,"waves_"+rule))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-expected,*p[1:]))

    def test_beats(self):
        q="If the frequency of one source of sound is 260 Hz and a second sound source is 275 Hz, then when the two waves interfere with each other, the beat frequency will be"
        self.check(q,("535 Hz","15 Hz","7.5 Hz"),1,"beats")
        self.check(q.replace("275","285"),("25 Hz","15 Hz","7.5 Hz"),0,"beats")
        self.assertIsNone(infer(q,("15 Hz","0.015 kHz","30 Hz")))
        self.assertIsNone(infer(q,("15 m","10 Hz")))

    def test_mach(self):
        q="Using the speed of sound at sea level as approximately 750 miles per hour, what is the velocity of a jet plane traveling at Mach number 2"
        self.check(q,("370 mph","1500 mph","750 mph"),1,"mach")
        self.check(q.replace("number 2","number 3"),("2250 mph","1500 mph","750 mph"),0,"mach")

    def test_echo(self):
        q="A sound is returned as an echo from a distant cliff in 4 s. How far away is the cliff, assuming the velocity of sound in air to be 1000 ft/sec"
        self.check(q,("4000 ft","2000 ft","1000 ft"),1,"echo_range")
        self.assertIsNone(infer(q.replace("4 s","-4 s"),("2000 ft","1000 ft")))

    def test_doppler(self):
        q="The driver of a police car hears an echo of the car’s siren from a wall toward which the car is moving with a speed of 20 m/s. If the speed of sound is 340 m/s and the frequency of the siren is 800 Hz, the driver hears the echo at a frequency nearest to which of the following"
        self.check(q,("900 Hz","800 Hz","850 Hz"),0,"moving_echo")
        self.assertIsNone(infer(q.replace("20 m/s","340 m/s"),("900 Hz","800 Hz")))

    def test_pipes(self):
        q="At 20°C, a pipe open at both ends resonates at a frequency of 500 Hz. At what frequency does the same pipe resonate on a particularly cold day when the speed of sound is 10 percent lower than it would be at 20°C"
        self.check(q,("550 Hz","450 Hz","500 Hz"),1,"pipe_speed_change")

    def test_de_broglie(self):
        q="Calculate the De Broglie wavelength, in nm, of an electron with kinetic energy 100 eV"
        self.check(q,("1.23","0.123","0.0123"),1,"de_broglie")
        self.assertIsNone(infer(q.replace("100 eV","1000000 eV"),("0.001","0.002")))

    def test_slit(self):
        q="Sound waves moving at 340 m/s diffract out of a speaker enclosure with an opening that is a long rectangular slit 0.2 m across. At about what frequency will the sound first disappear at an angle of 30° from the normal to the speaker face"
        self.check(q,("1700 Hz","3400 Hz","6800 Hz"),1,"slit_minimum")

    def test_rotor(self):
        q=r"The J=1 to 2 rotational transition in a certain diatomic molecule occurs at 40 GHz, where 1 GHz \equiv 10^9 Hz. Find the frequency of the J=3 to 4 absorption in this molecule"
        self.check(q,("80 GHz","40 GHz","100 GHz"),0,"rotor")
        self.check(q.replace("J=3 to 4","J=4 to 5"),("80 GHz","40 GHz","100 GHz"),2,"rotor")
        self.assertIsNone(infer(q.replace("J=3 to 4","J=3 to 5"),("80 GHz","40 GHz")))

    def test_pendulum(self):
        q="Two simple pendulums A and B consist of identical masses suspended from strings of length L_a and L_b, respectively. The two pendulums oscillate in equal gravitational fields. If the period of pendulum B is twice the period of pendulum A, which of the following is true of the lengths of the two pendulums"
        self.check(q,("L_b=2 L_a","L_b=4 L_a","L_b=L_a/4"),1,"pendulum_ratio")
        self.check(q.replace("is twice","is half"),("L_b=2 L_a","L_b=4 L_a","L_b=L_a/4"),2,"pendulum_ratio")

    def test_damped(self):
        q="Consider a damped harmonic oscillator. After three cycles the amplitude of the oscillator has dropped to 1/e of its initial value. Find the ratio of the frequency of the damped oscillator to its natural frequency"
        self.check(q,(r"\frac{4 \pi}{\sqrt{16 \pi^2+1}}",r"\frac{6 \pi}{\sqrt{36 \pi^2+1}}"),1,"damped_ratio")


if __name__ == "__main__":
    unittest.main()
