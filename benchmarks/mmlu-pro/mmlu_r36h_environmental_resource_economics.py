# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: environmental resource economics."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_environmental_resource_economics",concept_rows("""
hotelling rent~~environmental and resource economics concepts~scarcity value of exhaustible stock is preserved across extraction dates;net price grows at interest rate in ideal competitive model~function=model intertemporal extraction allocation
user cost resource depletion~~environmental and resource economics concepts~current extraction reduces value of remaining future stock;opportunity cost reflects forgone future scarcity rent~function=measure depletion cost beyond extraction expenditure
maximum sustainable yield~~environmental and resource economics concepts~harvest equals natural growth at stock maximizing growth rate;population stock can persist at that harvest under ideal dynamics~function=characterize biological harvest benchmark
maximum economic yield~~environmental and resource economics concepts~resource harvesting maximizes net economic return rather than physical catch;effort cost and stock dependent productivity enter objective~function=identify economically efficient harvest
open access resource equilibrium~~environmental and resource economics concepts~entry continues while positive private profit remains;resource scarcity rent is dissipated under unrestricted access~function=explain overuse of shared resource stock
safe minimum standard~~environmental and resource economics concepts~minimum resource stock is protected unless costs are intolerable;decision rule places precautionary constraint ahead of marginal optimization~function=preserve valued irreversible natural assets
existence value~~environmental and resource economics concepts~utility arises from knowing a resource survives;direct consumption or physical visit is unnecessary~function=measure nonuse environmental benefits
option value environment~~environmental and resource economics concepts~person values retaining opportunity for future use;future preferences or circumstances are uncertain~function=measure benefit of preserving access
bequest value~~environmental and resource economics concepts~current individual values resource availability for future generations;benefit is not contingent on current personal consumption~function=capture intergenerational nonuse benefit
quasi option value~~environmental and resource economics concepts~irreversible action can be delayed until information arrives;future knowledge improves choice among alternatives~function=measure value of preserving flexibility
travel cost valuation~~environmental and resource economics concepts~observed visitation patterns respond to travel expenses;visit demand reveals recreation benefit~function=infer use value from costly access
hedonic property valuation~~environmental and resource economics concepts~environmental attribute varies among otherwise comparable properties;price differences reflect implicit attribute valuation~function=estimate local environmental amenity value
replacement cost valuation~~environmental and resource economics concepts~lost ecosystem function could be provided by engineered substitute;substitute cost serves as conditional proxy rather than direct willingness to pay~function=estimate functional replacement expenditure
abatement cost curve~~environmental and resource economics concepts~successive emissions reduction units are ordered by marginal cost;total cost is area under marginal reduction schedule~function=compare mitigation effort costs
cap and trade system~~environmental and resource economics concepts~aggregate emissions quantity is limited by permits;transferable permits allow allocation to lower cost reducers~function=achieve quantity target using market incentives
carbon leakage~~environmental and resource economics concepts~regulated emissions intensive activity shifts to less constrained regions;domestic reductions are partly offset elsewhere~function=measure cross border displacement of emissions
rebound effect energy~~environmental and resource economics concepts~efficiency lowers effective price of energy services;increased service demand offsets some expected energy savings~function=evaluate net savings from efficiency improvements
green paradox~~environmental and resource economics concepts~anticipated tighter future resource restrictions alter extraction incentives;owners may accelerate near term extraction under stated conditions~function=analyze unintended timing response to future policy
"""),entity_rows("""

"""))
infer=G.infer
