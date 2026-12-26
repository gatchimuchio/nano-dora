# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: cost accounting methods."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_cost_accounting_methods",concept_rows("""
equivalent units production~~management accounting allocation mechanisms~partially completed output is converted to fully completed unit equivalents;different completion percentages may apply to cost elements~function=allocate process cost between completed and unfinished output
weighted average process costing~~management accounting allocation mechanisms~opening work in process cost is combined with current period cost;equivalent units include prior period work embodied in output~function=calculate combined average process cost
fifo process costing~~management accounting allocation mechanisms~prior work in process completion is distinguished from current production;current cost is assigned to current equivalent effort~function=isolate current production cost rates
normal spoilage accounting~~management accounting allocation mechanisms~expected unavoidable loss occurs under efficient operating conditions;cost is included in good output cost when appropriate~function=allocate expected production loss
abnormal spoilage accounting~~management accounting allocation mechanisms~spoilage exceeds level expected under normal efficient operations;loss is recognized separately from normal product cost~function=identify exceptional production loss
joint product costing~~management accounting allocation mechanisms~single process generates multiple outputs before splitoff;common costs are apportioned before separate processing~function=allocate shared upstream manufacturing cost
splitoff point~~management accounting allocation mechanisms~outputs become separately identifiable after joint process;further processing costs are individually attributable~function=distinguish joint and separable costs
physical measure joint cost allocation~~management accounting allocation mechanisms~common cost is spread using output quantity or physical measure;relative market price is not allocation basis~function=assign joint costs by production volume
net realizable value joint allocation~~management accounting allocation mechanisms~estimated final sales value is reduced by separable processing cost;relative residual values apportion joint output cost~function=assign joint costs when splitoff prices unavailable
byproduct cost treatment~~management accounting allocation mechanisms~minor output has comparatively low sale value;its net proceeds may reduce main product cost under policy~function=account for incidental production revenue
step down service allocation~~management accounting allocation mechanisms~service department cost is allocated in sequential order;allocated department does not receive reciprocal costs subsequently~function=approximate interdepartmental service cost
reciprocal service allocation~~management accounting allocation mechanisms~mutual services among support departments are modeled simultaneously;equations recognize all interservice shares~function=allocate fully reciprocal overhead
cost driver rate~~management accounting allocation mechanisms~activity cost pool is divided by associated driver quantity;per driver unit rate assigns cost to products~function=link consumed activities with overhead
unused capacity cost~~management accounting allocation mechanisms~practical resource capacity exceeds utilized quantity;capacity not consumed by products remains separately visible~function=distinguish resource supply from demand
"""),entity_rows("""

"""))
infer=G.infer
