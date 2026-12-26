# SPDX-License-Identifier: Apache-2.0
"""Typed rust collections iterator methods identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("rust_collections_iterator_methods_r36", """
rust VecDeque^^Rust library facility^growable ring buffer sequence;supports efficient insertion and removal at both ends^characteristic=growable ring buffer sequence;function=supports efficient insertion and removal at both ends
rust BinaryHeap^^Rust library facility^priority queue backed by binary heap;provides access to greatest element under ordering^characteristic=priority queue backed by binary heap;function=provides access to greatest element under ordering
rust BTreeMap^^Rust library facility^ordered key value map built from tree;iterates entries in key order^characteristic=ordered key value map built from tree;function=iterates entries in key order
rust BTreeSet^^Rust library facility^ordered unique element container;supports set operations with sorted iteration^characteristic=ordered unique element container;function=supports set operations with sorted iteration
rust HashMap entry^^Rust library facility^occupied or vacant map entry abstraction;supports insertion or modification with single lookup interface^characteristic=occupied or vacant map entry abstraction;function=supports insertion or modification with single lookup interface
rust Iterator enumerate^^Rust library facility^adaptor attaching running indices;produces pairs of index and source element^characteristic=adaptor attaching running indices;function=produces pairs of index and source element
rust Iterator zip^^Rust library facility^adaptor synchronizing two input sequences;yields pairs until either iterator is exhausted^characteristic=adaptor synchronizing two input sequences;function=yields pairs until either iterator is exhausted
rust Iterator chain^^Rust library facility^adaptor concatenating source sequences;yields elements from first then second iterator^characteristic=adaptor concatenating source sequences;function=yields elements from first then second iterator
rust Iterator scan^^Rust library facility^stateful sequence adaptor;allows each input to update mutable state and emit optional output^characteristic=stateful sequence adaptor;function=allows each input to update mutable state and emit optional output
rust Iterator flat_map^^Rust library facility^mapping and flattening sequence adaptor;yields individual elements from mapped iterables^characteristic=mapping and flattening sequence adaptor;function=yields individual elements from mapped iterables
rust Iterator filter_map^^Rust library facility^conditional mapping adaptor;drops absent mapped values and yields present results^characteristic=conditional mapping adaptor;function=drops absent mapped values and yields present results
rust Iterator take_while^^Rust library facility^prefix selection adaptor;stops yielding at first predicate failure^characteristic=prefix selection adaptor;function=stops yielding at first predicate failure
rust Iterator skip_while^^Rust library facility^initial prefix exclusion adaptor;starts yielding at first predicate failure^characteristic=initial prefix exclusion adaptor;function=starts yielding at first predicate failure
rust Iterator peekable^^Rust library facility^adaptor for one element lookahead;provides access to next item without advancing^characteristic=adaptor for one element lookahead;function=provides access to next item without advancing
rust Iterator cycle^^Rust library facility^repeating sequence adaptor requiring cloneable iterator;restarts sequence after exhaustion^characteristic=repeating sequence adaptor requiring cloneable iterator;function=restarts sequence after exhaustion
rust Iterator fuse^^Rust library facility^termination guarantee adaptor;yields no more elements once exhaustion is observed^characteristic=termination guarantee adaptor;function=yields no more elements once exhaustion is observed
rust Iterator partition^^Rust library facility^predicate based sequence separation;collects accepted and rejected elements separately^characteristic=predicate based sequence separation;function=collects accepted and rejected elements separately
rust Iterator try_fold^^Rust library facility^fallible sequential accumulation;can terminate early using short circuit residual^characteristic=fallible sequential accumulation;function=can terminate early using short circuit residual
rust Iterator map_while^^Rust library facility^partial mapping prefix adaptor;yields mapped present values until first absent result^characteristic=partial mapping prefix adaptor;function=yields mapped present values until first absent result
rust slice chunks_exact^^Rust library facility^fixed width slice partitioning;separately exposes final incomplete remainder^characteristic=fixed width slice partitioning;function=separately exposes final incomplete remainder
rust Iterator step_by^^Rust library facility^regularly subsampled sequence adaptor;advances by specified positive step between outputs^characteristic=regularly subsampled sequence adaptor;function=advances by specified positive step between outputs
rust Option transpose^^Rust library facility^optional result conversion;moves result outside optional container^characteristic=optional result conversion;function=moves result outside optional container
rust Result transpose^^Rust library facility^result of optional conversion;moves optional outside result container^characteristic=result of optional conversion;function=moves optional outside result container
rust mem replace^^Rust library facility^value exchange at mutable storage;returns old value without dropping it^characteristic=value exchange at mutable storage;function=returns old value without dropping it
rust mem take^^Rust library facility^default replacement at mutable storage;returns old value while leaving default value^characteristic=default replacement at mutable storage;function=returns old value while leaving default value
""")
infer=G.infer
