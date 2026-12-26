# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: administrative authority review."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_administrative_authority_review",concept_rows("""
subdelegation~~administrative law doctrine~delegate passes entrusted authority to another actor;validity may depend on permission supplied by enabling law~function=allocate exercise of delegated statutory powers
primary jurisdiction doctrine~~administrative law doctrine~court refers issue within specialized agency competence while retaining case role;coordination addresses technical or regulatory expertise~function=coordinate judicial and administrative decision authority
review for manifest error~~administrative law doctrine~review body scrutinizes clear significant mistakes under deferential standard;reasonable discretionary judgment may remain intact~function=identify exceptional defects in discretionary assessment
administrative record review~~administrative law doctrine~review of agency decision focuses on materials before deciding body;record documents basis for exercise of power~function=audit reasons and evidence supporting administrative action
reason giving requirement~~administrative law doctrine~decision maker states factual findings and legal basis for action;explanation supports affected party understanding and review~function=promote accountable public decision making
legitimate expectation doctrine~~administrative law doctrine~consistent practice or clear representation creates expectation of procedural treatment;legal protection varies across public law systems~function=assess fairness of changed administrative treatment
procedural ultra vires~~administrative law doctrine~public authority omits required method of exercising delegated power;action may be invalid despite substantive competence~function=enforce prescribed administrative process
substantive ultra vires~~administrative law doctrine~actor exceeds scope of power conferred by superior law;decision lacks required legal authorization~function=control material boundaries of delegated authority
improper purpose review~~administrative law doctrine~authority uses granted power for objective outside statutory purpose;otherwise authorized act can be unlawful due to objective~function=maintain statutory purpose fidelity
relevant considerations doctrine~~administrative law doctrine~decision maker must consider matters legally required by framework;irrelevant factors may vitiate exercise of discretion~function=enforce relevance of administrative reasoning
duty to consult~~administrative law doctrine~authority must seek views from designated affected persons before deciding in specified circumstances;meaningful opportunity to respond may be required~function=ensure procedural participation in administration
administrative reconsideration~~administrative law doctrine~agency revisits earlier decision under authorized internal process;correction can occur without immediate court intervention~function=provide internal decision review
regulatory sandboxes~~administrative law doctrine~supervised framework permits bounded testing of novel regulated activity;conditions limit experiment duration participants and safeguards~function=enable monitored regulatory learning
"""),entity_rows("""

"""))
infer=G.infer
