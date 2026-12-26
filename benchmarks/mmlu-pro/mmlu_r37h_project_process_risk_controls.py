# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: project process risk controls."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_project_process_risk_controls",concept_rows("""
work package~~project management and process improvement~lowest manageable deliverable grouping within work breakdown structure;assigned scope can be estimated and controlled~function=support decomposition of project execution
rolling wave planning~~project management and process improvement~near term project activities planned in detail;later activities retain higher level definition until information improves~function=manage progressive planning detail
progressive elaboration~~project management and process improvement~plan detail increases as project understanding develops;new information refines scope estimates and execution approach~function=support adaptive planning accuracy
control account~~project management and process improvement~management point integrates scope schedule and budget responsibility;performance measured against assigned baseline~function=aggregate work package oversight
schedule reserve~~project management and process improvement~time allowance addresses specified uncertainty in project schedule;usage governed by planning and control rules~function=buffer schedule variability
management reserve~~project management and process improvement~budget set aside for unforeseen work within authorized governance;separate from performance baseline under common frameworks~function=provide resources for unknown uncertainty
contingency reserve~~project management and process improvement~planned allowance covers identified risk responses or expected uncertainty;included in relevant cost or schedule planning baseline~function=fund recognized risk exposure
risk transference~~project management and process improvement~risk consequence or responsibility shifted to another party by agreement;insurance or guarantees can allocate financial exposure~function=select risk response through contractual allocation
risk acceptance~~project management and process improvement~project recognizes risk without taking immediate preventive action;contingent response or reserve may be established~function=decide to tolerate bounded risk
risk escalation~~project management and process improvement~identified threat lies outside project manager authority or scope;concern is transferred to appropriate higher governance level~function=route risk to authorized decision maker
issue log~~project management and process improvement~record tracks problems already occurring or needing resolution;ownership and status support follow through~function=coordinate active problem resolution
assumption log~~project management and process improvement~record lists uncertain planning premises and their consequences;assumptions are validated or revised as evidence emerges~function=track dependence on provisional conditions
change control board~~project management and process improvement~authorized committee evaluates proposed baseline changes;approval or rejection follows governance rules~function=coordinate formal project change decisions
acceptance criteria traceability~~project management and process improvement~deliverable completion conditions map to requirements;verification evidence can be linked to required outcomes~function=maintain auditable acceptance relationships
definition of done~~project management and process improvement~shared completion standard defines when increment is potentially usable;conditions apply consistently to completed work items~function=enforce common delivery quality threshold
retrospective improvement action~~project management and process improvement~team selects specific process change after reflecting on prior work;responsibility and review evaluate whether experiment helps~function=convert process feedback into controlled improvement
"""),entity_rows("""

"""))
infer=G.infer
