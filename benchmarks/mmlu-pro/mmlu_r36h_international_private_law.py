# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: international private law."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_international_private_law",concept_rows("""
lex loci delicti~~cross border private law concepts~tort choice of law traditionally follows place of wrong;forum applies substantive law selected by territorial connecting factor~function=identify traditional tort conflicts rule
lex situs property~~cross border private law concepts~law of property location governs specified proprietary questions;land title generally follows jurisdiction where land situated~function=connect property right to situs
lex fori procedure~~cross border private law concepts~forum ordinarily applies its own procedural rules;substantive law can be selected from another jurisdiction~function=distinguish procedural law from merits law
party autonomy choice law~~cross border private law concepts~parties select governing law subject to mandatory limits;contract dispute may use chosen jurisdiction substantive rules~function=allow agreed legal framework
exclusive jurisdiction agreement~~cross border private law concepts~designated forum is intended to exclude other competent courts;enforceability depends on governing procedural and public policy rules~function=channel disputes to specified adjudicator
lis pendens conflicts~~cross border private law concepts~parallel proceedings involve overlapping dispute or parties;priority or coordination rules may stay later action~function=manage competing litigation proceedings
renvoi conflicts~~cross border private law concepts~forum choice rule refers to foreign law including foreign choice rules;reference may return to forum or point to third jurisdiction~function=address referral between legal systems
characterization conflicts~~cross border private law concepts~forum classifies legal issue before selecting connecting rule;different legal categories can lead to different governing laws~function=determine applicable conflict category
mandatory overriding provision~~cross border private law concepts~rule applies irrespective of law otherwise chosen for issue;jurisdiction regards specified policy interest as requiring application~function=protect nonderogable local interest
public policy exception conflicts~~cross border private law concepts~otherwise applicable foreign rule is rejected when outcome fundamentally conflicts with forum policy;exception is ordinarily narrow~function=preserve essential forum legal values
recognition foreign judgment~~cross border private law concepts~forum accepts legal effect of judgment issued elsewhere under conditions;reexamination of merits is ordinarily limited~function=give legal effect across borders
enforcement foreign judgment~~cross border private law concepts~recognized foreign judgment is given execution effect through local procedures;assets may be reached according to forum mechanisms~function=implement foreign adjudicated obligation
incidental question conflicts~~cross border private law concepts~subsidiary legal relationship must be resolved to decide primary disputed issue;choice rule for subsidiary issue may differ from primary rule~function=handle nested governing law determination
habitual residence connection~~cross border private law concepts~actual stable center of life supplies jurisdictional link;formal nationality or domicile need not be identical~function=identify fact based connecting factor
"""),entity_rows("""

"""))
infer=G.infer
