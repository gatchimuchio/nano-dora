# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: civil commercial procedure."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_civil_commercial_procedure",concept_rows("""
interlocutory appeal~~civil procedure and adjudication~appellate review occurs before final judgment under specified authorization;certain preliminary orders qualify for exceptional review~function=review consequential intermediate decisions
final judgment rule~~civil procedure and adjudication~appeal generally awaits disposition of litigation at trial level;piecemeal review is limited subject to exceptions~function=organize timing of appellate review
declaratory relief~~civil procedure and adjudication~court states legal rights or obligations without necessarily awarding damages;binding declaration can resolve uncertainty between parties~function=clarify disputed legal relationship
injunctive relief~~civil procedure and adjudication~court orders party to perform or refrain from specified conduct;equitable remedy addresses threatened or continuing legal harm~function=control future conduct through judicial order
specific performance remedy~~civil procedure and adjudication~court directs fulfillment of contractual obligation itself;equitable criteria determine appropriateness beyond money damages~function=compel agreed performance in qualifying cases
forum shopping~~civil procedure and adjudication~litigant selects among available jurisdictions seeking favorable legal treatment;choice may exploit procedural or substantive variation~function=analyze strategic forum selection
antisuit injunction~~civil procedure and adjudication~court restrains party from pursuing particular separate litigation;order directed at litigant rather than foreign tribunal~function=manage conflicting parallel proceedings
lis pendens doctrine~~civil procedure and adjudication~pending proceeding affects treatment of same dispute elsewhere or rights in disputed property;effect depends on jurisdiction and application context~function=coordinate overlapping proceedings and claims
interpleader procedure~~civil procedure and adjudication~stakeholder facing competing claims deposits or identifies disputed property;claimants resolve entitlement within one proceeding~function=protect stakeholder from multiple inconsistent liabilities
derivative action~~civil procedure and adjudication~shareholder litigates qualifying wrong on behalf of corporation;recovery normally belongs to corporate entity~function=enforce corporate rights through representative claim
representative action~~civil procedure and adjudication~designated litigant pursues claims for defined group under procedural rules;court supervises representation and binding scope~function=facilitate collective dispute resolution
summary disposition~~civil procedure and adjudication~tribunal resolves claim without full trial when specified standard is satisfied;legal or factual insufficiency can eliminate trial need~function=dispose of issues lacking trial worthy dispute
"""),entity_rows("""

"""))
infer=G.infer
