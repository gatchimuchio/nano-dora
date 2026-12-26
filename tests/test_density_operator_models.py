# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.density_operator_models import find_density_operator_models as solve


class QuantumDensityTests(unittest.TestCase):
    def prove(self,q,choices,expected):
        p=solve(q,choices)
        self.assertEqual(len(p),1,(q,p))
        self.assertEqual(choices[p[0][0]],expected,q)
        self.assertEqual(solve(q,choices[::-1]),((len(choices)-1-p[0][0],*p[0][1:]),))

    def test_mixed_state_spectrum_entropy(self):
        q="A quantum density matrix has rho = [[1/2, i/4],[-i/4,1/2]]. "
        self.prove(q+"Find the purity.",["5/8","1/2","3/4","1"],"5/8")
        self.prove(q+"Determine the largest eigenvalue.",["0.75","0.25","0.5","1"],"0.75")
        self.prove(q+"Find the Bloch y component.",["-1/2","1/2","0","1"],"-1/2")
        self.prove(q+"Calculate the von Neumann entropy in bits.",["0.8113 bits","0.5 bits","1 bit","0.5623 bits"],"0.8113 bits")
        q="A finite-dimensional density operator with density matrix = (1/3,0,0;0,1/3,0;0,0,1/3). Find the von Neumann entropy in nats."
        self.prove(q,["ln(3) nats","ln(2) nats","1/3 nats","1 nats"],"ln(3) nats")

    def test_observables_and_projectors(self):
        q="A finite-dimensional quantum state has rho = [[3/4,0],[0,1/4]]; observable A = [[1,0],[0,-1]]. "
        self.prove(q+"Find the expectation value of observable A.",["1/2","1","-1/2","0"],"1/2")
        self.prove(q+"Find the variance of observable A.",["3/4","1/4","1","0"],"3/4")
        q="A quantum density matrix has rho = [[1/2,1/2],[1/2,1/2]]; projector P = [[1/2,1/2],[1/2,1/2]]. Find the projector outcome probability."
        self.prove(q,["100%","50%","25%","0%"],"100%")

    def test_two_qubit_partial_trace(self):
        q="A two-qubit pure state in computational basis order 00, 01, 10, 11 has state vector = [sqrt(3)/2,0,0,1/2]. "
        self.prove(q+"Find the purity of qubit a.",["5/8","1/2","3/4","1"],"5/8")
        self.prove(q+"Find the entanglement entropy in bits.",["0.8113 bits","0.5 bits","0 bits","1 bit"],"0.8113 bits")
        q="A two-qubit pure state in computational basis order 00, 01, 10, 11 has state vector = [0,1/sqrt(2),0,i/sqrt(2)]. Find the von Neumann entropy of qubit b in bits."
        self.prove(q,["0 bits","0.5 bits","0.8113 bits","1 bit"],"0 bits")

    def test_channel_and_unitary(self):
        q="A finite-dimensional quantum channel has input density matrix = [[0,0],[0,1]]; Kraus operator 0 = [[1,0],[0,sqrt(3)/2]]; Kraus operator 1 = [[0,1/2],[0,0]]. "
        self.prove(q+"Find the output purity.",["5/8","1/2","3/4","1"],"5/8")
        self.prove(q+"Find the output Bloch z component.",["-1/2","1/2","-1","1"],"-1/2")
        q="A finite-dimensional quantum state has rho = [[1,0],[0,0]]; unitary U = [[0,1],[1,0]]. Find the output Bloch z component."
        self.prove(q,["-1","1","0","1/2"],"-1")

    def test_reject_invalid_operators(self):
        c=["0","1/2","1","2"]
        qs=(
          "A finite-dimensional quantum state has rho = [[1/2,1],[1,1/2]]. Find the purity.",
          "A finite-dimensional quantum state has rho = [[1/2,i/2],[i/2,1/2]]. Find the purity.",
          "A finite-dimensional quantum state has rho = [[1,0],[0,1]]. Find the purity.",
          "A finite-dimensional quantum state has rho = [[1,0],[0,0]]; observable = [[0,1],[0,0]]. Find the variance of observable.",
          "A finite-dimensional quantum state has rho = [[1,0],[0,0]]; projector = [[1/2,0],[0,1/2]]. Find the projector outcome probability.",
          "A finite-dimensional quantum channel has rho = [[1,0],[0,0]]; Kraus operator 0 = [[1/2,0],[0,1/2]]. Find the output purity.",
          "A finite-dimensional quantum state has rho = [[1,0],[0,0]]; unitary = [[1,1],[0,1]]. Find the output purity.",
          "A two-qubit pure state in computational basis order 00, 01, 10, 11 has state vector = [1,0,0,1]. Find the purity of qubit a.",
        )
        for q in qs:
            self.assertEqual(solve(q,c),(),q)
        self.assertEqual(solve("A finite-dimensional density operator has rho = [[1,0],[0,0]]. Find the purity.",["1","100%","0","0.5"]),())


if __name__=="__main__":
    unittest.main()
