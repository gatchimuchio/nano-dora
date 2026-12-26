# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: executive function learning."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_executive_function_learning",concept_rows("""
goal shielding~~executive and metacognitive learning concepts~activation of focal goal inhibits competing goal representations;suppression helps protect current pursuit from distraction~function=maintain prioritization of chosen objective
proactive interference memory~~executive and metacognitive learning concepts~earlier learned information disrupts later learning or retrieval;past material competes with new material~function=explain backward in time source of competition
retroactive interference memory~~executive and metacognitive learning concepts~later acquired information impairs retrieval of earlier material;new traces compete with old content~function=explain forgetting after subsequent learning
part set cueing impairment~~executive and metacognitive learning concepts~providing subset of studied items can impair recall of remaining items;presented subset disrupts self generated retrieval organization~function=explain cue induced retrieval reduction
cue overload principle~~executive and metacognitive learning concepts~retrieval cue is associated with many targets;specificity and target accessibility decline as competing associations increase~function=explain limits of broadly shared cues
source confusion~~executive and metacognitive learning concepts~retrieved information is attributed to mistaken origin;content memory can persist despite provenance error~function=identify misattribution of remembered information
retrospective confidence~~executive and metacognitive learning concepts~learner judges accuracy after response or recall;judgment differs from prospective prediction~function=evaluate postresponse metacognition
judgment of learning calibration~~executive and metacognitive learning concepts~predicted future recall is compared with actual recall outcome;agreement assesses metacognitive accuracy~function=evaluate learning prediction reliability
labor in vain effect~~executive and metacognitive learning concepts~extra study time is allocated to difficult material without commensurate learning gain;persistence is not always efficient study allocation~function=identify ineffective monitoring control choice
hypercorrection effect~~executive and metacognitive learning concepts~high confidence error may be corrected especially well after feedback;surprise and attention to conflict facilitate learning~function=describe enhanced correction of confident mistakes
generation effect memory~~executive and metacognitive learning concepts~self produced item is remembered better than comparable read item;active generation creates distinctive encoding~function=explain benefit of producing information
forward testing effect~~executive and metacognitive learning concepts~tests on earlier material improve subsequent learning of new material;retrieval may reduce interference and reorient attention~function=explain prospective benefit of testing
"""),entity_rows("""

"""))
infer=G.infer
