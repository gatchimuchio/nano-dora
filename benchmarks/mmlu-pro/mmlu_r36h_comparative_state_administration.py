# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: comparative state administration."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_comparative_state_administration",concept_rows("""
principal agent accountability government~~comparative public administration mechanisms~delegating authority relies on officials with distinct interests or information;monitoring and incentive rules address divergence~function=analyze administrative delegation
street level bureaucratic discretion~~comparative public administration mechanisms~frontline officials interpret broad policy in individual encounters;resource limits and situational judgment shape implementation~function=explain policy variation at point of service
administrative burden~~comparative public administration mechanisms~citizen incurs learning compliance and psychological costs in accessing public program;formal eligibility does not guarantee realized participation~function=identify nonprice obstacles to policy access
learning costs administration~~comparative public administration mechanisms~person must discover eligibility requirements and procedures;information search and comprehension consume effort~function=classify informational burden of accessing benefits
compliance costs administration~~comparative public administration mechanisms~required paperwork visits or evidence consume time and resources;burden arises from meeting administrative procedures~function=classify practical access burden
psychological costs administration~~comparative public administration mechanisms~stigma stress or autonomy loss arises during public program interaction;emotional consequence differs from time and paperwork~function=classify experiential access burden
policy drift~~comparative public administration mechanisms~formal policy rules remain unchanged while environment changes;effective policy consequences shift through failure to update~function=explain gradual change without formal amendment
policy layering~~comparative public administration mechanisms~new rules are added alongside preexisting institutions;interaction slowly changes institutional operation~function=explain incremental institutional change by addition
institutional displacement~~comparative public administration mechanisms~existing institutional rules are replaced by different arrangements;change can accumulate or occur abruptly~function=explain change through replacement
path dependent institutional lockin~~comparative public administration mechanisms~past choices generate increasing switching costs or reinforced expectations;alternative arrangement becomes difficult despite later inefficiency~function=explain persistence after contingent initial choices
critical juncture institutional~~comparative public administration mechanisms~period of heightened contingency enables consequential choice among alternatives;later feedback narrows feasible paths~function=analyze formative moments of institutional divergence
policy feedback resource effect~~comparative public administration mechanisms~policy allocates material resources or capacities to groups;resulting resources shape future political participation~function=explain policy effects on subsequent politics
policy feedback interpretive effect~~comparative public administration mechanisms~program design changes perceptions of government and citizenship;interpretations alter political preferences or participation~function=explain symbolic feedback from policy
responsive regulation~~comparative public administration mechanisms~enforcement response escalates or deescalates based on regulated actor behavior;cooperation and sanctions coexist along graduated structure~function=tailor regulatory intervention dynamically
meta regulation~~comparative public administration mechanisms~state oversees regulated organizations internal governance and self regulation systems;direct rules are supplemented by supervision of control processes~function=regulate management of regulation
"""),entity_rows("""

"""))
infer=G.infer
