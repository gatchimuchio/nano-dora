# SPDX-License-Identifier: Apache-2.0
import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_r30q_network_flow import infer as flow
from mmlu_r30q_interpolation import infer as interp
from mmlu_r30q_recursions import infer as rec
from mmlu_r30q_hash_memory import infer as mem
from mmlu_r30q_coding_lattice import infer as code
from mmlu_r30q_grammar_algorithms import infer as grammar
from mmlu_r30q_financial_index import infer as index
from mmlu_r30q_cash_conversion import infer as cash
from mmlu_r30q_bond_duration import infer as bond

class SecondQuantWave(unittest.TestCase):
    def check(self,f,q,v,*wrong):
        c=(v,*wrong);p=f(q,c)
        self.assertIsNotNone(p,q);self.assertEqual(p[0],0,(q,p))
        self.assertEqual(f(q,c[::-1])[0],len(c)-1)
        self.assertIsNone(f(q,(v,v,*wrong)))
    def test_flow(self):
        q="Directed capacity network with zero-based vertices: capacity matrix=[[0,3,2,0],[0,0,2,2],[0,0,0,3],[0,0,0,0]]; source vertex=0;sink vertex=3. Find "
        self.check(flow,q+"maximum flow value","5","4","6")
        self.check(flow,q+"reachable vertices from source in the final residual graph","[0]","[0,1]","[0,1,2]")
        self.assertIsNone(flow(q.replace("sink vertex=3","sink vertex=0")+"maximum flow",("0","1")))
    def test_interp(self):
        q="A Lagrange interpolation model has sample abscissas=[0,1,2] and sample ordinates=[1,2,5] and evaluation point=3. Find "
        self.check(interp,q+"interpolated value","10","8","9")
        self.check(interp,q+"interpolant derivative","6","5","4")
        self.check(interp,"Composite Simpson quadrature with equally spaced samples: sample spacing=1;function values=[0,1,4]. Find integral estimate","8/3","3","4")
        q="Cubic Hermite interpolation on one interval: x0=0;x1=1;y0=0;y1=1;m0=0;m1=3;target x=0.5. Find "
        self.check(interp,q+"interpolated value","1/8","1/4","1/2")
        self.check(interp,q+"interpolant derivative","3/4","1/2","1")
        self.assertIsNone(interp(q.replace("x1=1","x1=0")+"interpolated value",("1","0")))
    def test_rec(self):
        q="Homogeneous linear recurrence with zero-based terms: recurrence coefficients in most-recent-first order=[1,1];initial consecutive terms=[0,1];target index=7. Find "
        self.check(rec,q+"target term","13","21","8")
        self.check(rec,q+"sum through the target index","33","34","21")
        q="Complete recursive call tree has branching factor of 3 and depth of 2. Find "
        self.check(rec,q+"number of leaves","9","3","13")
        self.check(rec,q+"total calls","13","9","10")
        q="Divide-and-conquer recurrence T(n)=a*T(n/b)+c*n with T(1)=t: a=2;b=2;n=8;c=1;t=1. Find "
        self.check(rec,q+"total cost","32","24","15")
        self.check(rec,q+"total recursive calls including root","15","8","16")
    def test_mem(self):
        q="Initially empty hash table using h(k)=k mod m with linear probing and wraparound: table size=5;insertion sequence=[4,9,14];queried slot index=1. Find "
        self.check(mem,q+"key in queried slot","14","4","9")
        self.check(mem,q+"total probes including first probe per insertion","6","3","9")
        self.check(mem,"A single-level page table and sequential TLB lookup without page faults has TLB hit rate of 90%, TLB lookup time of 5 ns and memory access time of 100 ns. Find effective memory access time in nanoseconds","115","105","205")
        self.check(mem,"Serial two-level cache hierarchy with local miss probabilities: l1 access time=1 ns;l2 access time=5 ns;l1 miss probability=10%;l2 miss probability=20%;additional main memory latency=100 ns. Find average memory access time","3.5","2.5","6")
    def test_code(self):
        self.check(code,"Binary linear block code over GF(2) with row-message convention: generator matrix=[[1,0,1],[0,1,1]];message bits=[1,1]. Find codeword bits","[1,1,0]","[1,1,1]","[0,0,0]")
        self.check(code,"Binary linear code over GF(2): parity-check matrix=[[1,1,1]];received vector=[1,0,0]. Find syndrome","[1]","[0]")
        q="Binary linear block code over GF(2) from a full row rank generator: generator matrix=[[1,1,1]]. Find "
        self.check(code,q+"minimum hamming distance","3","2","1")
        self.check(code,q+"maximum guaranteed correctable bit errors","1","2","0")
        self.check(code,q+"number of codewords","2","3","1")
        self.check(code,q+"code dimension","1","2","3")
    def test_grammar(self):
        q="Context-free grammar with start symbol S and productions S -> A B; A -> a | epsilon; B -> b. Find "
        self.check(grammar,q+"nullable set","{A}","{A,B}","{S}")
        self.check(grammar,q+"FIRST set of S","{a,b}","{a,epsilon}","{b}")
        self.check(grammar,q+"FIRST set of A","{a,epsilon}","{a}","{b}")
        self.check(grammar,q+"FOLLOW set of A","{b}","{a}","{$}")
        self.check(grammar,q+"FOLLOW set of B","{$}","{b}","{a}")
    def test_index(self):
        q="Price index with base and current prices and quantities on a base-100 scale: base prices=[1,2];current prices=[2,2];base quantities=[2,1];current quantities=[1,1]. Find "
        self.check(index,q+"laspeyres price index","150","125","100")
        self.check(index,q+"paasche price index","400/3","150","125")
        self.check(index,q+"fisher ideal price index","141.42","150","133.33")
        self.check(index,"Cobb-Douglas growth accounting with constant returns and small growth rates: output growth rate=5%;capital growth rate=6%;labor growth rate=2%;capital income share=25%. Find TFP growth rate","2%","1%","3%")
    def test_cash(self):
        q="Annual working capital cycle model: average inventory=100;average accounts receivable=200;average accounts payable=50;annual credit sales=3600;annual cost of goods sold=1800;days per year=360. Find "
        for k,v in (("days inventory outstanding","20"),("days sales outstanding","20"),("days payable outstanding","10"),("operating cycle","40"),("cash conversion cycle","30")):
            self.check(cash,q+k,v,"0","60")
        self.check(cash,"A three-factor DuPont model has net profit margin of 5%, asset turnover of 2 and equity multiplier of 3. Find return on equity","30%","10%","15%")
        q="Linear operating leverage and fixed interest model: fixed operating cost=50;EBIT=100;fixed interest expense=25. Find "
        self.check(cash,q+"degree of operating leverage","1.5","2","3")
        self.check(cash,q+"degree of financial leverage","4/3","2","3")
        self.check(cash,q+"degree of combined leverage","2","1","3")
    def test_bond(self):
        q="Fixed cash flow bond with nominal annual yield compounded per coupon period: cash flows at successive coupon dates=[0,100]; annual yield=0%;coupon periods per year=2. Find "
        self.check(bond,q+"bond price","100","50","200")
        self.check(bond,q+"macaulay duration in years","1","2","0.5")
        self.check(bond,q+"modified duration","1","2","0.5")
        self.check(bond,q+"annual yield convexity","1.5","2","0.5")
        self.check(bond,"First-order bond price sensitivity approximation: initial bond price=100;initial annual yield=5%;modified duration=5;annual yield change=1%. Find approximated new bond price","95","105","90")
if __name__=="__main__":unittest.main()
