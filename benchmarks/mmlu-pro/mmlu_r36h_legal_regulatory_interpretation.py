# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: legal regulatory interpretation."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_legal_regulatory_interpretation",concept_rows("""
expressio unius canon~~interpretive and regulatory legal concepts~express statutory inclusion of specified things may imply exclusion of others;inference depends on context and legislative design rather than automatic rule~function=interpret significance of selective enumeration
ejusdem generis canon~~interpretive and regulatory legal concepts~general words following particular categories are read within shared class where appropriate;enumerated examples guide scope of catchall~function=constrain broad residual statutory terms
noscitur a sociis canon~~interpretive and regulatory legal concepts~word meaning is inferred partly from neighboring associated words;linguistic context aids interpretation of ambiguous phrase~function=resolve contextual textual meaning
rule against surplusage~~interpretive and regulatory legal concepts~interpreter prefers reading that gives each provision meaningful work;redundancy avoidance is defeasible by context~function=interpret statutory text coherently
in pari materia canon~~interpretive and regulatory legal concepts~statutes addressing same subject are interpreted together where appropriate;related enactments help resolve ambiguity~function=coordinate legal provisions across enactments
last antecedent canon~~interpretive and regulatory legal concepts~qualifying phrase presumptively modifies nearest reasonable antecedent;syntax and context can rebut presumption~function=interpret modifier scope
whole act rule~~interpretive and regulatory legal concepts~particular provision is interpreted in structure of entire enactment;context of other sections informs local meaning~function=maintain coherence of statutory interpretation
specific over general canon~~interpretive and regulatory legal concepts~more specific provision governs overlap with general provision when conflict cannot be reconciled;scope comparison guides priority~function=resolve overlapping legal directives
presumption against retroactivity~~interpretive and regulatory legal concepts~new legal consequence is generally not attached to past completed conduct absent sufficiently clear authorization;temporal application depends on rule and jurisdiction~function=protect settled expectations in legal change
delegation doctrine~~interpretive and regulatory legal concepts~legislative authority transferred to administrative body is tested against constitutional constraints;standards or boundaries may be required~function=evaluate permissible regulatory authority
ultra vires administrative action~~interpretive and regulatory legal concepts~public body acts beyond statutory or legal authorization;action may be invalid irrespective of policy desirability~function=enforce scope of delegated authority
procedural legitimate expectation~~interpretive and regulatory legal concepts~prior assurance or consistent practice generates expectation of fair specified procedure;departure may require procedural safeguards under applicable public law~function=protect procedural reliance on administration
proportionality strict sense~~interpretive and regulatory legal concepts~benefits of rights restriction are balanced against seriousness of rights burden;measure already evaluated for suitability and necessity~function=evaluate final balancing stage
least restrictive means test~~interpretive and regulatory legal concepts~government must consider equally effective less burdensome alternatives under relevant scrutiny;objective alone does not justify unnecessary restriction~function=test necessity of rights limitation
"""),entity_rows("""

"""))
infer=G.infer
