# SPDX-License-Identifier: Apache-2.0
"""Independent typed concept knowledge: comparative public law."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("r34h_comparative_public_law",concept_rows("""
constitutional hardball~~comparative public law~use of formally legal powers in ways that strain constitutional conventions;political competition tests established norms~function=describe aggressive use of institutional discretion
constitutional entrenchment~~comparative public law~amendment of constitutional provision requires more demanding process than ordinary statute;higher legal protection against routine revision~function=identify increased amendment threshold
diffuse constitutional review~~comparative public law~ordinary courts may review legislation for constitutional conformity;review is not monopolized by specialized constitutional court~function=classify decentralized constitutional review
concentrated constitutional review~~comparative public law~specialized constitutional tribunal has central review authority;other courts may refer constitutional questions~function=classify centralized constitutional review
abstract constitutional review~~comparative public law~legislation examined independently of concrete individual dispute;authorized institution requests compatibility review~function=assess statutes outside particular litigation
concrete constitutional review~~comparative public law~constitutional issue arises within actual litigation;resolution connected to particular case~function=assess statutes in specific adjudication
severability doctrine~~comparative public law~invalid statutory provision separated from remaining valid provisions when legally appropriate;other text stays operative~function=preserve valid parts after partial invalidity
strict scrutiny standard~~comparative public law~classification or restriction subject to compelling interest and narrow tailoring under particular US constitutional doctrine;demanding review relative to deferential standards~function=evaluate highest specified constitutional justification
state action doctrine~~comparative public law~some constitutional rights constrain governmental conduct rather than purely private activity;private acts may require sufficient governmental connection~function=identify threshold constitutional applicability
constitutional standing~~comparative public law~party must satisfy recognized prerequisites to invoke judicial authority;personal injury and related conditions may be required~function=define entitlement to seek constitutional adjudication
constitutional ripeness~~comparative public law~dispute must have developed sufficiently for adjudication;premature hypothetical controversy may not be heard~function=avoid premature adjudication
constitutional mootness~~comparative public law~live controversy ceases during litigation;judicial decision may no longer affect parties under applicable exceptions~function=identify disappearance of justiciable controversy
qualified majority voting~~comparative public law~decision adopted when specified supermajority or weighted threshold reached;threshold exceeds simple majority or combines membership conditions~function=classify collective institutional decision requirement
subsidiarity principle~~comparative public law~public decisions should be taken at lower effective level unless higher level action justified;competence allocated by scale or effectiveness~function=guide multilevel governance allocation
constitutional ombudsman~~comparative public law~independent office investigates complaints about public administration;often issues recommendations rather than judicial judgments~function=support administrative accountability
"""),())
infer=G.infer
