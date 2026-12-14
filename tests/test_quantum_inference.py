# SPDX-License-Identifier: Apache-2.0
import math
import unittest

from nanodora.quantum_inference import find_quantum


class QuantumInferenceTests(unittest.TestCase):
    def first(self,q,c):
        findings = find_quantum(q,c)
        self.assertEqual(len(findings),1, findings)
        return findings[0]

    def test_matrix_spread_changes_with_bound_matrix(self):
        q = (r"The state vector is (2, 1, 2). The matrix form of the operator T_z "
             r"has elements in the first row as (2\hbar,0,0), second row as (0,0,0), "
             r"and third row as (0,0,-2\hbar). What is the uncertainty of T_z?")
        # variance 32/9, centered at zero
        self.assertEqual(self.first(q,(r"4\sqrt{2}\hbar/3",r"4\hbar/3",r"2\hbar"))[0],0)
        q2=q.replace("2\\hbar", "3\\hbar")
        self.assertEqual(self.first(q2,(r"2\sqrt{2}\hbar",r"4\hbar/3",r"4\sqrt{2}\hbar/3"))[0],0)
        self.assertEqual(find_quantum(q.replace("uncertainty of T_z", "uncertainty of P_z"),(r"4\sqrt{2}\hbar/3",r"2\hbar")),())

    def test_spin_numbers_not_a_precomputed_case(self):
        q="An electron has spin state (1i, 3). Calculate the expectation value of its spin along y-direction, S_y."
        self.assertEqual(self.first(q,("hbar/10","-3hbar/10","3hbar/10"))[0],1)
        self.assertEqual(self.first(q.replace("(1i, 3)","(-1i, 3)"),("hbar/10","-3hbar/10","3hbar/10"))[0],2)
        self.assertEqual(find_quantum(q,("0.3hbar","-0.3hbar", "-3hbar/10")),())

    def test_degenerate_projector_and_ordered_measurement(self):
        q=("The state vector is (2, 2, 1). The matrix operator A has first row as (0,0,0), second row as (0,0,0), "
           "third row as (0,0,2). The matrix operator B has first row as (1,0,0), second row as (0,-1,0), "
           "third row as (0,0,3). After measuring A, measure B. What is the joint probability of getting 0 for A and -1 for B?")
        self.assertEqual(self.first(q,("1/9","4/9","8/9"))[0],1)

    def test_oscillator_energy_and_combinatorics(self):
        q=(r"A particle moves in an isotropic four-dimensional potential V(r) = \frac{1}{2} m \omega^2 r^2. "
           r"What is the energy of the fourth excited state and how many linearly independent eigenfunctions share it?")
        self.assertEqual(self.first(q,(r"6\hbar\omega, 34",r"6\hbar\omega, 35",r"4\hbar\omega, 35"))[0],1)
        self.assertEqual(self.first(q.replace("four-dimensional","two-dimensional").replace("fourth excited","fifth excited"),(
            r"6\hbar\omega; 6",r"6\hbar\omega; 7",r"5\hbar\omega; 6"))[0],0)

    def test_anisotropic_separation_and_non_linear_rejection(self):
        q="A particle of mass m moves in two dimensions in V(r,theta)=1/2 k*r^2 + 4 k*r^2 cos^2(theta). Find the energy spectrum."
        self.assertEqual(self.first(q,(r"\hbar\sqrt{k/m}(3n_x+n_y+2)",r"\hbar\sqrt{k/m}(n_x+n_y+2)",
                                       r"\hbar\sqrt{k/m}(3n_x+n_y+2+n_x*n_y)"))[0],0)

    def test_rotational_momentum_si_scaling(self):
        q=("A diatomic molecule has rotational and vibrational energy. In its ground state what momentum of an absorbed photon "
           "causes the lowest energy excitation? Mass of atom M = 30 amu; mass of atom N = 10 amu. "
           "The bond length is 1.5 angstrom; vibrational angular frequency = 1.7*10^14 rad/s.")
        p=(1.054571817e-34)**2/(7.5*1.66053906660e-27*(1.5e-10)**2*299792458)
        vals=(f"{p*2:.6g} kg m/s",f"{p:.6g} kg m/s",f"{p*.5:.6g} kg m/s")
        self.assertEqual(self.first(q,vals)[0],1)
        self.assertEqual(self.first(q.replace("1.5 angstrom","1.5 nm"),(f"{p/100:.6g} kg m/s",*vals))[0],0)

    def test_angular_projection_for_allowed_and_forbidden_m(self):
        q=("The coupled angular momentum state is |j1,j2,J,M> = |1,1,2,1>. "
           "What is the joint probability for m1=0, m2=1?")
        self.assertEqual(self.first(q,("0","1/2","1"))[0],1)
        self.assertEqual(self.first(q.replace("m1=0","m1=1"),("0","1/2","1"))[0],0)

    def test_gaussian_reference_entropy(self):
        q=("Consider the non-Gaussianity of a Schrödinger cat state by relative entropy. "
           "The state is (cos(phi)|alpha> + sin(phi)|-alpha>)/N. Calculate for phi=pi/4 and alpha=1.")
        overlap=math.exp(-2)
        nbar=(1-overlap)/(1+overlap)
        n=math.sqrt((.5+nbar+1)*(.5+nbar-1))-.5
        result=(n+1)*math.log1p(n)-n*math.log(n)
        self.assertEqual(self.first(q, (f"{result:.9f} nats", "0.02 nats", "5 nats"))[0],0)

    def test_normalization_bound_changes_the_integral(self):
        q=("A wave function is given by (b / sqrt(2 + x)) + 0.2 * i. The amplitude is nonzero on [2,5]. "
           "What is the positive value of b?")
        value=math.sqrt((1-.2**2*3)/math.log(7/4))
        self.assertEqual(self.first(q,(str(value),str(-value),"0.01"))[0],0)
        self.assertEqual(find_quantum(q.replace("positive value","value"),(str(value),str(-value),"0.01")),())

    def test_cascade_rejects_non_downward_and_l_forbidden_routes(self):
        q=("The hydrogen atom state |5,1,0> decays to |1,0,0> through two electric dipole transitions. "
           "Find a permitted route.")
        # Two E1 steps conserve orbital parity, so opposite-parity endpoints do not work.
        choices=("|5,1,0> → |2,1,0> → |1,0,0>","|5,1,0> → |4,2,0> → |1,0,0>")
        self.assertEqual(find_quantum(q,choices),())
        q2=q.replace("5,1,0","5,0,0")
        choices=tuple(c.replace("5,1,0","5,0,0") for c in choices)
        self.assertEqual(self.first(q2,choices)[0],0)


if __name__=="__main__":
    unittest.main()
