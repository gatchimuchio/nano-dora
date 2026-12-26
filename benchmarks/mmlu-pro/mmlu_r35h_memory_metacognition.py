# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: memory metacognition."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_memory_metacognition",concept_rows("""
retrieval induced forgetting~~memory and metacognitive mechanisms~selective practice retrieves some category members;related unpracticed members become less accessible~function=describe competitive effects of retrieval
lag effect memory~~memory and metacognitive mechanisms~spacing intervals differ among repetitions;retention depends on temporal separation~function=describe interval effects within distributed study
interleaving effect~~memory and metacognitive mechanisms~different problem types alternate during practice;learner discriminates required strategies~function=explain mixed practice advantage
desirable difficulty~~memory and metacognitive mechanisms~practice condition initially increases effort;later retention or transfer improves under suitable demands~function=characterize productive learning challenge
self reference effect~~memory and metacognitive mechanisms~information is related to learner's own self;personal relevance enhances encoding and retrieval~function=explain memory benefit of self-related processing
enactment effect~~memory and metacognitive mechanisms~verbal instruction is physically enacted;performed action becomes more memorable~function=describe benefit of action-based encoding
production effect memory~~memory and metacognitive mechanisms~items are spoken aloud during learning;produced items receive distinct memory cues~function=explain enhanced recall of vocalized material
word length effect~~memory and metacognitive mechanisms~short words are recalled better in immediate serial tasks;longer pronunciation duration burdens rehearsal~function=describe length-related working memory limitation
phonological similarity effect~~memory and metacognitive mechanisms~sound-alike items occur in immediate memory set;serial order confusions become more frequent~function=describe acoustic similarity interference
irrelevant speech effect~~memory and metacognitive mechanisms~background speech changes while verbal list is held;serial recall declines despite speech irrelevance~function=explain disruption of order memory
modality effect memory~~memory and metacognitive mechanisms~auditory presentation benefits final list items;visual and auditory recency differ~function=describe presentation-channel memory differences
destination memory~~memory and metacognitive mechanisms~speaker recalls information previously conveyed;identity of recipient must also be remembered~function=track who received remembered information
judgment of learning~~memory and metacognitive mechanisms~learner predicts later recall after study;estimated performance is compared with actual retention~function=measure prospective metacognitive monitoring
tip of the tongue state~~memory and metacognitive mechanisms~target word is temporarily inaccessible;partial phonological or semantic information remains available~function=describe near-access lexical retrieval failure
metacognitive calibration~~memory and metacognitive mechanisms~confidence estimates correspond to actual accuracy;systematic mismatch reflects overconfidence or underconfidence~function=evaluate monitoring accuracy
"""),entity_rows("""

"""))
infer=G.infer
