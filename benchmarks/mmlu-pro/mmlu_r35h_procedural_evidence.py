# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: procedural evidence."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_procedural_evidence",concept_rows("""
prima facie showing~~general legal evidence and civil procedure concepts~initial evidence supports each required element;unrebutted showing permits claim to proceed~function=describe threshold case presentation
rebuttable presumption~~general legal evidence and civil procedure concepts~proved fact triggers presumed conclusion;opposing evidence can displace conclusion~function=organize provisional evidentiary inference
conclusive presumption~~general legal evidence and civil procedure concepts~law fixes consequence of proved predicate;contrary evidence cannot defeat specified consequence~function=describe irrebuttable legal inference
corroborating evidence~~general legal evidence and civil procedure concepts~independent information supports another account;consistency strengthens evidentiary basis~function=describe additional confirmation
demonstrative evidence~~general legal evidence and civil procedure concepts~visual representation explains other evidence;illustration aids understanding without necessarily being original object~function=support factfinder comprehension
real evidence~~general legal evidence and civil procedure concepts~physical object itself bears on disputed facts;object is presented for inspection~function=describe evidentiary material item
authentication evidence~~general legal evidence and civil procedure concepts~proponent establishes item is what is claimed;identity and origin foundation precede admission~function=verify asserted evidentiary identity
impeachment witness~~general legal evidence and civil procedure concepts~information challenges credibility of witness;contradictions or bias bear on reliability~function=evaluate witness credibility
rehabilitation witness~~general legal evidence and civil procedure concepts~evidence responds to credibility attack;reliability is restored or supported after challenge~function=answer impeachment
open examination question~~general legal evidence and civil procedure concepts~question permits witness's own description;answer is not predetermined by question~function=elicit narrative information
redirect examination~~general legal evidence and civil procedure concepts~witness addresses issues raised on cross examination;original examiner conducts follow-up~function=clarify testimony after challenge
recross examination~~general legal evidence and civil procedure concepts~opposing examiner addresses new matters raised on redirect;follow-up scope relates to additional testimony~function=test redirected testimony
stipulation of fact~~general legal evidence and civil procedure concepts~parties agree specified matter for proceeding;dispute is removed from ordinary proof burden~function=narrow contested factual issues
protective order discovery~~general legal evidence and civil procedure concepts~tribunal limits access or use of specified information;privacy or burden concerns shape discovery restrictions~function=balance disclosure against protected interests
discovery proportionality~~general legal evidence and civil procedure concepts~information requests are evaluated against case needs;burden and importance constrain scope~function=keep evidence collection appropriately bounded
interlocutory order~~general legal evidence and civil procedure concepts~ruling occurs before final resolution;proceeding remains pending after decision~function=distinguish intermediate procedural ruling
final judgment~~general legal evidence and civil procedure concepts~tribunal disposes of claims within relevant proceeding;ordinary finality conditions govern further review~function=identify completed adjudicative decision
consent judgment~~general legal evidence and civil procedure concepts~parties agree disposition entered as judicial order;settlement terms acquire judgment form~function=formalize mutually agreed resolution
"""),entity_rows("""

"""))
infer=G.infer
