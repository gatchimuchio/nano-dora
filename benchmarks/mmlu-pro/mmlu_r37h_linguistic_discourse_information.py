# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: linguistic discourse information."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_linguistic_discourse_information",concept_rows("""
contrastive topic~~linguistic information structure~topic invokes alternatives for separate claims;utterance marks which subset of issue addressed~function=organize parallel contrasts across discourse
contrastive focus~~linguistic information structure~focused element selects among salient alternatives;prosodic or syntactic marking can indicate exclusion~function=identify alternative centered emphasis
broad focus~~linguistic information structure~focus covers entire clause or large constituent;utterance supplies complete new information response~function=describe discourse wide informational update
narrow focus~~linguistic information structure~focus restricted to constituent in clause;remaining material treated as background relative to question~function=identify information bearing subpart
hanging topic~~linguistic information structure~initial expression loosely linked to following utterance by discourse relation;syntactic connection can be indirect~function=establish broader conversational topic
topic chain~~linguistic information structure~successive clauses maintain shared discourse referent;repeated nominal expressions may be omitted or reduced~function=track persistent topic through linked clauses
given new partition~~linguistic information structure~utterance separates accessible discourse information from newly introduced content;expression structure often reflects information status~function=represent discourse update organization
bridging anaphora~~linguistic information structure~new definite referent inferred from relationship to earlier discourse entity;reference depends on association rather than explicit identity~function=resolve indirect discourse reference
logophoricity~~linguistic information structure~referential expression identifies person whose perspective reported discourse adopts;marking depends on context of speech thought or perception~function=track reported point of view
switch reference marker~~linguistic information structure~grammatical marking indicates whether adjacent clauses share subject referent;system supports reference tracking across clauses~function=coordinate clause level subject identity
"""),entity_rows("""

"""))
infer=G.infer
