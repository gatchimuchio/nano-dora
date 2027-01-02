# SPDX-License-Identifier: Apache-2.0
"""Authored synthetic tests; no evaluation data and no benchmark entry points."""
from pathlib import Path
import sys
import unittest
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks'/'mmlu-pro'))
from mmlu_r46_constraint_ops import infer as csp
from mmlu_r46_probability_ops import infer as probability
from mmlu_r46_markov_ops import infer as markov
from mmlu_r46_combinatorial_opt import infer as combinatorial
from mmlu_r46_linear_opt import infer as linear_opt
from mmlu_r46_decision_tree import infer as tree
from mmlu_r46_bayesian_network import infer as bn
from mmlu_r46_reasoning_registry import infer as registry
RULES=set();CHECKS=[]

def wrong(v):
    if v=='yes':return 'no'
    if v=='no':return 'yes'
    try:return str(F(v)+1)
    except (ValueError,ZeroDivisionError):return 'unrelated'

C='The finite integer variables are a,b,c. Each variable has domain [1,2,3]. a,b,c are all different. a is less than b'
# Admissible rows (1,2,3),(1,3,2),(2,3,1).
C2='The finite integer variables are a,b. The domain of a is all integers from 0 to 4 inclusive. The domain of b is [1,2,3]. a is even. The sum of a,b is at most 5. If a equals 4 then b equals 1'
# rows (0,1),(0,2),(0,3),(2,1),(2,2),(2,3),(4,1)
P=('The complete sample space is a,b,c,d. The probabilities in sample-space order are [1/8,3/8,1/4,1/4]. '
 'Event e is {a,b}. Event f is {b,c}. Event g is {c,d}. Event h is {b}. Event t is {a,b,c}. '
 'Random variable x has values [0,2,4,6] in sample-space order. Random variable y has values [1,1,0,0] in sample-space order. '
 'Action safe has payoffs [3,3,3,3] in sample-space order. Action risk has payoffs [-1,1,7,7] in sample-space order. '
 'Action poor has payoffs [0,0,0,0] in sample-space order')
# E[X]=13/4, second moment 29/2, Var=63/16. E[Y]=1/2. E[XY]=3/4, Cov=-7/8.
M='The complete Markov chain has states a,b. The transition matrix is [[1/2,1/2],[0,1]]. The initial state is a. Reward r in state order is [1,3]'
M2='The complete Markov chain has states a,b. The transition matrix is [[0,1],[1,0]]. The initial state is a. Reward r in state order is [1,3]'
K='The complete 0-1 knapsack has items a,b,c. Item a has weight 2 and value 5. Item b has weight 3 and value 7. Item c has weight 4 and value 8. The capacity is 5'
# empty, a, b, c, ab
S='The complete set-cover universe is a,b,c. Covering set x contains {a,b} and costs 2. Covering set y contains {c} and costs 1. Covering set z contains {a,b,c} and costs 4'
# 8 feasible; 5 covers x+y,z,x+z,y+z,x+y+z. Disjoint: empty,x,y,z,xy
A='The complete assignment problem has workers a,b. Jobs are x,y,z. The cost matrix is [[1,4,3],[3,2,6]]'
# tuple xy=3, xz=7, yx=7, yz=10, zx=6, zy=5
L=('The bounded linear optimization variables are x,y. Variable x is between 0 and 4 inclusive. Variable y is between 0 and 4 inclusive. '
 'Constraint c is x plus y is at most 4. Objective profit is 2 times x plus y. Objective total is x plus y')

class ReasoningOps(unittest.TestCase):
    def check(self,f,b,q,v,w=None):
        t=b+'. '+q.rstrip('?')+'?';o=(w or wrong(v),v);p=f(t,o)
        self.assertIsNotNone(p,(q,v,o));self.assertEqual(p[0],1,(q,v,p));self.assertEqual(f(t,o[::-1]),(0,*p[1:]));self.assertIsNone(f(t,(v,v)));RULES.add(p[1]);CHECKS.append(p[1])
    def many(self,f,b,cases):
        for q,v in cases:
            with self.subTest(q=q):self.check(f,b,q,v)
    def test_csp(self):
        self.many(csp,C,(
          ('Is the constraint system satisfiable','yes'),('Is the feasible assignment unique','no'),('What is the number of feasible assignments','3'),('What is the number of infeasible assignments','24'),
          ('What is the fraction of assignments that are feasible','1/9'),('How many feasible assignments satisfy a equals 1','2'),
          ('What is the probability that a equals 1 given that b equals 3 under a uniform feasible assignment','1/2'),('What is the probability that c equals 3 under a uniform feasible assignment','1/3'),
          ('Must a is less than b','yes'),('Can c equals 3','yes'),('Can not a equals 3','yes'),('What is the minimum feasible value of a','1'),('What is the maximum feasible value of a','2'),
          ('What is the expected feasible value of a','4/3'),('What is the variance of a','2/9'),('What is the number of possible values of a','2'),('What is the number of impossible domain values of a','1'),
          ('What are the possible values of a','[1,2]'),('What is the most frequent value of a','1'),('What is the frequency of most frequent value of a','2'),
          ('What is the covariance of a and b','1/9'),('What is the correlation squared of a and b','1/4'),('Are a and b independent under a uniform feasible assignment','no'),
          ('What is the number of distinct feasible tuples of a,b','3'),('What is the number of forced variables','0'),('What are the forced variables','{}'),
          ('What is the minimum of a plus c','3'),('What is the maximum of b plus c','5'),('What is the number of feasible assignments maximizing a','1'),('What is the unique feasible tuple a,b maximizing a','[2,3]')))
        self.many(csp,C2,(('What is the number of feasible assignments','7'),('What is the maximum of a plus b','5'),('What is the number of feasible assignments satisfying a has remainder 0 modulo 4','4')))
        self.many(csp,'The finite integer variables are a,b. Each variable has domain [1,2]. The complete allowed tuples for a,b are (1,2)',(('What is the forced value of a','1'),('What is the unique feasible tuple of a,b','[1,2]'),('What are the forced variables','{a,b}')))
        for t in ('a,b are consecutive integers','a,b are pairwise coprime','a,b are strictly increasing','a,b are nondecreasing','a,b are nonincreasing','a,b are strictly decreasing','a,b are all equal','a is divisible by 2','a is between 1 and 2 inclusive','Exactly 1 of a,b equal 1','Either a equals 1 or b equals 1 but not both','Both a equals 1 and b equals 2','If a equals 1 then b equals 2','a equals 1 if and only if b equals 2','Not (a equals 1)'):
            count={'a,b are consecutive integers':2,'a,b are pairwise coprime':3,'a,b are strictly increasing':1,'a,b are nondecreasing':3,'a,b are nonincreasing':3,'a,b are strictly decreasing':1,'a,b are all equal':2,'a is divisible by 2':2,'a is between 1 and 2 inclusive':4,'Exactly 1 of a,b equal 1':2,'Either a equals 1 or b equals 1 but not both':2,'Both a equals 1 and b equals 2':1,'If a equals 1 then b equals 2':3,'a equals 1 if and only if b equals 2':2,'Not (a equals 1)':2}[t]
            with self.subTest(t=t):self.check(csp,'The finite integer variables are a,b. Each variable has domain [1,2]. '+t,'What is the number of feasible assignments',str(count))
    def test_probability(self):
        self.many(probability,P,(
          ('What is the probability of e','1/2'),('What is the probability of not e','1/2'),('What is the probability of e and f','3/8'),('What is the probability of e or f','3/4'),
          ('What is the probability of e given f','3/5'),('What is the probability of f given e','3/4'),('What are the odds in favor of f','5/3'),('What are the odds against f','3/5'),
          ('Are e and g mutually exclusive','yes'),('Are e and g equally likely','yes'),('Are e and f independent','no'),('Does h imply e','yes'),('Are events e,g a partition','yes'),
          ('Are events e,g mutually exclusive','yes'),('Are events e,g exhaustive','yes'),('Are events e,f,g pairwise independent','no'),('Are events e,f,g mutually independent','no'),
          ('What is the number of outcomes in e','2'),('What is the number of positive-probability outcomes in e','2'),('What are the outcomes in e','{a,b}'),
          ('What is the bayes factor for e versus g given f','3/2'),('What is the posterior odds ratio for e versus g given f','3/2'),
          ('What is the sensitivity of test f for condition e','3/4'),('What is the specificity of test f for condition e','1/2'),('What is the positive predictive value of test f for condition e','3/5'),
          ('What is the negative predictive value of test f for condition e','2/3'),('What is the false positive rate of test f for condition e','1/2'),('What is the false negative rate of test f for condition e','1/4'),
          ('What is the accuracy of test f for condition e','5/8'),('What is the balanced accuracy of test f for condition e','5/8'),('What is the f1 score of test f for condition e','2/3'),
          ('What is the positive likelihood ratio of test f for condition e','3/2'),('What is the negative likelihood ratio of test f for condition e','1/2'),
          ('What is the expected value of x','13/4'),('What is the variance of x','63/16'),('What is the second moment of x','29/2'),('What is the third moment of x','73'),
          ('What is the expected absolute deviation from the mean of x','7/4'),('What is the minimum possible value of x','0'),('What is the maximum possible value of x','6'),('What is the support size of x','4'),
          ('What is the mode of x','2'),('What is the probability of a value above the mean of x','1/2'),('What is the probability of a value below the mean of x','1/2'),
          ('What is the coefficient of variation squared of x','63/169'),('What is the collision probability of x','9/32'),('What is the probability that x equals 4','1/4'),
          ('What is the 1/2 quantile of x','2'),('What is the covariance of x and y','-7/8'),('What is the correlation squared of x and y','7/9'),('Are random variables x and y independent','no'),
          ('What is the expected conditional variance of x across partition e,g','7/8'),('What is the variance of conditional expectation of x across partition e,g','49/16'),
          ('What is the maximum expected payoff','15/4'),('What is the expected value with perfect information','5'),('What is the expected value of perfect information','5/4'),
          ('What is the maximin payoff','3'),('What is the maximax payoff','7'),('What is the minimax regret','4'),('What is the minimum expected regret','5/4'),
          ('What is the expected payoff of action risk','15/4'),('What is the worst-case payoff of action risk','-1'),('What is the best-case payoff of action risk','7'),
          ('What is the expected regret of action risk','5/4'),('What is the maximum regret of action risk','4'),('What is the probability of loss of action risk','1/8'),
          ('What is the probability of being optimal of action risk','1/2'),('Which action has highest expected payoff','risk'),('Which action has greatest worst-case payoff','safe'),
          ('Which action has greatest best-case payoff','risk'),('Which action has lowest expected regret','risk'),('Does action safe strictly dominate action poor','yes'),('Does action safe weakly dominate action poor','yes'),
          ('Does action safe first-order stochastically dominate action poor','yes'),('What is the expected payoff with information from partition e,g','5'),('What is the expected value of information from partition e,g','5/4'),
          ('Which action maximizes expected payoff given e','safe'),('Which action maximizes mean minus 1 times variance','safe')))
        self.check(probability,P,'What is the expected value of x given e','3/2')
        self.check(probability,P,'What is the probability that x equals 2 given e','3/4')
    def test_markov(self):
        self.many(markov,M,(
          ('What is the transition probability from a to b','1/2'),('What is the 3-step transition probability from a to b','7/8'),('What is the 2-step transition matrix','[[1/4,3/4],[0,1]]'),
          ('What is the distribution after 2 steps','[1/4,3/4]'),('What is the probability of being in b after 2 steps','3/4'),('What is the probability of path a,b,b','1/2'),('What is the probability of path a,a,b given start','1/4'),
          ('What is the probability of ever hitting b','1'),('What is the expected time to first hit b','2'),('What is the probability of first hitting b within 2 steps','3/4'),('What is the probability of first hitting b at exactly 2 steps','1/4'),
          ('What is the probability of first hitting b after more than 2 steps','1/4'),('What is the expected return time to b','1'),('What is the probability of ever returning to a','1/2'),
          ('What is the stationary distribution','[0,1]'),('What is the number of stationary distributions','1'),('What is the number of communicating classes','2'),('What is the number of closed communicating classes','1'),
          ('What is the number of transient states','1'),('What is the number of recurrent states','1'),('What is the number of absorbing states','1'),('What is the number of nonabsorbing states','1'),
          ('What are the transient states','{a}'),('What are the recurrent states','{b}'),('What are the absorbing states','{b}'),('What is the number of free parameters in the stationary distribution','0'),
          ('What is the stationary probability of b','1'),('What is the period of a','1'),('What is the communicating class of a','{a}'),('Is a absorbing','no'),('Is a recurrent','no'),('Is a transient','yes'),('Is a aperiodic','yes'),('Do a and b communicate','no'),
          ('Is the chain irreducible','no'),('Is the chain aperiodic','yes'),('Is the chain ergodic','no'),('Is the chain absorbing','yes'),('Does the chain have a unique stationary distribution','yes'),
          ('What is the expected number of visits to a during the first 3 states','7/4'),('What is the expected total reward r during the first 3 states','11/2'),('What is the expected reward r after 2 steps','5/2'),
          ('What is the expected discounted total reward r with discount 1/2','10/3'),('What is the long-run expected reward r under the stationary distribution','3'),('What is the total variation distance from stationarity after 2 steps','1/4'),
          ('What is the fundamental matrix of transient states','[[2]]'),('What is the expected total visits to transient state a','2'),('What is the probability of eventual absorption in b','1'),('What is the expected time to absorption','2')))
        self.many(markov,M2,(('Is the chain irreducible','yes'),('Is the chain aperiodic','no'),('What is the period of a','2'),('What is the stationary distribution','[1/2,1/2]'),('What is the expected return time to a','2')))
    def test_knapsack(self):
        self.many(combinatorial,K,(
          ('Is there a feasible selection','yes'),('What is the number of feasible selections','5'),('What is the maximum total value','12'),('What is the minimum total value','0'),('What is the maximum feasible weight','5'),('What is the minimum feasible weight','0'),
          ('What is the maximum number of selected items','2'),('What is the minimum number of selected items','0'),('What is the number of maximum-value selections','1'),('What is the unique maximum-value selection','{a,b}'),
          ('What is the minimum weight among maximum-value selections','5'),('What is the maximum weight among maximum-value selections','5'),('What is the maximum-value selection of minimum weight','{a,b}'),
          ('What is the unused capacity in the lightest maximum-value selection','0'),('What are the items in every maximum-value selection','{a,b}'),('What are the items in any maximum-value selection','{a,b}'),('What are the items in no maximum-value selection','{c}'),
          ('What is the number of distinct pareto-optimal weight-value pairs','5'),('What is the number of pareto-optimal selections','5'),('What is the minimum weight to achieve value at least 7','3'),('What is the number of feasible selections worth at least 7','3'),
          ('What is the maximum value with item c','8'),('What is the maximum value without item a','8'),('What is the marginal loss from excluding item a','4'),('Can items a,b form a feasible selection','yes'),
          ('What is the total value of selection a,b','12'),('What is the total weight of selection a,b','5'),('What is the unused capacity of selection b','2')))
    def test_set_system(self):
        self.many(combinatorial,S,(
          ('Is the universe coverable','yes'),('Does an exact cover exist','yes'),('What is the number of covers','5'),('What is the number of exact covers','2'),('What is the number of packings','5'),('What is the number of feasible selections','8'),
          ('What is the minimum number of sets in a cover','1'),('What is the minimum cost of a cover','3'),('What is the minimum cost of an exact cover','3'),('What is the maximum number of pairwise disjoint sets','2'),('What is the maximum coverage by a packing','3'),
          ('What is the maximum coverage by any feasible selection','3'),('What is the minimum-cost cover','{x,y}'),('What is the minimum-cardinality cover','{z}'),('What is the minimum-cost exact cover','{x,y}'),('What is the maximum-cardinality packing','{x,y}'),
          ('What is the number of minimum-cost covers','1'),('What is the number of minimum-cardinality covers','1'),('What is the number of minimum-cost exact covers','1'),('What is the number of maximum-cardinality packings','1'),
          ('What are the sets in every minimum-cost cover','{x,y}'),('What are the sets in any minimum-cost cover','{x,y}'),('What is the number of inclusion-minimal covers','2'),('What is the number of inclusion-maximal packings','2'),
          ('What is the coverage size of selection x','2'),('What are the covered elements of selection x','{a,b}'),('What are the uncovered elements of selection x','{c}'),('What is the total cost of selection x','2'),
          ('What is the number of sets covering element b','2'),('What is the maximum coverage using at most 1 sets','3'),('What is the minimum cost to cover at least 2 elements','2'),('Is selection x,y a cover','yes')))
        self.check(combinatorial,S+'. The budget is 2','What is the maximum coverage under the budget','2')
    def test_assignment(self):
        self.many(combinatorial,A,(
          ('Is a complete assignment possible','yes'),('What is the number of feasible complete assignments','6'),('What is the minimum total assignment cost','3'),('What is the maximum total assignment cost','10'),('What is the minimum maximum individual cost','2'),('What is the maximum minimum individual cost','4'),
          ('What is the minimum individual cost range','0'),('What is the number of minimum-cost assignments','1'),('What is the number of maximum-cost assignments','1'),('What is the number of bottleneck-optimal assignments','1'),
          ('What is the minimum-cost assignment','{(a,x),(b,y)}'),('What is the maximum-cost assignment','{(a,y),(b,z)}'),('What is the bottleneck-optimal assignment','{(a,x),(b,y)}'),
          ('What are the pairs in every minimum-cost assignment','{(a,x),(b,y)}'),('What are the pairs in any minimum-cost assignment','{(a,x),(b,y)}'),('What are the pairs in no minimum-cost assignment','{(a,y),(a,z),(b,x),(b,z)}'),
          ('What is the job of worker a in every minimum-cost assignment','x'),('What is the minimum total cost with worker a assigned to job z','5'),('What is the maximum total cost with worker a assigned to job z','6'),('What is the number of feasible assignments with worker a assigned to job z','2'),
          ('What is the cost increase from prohibiting worker a from job x','2'),('What is the number of feasible assignments with total cost at most 6','3'),('Is the assignment x,y feasible','yes'),('What is the second-smallest distinct total assignment cost','5')))
    def test_linear(self):
        self.many(linear_opt,L,(
          ('Is the linear system feasible','yes'),('What is the number of vertices of the feasible region','3'),('Is point [2,2] feasible','yes'),('What is the dimension of the feasible region','2'),('What is the centroid of the vertices','[4/3,4/3]'),
          ('What is the number of constraints active at every feasible point','0'),('What are the constraints active at every feasible point','{}'),('What are the constraints active at some vertex','{c,bound_x_upper,bound_x_lower,bound_y_upper,bound_y_lower}'),('What is the area of the feasible region','8'),
          ('What is the maximum of objective profit','8'),('What is the minimum of objective profit','0'),('What is the maximum attainable value of variable x','4'),('What is the minimum attainable value of variable y','0'),
          ('Does objective profit have a unique maximizer','yes'),('What is the maximizing point for objective profit','[4,0]'),('What is the number of optimal vertices when maximizing objective total','2'),('What is the dimension of the optimal face when maximizing objective total','1'),
          ('What are the constraints active at every optimum when maximizing objective total','{c}'),('What is the number of constraints active at every optimum when maximizing objective total','1'),
          ('What is the lexicographic optimum point when maximizing objective total then minimizing x','[0,4]'),('Is point [0,4] a vertex','yes'),('What is the number of active constraints at point [2,2]','1'),('What are the active constraints at point [2,2]','{c}'),
          ('What is the minimum slack of constraint c','0'),('What is the maximum slack of constraint c','4'),('Is constraint c active at every optimum when maximizing objective total','yes')))
        self.check(linear_opt,'The bounded linear optimization variables are x,y. Variable x is between 0 and 4 inclusive. Variable y is between 0 and 4 inclusive. x equals y','What is the dimension of the feasible region','1')
    def test_decision_tree(self):
        b='The complete decision tree starts at node r. Decision node r can choose safe,risk. Terminal node safe has payoff 3. Chance node risk has branches l:1/4,h:3/4. Terminal node l has payoff -1. Terminal node h has payoff 7'
        self.many(tree,b,(
          ('What is the optimal expected payoff','5'),('What is the minimum expected payoff','3'),('What is the optimal guaranteed payoff','3'),('What is the maximum possible payoff','7'),
          ('What is the number of deterministic contingent policies','2'),('What is the number of optimal deterministic contingent policies','1'),('What is the maximum tree depth','2'),('What is the number of leaf nodes','3'),
          ('What is the number of decision nodes','1'),('What is the number of chance nodes','1'),('What is the number of nodes','5'),('What is the expected optimal payoff from node risk','5'),('What is the minimum expected payoff from node risk','5'),
          ('What is the guaranteed optimal payoff from node risk','-1'),('What is the maximum possible payoff from node risk','7'),('What is the number of deterministic contingent policies from node risk','1'),('What is the number of optimal deterministic contingent policies from node risk','1'),
          ('What is the optimal choice at node r','risk'),('What are all optimal choices at node r','{risk}'),('What is the number of optimal choices at node r','1'),('What is the unique maximin choice at node r','safe'),('What is the unique minimum-expected-payoff choice at node r','safe'),
          ('What is the expected payoff after choosing risk at node r','5'),('What is the expected opportunity loss from choosing safe at node r','2'),('Does choosing safe at node r maximize expected payoff','no'),
          ('What is the optimal expected utility with squared payoff','37'),('What is the optimal expected absolute payoff','11/2'),('What is the maximum probability of payoff at least 6','3/4'),('What is the maximum probability of payoff below 0','1/4'),
          ('What is the optimal expected discounted payoff with discount 1/2','3/2'),('What is the probability of terminal h under the optimal policy','3/4'),('What is the probability of terminal h under the uniform random policy','3/8'),
          ('What is the probability of negative payoff under the optimal policy','1/4'),('What is the probability of payoff at least 6 under the optimal policy','3/4'),('What is the expected payoff under the optimal policy','5'),('What is the expected payoff under the uniform random policy','4'),
          ('What is the variance of payoff under the optimal policy','12'),('What is the minimum possible payoff under the optimal policy','-1'),('What is the maximum possible payoff under the optimal policy','7'),
          ('What is the number of reachable positive-probability terminals under the optimal policy','2'),('What is the most probable terminal under the optimal policy','h'),('What is the number of terminal descendants of node risk','2'),('What is the depth of node h','2')))
        tie='The complete decision tree starts at node r. Decision node r can choose a,b. Terminal node a has payoff 5. Terminal node b has payoff 5'
        self.check(tree,tie,'What is the number of optimal choices at node r','2')
        self.check(tree,tie,'What are all optimal choices at node r','{a,b}')
        self.assertIsNone(tree(tie+'. What is the optimal choice at node r?',('a','b')))
        self.assertIsNone(tree(tie+'. What is the probability of terminal a under the optimal policy?',('0','1')))
        self.assertIsNone(tree(b+'. Terminal node stray has payoff 5. What is the optimal expected payoff?',('5','3')))
        self.assertEqual(registry(b+'. What is the optimal expected payoff?',('3','5')),tree(b+'. What is the optimal expected payoff?',('3','5')))
    def test_bayesian_network(self):
        b='The complete binary causal Bayesian network has variables a,b,c. Node a has no parents and probability 1/2 of being true. Node b has parents a and true probabilities [1/4,3/4] in false-first parent-state order. Node c has parents b and true probabilities [1/4,3/4] in false-first parent-state order'
        # Enumerated by hand: masses in lexicographic a,b,c order are
        # 9,3,1,3,3,1,3,9 divided by 32.
        self.many(bn,b,(
          ('What is the probability that a is true','1/2'),('What is the probability that a is false and b is true and c is false','1/32'),('What is the probability that c is true given a is true','5/8'),
          ('What is the probability that c is true under intervention b is true','3/4'),('What is the probability that c is true given a is false under intervention b is true','3/4'),
          ('What are the odds that c is true','1:1'),('What are the odds that c is true given a is true','5:3'),('What are the odds that c is true under intervention b is true','3:1'),
          ('What is the expected number of a,b,c being true','3/2'),('What is the variance of the number of a,b,c being true','11/8'),('What is the probability all a,b,c are true','9/32'),
          ('What is the probability none of a,b,c are true','9/32'),('What is the probability at least 2 of a,b,c are true','1/2'),('What is the probability exactly 1 of a,b,c are true','7/32'),
          ('What is the most probable truth tuple of all variables given a is true','[1,1,1]'),('What is the probability of the most probable truth tuple of all variables','9/32'),
          ('What is the number of positive-probability truth tuples of all variables','8'),('What is the collision probability of truth tuples of all variables','25/128'),
          ('Are a and c d-separated given b','yes'),('Are a and c conditionally independent given b','yes'),('Are a and c independent','no'),('What is the covariance of a and c','1/16'),('What is the correlation squared of a and c','1/16'),
          ('What are the parents of c','{b}'),('What are the children of b','{c}'),('What are the ancestors of c','{a,b}'),('What are the descendants of a','{b,c}'),('What is the Markov blanket of b','{a,c}'),
          ('What is the number of root variables','1'),('What is the number of leaf variables','1'),('What is the number of directed edges','2'),('What is the number of complete true-false CPT probability entries','10'),
          ('What is the number of stated true-probability entries','5'),('What is the number of free Bernoulli parameters','5'),('What is the number of variables','3'),
          ('What is the average causal effect of a on c','1/4'),('What is the causal risk ratio of a on c','5/3'),('What is the causal odds ratio of a on c','25/9'),('What is the observational risk difference of a on c','1/4'),
          ('What is the observational risk ratio of a on c','5/3'),('What is the confounding bias in the risk difference of a on c','0'),('What is the posterior probability of c is true after observing b is false','1/4')))
        fork=b.replace('Node c has parents b','Node c has parents a')
        self.check(bn,fork,'What is the average causal effect of b on c','0')
        self.check(bn,fork,'What is the observational risk difference of b on c','1/4')
        self.check(bn,fork,'What is the confounding bias in the risk difference of b on c','1/4')
        self.check(bn,fork,'Are b and c d-separated given a','yes')
        collider='The complete binary Bayesian network has variables a,b,c. Node a has no parents and probability 1/2 of being true. Node b has no parents and probability 1/2 of being true. Node c has parents a,b and true probabilities [0,1,1,1] in false-first parent-state order'
        self.check(bn,collider,'Are a and b d-separated','yes')
        self.check(bn,collider,'Are a and b d-separated given c','no')
        self.check(bn,collider,'Are a and b independent','yes')
        self.check(bn,collider,'Are a and b conditionally independent given c','no')
        self.assertIsNone(bn(collider+'. What is the probability that c is true under intervention a is true?',('1','1/2')))
        self.assertIsNone(bn(collider+'. What is the average causal effect of a on c?',('0','1/2')))
        self.assertIsNone(bn(b+'. What is the most probable truth tuple of all variables?',('[0,0,0]','[1,1,1]')))
        self.assertIsNone(bn(b+'. What is the probability that c is true given b is false under intervention b is true?',('0','1')))
        self.assertIsNone(bn(b.replace('[1/4,3/4]','[1/4]',1)+'. What is the probability that a is true?',('1/2','1/4')))
        self.assertEqual(registry(b+'. What is the probability that c is true under intervention b is true?',('1/2','3/4')),bn(b+'. What is the probability that c is true under intervention b is true?',('1/2','3/4')))
    def test_aggregate_and_reject(self):
        for f,b,q,v in ((csp,C,'What is the number of feasible assignments','3'),(probability,P,'What is the probability of e','1/2'),(markov,M,'What is the expected time to absorption','2'),(combinatorial,K,'What is the maximum total value','12'),(linear_opt,L,'What is the area of the feasible region','8')):
            t=b+'. '+q+'?';o=(wrong(v),v);self.assertEqual(registry(t,o),f(t,o));self.assertEqual(registry(t,o[::-1]),f(t,o[::-1]))
        for f,b,q,o in (
            (csp,'The finite integer variables are a,b. The domain of a is [1,2]','What is the number of feasible assignments',('1','2')),
            (csp,C+'. a equals 3','What is the forced value of a',('1','3')),
            (csp,C,'What is the forced value of a',('1','2')),
            (probability,'The complete sample space is a,b. Outcome a has probability 1/2','What is the probability of outcome a',('1/2','1')),
            (probability,P,'What is the probability of e given impossible event',('0','1')),
            (probability,P,'What is the expected value of information from partition e,f',('0','1')),
            (markov,'The complete Markov chain has states a,b. The transition matrix is [[1,1],[0,1]]','What is the stationary distribution',('[0,1]','[1,0]')),
            (markov,M,'What is the expected return time to a',('1','2')),
            (markov,M2,'What is the expected time to absorption',('0','1')),
            (combinatorial,K+'. Item d has weight 1 and value 9','What is the maximum total value',('12','14')),
            (combinatorial,S,'What is the maximum-coverage selection',('{z}','{x,y}')),
            (linear_opt,L,'What is the maximizing point for objective total',('[0,4]','[4,0]')),
            (linear_opt,'The bounded linear optimization variables are x,y. Variable x is between 0 and 4 inclusive','What is the maximum of x',('4','5')),
        ):self.assertIsNone(f(b+'. '+q+'?',o),(b,q))
        self.assertIsNone(registry(M+'. Is the chain absorbing?',('yes','no'),numeric_only=True))

if __name__=='__main__':
    unittest.main()
