# SPDX-License-Identifier: Apache-2.0
ROWS="""
bit vector|data structure|component=indexed sequence of binary values|function=compact representation of Boolean flags
bitset|data structure|characteristic=set membership stored as indexed bits|function=efficient bitwise set operations
sparse matrix|matrix data representation|characteristic=stores mainly nonzero entries|target=matrices dominated by zero values
compressed sparse row|sparse matrix representation|component=row offsets column indices and values|function=compact row oriented sparse storage
compressed sparse column|sparse matrix representation|component=column offsets row indices and values|function=compact column oriented sparse storage
priority queue|abstract data type|function=removes item according to priority|characteristic=priority rather than arrival ordering
multiset|abstract data type|characteristic=permits duplicate element multiplicities|target=collection with occurrence counts
disjoint set forest|data structure|component=parent linked rooted trees|function=maintains partition into equivalence classes
path compression|disjoint set optimization|function=redirects traversed nodes toward representative root|effect=reduces future lookup path lengths
union by rank|disjoint set optimization|function=attaches shallower estimated tree beneath taller|effect=controls tree height growth
treap|tree data structure|component=search key ordering and heap priorities|characteristic=combines binary search tree with heap
splay tree|tree data structure|characteristic=accessed node moved toward root by rotations|function=amortized adaptive search access
interval tree|tree data structure|function=reports intervals overlapping query interval|component=tree organization with interval augmentation
range tree|tree data structure|function=supports orthogonal range searching|target=multidimensional point queries
k d tree|tree data structure|characteristic=recursively partitions points along coordinate dimensions|target=multidimensional geometric search
quad tree|tree data structure|characteristic=recursively divides two dimensional region into four|target=recursive planar spatial partitioning
R tree|tree data structure|component=hierarchical bounding rectangles of spatial objects|function=spatial range query indexing
rope|string data structure|component=balanced tree of string segments|function=efficient string concatenation and splitting
suffix array|string index structure|characteristic=stores start positions of lexicographically sorted suffixes|function=substring pattern search
suffix tree|string index structure|characteristic=compressed trie of string suffixes|function=substring and repeated pattern analysis
longest common prefix array|String index structure|characteristic=common prefix lengths of adjacent sorted suffixes|target=suffix array auxiliary information
Knuth Morris Pratt algorithm|string matching algorithm|component=prefix fallback table for pattern|function=avoids rescanning matched text characters
Boyer Moore algorithm|string matching algorithm|characteristic=compares pattern from right with skip rules|function=accelerates exact substring matching
Rabin Karp algorithm|string matching algorithm|characteristic=rolling hash screens candidate substrings|function=matches pattern with verification of hash hits
Aho Corasick algorithm|string matching algorithm|component=trie and failure link transitions|function=simultaneous matching of multiple patterns
longest common subsequence|sequence algorithm problem|characteristic=matching ordered elements may skip positions|target=maximum shared subsequence length
longest increasing subsequence|sequence algorithm problem|characteristic=selects increasing elements preserving original order|target=maximum length ordered increasing selection
maximum subarray problem|sequence algorithm problem|characteristic=contiguous segment maximizes summed values|target=optimal interval of sequence
Kadane algorithm|sequence algorithm|function=tracks best ending and overall subarray sums|target=linear time maximum subarray computation
binary lifting|algorithm technique|characteristic=precomputes jumps of powers of two|function=accelerates ancestor and repeated transition queries
lowest common ancestor|tree relation|characteristic=deepest node ancestral to both queried nodes|target=rooted tree ancestor intersection
Euler tour tree traversal|tree traversal technique|characteristic=records tree visits through edge traversals|function=converts subtree structure to sequence intervals
Tarjan SCC algorithm|graph algorithm|component=depth first indices lowlink values and stack|function=identifies strongly connected directed components
Kosaraju algorithm|graph algorithm|component=two depth first passes including reversed graph|function=computes strongly connected components
Edmonds Karp algorithm|network flow algorithm|characteristic=augmenting paths chosen by breadth first search|target=maximum flow in directed network
Ford Fulkerson method|network flow algorithm|function=augments flow along residual paths repeatedly|target=maximum flow under capacity constraints
residual network|network flow concept|component=remaining forward and reversible backward capacity|target=feasible flow adjustments
Dinic algorithm|network flow algorithm|component=level graph and blocking flow|target=maximum flow computation
bipartite matching|graph optimization problem|characteristic=selected edges connect distinct vertices across partitions|target=maximum compatible pairing
Hall marriage theorem|combinatorial matching theorem|characteristic=each left subset has enough distinct neighbors|target=existence of matching covering left partition
Eulerian path|graph path type|characteristic=traverses each edge exactly once|target=edge coverage rather than vertex coverage
Hamiltonian path|graph path type|characteristic=visits each vertex exactly once|target=vertex coverage through graph
clique|graph structural concept|characteristic=all distinct vertex pairs adjacent|target=complete induced subgraph
independent set|graph structural concept|characteristic=no two chosen vertices adjacent|target=pairwise nonadjacent vertex subset
vertex cover|graph structural concept|characteristic=each edge incident to selected vertex|target=covering all edges by vertices
chromatic number|graph quantity|characteristic=minimum colors for adjacent vertices distinct|target=proper graph coloring
planar graph|graph class|characteristic=admits drawing without edge crossings|target=embedding in plane
bipartite graph|graph class|characteristic=vertices partition into two independent sets|target=absence of odd cycles
connected graph|graph class|characteristic=path exists between every vertex pair|target=undirected graph reachability
regular graph|graph class|characteristic=each vertex has same degree|target=uniform local edge incidence
weighted graph|graph representation|component=edges with associated numerical weights|target=cost distance or capacity relationships
comparison sorting lower bound|complexity result|characteristic=decision tree needs logarithm of factorial comparisons|target=worst case comparison sorting
NP complexity class|computational complexity class|characteristic=solutions verifiable in polynomial time|target=decision problems with efficient certificates
P complexity class|computational complexity class|characteristic=solvable deterministically in polynomial time|target=efficient decision problem class
NP hard problem|complexity class concept|characteristic=at least as hard as every NP problem under reductions|target=relative computational difficulty
NP complete problem|complexity class concept|component=membership in NP and NP hardness|target=hardest decision problems within NP
polynomial time reduction|complexity relation|characteristic=efficient transformation preserving decision answer|function=relates difficulty of decision problems
undecidability|computability concept|characteristic=no algorithm always decides all valid instances|target=limits of algorithmic decision
halting problem|computability problem|target=whether arbitrary program eventually terminates|characteristic=undecidable for unrestricted computation
Rice theorem|computability theorem|characteristic=nontrivial semantic program properties undecidable|target=properties of recognized languages or computed functions
Church Turing thesis|computability thesis|characteristic=effective computation captured by Turing computability|target=formalization of algorithmic procedures
deterministic algorithm|algorithm category|characteristic=same state and input determine next step|target=nonrandom execution choices
randomized algorithm|algorithm category|characteristic=uses random choices during computation|target=probabilistic performance or correctness
Las Vegas algorithm|randomized algorithm type|characteristic=always correct when returns with random runtime|target=randomized running time
Monte Carlo algorithm|randomized algorithm type|characteristic=bounded resource algorithm with possible error|target=probabilistic correctness guarantee
relational database|database model|component=tables representing relations with attributes|target=structured data through relational operations
primary key|database constraint|characteristic=uniquely identifies table rows without null|target=unique relational row identity
foreign key|database constraint|characteristic=references candidate key in related table|function=maintains referential integrity
candidate key|database constraint|characteristic=minimal attribute set uniquely identifies row|target=possible relation identifier
functional dependency|database relation|characteristic=one attribute set determines another|target=constraints on admissible relation tuples
first normal form|database normalization form|characteristic=attribute values treated as atomic|target=repeating or nested relational groups
second normal form|database normalization form|characteristic=no nonprime attribute partially depends on candidate key|target=partial dependency removal
third normal form|database normalization form|characteristic=determinants of dependencies superkey or dependent prime|target=specified transitive dependency restrictions
Boyce Codd normal form|database normalization form|characteristic=nontrivial functional dependency determinant is superkey|target=strong dependency normalization
atomicity|database transaction property|characteristic=transaction changes all applied or none|target=indivisible transaction completion
consistency in ACID|database transaction property|characteristic=transaction preserves validity constraints when correctly specified|target=valid database state transitions
isolation in ACID|database transaction property|characteristic=concurrent transaction interactions controlled by isolation level|target=visibility of concurrent effects
durability in ACID|database transaction property|characteristic=committed changes persist despite specified failures|target=survival of confirmed transactions
serializability|database concurrency property|characteristic=execution equivalent to some serial order|target=correct concurrent transaction histories
"""
