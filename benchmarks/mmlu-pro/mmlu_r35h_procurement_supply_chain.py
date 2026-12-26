# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: procurement supply chain."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_procurement_supply_chain",concept_rows("""
kraljic matrix~~procurement and supply chain strategy~purchases are classified by supply risk and profit impact;quadrants determine sourcing approach~function=prioritize supplier relationship strategies
strategic sourcing~~procurement and supply chain strategy~purchasing decisions consider long term supplier value;market analysis informs total cost and risk~function=develop structured procurement strategy
dual sourcing~~procurement and supply chain strategy~two qualified suppliers serve same requirement;alternate capacity mitigates concentration risk~function=diversify procurement continuity
sole sourcing~~procurement and supply chain strategy~buyer selects one supplier although alternatives exist;commercial choice creates exclusivity~function=describe voluntary supplier concentration
single source availability~~procurement and supply chain strategy~only one feasible supplier exists for requirement;technical or market constraints prevent alternatives~function=identify involuntary supply dependence
consignment inventory~~procurement and supply chain strategy~supplier retains ownership until specified consumption or sale;stock is physically held by another party~function=separate physical custody from inventory ownership
postponement strategy~~procurement and supply chain strategy~final customization is delayed until demand becomes clearer;generic upstream goods serve multiple variants~function=reduce uncertain finished inventory
mass customization~~procurement and supply chain strategy~standardized platform supports individual variation;scale efficiencies coexist with configurable outputs~function=provide differentiated products with repeatable processes
configure to order~~procurement and supply chain strategy~customer selects options within predefined system;production uses standard modules rather than bespoke design~function=fulfill customized standardized configurations
engineer to order~~procurement and supply chain strategy~customer requirements trigger new engineering work;design precedes procurement and production~function=satisfy unique technical specifications
make to stock~~procurement and supply chain strategy~products are manufactured before individual orders;finished goods buffer anticipated demand~function=provide rapid delivery from inventory
make to order~~procurement and supply chain strategy~production begins after confirmed order;finished inventory is reduced while delivery time increases~function=align production with actual orders
assemble to order~~procurement and supply chain strategy~components are stocked in advance;final assembly follows customer configuration~function=combine component readiness and demand-driven assembly
cycle stock~~procurement and supply chain strategy~inventory exists to cover routine lot replenishment;stock declines during ordinary demand between orders~function=support recurrent consumption
pipeline inventory~~procurement and supply chain strategy~goods are committed and in transit;delivery lead time delays physical availability~function=represent inventory within transport channels
anticipation inventory~~procurement and supply chain strategy~stock builds before expected demand increase;planned production smoothing precedes peak sales~function=prepare inventory for foreseeable peaks
decoupling inventory~~procurement and supply chain strategy~buffer stock separates adjacent process dependencies;one operation can continue despite upstream variation~function=reduce disruption transmission
dead stock~~procurement and supply chain strategy~inventory has no expected ordinary sales;items remain indefinitely without useful turnover~function=identify obsolete inventory burden
shrinkage inventory~~procurement and supply chain strategy~recorded quantities exceed physical stock;loss damage or miscount creates discrepancy~function=measure unreconciled inventory reduction
supply chain bullwhip~~procurement and supply chain strategy~order variability amplifies upstream;forecast updates and batching distort downstream demand signals~function=explain demand amplification across tiers
available to promise~~procurement and supply chain strategy~uncommitted supply is computed from orders and planned receipts;future delivery quantities are checked against remaining capacity~function=determine acceptable customer delivery commitment
capable to promise~~procurement and supply chain strategy~material and resource feasibility inform order dates;production constraints are evaluated before commitment~function=estimate achievable fulfillment timing
"""),entity_rows("""

"""))
infer=G.infer
