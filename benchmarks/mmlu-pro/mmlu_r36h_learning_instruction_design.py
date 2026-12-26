# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: learning instruction design."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_learning_instruction_design",concept_rows("""
redundancy effect instruction~~instructional design and educational learning mechanisms~unnecessary overlapping information requires extra processing;removing redundant source can improve performance in relevant conditions~function=reduce irrelevant instructional load
modality effect instruction~~instructional design and educational learning mechanisms~presentation coordinates relevant visual material with spoken information where beneficial;distribution across processing channels can reduce overload~function=design complementary instructional channels
signaling principle multimedia~~instructional design and educational learning mechanisms~visual or verbal cues highlight essential organization;attention is directed toward relevant content without introducing new facts~function=support efficient information selection
coherence principle multimedia~~instructional design and educational learning mechanisms~extraneous material unrelated to instructional objective is removed;reduced irrelevant processing supports learning~function=maintain focused instructional content
spatial contiguity principle~~instructional design and educational learning mechanisms~related labels and representations are placed near each other;less search is needed to connect them mentally~function=reduce integration burden
temporal contiguity principle~~instructional design and educational learning mechanisms~corresponding visual and verbal representations occur together;learner need not bridge unnecessary time separation~function=support synchronized multimedia integration
pretraining principle~~instructional design and educational learning mechanisms~names and behavior of essential components are taught before complex system explanation;prior schema reduces concurrent element processing~function=prepare learner for complex material
segmenting principle instruction~~instructional design and educational learning mechanisms~complex presentation is divided into manageable learner paced units;processing time separates successive content sections~function=adapt pace to understanding
self explanation prompting~~instructional design and educational learning mechanisms~learner generates explanations connecting problem steps and underlying principles;articulated reasoning reveals and repairs gaps~function=promote generative understanding
productive failure instruction~~instructional design and educational learning mechanisms~learner attempts challenging problem before explicit explanation;initial solution attempts prepare noticing of relevant distinctions~function=support conceptual learning through structured exploration
contrasting cases pedagogy~~instructional design and educational learning mechanisms~examples vary systematically on relevant dimensions;comparison helps identify which features matter and which do not~function=support abstraction of discriminating principles
successive relearning~~instructional design and educational learning mechanisms~retrieval practice is repeated to criterion across separated sessions;mastery is reestablished after intervening forgetting~function=support durable retention
"""),entity_rows("""

"""))
infer=G.infer
