# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: international public institutions."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_international_public_institutions",concept_rows("""
international legal personality~~international public law concepts~entity has capacity to hold some rights and duties under international law;scope of capacity differs by kind of actor~function=identify international law subjects
erga omnes obligation~~international public law concepts~obligation is owed toward international community as whole;all states have legal interest in its protection under doctrine~function=describe community wide legal concern
jus cogens norm~~international public law concepts~peremptory norm permits no derogation under applicable international law;conflicting treaty may be invalid~function=identify hierarchically fundamental international norms
persistent objector doctrine~~international public law concepts~state consistently objects to developing customary rule in specified manner;rule may be inapplicable to state subject to limits~function=assess exception to customary obligation
state succession doctrine~~international public law concepts~one state replaces another in responsibility for territory's international relations;treaty property or debt consequences depend on legal framework~function=analyze legal effects of state replacement
de facto recognition~~international public law concepts~recognizing actor acknowledges factual control in provisional or limited manner;distinguished in some contexts from full formal legal recognition~function=describe acknowledgment of effective authority
de jure recognition~~international public law concepts~recognizing actor formally acknowledges legal status under applicable approach;recognition may have diplomatic and legal consequences~function=describe full formal acknowledgment
nonintervention principle~~international public law concepts~state must avoid coercive intervention in matters reserved to another state;coercion is central to relevant prohibition~function=protect sovereign decision autonomy
diplomatic protection doctrine~~international public law concepts~state invokes responsibility regarding injury to qualifying national;nationality and exhaustion conditions may apply~function=allow state pursuit of international claim for national
countermeasure doctrine~~international public law concepts~injured state may take otherwise wrongful temporary measure under strict conditions;measure seeks compliance and must respect specified limits~function=induce cessation and reparation within legal framework
retorsion~~international public law concepts~unfriendly action remains within actor's lawful discretion;distinguished from action whose usual unlawfulness requires justification~function=describe lawful diplomatic response
treaty reservation~~international public law concepts~unilateral statement purports to exclude or modify effect of specified treaty provisions;acceptance and permissibility follow applicable treaty law~function=define qualified treaty consent
treaty denunciation~~international public law concepts~party formally withdraws from treaty under applicable procedure;legal effect depends on treaty terms and international law~function=terminate treaty participation
rebus sic stantibus~~international public law concepts~fundamental unforeseen change may justify treaty termination only under restrictive conditions;doctrine contains safeguards and exclusions~function=address exceptional transformation of treaty foundation
"""),entity_rows("""

"""))
infer=G.infer
