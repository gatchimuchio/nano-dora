# SPDX-License-Identifier: Apache-2.0
"""Orbit counts under cyclic or dihedral action and restricted placements."""
from mmlu_r31q_support import *
def colors(n,k,bracelet=False):
    n,k=integer(n,1,100),integer(k,1,100)
    if n*math.log2(k)>128:raise ValueError("count budget")
    rotations=sum(k**math.gcd(i,n) for i in range(n))
    if not bracelet:return rotations//n
    reflect=n*k**((n+1)//2) if n%2 else n//2*(k**(n//2+1)+k**(n//2))
    return (rotations+reflect)//(2*n)
def derangements(n):
    n=integer(n,0,20);a,b=1,0
    if n==0:return a
    for i in range(2,n+1):a,b=b,(i-1)*(a+b)
    return b
def exactfixed(n,k):
    n=integer(n,0,20);k=integer(k,0,n)
    return math.comb(n,k)*derangements(n-k)
def onto(n,k):
    n=integer(n,0,60);k=integer(k,1,30)
    return sum((-1)**j*math.comb(k,j)*(k-j)**n for j in range(k+1))
MODELS=(
 Model(r"circular necklace coloring with indistinguishability under rotation|colored necklace model identifying rotations only",{"n":scalar("positions|beads|number of beads"),"k":scalar("colors|available colors")},{
 r"distinct colorings|distinct necklaces":out("necklace_burnside","Burnside average over rotations with gcd(n,shift) orbits",colors)}),
 Model(r"bracelet coloring identifying rotations and reflections|colored bracelet model under dihedral equivalence",{"n":scalar("positions|beads|number of beads"),"k":scalar("colors|available colors")},{
 r"distinct colorings|distinct bracelets":out("bracelet_burnside","Burnside average including reflection cycle structures",lambda **v:colors(**v,bracelet=True))}),
 Model(r"derangement of labeled objects|fixed-point-free permutation model",{"n":scalar("objects|number of objects")},{
 r"number of derangements|permitted permutations":out("derangement_count","recurrence D(n)=(n-1)(D(n-1)+D(n-2))",derangements)}),
 Model(r"permutation model with an exact number of fixed points",{"n":scalar("objects|number of objects"),"k":scalar("fixed points|required fixed points")},{
 r"permutation count|number of permutations":out("rencontres_count","choose fixed labels, derange remaining labels",exactfixed)}),
 Model(r"surjective function between labeled finite sets",{"n":scalar("domain size"),"k":scalar("codomain size")},{
 r"number of surjections|onto function count":out("onto_inclusion_exclusion","inclusion-exclusion over missing codomain labels",onto)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
