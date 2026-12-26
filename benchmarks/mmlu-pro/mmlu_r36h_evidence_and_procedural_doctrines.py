# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: evidence and procedural doctrines."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_evidence_and_procedural_doctrines",concept_rows("""
offer of proof~~evidence and adjudicative doctrine concepts~party states substance of excluded evidence for record;appellate review requires understanding what was excluded~function=preserve evidentiary challenge
limiting instruction evidence~~evidence and adjudicative doctrine concepts~judge directs fact finder to use evidence only for permitted purpose;same evidence may be impermissible for another inference~function=reduce evidentiary misuse
completeness doctrine evidence~~evidence and adjudicative doctrine concepts~introduced extract may require related portions to prevent misleading impression;context can be admitted when fairness requires~function=preserve meaning of partially introduced statement
refreshing recollection~~evidence and adjudicative doctrine concepts~witness consults item to revive memory;testimony proceeds from refreshed personal recollection rather than item itself~function=assist present witness memory
recorded recollection exception~~evidence and adjudicative doctrine concepts~record made or adopted when matter fresh accurately reflects prior knowledge;witness lacks sufficient present recollection to testify fully~function=permit reliable prior record under exception
present sense impression exception~~evidence and adjudicative doctrine concepts~statement describes event during or immediately after perception;limited interval reduces opportunity for fabrication under applicable rule~function=classify contemporaneous statement hearsay exception
excited utterance exception~~evidence and adjudicative doctrine concepts~statement relates to startling event while speaker under stress caused by event;condition rather than exact immediate timing supports reliability rationale~function=classify stress related hearsay exception
statement against interest exception~~evidence and adjudicative doctrine concepts~unavailable declarant made statement contrary to specified substantial interest;reasonable person would not make statement unless believed true under rationale~function=classify qualifying disserving declaration
former testimony exception~~evidence and adjudicative doctrine concepts~declarant is unavailable and prior testimony was subject to qualifying examination opportunity;party or predecessor had similar motive where required~function=admit previous sworn evidence under conditions
business records exception~~evidence and adjudicative doctrine concepts~record was made near relevant event by person with knowledge in regular practice;trustworthiness and foundation are required~function=admit routine organizational records under evidence rule
public records exception~~evidence and adjudicative doctrine concepts~record concerns activities or qualifying observations of public office;legal exclusions and trustworthiness limits can apply~function=classify official records evidence
judicial notice adjudicative fact~~evidence and adjudicative doctrine concepts~court recognizes fact not subject to reasonable dispute under applicable rule;formal evidentiary proof may be unnecessary~function=simplify proof of indisputable factual matters
harmless error review~~evidence and adjudicative doctrine concepts~procedural or evidentiary mistake does not affect relevant substantial rights under review standard;judgment need not reverse solely because error occurred~function=separate consequential errors from nonprejudicial ones
plain error review~~evidence and adjudicative doctrine concepts~unpreserved error may exceptionally be corrected under heightened criteria;ordinary objection requirement remains default~function=review serious unpreserved legal mistakes
"""),entity_rows("""

"""))
infer=G.infer
