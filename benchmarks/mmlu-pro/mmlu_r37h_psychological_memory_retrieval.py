# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: psychological memory retrieval."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_psychological_memory_retrieval",concept_rows("""
serial recall transposition~~memory retrieval mechanisms~remembered item placed in wrong serial position;item retained while order lost~function=distinguish order from item recall
list method directed forgetting~~memory retrieval mechanisms~instruction to forget earlier list alters later recall;context change or inhibition proposed~function=study intentional retention control by list
item method directed forgetting~~memory retrieval mechanisms~remember or forget cue follows each item;selective rehearsal shapes later memory~function=study item specific memory control
part set cuing impairment~~memory retrieval mechanisms~subset of known items provided as cues impairs recall of remainder;cue disruption or interference constrains search~function=explain adverse retrieval hints
output interference~~memory retrieval mechanisms~earlier retrieval makes later retrieval more difficult;previous responses alter remaining accessibility~function=explain decline during prolonged recall
retrieval fluency heuristic~~memory retrieval mechanisms~ease of recalling used to judge likelihood or familiarity;subjective ease can diverge from objective amount~function=study inference from accessibility
judgment of learning resolution~~memory retrieval mechanisms~predicted memory discriminates subsequently remembered and forgotten items;association concerns item level forecasts and outcomes~function=measure relative metacognitive accuracy
"""),entity_rows("""

"""))
infer=G.infer
