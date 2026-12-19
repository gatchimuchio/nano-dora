import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_emfield import infer


class ElectromagneticProofs(unittest.TestCase):
    def check(self,q,c,i,rule):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[:2],(i,"emfield_"+rule))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-i,*p[1:]))

    def test_decay(self):
        q="A capacitor loses half its remaining charge every second. If after three seconds its charge is q what was its initial charge?"
        c=("4 q","8 q","16 q")
        self.check(q,c,1,"charge_decay")
        self.check(q.replace("three","four"),c,2,"charge_decay")
        self.assertIsNone(infer(q,("8 q","8q","16 q")))

    def test_flux(self):
        q="A bar with a cross-sectional area of 4 square centimeters and a permeability of 200 units is placed in a magnetic field of intensity 3 oersteds. What is the total number of lines of magnetic flux in the iron?"
        c=("1200 lines of flux","2400 lines of flux","4800 lines of flux")
        self.check(q,c,1,"cgs_flux")
        self.check(q.replace("3 oersteds","6 oersteds"),c,2,"cgs_flux")

    def test_no_work(self):
        q="Traveling at an initial speed of 3 m/s, a proton enters a region of constant magnetic field of magnitude 2 T. If the proton's initial velocity vector makes an angle of 15° with the magnetic field, compute the proton's speed 7 seconds after entering the magnetic field."
        c=("3 m/s","4 m/s","0 m/s")
        self.check(q,c,0,"magnetic_no_work")
        self.assertIsNone(infer(q.replace("3 m/s","5 m/s"),c))

    def test_cyclotron(self):
        q="A nonrelativistic particle with a charge twice that of an electron moves through a uniform magnetic field. The field has a strength of π/2 tesla and is perpendicular to the velocity of the particle. What is the particle's mass if it has a cyclotron frequency of 4000 hertz?"
        c=("2.0 * 10^-23 kg","4.0 * 10^-23 kg","1.0 * 10^-23 kg")
        self.check(q,c,0,"cyclotron_mass")
        self.check(q.replace("4000","2000"),c,1,"cyclotron_mass")
        self.assertIsNone(infer(q.replace("perpendicular","parallel"),c))

    def test_shunt(self):
        q="A 2-kW 100 V self-excited generator, when delivering rated load, has an armature-circuit voltage drop that is 11% of the terminal voltage and a shunt-field current equal to 10% of rated load current. Calculate the resistance of the armature circuit and that of the field circuit."
        c=("Armature circuit resistance: 0.5 ohm, field circuit resistance: 50 ohm","Armature circuit resistance: 1 ohm, field circuit resistance: 50 ohm","Armature circuit resistance: 0.5 ohm, field circuit resistance: 20 ohm")
        self.check(q,c,0,"shunt_resistance")
        self.check(q.replace("11%","22%"),c,1,"shunt_resistance")
        self.assertIsNone(infer(q,(c[1],c[2])))

    def test_faraday(self):
        q="A single turn loop is situated in air, with a uniform magnetic field normal to its plane. The area of the loop is 3 meter^2. What is the emf appearing at the terminals of the loop, if the rate of change of flux density is 4 webers/meter^2/s?"
        c=("12 volts","4 volts","8 volts")
        self.check(q,c,0,"faraday_loop")
        self.check(q.replace("3 meter","2 meter"),c,2,"faraday_loop")

    def test_radius_rank(self):
        q="Each of the following ionized isotopes is projected with the same speed into a uniform magnetic field B such that the isotope's initial velocity is perpendicular to B. Which combination of mass and charge would result in a circular path with the largest radius?"
        c=("m = 12 u, q = -2 e","m = 16 u, q = 1 e","m = 20 u, q = 2 e")
        self.check(q,c,1,"radius_rank")
        self.assertIsNone(infer(q,(c[0],c[1],"m = 32 u, q = -2 e")))

    def test_radial_divergence(self):
        q=r"A charge distribution that is spherically symmetric but not uniform radially produces an electric field of magnitude E=K r^2, directed radially outward from the center of the sphere. Here r is the radial distance from that center, and K is a constant. What is the volume density \rho of the charge distribution?"
        c=(r"4 K \varepsilon_0 r",r"5 K \varepsilon_0 r^2",r"2 K \varepsilon_0 r")
        self.check(q,c,0,"radial_divergence")

    def test_long_shunt(self):
        q="A 10-kW 100 V compound generator is delivering 50 A at 100 V. The shunt-field current is 10 A. The armature resistance is 0.1 ohm, and the series-field resistance is 0.1 ohm. The stray power at this load is 280 W. The generator is connected long-shunt. Determine generator efficiency at this load."
        self.check(q,("71.43%","80%","75%"),0,"long_shunt")
        self.assertIsNone(infer(q.replace("long-shunt","short-shunt"),("71.43%","80%")))

    def test_rated_efficiency(self):
        q="The following data apply to a 10-kW 100 V four-pole 600-rpm compound generator (long-shunt connection): no-load rotational losses=100 W armature resistance at 75°C=0.01 ohm series-field resistance at 75°C=0.01 ohm commutating pole field resistance at 75°C=0.01 ohm shunt-field current=10 A assume a stray-load loss equal to 1% of the output and calculate the rated-load efficiency"
        self.check(q,("0.865","0.8","0.9"),0,"rated_efficiency")
        self.assertIsNone(infer(q.replace("armature resistance at 75","armature resistance at 50"),("0.865","0.8")))


if __name__=="__main__":
    unittest.main()
