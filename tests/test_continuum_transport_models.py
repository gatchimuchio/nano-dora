# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.continuum_transport_models import find_continuum_transport_models as solve


class ContinuumPhysicsTests(unittest.TestCase):
    def proof(self,q,choices,expected):
        p=solve(q,choices)
        self.assertEqual(len(p),1,(q,p))
        self.assertEqual(choices[p[0][0]],expected,q)
        self.assertEqual(solve(q,choices[::-1]),((len(choices)-1-p[0][0],*p[0][1:]),))

    def test_laminar_and_bernoulli(self):
        q="A fully developed laminar Newtonian flow in a rigid circular pipe has dynamic viscosity = 1 Pa*s, length = 1 m, radius = 1 cm and pressure difference = 1000 Pa. "
        self.proof(q+"Find the volumetric flow rate.",["3.927e-6 m^3/s","7.854e-6 m^3/s","0.003927 m^3/s","1e-8 m^3/s"],"3.927e-6 m^3/s")
        self.proof(q+"Find the mean flow velocity.",["0.0125 m/s","0.025 m/s","0.125 m/s","1.25 m/s"],"0.0125 m/s")
        q="A steady incompressible inviscid flow through two pipe sections has fluid density = 1000 kg/m^3, gravitational acceleration = 10 m/s^2, upstream area = 4 m^2, downstream area = 2 m^2, upstream speed = 2 m/s, upstream absolute pressure = 100 kPa, upstream elevation = 1 m and downstream elevation = 2 m. "
        self.proof(q+"Determine the downstream absolute pressure.",["84 kPa","94 kPa","106 kPa","116 kPa"],"84 kPa")
        self.proof(q+"Find the downstream speed.",["1 m/s","2 m/s","4 m/s","8 m/s"],"4 m/s")

    def test_stokes_and_hydrostatic(self):
        q="A rigid sphere settling in a Newtonian fluid in the Stokes creeping-flow limit has particle density = 2000 kg/m^3, fluid density = 1000 kg/m^3, dynamic viscosity = 1 Pa*s, gravitational acceleration = 9 m/s^2 and particle radius = 1 mm. Determine the signed downward terminal velocity."
        self.proof(q,["2 mm/s","1 mm/s","4 mm/s","0.5 mm/s"],"2 mm/s")
        q="A homogeneous static liquid column has density = 1000 kg/m^3, gravitational acceleration = 10 m/s^2, surface pressure = 100 kPa and depth = 3 m. Find the absolute pressure."
        self.proof(q,["30 kPa","100 kPa","130 kPa","70 kPa"],"130 kPa")
        q="A calorically perfect ideal gas in isentropic flow has specific heat ratio = 1.4 and Mach number = 1. Find the static to stagnation temperature ratio."
        self.proof(q,["5/6","1.2","0.5","0.6"],"5/6")

    def test_conduction(self):
        q="A homogeneous planar slab in one-dimensional steady heat conduction has thickness = 20 mm, area = 2 m^2, temperature difference = 20 K and thermal conductivity = 0.5 W/m/K. "
        self.proof(q+"Find the heat flow rate.",["1000 W","500 W","50 W","100 W"],"1000 W")
        self.proof(q+"Find the thermal resistance.",["0.02 K/W","0.04 K/W","0.4 K/W","0.2 K/W"],"0.02 K/W")
        q="Two perfectly contacting planar slabs in series under steady one-dimensional heat conduction have area = 2 m^2, first slab thickness = 0.1 m, second slab thickness = 0.2 m, first slab conductivity = 1 W/m/K, second slab conductivity = 1 W/m/K, first outer surface temperature = 400 K and second outer surface temperature = 300 K. Find the interface temperature."
        # The explicit model header can start with a non-article; the verbs
        # both singular and plural are accepted by the named model grammar.
        q=q.replace("have area","with area")
        self.proof(q,["366.7 K","350 K","333.3 K","400 K"],"366.7 K")

    def test_lumped_and_diffusion(self):
        q="A lumped capacitance body in Newton cooling with constant ambient temperature has heat capacity = 100 J/K, heat transfer coefficient = 5 W/m^2/K, area = 2 m^2, time = 10 s, initial temperature = 400 K and ambient temperature = 300 K. "
        self.proof(q+"Find the body temperature.",["336.8 K","363.2 K","300 K","400 K"],"336.8 K")
        self.proof(q+"Find the heat lost.",["6.32 kJ","3.68 kJ","10 kJ","1 kJ"],"6.32 kJ")
        q="A steady one-dimensional Fick diffusion through a planar membrane without reaction has diffusion coefficient = 2e-9 m^2/s, thickness = 1 mm, area = 1 m^2, first boundary concentration = 100 mol/m^3 and second boundary concentration = 200 mol/m^3. Find the signed molar flux from side 1 to side 2."
        self.proof(q,["-2e-4 mol/m^2/s","2e-4 mol/m^2/s","-2e-6 mol/m^2/s","2e-6 mol/m^2/s"],"-2e-4 mol/m^2/s")
        q="An unbiased isotropic free Brownian diffusion has diffusivity = 2 m^2/s, elapsed time = 3 s and spatial dimension = 3. Find the rms displacement."
        self.proof(q,["6 m","36 m","3 m","2 m"],"6 m")

    def test_elasticity(self):
        q="A uniform linear elastic rod under uniaxial axial load has area = 1e-4 m^2, Young modulus = 100 GPa, length = 2 m and signed tensile force = 1 kN. "
        self.proof(q+"Find the signed extension.",["0.2 mm","0.1 mm","2 mm","20 mm"],"0.2 mm")
        self.proof(q+"Find the strain energy.",["0.1 J","1 J","10 J","100 J"],"0.1 J")
        q="A closed-end thin-walled cylindrical pressure vessel has gauge pressure = 2 MPa, radius = 0.5 m and thickness = 1 cm. "
        self.proof(q+"Find the hoop stress.",["100 MPa","50 MPa","2 MPa","10 MPa"],"100 MPa")
        self.proof(q+"Find the axial stress.",["100 MPa","50 MPa","2 MPa","10 MPa"],"50 MPa")
        q="A homogeneous stable isotropic linearly elastic solid has Young's modulus = 30 GPa and Poisson's ratio = 0.25. Find the shear modulus."
        self.proof(q,["12 GPa","20 GPa","30 GPa","15 GPa"],"12 GPa")

    def test_oscillator_and_acoustics(self):
        q="A viscously damped linear mechanical oscillator has mass = 1 kg, spring constant = 25 N/m and damping coefficient = 6 kg/s. "
        self.proof(q+"Find the damped angular frequency.",["4 rad/s","5 rad/s","3 rad/s","6 rad/s"],"4 rad/s")
        self.proof(q+"Find the damping ratio.",["0.6","0.4","1","0.3"],"0.6")
        q="A one-dimensional subsonic acoustic Doppler effect with positive velocities in propagation direction has sound speed = 300 m/s, source frequency = 1000 Hz, signed source velocity = 30 m/s and signed observer velocity = -24 m/s. Find the observed frequency."
        self.proof(q,["1200 Hz","1000 Hz","900 Hz","800 Hz"],"1200 Hz")

    def test_reject_boundaries(self):
        c=["1","0.5","0.1","0.2"]
        q="An unbiased isotropic free Brownian diffusion has diffusivity = 2 m^2/s, elapsed time = 3 s and spatial dimension = 4. Find the rms displacement."
        self.assertEqual(solve(q,["1 m","2 m","3 m","4 m"]),())
        q="A homogeneous stable isotropic linearly elastic solid has Young's modulus = 30 GPa and Poisson ratio = 0.5. Find the bulk modulus."
        self.assertEqual(solve(q,["1 GPa","2 GPa","3 GPa","4 GPa"]),())
        q="A viscously damped linear mechanical oscillator has mass = 1 kg, spring constant = 25 N/m and damping coefficient = 11 kg/s. Find the damped angular frequency."
        self.assertEqual(solve(q,["1 rad/s","2 rad/s","3 rad/s","4 rad/s"]),())
        q="A closed-end thin-walled cylindrical pressure vessel has gauge pressure = 2 MPa, radius = 0.5 m and thickness = 10 cm. Find the hoop stress."
        self.assertEqual(solve(q,["10 MPa","5 MPa","2 MPa","20 MPa"]),())


if __name__=="__main__":
    unittest.main()
