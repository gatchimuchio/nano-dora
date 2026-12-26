# SPDX-License-Identifier: Apache-2.0
"""Independent invariant and alternate-algorithm checks on additional synthetic quantities."""
from fractions import Fraction as F
from itertools import combinations,permutations
from math import comb
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
def v(*x):return tuple(F(t) for t in x)
class QuantInvariantTests(unittest.TestCase):
    def test_cholesky_reconstruct_and_exact_boundary(self):
        from mmlu_r34q_cholesky_two import calc
        for A in ((v(9,6),v(6,20)),(v(2,2),v(2,4)),(v(25,-10),v(-10,13))):
            x,y,z,d,D=calc(A)
            self.assertAlmostEqual(float(x*x),float(A[0][0]))
            self.assertAlmostEqual(float(x*y),float(A[0][1]))
            self.assertAlmostEqual(float(y*y+z*z),float(A[1][1]))
            self.assertAlmostEqual(float(d*d),float(D))
        with self.assertRaises(ValueError):calc((v(2,2),v(2,2)))
        eps=F(1,10**40)
        self.assertGreater(calc((v(2,2),v(2,2+eps)))[2],0)
    def test_reflection_involution(self):
        from mmlu_r34q_householder_reflection import calc
        for x,n in ((v(-2,3,5),v(3,2,1)),(v(2,4),v(1,-3))):
            y,_,dy,sy,_=calc(x,n)
            self.assertEqual(calc(y,n)[0],x)
            self.assertEqual(sy,sum(t*t for t in x))
            self.assertEqual(dy,-sum(a*b for a,b in zip(x,n)))
    def test_crt_observations(self):
        from mmlu_r34q_crt_coprime import calc
        for a,m in ((v(1,3,7),v(2,5,11)),(v(0,1),v(4,9)),(v(5),v(7))):
            x,P,z,neg=calc(a,m,F(3))
            self.assertEqual(tuple(x%u for u in m),a)
            self.assertTrue(0<=x<P and -P<=neg<0)
            self.assertEqual(z-x,3*P)
    def test_weighted_interval_alternate_enumeration(self):
        from mmlu_r34q_weighted_interval_optimum import calc
        A=(v(0,4,8),v(0,2,4),v(2,4,4),v(4,6,1),v(3,7,6),v(7,8,2))
        sets=[]
        for k in range(len(A)+1):
            for S in combinations(A,k):
                if all(b[0]>=a[1] or a[0]>=b[1] for a,b in combinations(S,2)):
                    sets.append((sum(s[2] for s in S),k))
        m=max(s[0] for s in sets);K=[k for z,k in sets if z==m]
        self.assertEqual(calc(A),(m,len(K),min(K),max(K)))
    def test_cyk_catalan_family(self):
        from mmlu_r34q_cyk_parse_counts import calc
        for n in range(1,8):
            x,pre,_,_=calc((v(1,1,1),),(v(1,3),),v(*([3]*n)),F(1))
            self.assertEqual(x,comb(2*n-2,n-1)//n)
            self.assertEqual(pre,tuple(comb(2*k-2,k-1)//k for k in range(1,n+1)))
    def test_tank_volume_and_film_momentum(self):
        from mmlu_r34q_constant_area_tank_drain import calc as drain
        from mmlu_r34q_vertical_viscous_film import calc as film
        A=F(12);h=F(4)
        for t in v(0,3,12,100):
            _,z,r,d,q=drain(A,F(1),F(2),F(1,2),h,t)
            self.assertEqual(r+d,A*h)
            self.assertEqual(r,A*z)
            self.assertGreaterEqual(q,0)
        x,s,m,q,w,z=film(*v(3,4,2,3,3))
        self.assertEqual(x,s);self.assertEqual(q,3*m);self.assertEqual(z,0);self.assertEqual(w,24)
    def test_binary_flash_mass_balance(self):
        from mmlu_r34q_binary_ideal_flash import calc
        for a,b,p,z in (v(4,1,2,F(1,2)),v(8,2,5,F(13,20))):
            x,y,f,l,_,p1,p2=calc(a,b,p,z)
            self.assertEqual(f*y+l*x,z);self.assertEqual(f+l,1)
            self.assertEqual(p1+p2,p);self.assertEqual(p1/p,y)
    def test_population_and_selection_conservation(self):
        from mmlu_r34q_theoretical_sir_rates import calc
        from mmlu_r34q_diploid_viability_selection import calc as viab
        for s,i,b,g in (v(F(3,5),F(1,5),3,2),v(0,1,1,2),v(1,0,1,2)):
            a,h,c,*_=calc(s,i,1-s-i,b,g)
            self.assertEqual(a+h+c,0)
        for p,a,b,c in (v(F(1,3),1,F(1,3),F(3,4)),v(F(3,4),1,1,1)):
            _,f,s,q,d=viab(p,a,b,c)
            self.assertEqual(sum(f),1);self.assertEqual(s+q,1)
            self.assertEqual(s,f[0]+f[1]/2);self.assertEqual(p+d,s)
    def test_cost_allocation_conservation(self):
        from mmlu_r34q_activity_based_costing import calc
        from mmlu_r34q_reciprocal_service_department_cost import calc as reciprocal
        from mmlu_r34q_joint_cost_net_realizable import calc as joint
        R,P,U,C=calc(v(70,25),(v(4,6),v(3,2)),v(2,3))
        self.assertEqual(C,95);self.assertEqual(sum(P),95)
        self.assertEqual(tuple(x*y for x,y in zip(U,v(2,3))),P)
        A,B,x,y,p,q,C=reciprocal(*v(31,27,F(1,7),F(1,3)))
        self.assertEqual(A,31+y);self.assertEqual(B,27+x);self.assertEqual(p+q,58)
        N,W,J,P,T=joint(F(77),v(131,181,91),v(11,41,21))
        self.assertEqual(sum(J),77);self.assertEqual(sum(P),sum(N)-77)
    def test_shapley_permutations(self):
        from mmlu_r34q_cooperative_shapley_value import calc
        A=v(0,2,5,10,1,7,13,18)
        sh=calc(F(3),A)[0]
        sums=[F(0)]*3
        for order in permutations(range(3)):
            S=0
            for i in order:
                T=S|(1<<i);sums[i]+=A[T]-A[S];S=T
        self.assertEqual(sh,tuple(t/6 for t in sums));self.assertEqual(sum(sh),A[-1])
    def test_unequal_cost_cournot_fo_conditions(self):
        from mmlu_r34q_asymmetric_cournot_interior import calc
        a=F(35);b=F(2);c=v(1,6,7)
        p,q,Q,profits,CS=calc(a,b,c)
        self.assertEqual(sum(q),Q);self.assertEqual(p,a-b*Q)
        for cost,x,profit in zip(c,q,profits):
            self.assertEqual(p-b*x-cost,0)
            self.assertEqual(profit,x*(p-cost))
    def test_rate_decomposition_reconciliation(self):
        from mmlu_r34q_kitagawa_two_rate_decomposition import calc
        a=v(F(1,3),F(2,3));b=v(F(4,5),F(1,5));u=v(F(1,4),F(2,5));v2=v(F(1,8),F(4,5))
        x,y,d,composition,rate=calc(a,b,u,v2)
        self.assertEqual(x-y,d);self.assertEqual(composition+rate,d)
if __name__=="__main__":unittest.main()
