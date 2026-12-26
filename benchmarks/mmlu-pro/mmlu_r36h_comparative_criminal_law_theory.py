# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: comparative criminal law theory."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_comparative_criminal_law_theory",concept_rows("""
actus reus conduct~~comparative criminal responsibility concepts~external prohibited conduct or legally relevant omission is required;mental state alone does not constitute completed offense~function=identify objective element of criminal offense
mere preparation doctrine~~comparative criminal responsibility concepts~preliminary planning generally remains short of criminal attempt;required threshold of conduct toward offense differs by jurisdiction~function=distinguish preparation from attempt
substantial step attempt~~comparative criminal responsibility concepts~conduct strongly corroborates criminal purpose under relevant attempt standard;act goes beyond mere mental resolution~function=identify inchoate offense conduct threshold
impossibility defense distinction~~comparative criminal responsibility concepts~factual impossibility is distinguished from absence of legally prohibited target offense;liability treatment depends on jurisdiction and attempt elements~function=analyze impossible completion under attempt doctrine
renunciation attempt defense~~comparative criminal responsibility concepts~actor voluntarily and completely abandons criminal purpose under statute recognizing defense;abandonment motivated by detection risk is commonly insufficient~function=classify qualifying abandonment where recognized
accomplice liability doctrine~~comparative criminal responsibility concepts~person intentionally aids or encourages another offense under required mental element;liability derives from participation rather than personal completion of every act~function=attribute responsibility for assistance
solicitation offense~~comparative criminal responsibility concepts~person requests or encourages another to commit specified offense with required intent;offense may be complete regardless of acceptance~function=distinguish inducement from completed target offense
conspiracy agreement element~~comparative criminal responsibility concepts~participants agree to pursue unlawful objective under required intent;some jurisdictions require overt act in addition~function=identify agreement based inchoate liability
withdrawal from conspiracy~~comparative criminal responsibility concepts~participant takes qualifying affirmative steps to disengage;prior completed conspiracy liability may persist despite limiting future attribution~function=distinguish withdrawal consequences
mistake of fact defense~~comparative criminal responsibility concepts~erroneous factual belief can negate required mental element;effect depends on offense culpability standard and jurisdiction~function=assess factual belief and responsibility
strict liability offense~~comparative criminal responsibility concepts~specified element does not require proof of culpable mental state under governing law;prosecution still must establish required conduct and other elements~function=distinguish liability without mens rea for element
transferred intent doctrine~~comparative criminal responsibility concepts~intended harm toward one victim causes legally comparable harm to another;mental element may transfer under applicable doctrine~function=attribute culpable intent despite unintended victim identity
proximate cause criminal law~~comparative criminal responsibility concepts~actual causal connection is limited by legal responsibility principles;intervening events and scope of risk affect attribution~function=evaluate legally attributable consequences
merger doctrine criminal attempt~~comparative criminal responsibility concepts~attempt generally merges into completed target crime for same conduct under applicable rule;separate punishment may be restricted~function=avoid duplicative liability for attempt and completion
affirmative defense burden~~comparative criminal responsibility concepts~defendant may bear production or persuasion responsibility for specified defense;constitutional and statutory rules distinguish element negation from excuse~function=identify allocated evidentiary responsibility
lesser included offense~~comparative criminal responsibility concepts~elements of lesser offense are necessarily included in greater offense under applicable test;conviction option may be available when evidence supports only lesser elements~function=classify nested offense relationship
"""),entity_rows("""

"""))
infer=G.infer
