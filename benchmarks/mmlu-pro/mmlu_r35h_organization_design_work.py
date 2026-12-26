# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: organization design work."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_organization_design_work",concept_rows("""
matrix reporting~~organizational design and work analysis~employee reports along two organizational dimensions;functional and project authorities coexist~function=coordinate specialist resources across projects
projectized organization~~organizational design and work analysis~resources are allocated around projects;project manager has substantial direct authority~function=prioritize temporary project delivery
network organization~~organizational design and work analysis~coordination spans independent organizational participants;relationships complement formal hierarchy~function=organize distributed value creation
boundaryless organization~~organizational design and work analysis~internal and external structural barriers are reduced;information and collaboration cross conventional units~function=facilitate cross-boundary coordination
shared service center~~organizational design and work analysis~repeated support activities are centralized;multiple units purchase or receive standardized services~function=consolidate administrative delivery
center of excellence~~organizational design and work analysis~specialized expertise is pooled in designated unit;other units draw on standards and capability support~function=propagate expert practices
scalar chain~~organizational design and work analysis~formal reporting lines connect organizational levels;authority follows ordered hierarchy~function=trace organizational command relationships
line authority~~organizational design and work analysis~manager directs employees within command chain;authority attaches to operational responsibility~function=describe formal supervisory decision power
staff authority~~organizational design and work analysis~expert staff advises operational managers;recommendations support rather than ordinarily replace line command~function=describe advisory administrative responsibility
functional authority~~organizational design and work analysis~specialist receives delegated authority over defined subject;power crosses departments within narrow scope~function=coordinate institution-wide specialist standards
job crafting~~organizational design and work analysis~employee proactively alters task relationship or cognitive boundaries;changes adapt work to strengths and interests~function=describe bottom-up shaping of work
work sampling~~organizational design and work analysis~random observations classify activity states;proportions estimate time allocation~function=estimate utilization without continuous timing
time study~~organizational design and work analysis~work elements are timed repeatedly;observed duration informs standard time estimation~function=measure repeatable work duration
critical incident appraisal~~organizational design and work analysis~specific effective or ineffective behaviors are documented;performance discussion relies on observable episodes~function=anchor evaluation in concrete behavior
behavioral observation scale~~organizational design and work analysis~frequency of specified behaviors is rated;assessment focuses on occurrences rather than global traits~function=measure observable work behavior
360 degree feedback~~organizational design and work analysis~input comes from multiple workplace roles;different perspectives inform developmental assessment~function=collect multidirectional performance observations
"""),entity_rows("""

"""))
infer=G.infer
