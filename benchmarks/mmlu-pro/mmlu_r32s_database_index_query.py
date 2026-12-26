# SPDX-License-Identifier: Apache-2.0
"""Database structures and transaction/query reasoning."""
from mmlu_r30s_common import make_graph
G=make_graph("database_index_query_r32","""
b tree^^search tree^balanced multiway nodes;keys held in internal and leaf nodes^function=ordered persistent lookup
b plus tree^^search tree^internal nodes guide search;records at linked leaf level^function=range query indexing
bitmap index^^database index^stores bit vector for value membership;efficient bitwise query combinations^function=membership filtering
secondary index^^database index^separate access path from underlying record organization;references matching rows^function=alternate lookup path
composite index^^database index^ordered key includes multiple columns;prefix order affects usable predicates^characteristic=multiple key fields
covering index^^database index^contains all needed query attributes;can avoid fetching base rows^function=index only access
partial index^^database index^includes only rows satisfying predicate;smaller than full index^characteristic=predicate filtered index
inverted index^^search index^maps terms to document postings;supports text retrieval^function=term to document lookup
query plan^^database execution structure^physical operator sequence for query;determines access and join methods^function=query execution
predicate pushdown^^query optimization^applies filters near data source;reduces intermediate rows^function=early filtering
projection pushdown^^query optimization^removes unused columns near scan;reduces intermediate row width^function=early column reduction
join reordering^^query optimization^rearranges logically compatible join sequence;aims to reduce intermediate cost^function=reduce join cost
nested loop join^^relational operator^iterates outer records;searches inner matching records per iteration^function=join matching rows
hash join^^relational operator^builds hash table from one relation;probes with keys from other relation^function=equality join
merge join^^relational operator^both inputs ordered by join keys;advances cursors through matching runs^function=ordered join
left outer join^^relational operator^preserves all left input rows;unmatched right attributes become null^characteristic=left preservation
right outer join^^relational operator^preserves all right input rows;unmatched left attributes become null^characteristic=right preservation
full outer join^^relational operator^preserves unmatched rows from both inputs;null extends missing attributes^characteristic=both side preservation
semi join^^relational operator^returns left rows having right match;does not include right attributes^function=existence filtering
anti join^^relational operator^returns left rows lacking right match;right attributes absent from output^function=absence filtering
multivalued dependency^^database constraint^independent attribute value sets for a determinant;recombination of tuples permitted^characteristic=independent multivalued facts
lossless decomposition^^database design property^join of projected relations reconstructs original;avoids spurious tuples^function=preserve reconstructability
dependency preserving decomposition^^database design property^original dependencies enforceable through component constraints;no join required for verification^function=preserve dependency enforcement
surrogate key^^database key^artificial identifier independent of domain meaning;used for row identity^function=synthetic identity
natural key^^database key^identifier based on existing domain attributes;meaningful outside database^characteristic=domain derived identity
foreign key constraint^^database constraint^references candidate key in another relation or same relation;enforces referential integrity^function=reference integrity
write skew^^transaction anomaly^concurrent writes to different records;joint constraint violation after independent reads^effect=cross row constraint violation
snapshot isolation^^transaction isolation^reads from transaction snapshot;typically rejects conflicting same row writes^characteristic=snapshot based visibility
two phase locking^^transaction protocol^growing phase acquires locks;shrinking phase releases locks^function=conflict serializability
write ahead logging^^recovery protocol^log record durable before corresponding data page write;supports redo and undo recovery^function=crash recovery
database checkpoint^^recovery mechanism^records progress in recovery state;reduces recovery log scanning^function=bound recovery work
""")
infer=G.infer
