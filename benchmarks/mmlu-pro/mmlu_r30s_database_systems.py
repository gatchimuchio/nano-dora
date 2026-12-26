# SPDX-License-Identifier: Apache-2.0
"""Database models, relational semantics and data management methods."""
from mmlu_r30s_common import make_graph
G=make_graph("database_systems_r30","""
relational model^^database model^data represented as relations|tables of tuples;attributes define columns|relational attributes^component=relations
database relation^^relational structure^set of tuples|collection of relational rows;same attribute headings|common relation schema^component=tuples
database tuple^^relational structure^one row of relation|single relational record;attribute values ordered by schema|assigns values to attributes^part of=database relation
candidate key^^relational constraint^uniquely identifies each tuple|unique row identification;minimal attribute set|minimal superkey^characteristic=minimal uniqueness
superkey^^relational constraint^attribute set uniquely identifies tuple|unique row identification;may contain redundant attributes|not necessarily minimal^characteristic=unique identifier set
alternate key^^relational constraint^candidate key|minimal unique identifier;not chosen as primary key|nonprimary candidate key^characteristic=unchosen candidate key
composite key^^relational constraint^multiple attributes form key|two or more columns;collectively identify tuple|combined attributes uniquely identify record^characteristic=multiattribute key
referential integrity^^database constraint^foreign key values|referencing relation values;match referenced candidate key or allowed null|reference must exist^function=maintain valid references
entity integrity^^database constraint^primary key identifies tuples|unique row identifiers;primary key cannot contain null|non-null primary key^function=maintain row identity
functional dependency^^relational constraint^one attribute set determines another|values of x determine values of y;equal determinant implies equal dependent values|same x must yield same y^characteristic=determinant fixes dependent
transitive dependency^^relational constraint^dependency through intermediary attribute set|x determines y and y determines z;indirect dependency|dependency via intermediate determinant^characteristic=indirect dependency
partial functional dependency^^relational constraint^nonkey attribute depends on proper subset|dependency on part of composite key;not dependent on full key|minimal subset determinant^characteristic=partial-key dependence
first normal form^1nf^relational normal form^atomic attribute values|single-valued cells;no repeating groups|no nested repeating entries^characteristic=atomic attribute values
second normal form^2nf^relational normal form^relation in first normal form|satisfies 1nf;all nonprime attributes fully dependent on candidate keys|no partial dependency of nonprime attribute^characteristic=no partial dependency of nonprime attributes
third normal form^3nf^relational normal form^functional dependency determinant is superkey or dependent is prime|for nontrivial dependencies determinant superkey or right side prime attribute;addresses transitive dependencies|reduces nonkey transitive dependence^characteristic=superkey determinant or prime dependent
boyce-codd normal form^bcnf^relational normal form^every nontrivial dependency determinant is superkey|each determinant must be superkey;stricter than third normal form|stronger than 3nf^characteristic=every nontrivial determinant superkey
fourth normal form^4nf^relational normal form^eliminates nontrivial multivalued dependencies on non-superkeys|nontrivial multivalued determinant must be superkey;separates independent multivalued facts|multivalued dependency decomposition^characteristic=superkey for nontrivial multivalued dependency
denormalization^^database design technique^intentionally introduces redundancy|combines normalized data;reduces need for joins|can improve read performance^effect=controlled redundancy
relational selection^^relational algebra operation^filters tuples by predicate|rows satisfying condition;preserves relation columns|selects a subset of rows^function=filter rows
relational projection^^relational algebra operation^chooses specified attributes|selects subset of columns;duplicate tuples eliminated in set algebra|reduced schema^function=select columns
relational join^^relational algebra operation^combines tuples from two relations|combines matching rows;join predicate or shared attributes|based on related column values^function=combine related rows
natural join^^relational algebra operation^matches common attribute names|equal values in shared columns;common attributes appear once|automatically uses common attributes^function=join on shared attributes
outer join^^relational operation^retains unmatched rows|includes rows with no match;missing-side attributes padded with null|null-extended unmatched rows^characteristic=preserves unmatched rows
cross join^^relational operation^all pairs of tuples|cartesian product of relations;no join condition|all combinations of rows^function=produce Cartesian product
database view^^database object^virtual table defined by query|stored query definition;derived from underlying relations|does not ordinarily store rows separately^characteristic=virtual derived relation
materialized view^^database object^stores query result physically|persisted derived query output;refresh needed after changes|maintained by refresh mechanism^characteristic=persisted query result
database index^^database object^auxiliary access structure|additional data structure;accelerates lookup of rows|faster indexed retrieval^function=improve lookup performance
b-tree index^^database index^balanced multiway ordered tree|height-balanced search tree;supports range lookups|ordered keys^characteristic=ordered balanced tree
hash index^^database index^hash function maps key to bucket|key hashed into buckets;efficient equality lookup|direct equality search^characteristic=hash-based key lookup
clustered index^^database index^table storage order follows index key|rows stored in index key order;physical clustering of rows|related keys near each other^characteristic=physical ordering of rows
transaction log^^database structure^records modifications and transaction events|sequential record of database changes;supports recovery|records updates for recovery^function=support recovery
write-ahead logging^wal^database recovery principle^log information persisted first|log flushed before changed data pages;enables crash recovery|undo or redo after crash^function=support crash recovery
savepoint^^database transaction construct^named point within transaction|marker inside transaction;partial rollback can return to marker|rollback to earlier point^function=enable partial rollback
serializability^^concurrency property^concurrent transactions result equivalent to serial execution|equivalent to some serial order;preserves transactional correctness|safe interleaving criterion^characteristic=serial-order equivalence
dirty read^^concurrency anomaly^reads data from uncommitted transaction|uncommitted update observed;other transaction might roll back|reads uncommitted value^cause=read of uncommitted data
nonrepeatable read^^concurrency anomaly^same row read twice|repeated row read;different committed values after concurrent update|row value changes between reads^cause=concurrent update between reads
phantom read^^concurrency anomaly^same predicate query repeated|repeated range query;set of matching rows changes|inserted or deleted matching rows^cause=concurrent change in matching row set
lost update^^concurrency anomaly^multiple transactions modify same data|competing updates;one change overwritten without being reflected|earlier write lost^effect=one update discarded
optimistic concurrency control^^concurrency method^assumes conflicts are uncommon|transactions proceed without extensive locking;validation before commit|checks conflict at end^function=control concurrency by validation
multiversion concurrency control^mvcc^concurrency method^maintains multiple versions of records|versioned row images;readers observe consistent snapshots|snapshot-based reads^function=coordinate reads and writes
sharding^^database distribution method^horizontal partitions across servers|splits rows among nodes;each partition stores subset of data|distributes dataset by partition key^function=distribute data load
database replication^^database distribution method^maintains copies on multiple nodes|duplicated database data;improves availability or read distribution|redundant copies^function=provide redundant data copies
""")
infer=G.infer
