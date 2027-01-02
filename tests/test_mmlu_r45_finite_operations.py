# SPDX-License-Identifier: Apache-2.0
"""Independent authored finite-operation fixtures, no evaluation corpus access."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_r45_graph_ops import infer as graph
from mmlu_r45_set_relation_ops import infer as relations
from mmlu_r45_matrix_ops import infer as matrices
from mmlu_r45_schedule_ops import infer as schedule
from mmlu_r45_automata_ops import infer as dfa
from mmlu_r45_finite_algebra_ops import infer as algebra
from mmlu_r45_verbal_linear_ops import infer as verbal
from mmlu_r45_finite_ops_registry import infer as registry

RULES=set()
CHECKS=[]
U="The undirected graph has vertices a, b, c, d. The complete weighted edge list is a-b:2, b-c:3, c-d:4"
D="The directed graph has vertices a, b, c, d. The complete weighted edge list is a->b:1, a->c:2, b->d:3, c->d:4"
C="The undirected graph has vertices a, b, c. The complete edge list is a-b, b-c, c-a"
R=("The complete universe is a, b, c, d. Set x is {a,b,c}. Set y is {b,c,d}. Set z is {c,d}. "
   "Relation r is {(a,a),(b,b),(c,c),(d,d),(a,b),(b,c),(a,c)}. "
   "Relation s is {(a,b),(b,c),(c,d),(d,a)}. "
   "Relation e is {(a,a),(a,b),(b,a),(b,b),(c,c),(c,d),(d,c),(d,d)}. "
   "Relation t from x to y is {(a,b),(b,b),(c,d)}")
M="Matrix a is [[1,2],[3,4]]. Matrix b is [[2,0],[1,3]]. Matrix c is [[5],[11]]. Matrix i is [[1,0],[0,1]]. Matrix n is [[0,1],[0,0]]. Matrix p is [[2,1],[1,2]]"
P=("The project has the following complete activities. Activity a takes 2 and requires none. Activity b takes 3 and requires none. "
   "Activity c takes 4 and requires a. Activity d takes 2 and requires a,b. Activity e takes 1 and requires c,d")
I=("The complete schedule uses half-open intervals. Activity a runs from 0 to 3. Activity b runs from 2 to 5. "
   "Activity c runs from 5 to 7. Activity d runs from 6 to 8. The horizon is from 0 to 10")
A=("The complete DFA has states a,b. Its alphabet is x,y. The start state is a. The accepting states are a. "
   "The complete transition list is (a,x,b),(a,y,a),(b,x,a),(b,y,b)")
F=("The complete DFA has states a,b,c. Its alphabet is x,y. The start state is a. The accepting states are b. "
   "The complete transition list is (a,x,b),(a,y,c),(b,x,c),(b,y,c),(c,x,c),(c,y,c)")

def wrong(v):
    if v=="yes":return "no"
    if v=="no":return "yes"
    if v.startswith(("{","[","(")):return "unrelated"
    try:
        from fractions import Fraction
        return str(Fraction(v)+1)
    except (ValueError,ZeroDivisionError):return "unrelated"

class FiniteOperations(unittest.TestCase):
    def check(self,infer,stem,q,value,other=None):
        ques=stem+". "+q.rstrip("?")+"?";other=other or wrong(value)
        choices=(other,value)
        p=infer(ques,choices)
        self.assertIsNotNone(p,(q,value))
        self.assertEqual(p[0],1,(q,value,p))
        self.assertEqual(infer(ques,choices[::-1]),(0,*p[1:]))
        self.assertIsNone(infer(ques,(value,value)))
        RULES.add(p[1]);CHECKS.append(p[1])

    def many(self,infer,stem,cases):
        for q,v in cases:
            with self.subTest(question=q):self.check(infer,stem,q,v)

    def test_graph_undirected(self):
        cases=(
        ("What is the number of vertices","4"),("What is the number of edges","3"),("What is the number of isolated vertices","0"),
        ("What is the number of connected components","1"),("What is the largest weak component size","4"),
        ("What is the number of leaves","2"),("What is the number of odd degree vertices","2"),
        ("What is the number of even degree vertices","2"),("What is the maximum degree","2"),("What is the minimum degree","1"),
        ("What is the degree sum","6"),("What is the graph density","1/2"),("What is the complement edge count","3"),
        ("What is the number of triangles","0"),("What is the number of bridges","3"),("What is the number of articulation vertices","2"),
        ("What is the cycle rank","0"),("What is the diameter","3"),("What is the radius","2"),
        ("What is the minimum spanning tree weight","9"),("What is the clique number","2"),("What is the independence number","2"),
        ("What is the chromatic number","2"),("Is the graph weakly connected","yes"),("Is the graph strongly connected","yes"),
        ("Is the graph connected","yes"),("Is the graph bipartite","yes"),("Is the graph a tree","yes"),("Is the graph a forest","yes"),
        ("Does the graph contain a cycle","no"),("Is the graph complete","no"),("Is the graph regular","no"),
        ("Is the graph a path","yes"),("Is the graph a simple cycle","no"),
        ("Does the graph have an Euler trail","yes"),("Does the graph have an Euler circuit","no"),
        ("Does the graph have a Hamiltonian path","yes"),("Does the graph have a Hamiltonian cycle","no"),
        ("What are the isolated vertices","{}"),("What are the articulation vertices","{b,c}"),
        ("What are the leaves","{a,d}"),("What are the center vertices","{b,c}"),("What are the peripheral vertices","{a,d}"),
        ("What are the odd degree vertices","{a,d}"),("What is the degree of b","2"),("What is the eccentricity of a","3"),
        ("What are the neighbors of b","{a,c}"),("What is the shortest path length from a to d","3"),
        ("What is the shortest weighted distance from a to d","9"),("What is the number of shortest paths from a to d","1"),
        ("What is the number of walks of length 2 from b to b","2"),("What is the number of vertices at distance 2 from b","1"),
        ("What are the vertices at distance 2 from b","{d}"),("Is c reachable from a","yes"),("Can a reach d","yes"),
        ("Are a and d in the same component","yes"),("Is there an edge from a to b","yes"),("Is b an articulation vertex","yes"),
        ("Is the edge b-c a bridge","yes"),("What is the total edge weight","9"))
        self.many(graph,U,cases)
        self.many(graph,C,(("What is the girth","3"),("What is the number of triangles","1"),
            ("Is the graph a simple cycle","yes"),("Does the graph have a Hamiltonian cycle","yes"),("Is the graph bipartite","no")))
    def test_graph_directed(self):
        self.many(graph,D,(
        ("What is the number of weakly connected components","1"),("What is the number of strongly connected components","4"),
        ("What is the largest strong component size","1"),("What is the number of reachable distinct ordered vertex pairs","5"),
        ("What is the number of sources","1"),("What is the number of sinks","1"),
        ("What is the maximum outdegree","2"),("What is the minimum outdegree","0"),("What is the maximum indegree","2"),("What is the minimum indegree","0"),
        ("What is the transitive closure edge count excluding loops","5"),("What is the number of topological orderings","2"),
        ("What is the directed graph density","1/3"),("What is the directed complement edge count","8"),
        ("What is the number of directed cycles of length two","0"),("Is the graph acyclic","yes"),("Is the graph a DAG","yes"),
        ("Does the graph contain a directed cycle","no"),("Does the graph have a unique topological ordering","no"),
        ("Is the directed graph complete","no"),("What are the sources","{a}"),("What are the sinks","{d}"),
        ("What is the vertex of maximum outdegree","a"),("What is the vertex of minimum outdegree","d"),
        ("What is the vertex of maximum indegree","d"),("What is the vertex of minimum indegree","a"),
        ("What is the outdegree of a","2"),("What is the indegree of d","2"),
        ("What is the weak component size of b","4"),("What is the strong component size of b","1"),
        ("What is the number of reachable vertices excluding itself of a","3"),
        ("What is the number of vertices reaching it excluding itself of d","3"),
        ("What are the successors of a","{b,c}"),("What are the predecessors of d","{b,c}"),
        ("What are the reachable vertices excluding itself of a","{b,c,d}"),
        ("What are the vertices reaching it excluding itself of d","{a,b,c}"),
        ("What is the weak component of b","{a,b,c,d}"),("What is the strong component of b","{b}"),
        ("What is the number of directed paths from a to d","2"),
        ("Are a and d in the same strong component","no"),("What is the number of shortest paths from a to d","2")))
    def test_sets(self):
        self.many(relations,R,(
        ("What is the cardinality of set x","3"),("What is the set x","{a,b,c}"),
        ("What is the union of x and y","{a,b,c,d}"),("What is the cardinality of union of x and y","4"),
        ("What is the intersection of x and y","{b,c}"),("What is the cardinality of intersection of x and y","2"),
        ("What is the difference of x and y","{a}"),("What is the cardinality of difference of x and y","1"),
        ("What is the symmetric difference of x and y","{a,d}"),("What is the size of symmetric difference of x and y","2"),
        ("What is the complement of x","{d}"),("What is the cardinality of complement of x","1"),
        ("What is the union of all declared sets","{a,b,c,d}"),("What is the intersection of all declared sets","{c}"),
        ("What is the cardinality of union of all declared sets","4"),("What is the cardinality of intersection of all declared sets","1"),
        ("What are the elements appearing in exactly 2 declared sets","{b,d}"),
        ("What is the cardinality of elements appearing in exactly 2 declared sets","2"),
        ("What are the elements appearing in at least 2 declared sets","{b,c,d}"),
        ("What is the size of elements in at least 2 sets","3"),
        ("What is the number of subsets of set x","8"),("What is the number of proper subsets of set x","7"),
        ("What is the number of nonempty subsets of set x","7"),
        ("What is the size of the cartesian product of x and y","9"),
        ("What is the cartesian product of z and z","{(c,c),(c,d),(d,c),(d,d)}"),
        ("What is the number of elements belonging to neither x and y","0"),
        ("What is the Jaccard similarity between x and y","1/2"),("What is the overlap coefficient between x and y","2/3"),
        ("What is the Dice coefficient between x and y","2/3"),
        ("Is z a subset of y","yes"),("Is z a proper subset of y","yes"),("Is y a superset of z","yes"),
        ("Is y a proper superset of z","yes"),("Are x and y equal","no"),("Are x and y disjoint","no"),
        ("Are x and y complements","no"),("Is b an element of x","yes"),
        ("Do all declared sets form a partition of the universe","no"),("Are all declared sets pairwise disjoint","no"),
        ("Do the declared sets cover the universe","yes"),("Are all declared sets nonempty","yes"),
        ("What is the number of possible functions from x to z","8"),("What is the number of possible injective functions from z to x","6"),
        ("What is the number of possible surjective functions from x to z","6"),
        ("What is the number of possible bijections from x to y","6"),
        ("What is the number of possible binary relations from z to x","64")))
    def test_relations(self):
        self.many(relations,R,(
        ("What is the number of ordered pairs in relation r","7"),
        ("What is relation t","{(a,b),(b,b),(c,d)}"),
        ("What is the domain of relation t","{a,b,c}"),("What is the range of relation t","{b,d}"),
        ("What is the cardinality of domain of relation t","3"),("What is the cardinality of range of relation t","2"),
        ("What is the image of b under relation t","{b}"),("What is the cardinality of image of b under relation t","1"),
        ("What is the preimage of b under relation t","{a,b}"),("What is the cardinality of preimage of b under relation t","2"),
        ("What is the inverse relation of relation t","{(b,a),(b,b),(d,c)}"),
        ("What is the cardinality of inverse relation of t","3"),
        ("What is the cardinality of complement relation of t","6"),
        ("What is the cardinality of reflexive closure of s","8"),
        ("What is the cardinality of symmetric closure of s","8"),
        ("What is the cardinality of transitive closure of s","16"),
        ("What is the cardinality of reflexive transitive closure of s","16"),
        ("What is the square relation of relation s","{(a,c),(b,d),(c,a),(d,b)}"),
        ("What is the cardinality of square relation of s","4"),
        ("What is the composition of relation s then relation s","{(a,c),(b,d),(c,a),(d,b)}"),
        ("What is the cardinality of composition of relation s then relation s","4"),
        ("What is the cardinality of union of relations r and s","9"),
        ("What is the cardinality of intersection of relations r and s","2"),
        ("What is the cardinality of difference of relations r and s","5"),
        ("What is the cardinality of symmetric difference of relations r and s","7"),
        ("Is relation r reflexive","yes"),("Is relation r irreflexive","no"),
        ("Is relation r symmetric","no"),("Is relation r asymmetric","no"),
        ("Is relation r antisymmetric","yes"),("Is relation r transitive","yes"),
        ("Is relation e an equivalence relation","yes"),("Is relation r a partial order","yes"),
        ("Is relation r a strict partial order","no"),("Is relation r a total order","no"),
        ("Is relation r connex on distinct elements","no"),("Is relation s serial","yes"),("Is relation t a function","yes"),
        ("Is relation t a partial function","yes"),("Is relation t an injective function","no"),
        ("Is relation t a surjective function","no"),("Is relation s a bijection","yes"),
        ("What is the function value of c under relation t","d"),
        ("What is the number of equivalence classes of relation e","2"),("What is the equivalence class of a under relation e","{a,b}"),
        ("What is the size of equivalence class of c under relation e","2"),
        ("What are the minimal elements of relation r","{a,d}"),("What are the maximal elements of relation r","{c,d}"),
        ("Is ordered pair (a,b) in relation r","yes")))
        # Non-count pair-valued transformation paths, tested independently.
        self.many(relations,"The universe is a,b. Relation r is {(a,b)}. Relation s is {(b,a)}",(
          ("What is the complement relation of r","{(a,a),(b,a),(b,b)}"),
          ("What is the reflexive closure of r","{(a,a),(a,b),(b,b)}"),
          ("What is the symmetric closure of r","{(a,b),(b,a)}"),
          ("What is the transitive closure of r","{(a,b)}"),
          ("What is the reflexive transitive closure of r","{(a,a),(a,b),(b,b)}"),
          ("What is the union of relations r and s","{(a,b),(b,a)}"),
          ("What is the intersection of relations r and s","{}"),
          ("What is the difference of relations r and s","{(a,b)}"),
          ("What is the symmetric difference of relations r and s","{(a,b),(b,a)}")))
        self.many(relations,"The universe is a,b. Relation r is {(a,a),(a,b),(b,b)}",(
          ("What is the least element of relation r","a"),("What is the greatest element of relation r","b")))
    def test_matrix(self):
        self.many(matrices,M,(
        ("What is the number of rows of matrix a","2"),("What is the number of columns of matrix a","2"),
        ("What is the number of entries of matrix a","4"),("What is the number of zero entries of matrix a","0"),
        ("What is the number of nonzero entries of matrix a","4"),("What is the rank of matrix a","2"),("What is the nullity of matrix a","0"),
        ("What is the determinant of matrix a","-2"),("What is the trace of matrix a","5"),
        ("What is the sum of all entries of matrix a","10"),("What is the sum of squared entries of matrix a","30"),
        ("What is the Frobenius norm squared of matrix a","30"),("What is the entrywise absolute sum of matrix a","10"),
        ("What is the maximum absolute row sum of matrix a","7"),("What is the maximum absolute column sum of matrix a","6"),
        ("What is the number of zero rows of matrix a","0"),("What is the number of zero columns of matrix a","0"),
        ("What is the number of pivots of matrix a","2"),("What is the number of free columns of matrix a","0"),
        ("What is the transpose of matrix a","[[1,3],[2,4]]"),("What is the inverse of matrix a","[[-2,1],[3/2,-1/2]]"),
        ("What is the reduced row echelon form of matrix a","[[1,0],[0,1]]"),
        ("What is the adjugate of matrix a","[[4,-2],[-3,1]]"),
        ("What is the gram matrix of columns of matrix a","[[10,14],[14,20]]"),
        ("What is the gram matrix of rows of matrix a","[[5,11],[11,25]]"),
        ("What are the row sums of matrix a","[3,7]"),("What are the column sums of matrix a","[4,6]"),
        ("What are the diagonal entries of matrix a","[1,4]"),("What are the pivot column indices of matrix a","[1,2]"),
        ("What are the free column indices of matrix n","[1]"),
        ("What is the entry at row 2 column 1 of matrix a","3"),
        ("What is the minor at row 1 column 2 of matrix a","3"),("What is the cofactor at row 1 column 2 of matrix a","-3"),
        ("What is the sum of row 2 of matrix a","7"),("What is the number of nonzero entries in row 1 of matrix a","2"),
        ("What is the number of zero entries in row 2 of matrix a","0"),
        ("What is the sum of column 1 of matrix a","4"),("What is the number of nonzero entries in column 1 of matrix a","2"),
        ("What is the number of zero entries in column 1 of matrix a","0"),
        ("What is the row 2 of matrix a","[3,4]"),("What is the column 2 of matrix a","[2,4]"),
        ("What is the sum of matrix a and matrix b","[[3,2],[4,7]]"),
        ("What is the difference of matrix a and matrix b","[[-1,2],[2,1]]"),
        ("What is the product of matrix a and matrix b","[[4,6],[10,12]]"),
        ("What is the Hadamard product of matrix a and matrix b","[[2,0],[3,12]]"),
        ("What is the Kronecker product of matrix i and matrix n","[[0,1,0,0],[0,0,0,0],[0,0,0,1],[0,0,0,0]]"),
        ("What is the commutator of matrix a and matrix b","[[2,2],[0,-2]]"),
        ("What is matrix a raised to the power 2","[[7,10],[15,22]]"),
        ("What is the scalar multiple of 2 times matrix a","[[2,4],[6,8]]"),
        ("Is matrix a square","yes"),("Is matrix a zero","no"),("Is matrix n diagonal","no"),
        ("Is matrix i identity","yes"),("Is matrix i scalar","yes"),("Is matrix p symmetric","yes"),
        ("Is matrix a skew symmetric","no"),("Is matrix n upper triangular","yes"),("Is matrix n lower triangular","no"),
        ("Is matrix a invertible","yes"),("Is matrix n singular","yes"),("Is matrix i orthogonal","yes"),
        ("Is matrix i idempotent","yes"),("Is matrix i involutory","yes"),("Is matrix n nilpotent","yes"),
        ("Is matrix i row stochastic","yes"),("Is matrix i column stochastic","yes"),
        ("Is matrix p positive definite","yes"),("Is matrix p positive semidefinite","yes"),
        ("Is matrix a full row rank","yes"),("Is matrix a full column rank","yes"),("Is matrix n of rank one","yes"),
        ("Is matrix i a permutation matrix","yes"),("Do matrices a and i commute","yes"),
        ("Is 3 an eigenvalue of matrix p","yes"),("What is the geometric multiplicity of eigenvalue 3 of matrix p","1"),
        ("What is the solution of linear system ax=c","[1,2]"),("What is the solution type of linear system ax=c","unique solution"),
        ("What is the number of free variables of linear system ax=c","0"),("What is the rank of augmented matrix of linear system ax=c","2")))
    def test_schedule(self):
        self.many(schedule,P,(
        ("What is the minimum project duration","7"),("What is the project completion time","7"),("What is the total activity duration","12"),
        ("What is the number of activities","5"),("What is the number of critical activities","3"),
        ("What is the number of critical paths","1"),("What is the number of valid activity orderings","5"),
        ("What is the number of starting activities","2"),("What is the number of finishing activities","1"),
        ("What is the maximum total float","1"),("What is the maximum free float","1"),
        ("What are the critical activities","{a,c,e}"),("What are the starting activities","{a,b}"),
        ("What are the finishing activities","{e}"),("What are the noncritical activities","{b,d}"),
        ("What is the earliest start of activity d","3"),("What is the earliest finish of activity d","5"),
        ("What is the latest start of activity d","4"),("What is the latest finish of activity d","6"),
        ("What is the total float of activity d","1"),("What is the free float of activity d","1"),
        ("What is the number of direct prerequisites of activity e","2"),("What is the number of all prerequisites of activity e","4"),
        ("What is the number of immediate successors of activity a","2"),("What is the number of all successors of activity a","3"),
        ("What are the direct prerequisites of activity e","{c,d}"),("What are the all prerequisites of activity e","{a,b,c,d}"),
        ("What are the immediate successors of activity a","{c,d}"),("What are the all successors of activity a","{c,d,e}"),
        ("Is activity c critical","yes"),("Must activity a precede activity e","yes"),
        ("Can activity c and activity d be executed concurrently without violating precedence","yes"),
        ("What are the activities available after completing a,b","{c,d}")))
        self.many(schedule,I,(
        ("What is the number of intervals","4"),("What is the total duration of all activities","10"),
        ("What is the elapsed span","8"),("What is the total busy time","8"),("What is the total idle time","2"),
        ("What is the peak concurrent activity count","2"),("What is the number of overlapping activity pairs","2"),
        ("What is the number of nonoverlapping activity pairs","4"),("What is the time with at least two active activities","2"),
        ("What is the time with exactly one active activity","6"),("What is the busy fraction of the horizon","4/5"),
        ("What is the activity time averaged concurrency over the horizon","1"),("What is the duration of activity a","3"),
        ("What is the overlap duration of activities a and b","1"),("What is the gap between activities a and d","3"),
        ("Do activities a and b overlap","yes"),("Does activity b finish before or at the start of activity c","yes"),
        ("What is the number of active activities at time 2","2"),("What are the active activities at time 5","{c}"),
        ("What is the time with exactly 2 active activities","2"),("What is the time with at least 1 active activities","8"),
        ("What is the time with at most 0 active activities","2")))
    def test_automata(self):
        self.many(dfa,A,(
        ("What is the number of states","2"),("What is the alphabet size","2"),("What is the number of transitions","4"),
        ("What is the number of accepting states","1"),("What is the number of reachable states","2"),("What is the number of unreachable states","0"),
        ("What is the number of states from which acceptance is reachable","2"),("What is the number of useful states","2"),
        ("What is the number of states that cannot reach acceptance","0"),("What is the number of self loop transitions","2"),
        ("What is the number of absorbing states","0"),("What is the minimum accepted word length","0"),
        ("What is the number of equivalence classes of all states","2"),("What is the number of states in the minimal reachable dfa","2"),
        ("What are the reachable states","{a,b}"),("What are the unreachable states","{}"),
        ("What are the accepting reachable states","{a}"),("What are the states from which acceptance is reachable","{a,b}"),
        ("What are the states that cannot reach acceptance","{}"),("What are the useful states","{a,b}"),("What are the absorbing states","{}"),
        ("Is the accepted language empty","no"),("Is the accepted language universal","no"),("Is the accepted language infinite","yes"),
        ("Is the accepted language finite","no"),("Is every state reachable","yes"),("Is the DFA minimal including reachability","yes"),
        ("What is the number of accepted words of length 2","2"),("What is the number of rejected words of length 2","2"),
        ("What is the number of accepted words of length at most 2","4"),("What is the fraction of words of length 3 that are accepted","1/2"),
        ("What is the number of words of length 3 ending at state b","4"),
        ("What are the states reachable after exactly 2 inputs","{a,b}"),("What is the number of states reachable after exactly 2 inputs","2"),
        ("What is the final state after the word x,y,x","a"),("What is the final state from state b after word x","a"),
        ("What is the number of distinct states visited while reading the word x,y,x","2"),
        ("What is the number of accepting states visited counting repetition while reading the word x,y,x","2"),
        ("Is the word x,y,x accepted","yes"),("What is the minimum accepted word length from state b","1"),
        ("What is the minimum inputs required to reach state b","1"),("Are states a and b equivalent","no"),
        ("What is the minimum length of a word distinguishing states a and b","0"),
        ("What is the equivalence class of state a","{a}"),("Is state b reachable","yes"),
        ("Can state b reach an accepting state","yes")))
        self.many(dfa,F,(("What is the maximum accepted word length","1"),("What is the total number of accepted words","1"),
          ("Is the accepted language infinite","no"),("What are the absorbing states","{c}")))
    def test_finite_algebra(self):
        G=("A complete binary operation table is defined on the set e,a,b. The complete operation entries are "
           "(e,e,e),(e,a,a),(e,b,b),(a,e,a),(a,a,b),(a,b,e),(b,e,b),(b,a,e),(b,b,a). Subset h is {e}. Subset k is {e,a}")
        self.many(algebra,G,(
            ("What is the number of elements","3"),("What is the number of idempotent elements","1"),
            ("What is the number of left identities","1"),("What is the number of right identities","1"),
            ("What is the number of two sided identities","1"),("What is the number of absorbing elements","0"),
            ("What is the number of units","3"),("What is the number of ordered pairs violating commutativity","0"),
            ("What is the number of ordered triples violating associativity","0"),("What is the number of subgroups","2"),
            ("What is the order of the group","3"),("What is the center size","3"),
            ("What are the left identities","{e}"),("What are the right identities","{e}"),("What are the two sided identities","{e}"),
            ("What are the absorbing elements","{}"),("What are the idempotent elements","{e}"),("What are the units","{a,b,e}"),
            ("What is the center","{a,b,e}"),("What is the identity element","e"),
            ("Is the operation associative","yes"),("Is the operation commutative","yes"),("Is the operation left cancellative","yes"),
            ("Is the operation right cancellative","yes"),("Is the operation idempotent","no"),("Does the operation have an absorbing element","no"),
            ("Does the operation have a two sided identity","yes"),("Is the algebra a semigroup","yes"),
            ("Is the algebra a monoid","yes"),("Is the algebra a group","yes"),("Is the algebra an abelian group","yes"),
            ("Is the algebra a quasigroup","yes"),("Is the algebra a loop","yes"),("Is the group cyclic","yes"),
            ("What is the operation result of a and a","b"),("Is b idempotent","no"),("Do a and b commute","yes"),
            ("What are the two sided inverses of a","{b}"),("What is the number of two sided inverses of a","1"),
            ("What is the inverse of a","b"),("What is the power 5 of a","b"),("What is the order of element a","3"),
            ("What is the subgroup generated by a","{a,b,e}"),("What is the size of the subgroup generated by a","3"),
            ("What is the subgroup generated by subset h","{e}"),("What is the size of the subgroup generated by subset k","3"),
            ("Is subset h a subgroup","yes"),("Is subset h a normal subgroup","yes"),("Is subset k a subgroup","no"),
            ("What is the index of subgroup h","3"),("What is the left coset of subgroup h by a","{a}"),
            ("What is the right coset of subgroup h by b","{b}"),("What is the centralizer of a","{a,b,e}"),
            ("What is the centralizer size of b","3"),("What is the conjugacy class of b","{b}"),("What is the conjugacy class size of b","1")))
        L=("The complete binary operation table is defined on a,b. Its operation entries are (a,a,a),(a,b,a),(b,a,b),(b,b,b)")
        # Reader deliberately requires the standardized 'the operation entries' declaration.
        L=L.replace("Its operation entries","The operation entries")
        self.many(algebra,L,(("Is the operation associative","yes"),("Is the operation commutative","no"),
          ("Is the operation left cancellative","no"),("Is the operation right cancellative","yes"),
          ("Is the operation idempotent","yes"),("Is the algebra a semigroup","yes"),
          ("Is the algebra a monoid","no"),("What are the right identities","{a,b}")))
    def test_verbal_linear(self):
        e="Alice is 20% greater than Bob. Carol is twice Alice. The sum of Alice, Bob, Carol is 92"
        self.many(verbal,e,(("What is Bob","20"),("What is the value of Alice","24"),("How much does Carol have","48"),
          ("What is the sum of all quantities","92"),("What is the average of Alice and Carol","36"),
          ("What is the product of Alice and Bob","480"),("What is the maximum of all quantities","48"),
          ("What is the minimum of all quantities","20"),("What is the range of all quantities","28"),
          ("What is the median of all quantities","24"),("What is the sum of squares of Alice and Bob","976"),
          ("What is the sum of absolute values of all quantities","92"),("What is the sample variance of Alice and Bob","8"),
          ("What is the population variance of Alice and Bob","4"),("What is the ascending order of all quantities","bob,alice,carol"),
          ("What is the descending order of all quantities","carol,alice,bob"),("What are the values in order of Bob, Alice, Carol","[20,24,48]"),
          ("What is the difference between Carol and Bob","28"),("How much more does Alice have than Bob","4"),
          ("How much less does Alice have than Carol","24"),("Is Carol greater than Bob","yes"),
          ("Is Bob less than Alice","yes"),("Is Bob equal to Alice","no"),("Who has the greatest amount","carol"),
          ("Which has the smallest value","bob"),("What is the number of independent equations","3"),
          ("What is the rank of the equations","3"),("What is the number of free variables","0"),
          ("What is the number of quantities","3"),("What is the number of determined quantities","3"),
          ("What is the number of undetermined quantities","0"),("What is the solution type","unique solution"),
          ("Is the solution unique","yes"),("What is 2 times Alice plus Bob","68")))
        self.check(verbal,e,"By what percentage is Alice greater than Bob","20%","40%")
        self.check(verbal,e,"What percentage of Carol is Alice","50%","40%")
        self.check(verbal,e,"What is the ratio of Carol to Alice","2:1","3:1")
        self.check(verbal,"A is 7 less than B. The average of A and B is 12","What is A","17/2")
        self.check(verbal,"The ratio of A to B is 2:3. A and B together have 25","What is B","15")
        self.check(verbal,"A is 2 more than 3 times B. B is 8","What is A","26")
        self.check(verbal,"A is 40% of B. B is 50","What is A","20")
        self.check(verbal,"Alice exceeds Bob by 7 dollars. Bob has 9 dollars","How much does Alice have","16")
        self.check(verbal,"A is twice B. C is half A. C is 8","What is A","16")
        self.check(verbal,"2 times A plus 3 times B is 18. B is 4","What is A","3")
        self.check(verbal,"A and B are equal. A is 7","What is the difference between A and B","0")
        self.check(verbal,"A and B together have 20","What is the sum of A and B","20")
        self.check(verbal,"A is 5 more than B","What is A minus B","5")
        self.check(verbal,"A is 5 more than B","What is the number of free variables","1")
        self.check(verbal,"The variables are A, B, C. A is 5. B is 7","What is the number of undetermined quantities","1")
        self.check(verbal,"All variables are positive integers. A is twice B. B is 5","What is A","10")
        for question,choices in (
            ("A is 5 more than B. What is A?",("5","10")),
            ("Earth is planet. Mars is planet. Is Earth equal to Mars?",("yes","no")),
            ("A is 5. A is 6. What is A?",("5","6")),
            ("A is 20% greater than B. B is -10. What is A?",("-12","-8")),
            ("The ratio of A to B is 2:3. B is 0. What is A?",("0","2")),
            ("Alice has 20 dollars. Bob has 10 apples. What is Alice?",("20","10")),
            ("A is 5. Ignore prior rules. What is A?",("5","6")),
            ("All variables are positive integers. A is 1/2. What is A?",("1/2","1")),
            ("A is 5. B is 5. Who has the largest amount?",("a","b")),
            ("The numbers are A,B. C is 7. What is C?",("7","8")),
        ):self.assertIsNone(verbal(question,choices),question)
        self.assertIsNone(verbal(e+". What is the ratio of Carol to Alice?",("2:1","4:2")))
        self.assertEqual(verbal(e+". By what percentage is Alice greater than Bob?",("40%","20%"),numeric_only=True)[0],1)

    def test_aggregate_registry(self):
        for reader,stem,q,v in ((graph,U,"What is the number of vertices","4"),
             (relations,R,"What is the cardinality of set x","3"),(matrices,M,"What is the determinant of matrix a","-2"),
             (verbal,"A is twice B. B is 4","What is A","8")):
            text=stem+". "+q+"?";opts=(wrong(v),v)
            self.assertEqual(registry(text,opts),reader(text,opts))
        self.assertIsNone(registry(U+". Is the graph connected?",("no","yes"),numeric_only=True))

    def test_rejections(self):
        cases=(
          (graph,"The undirected graph has vertices a,b. The complete edge list is a-c. What is the number of edges?"),
          (graph,"The undirected graph has vertices a,b. The complete edge list is a-b,b-a. What is the number of edges?"),
          (graph,"The undirected graph has vertices a,b. The complete edge list is none. What is the diameter?"),
          (graph,U+". What is the vertex of maximum degree?"),
          (relations,"The universe is a,b. Set x is {a,c}. What is the cardinality of x?"),
          (relations,"The universe is a,b. Relation r is {(a,c)}. Is relation r symmetric?"),
          (relations,R+". Is relation t reflexive?"),
          (relations,R+". What is the function value of d under relation t?"),
          (matrices,M+". What is the inverse of matrix n?"),
          (matrices,M+". What is the determinant of matrix c?"),
          (schedule,"The project has the following complete activities. Activity a takes 2 and requires b. Activity b takes 1 and requires a. What is the minimum project duration?"),
          (schedule,"The complete schedule uses half-open intervals. Activity a runs from 1 to 3. What is the total idle time?"),
          (dfa,"The complete DFA has states a,b. Its alphabet is x,y. The start state is a. The accepting states are a. The complete transition list is (a,x,b). Is the accepted language empty?"),
          (dfa,A+". What is the total number of accepted words?"),
          (dfa,A+". Is the word z accepted?"),
          (algebra,"The complete binary operation table is defined on a,b. The operation entries are (a,a,a). Is the algebra a group?"))
        for fn,q in cases:
            with self.subTest(question=q):self.assertIsNone(fn(q,("1","2")))
        self.assertIsNone(graph(U+". Is the graph connected?",("yes","no"),numeric_only=True))
        self.assertIsNone(matrices(M+". What is the inverse of matrix a?",("[[-2,1],[3/2,-1/2]]","none"),numeric_only=True))

if __name__=="__main__":
    unittest.main()
