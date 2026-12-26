# SPDX-License-Identifier: Apache-2.0
from test_mmlu_r31q_first import QuantCases
from mmlu_r31q_financial_decomposition import infer as dupont
from mmlu_r31q_depreciation_schedule import infer as dep
from mmlu_r31q_option_pricing import infer as option
from mmlu_r31q_market_concentration import infer as hhi
from mmlu_r31q_income_distribution import infer as gini
from mmlu_r31q_externality import infer as ext
from mmlu_r31q_queueing_multiserver import infer as queue
from mmlu_r31q_sequence_alignment import infer as align
from mmlu_r31q_assignment_matching import infer as assign
from mmlu_r31q_dag_structure import infer as dag

class ThirdQuantWave(QuantCases):
    def test_dupont(self):
        q="Three-factor DuPont analysis using common-period average balance sheet values: net income=$20;sales revenue=$100;average total assets=$50;average shareholders equity=$25. Find "
        self.check(dupont,q+"net profit margin","20%","40%","80%")
        self.check(dupont,q+"total asset turnover","2","4","1")
        self.check(dupont,q+"equity multiplier","2","1/2","4")
        self.check(dupont,q+"return on equity","80%","20%","40%")
        self.check(dupont,q+"return on assets","40%","20%","80%")
        self.assertIsNone(dupont(q.replace("$25","$60")+"return on equity",("1/3","2/3")))
    def test_depreciation(self):
        q="Fixed-rate declining-balance asset depreciation with residual floor and no switch to straight line: asset acquisition cost=$1000;asset residual value=$100;useful life in complete years=4;year number starting at one=4;annual declining balance rate=50%. Find "
        self.check(dep,q+"depreciation expense for specified year","$25","$62.5","$100")
        self.check(dep,q+"end of specified year book value","$100","$62.5","$125")
        self.check(dep,q+"accumulated depreciation at end of specified year","$900","$800","$400")
        q="Sum of years digits asset depreciation with no partial periods: asset acquisition cost=$1000;asset residual value=$100;useful life in complete years=4;year number starting at one=2. Find "
        self.check(dep,q+"depreciation expense for specified year","$270","$360","$450")
        self.check(dep,q+"end of specified year book value","$370","$630","$730")
    def test_option(self):
        q="European put call parity for a nondividend underlying at identical strike and maturity: underlying spot price=$90;strike price=$100;discount factor to maturity=0.9;"
        self.check(option,q+"put option premium=$7. Find call option premium","$7","$3","$10")
        self.check(option,q+"call option premium=$7. Find put option premium","$7","$3","$10")
        q="Black Scholes model for European options on an underlying with no dividends: underlying spot price=$100;strike price=$100;time to maturity in years=1;continuously compounded annual risk free rate=0%;annual volatility=20%. Find "
        self.check(option,q+"call option premium","$7.9656","$10.00","$6.50")
        self.check(option,q+"put delta","-0.46017","0.46017","-0.53983")
        self.assertIsNone(option(q.replace("20%","0%")+"call option premium",("$0","$1")))
    def test_hhi(self):
        q="Market Herfindahl Hirschman concentration analysis: market shares as fractions=[1/2,1/4,1/4]. Find "
        self.check(hhi,q+"Herfindahl Hirschman index on a 10000 point scale","3750","5000","10000")
        self.check(hhi,q+"effective number of equally sized firms","8/3","3","2")
        q="Merger of two firms in a market with unchanged combined market shares: premerger market shares as fractions=[1/2,1/4,1/4];first merging firm index starting at one=2;second merging firm index starting at one=3. Find "
        self.check(hhi,q+"postmerger Herfindahl Hirschman index on a 10000 point scale","5000","3750","6250")
        self.check(hhi,q+"increase in Herfindahl Hirschman index points","1250","2500","3750")
    def test_income(self):
        q="Income distribution of equally weighted households with nonnegative incomes: household incomes in common currency units=[0,2,4,6]. Find "
        self.check(gini,q+"Gini coefficient","5/12","1/2","1/4")
        self.check(gini,q+"mean household income","3","4","2")
        self.check(gini,"Lorenz curve for equally weighted households with nonnegative incomes: household incomes in common currency units=[0,2,4,6];number of poorest households=2. Find cumulative income share of specified bottom households","1/6","1/2","1/3")
    def test_externality(self):
        q="Competitive market with a linear inverse demand and linear private marginal cost and constant marginal external damage: inverse demand intercept=20;positive inverse demand slope magnitude=2;private marginal cost intercept=4;private marginal cost slope=2;constant marginal external damage=4. Find "
        self.check(ext,q+"unregulated equilibrium quantity","4","3","5")
        self.check(ext,q+"socially efficient quantity","3","4","5")
        self.check(ext,q+"unregulated deadweight loss","2","4","8")
        self.check(ext,q+"efficient price received by producers","10","14","8")
        self.check(ext,q+"efficient price paid by consumers","14","10","8")
    def test_queue(self):
        q="Erlang C M/M/c queue with infinite waiting capacity: arrival rate per hour=2;service rate per server per hour=2;number of identical servers=2. Find "
        self.check(queue,q+"probability system is empty","1/3","1/2","2/3")
        self.check(queue,q+"probability arrival must wait","1/3","1/5","1/2")
        self.check(queue,q+"mean waiting time before service in hours","1/6","1/3","1/2")
        self.check(queue,q+"mean total time in system in hours","2/3","1/3","1/2")
        self.assertIsNone(queue(q.replace("arrival rate per hour=2","arrival rate per hour=4")+"probability system is empty",("1/3","0")))
        self.check(queue,q.replace("Erlang C M/M/c queue with infinite waiting capacity","Erlang B M/M/c/c loss system with no waiting room")+"probability of blocking","1/5","1/3","1/2")
        q="Finite capacity M/M/1/K queue with blocked arrivals: arrival rate per hour=2;service rate per server per hour=2;maximum system population including service=2. Find "
        self.check(queue,q+"probability of blocking","1/3","1/2","1/4")
        self.check(queue,q+"mean time in system for admitted arrivals in hours","3/4","1/2","1")
    def test_alignment(self):
        q="Weighted Levenshtein edit distance on integer token sequences with no transpositions: source sequence=[1,2,3];target sequence=[1,3,4];insertion cost=1;deletion cost=2;unequal token substitution cost=2. Find minimum total edit cost"
        self.check(align,q,"3","2","4")
        self.check(align,"Longest common subsequence of two integer token sequences: source sequence=[1,3,2,4];target sequence=[1,2,3,4]. Find length of longest common subsequence","3","4","2")
        self.check(align,"Knuth Morris Pratt prefix function for an integer token sequence: pattern token sequence=[1,2,1,2,1]. Find prefix function vector with proper prefixes","[0,0,1,2,3]","[0,0,1,0,1]","[1,2,3,4,5]")
    def test_matching(self):
        q="Unweighted bipartite graph with rows as left vertices and columns as right vertices: binary edge incidence matrix=[[1,1,0],[1,0,0],[0,0,1]]. Find "
        self.check(assign,q+"maximum matching cardinality","3","2","1")
        self.check(assign,q+"minimum vertex cover cardinality","3","2","1")
        self.check(assign,"Complete one-to-one minimum cost assignment problem: square assignment cost matrix=[[1,2,5],[1,5,2],[3,1,1]]. Find minimum total assignment cost","4","3","5")
        self.assertIsNone(assign(q.replace("[1,1,0]","[2,1,0]")+"maximum matching cardinality",("3","2")))
    def test_dag(self):
        q="Directed graph with adjacency matrix row sending to column and vertices in supplied order: binary adjacency matrix=[[0,1,1],[0,0,0],[0,0,0]]. Find "
        self.check(dag,q+"number of valid topological vertex orders","2","6","3")
        self.check(dag,q+"number of strongly connected components","3","1","2")
        self.check(dag,q+"reflexive transitive closure matrix","[[1,1,1],[0,1,0],[0,0,1]]","[[0,1,1],[0,0,0],[0,0,0]]","[[1,1,1],[1,1,1],[1,1,1]]")
        self.check(dag,q.replace("[0,0,0],[0,0,0]","[1,0,0],[0,0,0]")+"number of strongly connected components","2","1","3")
        self.check(dag,q.replace("[0,0,0],[0,0,0]","[1,0,0],[0,0,0]")+"number of valid topological vertex orders","0","1","2")
