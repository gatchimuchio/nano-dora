# SPDX-License-Identifier: Apache-2.0
"""Independent typed concept knowledge: education curriculum."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("r34h_education_curriculum",concept_rows("""
backward design curriculum~~curriculum and instruction~desired learning results specified before instruction;acceptable evidence determined before planning learning experiences~function=align activities with intended understanding
curriculum mapping~~curriculum and instruction~document content goals assessment and instructional timing across courses;mapping reveals gaps redundancies and sequencing problems~function=audit curricular coverage and coherence
mastery learning progression~~curriculum and instruction~students demonstrate specified competency before advancing;additional time and corrective instruction available when needed~function=support attainment of prerequisite mastery
worked example effect~~curriculum and instruction~novice learners benefit from studying complete solution steps;reduced search burden compared with unguided problem solving~function=support efficient early schema acquisition
expertise reversal effect~~curriculum and instruction~instructional support useful to novices becomes redundant or burdensome for experts;optimal guidance depends on prior knowledge~function=adapt guidance to learner expertise
split attention effect~~curriculum and instruction~learners must mentally integrate separated mutually dependent instructional sources;unnecessary integration consumes cognitive resources~function=identify avoidable presentation burden
redundancy effect in instruction~~curriculum and instruction~duplicated independently understandable information adds processing burden;removing needless repetition can improve learning~function=reduce extraneous processing from redundant material
retrieval practice~~curriculum and instruction~student actively reconstructs learned information from memory;retrieval itself can improve later retention~function=strengthen durable recall through practice
generative learning~~curriculum and instruction~learner actively produces relationships or explanations;new knowledge integrated with prior knowledge~function=support meaningful knowledge construction
transfer appropriate processing~~curriculum and instruction~learning benefits depend on overlap between encoding and retrieval operations;matching cognitive processes can improve subsequent performance~function=explain context of successful transfer
"""),())
infer=G.infer
