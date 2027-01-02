# SPDX-License-Identifier: Apache-2.0
ROWS = """
stack|linear data structure|characteristic=last inserted element removed first|component=push and pop operations
queue|linear data structure|characteristic=first inserted element removed first|component=enqueue and dequeue operations
deque|linear data structure|characteristic=insertion and removal permitted both ends|function=maintains sequence with two end access
linked list|linear data structure|component=nodes connected by reference links|characteristic=elements need not be contiguous in memory
doubly linked list|linked list type|component=previous and next node references|function=permits bidirectional sequential traversal
circular linked list|linked list type|characteristic=tail points back to initial node|effect=traversal can revisit start indefinitely
dynamic array|linear data structure|characteristic=resizable contiguous element storage|function=supports indexed access with growth
hash table|associative data structure|component=hash mapping and storage buckets|function=associates lookup keys with values
hash collision|hashing concept|characteristic=distinct keys map to same hash location|cause=finite output space or mapping behavior
separate chaining|collision resolution method|component=bucket collections retaining colliding entries|function=stores multiple keys per bucket
open addressing|collision resolution method|characteristic=all entries stored in table slots|function=searches alternate slots for collisions
linear probing|open addressing method|characteristic=examines consecutive table slots|effect=can create contiguous occupancy clustering
quadratic probing|open addressing method|characteristic=uses quadratic displacement from hash index|function=varies alternate slot search pattern
double hashing|open addressing method|component=second hash determines probing step|function=reduces correlated collision probe sequences
trie|tree data structure|characteristic=paths encode successive key symbols|function=supports prefix based lookup
binary search tree|tree data structure|characteristic=ordered keys partition left and right subtrees|function=supports ordered key lookup
AVL tree|balanced search tree|characteristic=child subtree heights differ by at most one|function=maintains logarithmic search height
B tree|balanced search tree|component=multiway nodes with ordered key ranges|function=supports efficient block oriented search
B plus tree|balanced search tree|characteristic=records or record references reside in leaves|component=linked leaf level for sequential access
segment tree|tree data structure|component=nodes representing nested intervals|function=supports range aggregation and updates
Fenwick tree~binary indexed tree|tree data structure|characteristic=partial sums encoded using index bit structure|function=supports logarithmic prefix sum operations
adjacency matrix|graph representation|component=matrix indexed by vertex pairs|function=represents edge relation entries
adjacency list|graph representation|component=neighbor collection per vertex|function=represents graph with edge proportional storage
directed acyclic graph|directed graph concept|characteristic=contains no directed cycle|function=represents acyclic dependency relations
topological ordering|graph ordering concept|characteristic=every directed edge goes forward in order|target=directed acyclic graph vertices
breadth first search|graph search method|characteristic=explores vertices layer by layer|component=frontier queue of discovered vertices
depth first search|graph search method|characteristic=explores branch before alternative branches|component=recursion or explicit stack
Dijkstra algorithm|shortest path algorithm|characteristic=settles vertices in nondecreasing tentative distance|target=graph with nonnegative edge weights
Bellman Ford algorithm|shortest path algorithm|component=repeated relaxation of all edges|function=computes distances with negative edge weights when well defined
Floyd Warshall algorithm|shortest path algorithm|characteristic=dynamic programming over allowed intermediate vertices|function=computes all pairs shortest distances
Kruskal algorithm|spanning tree algorithm|characteristic=considers edges in nondecreasing weights|function=constructs minimum spanning forest without cycles
Prim algorithm|spanning tree algorithm|characteristic=grows tree by cheapest connecting edge|function=constructs minimum spanning tree in connected graph
A star search|heuristic search method|component=path cost plus heuristic estimate|function=prioritizes promising candidate paths
binary search|search algorithm|characteristic=repeatedly halves sorted candidate interval|target=ordered sequence of comparable keys
linear search|search algorithm|characteristic=checks candidate entries sequentially|target=arbitrary sequence of entries
insertion sort|sorting algorithm|characteristic=inserts next item into sorted prefix|function=builds sorted sequence progressively
selection sort|sorting algorithm|characteristic=selects extremal remaining item repeatedly|effect=places one item at final boundary
bubble sort|sorting algorithm|characteristic=swaps adjacent out of order entries|effect=extremal entries move to sequence ends
merge sort|sorting algorithm|characteristic=recursively divides and merges sorted portions|component=linear merge of ordered sequences
quick sort|sorting algorithm|characteristic=partitions sequence around chosen pivot|component=recursive sorting of resulting partitions
heap sort|sorting algorithm|component=heap construction and repeated extremum removal|function=orders sequence using heap structure
counting sort|sorting algorithm|characteristic=counts occurrences within discrete key range|target=bounded integer or discrete keys
radix sort|sorting algorithm|characteristic=processes keys by positional digits or groups|component=stable passes over key positions
stable sorting|algorithm property|characteristic=equal key records preserve original relative order|target=records sharing identical sorting key
dynamic programming|algorithm design method|characteristic=solves reusable overlapping subproblems|function=combines saved subproblem results
greedy algorithm|algorithm design method|characteristic=chooses locally preferred available option|target=optimization with suitable choice property
backtracking|combinatorial search method|characteristic=abandons partial candidates violating constraints|function=enumerates feasible alternatives systematically
branch and bound|optimization search method|characteristic=uses bounds to eliminate inferior subproblems|function=prunes search without losing optimum
divide and conquer|algorithm design method|component=subproblem division and result combination|characteristic=recursively solves smaller instances
loop invariant|program correctness concept|characteristic=assertion holds each loop iteration boundary|function=supports proof of algorithm correctness
recurrence relation|algorithm analysis concept|characteristic=quantity defined using smaller indexed quantities|function=expresses recursive running time
Big O notation|asymptotic complexity relation|characteristic=eventual constant multiple upper bound|target=growth rate of mathematical function
Big Omega notation|asymptotic complexity relation|characteristic=eventual constant multiple lower bound|target=growth rate of mathematical function
Big Theta notation|asymptotic complexity relation|characteristic=both eventual upper and lower bounds|target=tight asymptotic growth classification
finite automaton|computation model|component=finite states and input transitions|function=recognizes regular languages
deterministic finite automaton|finite automaton type|characteristic=one prescribed transition per state symbol pair|function=accepts regular languages deterministically
nondeterministic finite automaton|finite automaton type|characteristic=multiple possible computation paths|function=accepts if some path reaches acceptance
pushdown automaton|computation model|component=finite control plus unbounded stack|function=recognizes context free languages nondeterministically
Turing machine|computation model|component=finite control and unbounded tape|function=models general effective symbolic computation
regular expression|formal language representation|component=alternation concatenation and repetition operations|function=describes regular language patterns
context free grammar|formal language grammar|characteristic=single nonterminal at production left side|function=generates context free languages
lexical analysis|compiler phase|input=source character stream|product=sequence of lexical tokens
syntax analysis|compiler phase|input=lexical token sequence|product=parse tree or syntax representation
semantic analysis|compiler phase|target=language meaning rules and type constraints|function=validates well formed program relationships
intermediate representation|compiler data model|characteristic=internal representation between source and output|function=supports machine independent transformations
register allocation|compiler task|target=variables or temporaries and machine registers|function=assigns limited registers to live values
process|operating system execution abstraction|component=execution state and resource context|characteristic=isolated program execution instance
thread|operating system execution abstraction|characteristic=execution flow inside process context|component=instruction state and private stack
virtual memory|memory management technique|characteristic=program uses virtual address space abstraction|function=maps virtual addresses to storage
paging|memory management technique|component=fixed size pages and frames|function=translates and manages memory blocks
page fault|memory management event|cause=addressed virtual page not presently mapped as needed|effect=operating system handles memory access exception
mutual exclusion|concurrency property|characteristic=only one participant accesses protected region|function=prevents conflicting simultaneous shared resource access
deadlock|concurrency state|characteristic=participants wait indefinitely for one another|cause=unsatisfiable cycle of resource dependencies
race condition|concurrency defect|characteristic=result depends on execution timing|cause=unsynchronized conflicting shared operations
semaphore|synchronization primitive|component=counter with atomic wait and signal|function=coordinates concurrent access to resources
mutex|synchronization primitive|characteristic=exclusive lock ownership control|function=protects critical section from concurrent access
"""
