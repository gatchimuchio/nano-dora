# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: operations constraint quality methods."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_operations_constraint_quality_methods",concept_rows("""
drum buffer rope scheduling~~operations improvement and quality engineering concepts~constraint sets system production pace;buffer protects constraint and release mechanism synchronizes upstream flow~function=manage throughput around bottleneck
throughput accounting~~operations improvement and quality engineering concepts~sales revenue less truly variable cost determines throughput contribution;decision prioritizes constraint use over local utilization~function=evaluate profit improvement at system constraint
protective capacity~~operations improvement and quality engineering concepts~nonconstraint resources have available capacity beyond average load;surplus absorbs variability and recovers schedule disruptions~function=protect flow despite fluctuations
subordination constraint management~~operations improvement and quality engineering concepts~nonconstraint activities align output to bottleneck requirements;local utilization may be sacrificed for global flow~function=prevent excess upstream work
buffer management~~operations improvement and quality engineering concepts~remaining time or stock protection is monitored relative to demand;penetration signals priority for corrective intervention~function=prioritize work by threatened completion protection
heijunka leveling~~operations improvement and quality engineering concepts~production mix and quantity are distributed across time;small repeated schedules reduce unevenness~function=smooth demand transmitted upstream
andon signal~~operations improvement and quality engineering concepts~visual or audible status highlights need for assistance;team members respond promptly to process abnormality~function=communicate operational exception
takt time production~~operations improvement and quality engineering concepts~available production time is divided by required customer units;target interval reflects demand pace rather than measured cycle~function=align process pace to demand
standard work combination~~operations improvement and quality engineering concepts~defined sequence times and standard in process stock are specified;repeatable current best method enables comparison~function=stabilize operations and identify improvement opportunities
gemba observation~~operations improvement and quality engineering concepts~investigation occurs at actual site where work is performed;observed activity informs problem understanding~function=ground process improvement in firsthand evidence
a3 problem solving~~operations improvement and quality engineering concepts~structured concise report records current condition cause countermeasures and followup;problem reasoning is shared visually as iterative management practice~function=coordinate evidence based improvement
"""),entity_rows("""

"""))
infer=G.infer
