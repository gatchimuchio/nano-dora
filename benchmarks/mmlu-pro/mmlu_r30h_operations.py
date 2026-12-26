# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_operations",concept_rows("""
capacity utilization~~operations metric~actual output|produced output;divided by design capacity|proportion used~function=measure use of productive capacity
efficiency ratio operations~~operations metric~actual output|actual production;divided by effective capacity|effective achievable maximum~function=measure performance versus effective capacity
bottleneck resource~~operations concept~lowest effective capacity|constraining process stage;limits total throughput|slowest capacity relative to demand~function=identify throughput constraint
theory of constraints~~operations method~identify binding constraint|locate bottleneck;exploit and elevate constraint|subordinate remaining processes~function=improve throughput through constraint management
throughput rate~~operations metric~units completed per time|output rate;process boundary|finished flow~function=measure completion rate
cycle time operations~~operations metric~time between successive completions|interval per completed unit;steady-state production|inverse of throughput rate~function=measure production completion interval
flow time~~operations metric~time unit spends in process|elapsed time within system;includes waiting and processing|from entry to departure~function=measure item residence time
takt time~~operations metric~available production time|net available time;divided by customer demand|required production pace~function=align production pace with demand
work in process~wip~inventory category~partially completed units|unfinished products;currently in production|not yet finished goods~function=represent incomplete production inventory
little's law~~operations principle~average number in system|average work in process;throughput rate times average flow time|stable flow relationship~function=relate inventory throughput and time
process layout~~facility layout~similar machines grouped|functional departments;different routing for jobs|varied process paths~function=organize by production function
product layout~~facility layout~equipment arranged by processing sequence|assembly-line arrangement;standardized high-volume output|fixed sequential flow~function=organize sequential product flow
fixed position layout~~facility layout~product remains stationary|large fixed object;workers and equipment move to product|resources travel to site~function=organize around immobile product
cellular manufacturing~~facility layout~group machines into cells|manufacturing cells;similar product families|complete multiple operations within cell~function=organize flow for product families
line balancing~~operations technique~assign tasks to workstations|allocate assembly activities;respect precedence and cycle time|reduce idle station time~function=balance workload across production stations
critical path method~cpm~project method~network of dependent activities|project precedence network;longest duration path|determines earliest completion time~function=identify project duration constraint
project slack~total float~project metric~time an activity may be delayed|allowable activity delay;without delaying project completion|latest minus earliest start~function=measure schedule flexibility
program evaluation review technique~pert~project method~optimistic most likely pessimistic times|three time estimates;probabilistic task duration|weighted duration estimate~function=estimate uncertain project durations
gantt chart~~project tool~horizontal bars represent tasks|bar schedule;calendar time axis|task duration and progress~function=visualize project schedule
work breakdown structure~wbs~project tool~hierarchical decomposition of project work|decompose deliverables;manageable work packages|scope organized into hierarchy~function=structure project scope
resource leveling~~project technique~adjust activity schedule|reschedule tasks;limit resource overload|resource availability constraints~function=align project demand with available resources
project crashing~~project technique~shorten project duration|accelerate selected activities;additional costs or resources|cost-time tradeoff~function=reduce project completion duration
fast tracking project~~project technique~activities performed in parallel|overlap normally sequential tasks;shorten schedule|increased coordination risk~function=compress schedule through overlap
earned value management~evm~project control~integrates scope cost schedule|planned value earned value actual costs;monitor deviations|performance measurement~function=monitor combined project performance
scope creep~~project risk~uncontrolled increase in requirements|additional work added;without corresponding formal approval or resources|expanding project scope~function=identify unmanaged scope expansion
quality assurance~~quality system~prevent defects|systematic process planned;ensures processes meet requirements|process-oriented prevention~function=provide confidence in process quality
quality control~~quality system~inspect actual outputs|test products against standards;detect defects|output-oriented verification~function=identify nonconforming output
prevention costs~~quality cost category~avoid defects before production|training or process planning;expenditure preventing quality failure|proactive quality expenditure~function=measure defect-prevention expenditure
appraisal costs~~quality cost category~inspection and testing|evaluate conformance;cost of detecting defects before delivery|quality assessment expenditure~function=measure conformance assessment costs
internal failure costs~~quality cost category~defect detected before customer delivery|scrap and rework;nonconformance within organization|pre-delivery quality failure~function=measure internal defect costs
external failure costs~~quality cost category~defect discovered after delivery|warranty returns or recalls;customer receives defect|post-delivery quality failure~function=measure customer-facing failure costs
continuous improvement~kaizen~quality method~small ongoing improvements|incremental changes;involvement of workers|ongoing process refinement~function=improve processes incrementally
plan-do-check-act~pdca~quality method~plan implement evaluate act|iterative improvement cycle;compare outcomes with objective|adjust based on results~function=repeat evidence-based improvement
six sigma~~quality method~reduce process variation|statistical defect reduction;dmaic approach|defects per million opportunities~function=improve process consistency
poka-yoke~mistake proofing~quality method~prevent inadvertent errors|error-proof design;physical or procedural safeguard|makes erroneous action difficult~function=prevent predictable errors
andon~~lean production tool~visual signal of process abnormality|production status light;alert team when problem occurs|operator can signal issue~function=make production problems visible
kanban~~lean production tool~visual replenishment signal|card or electronic signal;pull-based flow control|authorize production when needed~function=control pull-based replenishment
value stream mapping~~lean production tool~visualizes material and information flows|maps current and future processes;identify non-value-added steps|flow of value to customer~function=identify waste across value stream
five whys~~root cause method~repeatedly ask why|successive why questions;trace problem to underlying cause|iterative causal inquiry~function=trace underlying cause
fishbone diagram~ishikawa diagram~quality tool~cause and effect diagram|branches of possible causes;organizes contributing factors|problem at head~function=organize candidate causes
pareto chart~~quality tool~categories sorted by frequency|descending bars;cumulative frequency line|identify vital few causes~function=prioritize frequent contributing causes
control chart~~quality tool~time-ordered process measurements|data over time;statistical upper and lower control limits|detect special causes~function=monitor process stability
acceptance sampling~~quality technique~inspect sample from lot|random sample of items;accept or reject entire lot|sampling plan criteria~function=decide lot acceptance
process capability~~quality metric~natural process variation|process spread;compared with specification limits|stable process assumption~function=measure ability to meet specifications
economic order quantity~eoq~inventory model~balances ordering and holding costs|order cost versus carrying costs;optimal fixed lot size|constant demand assumption~function=minimize inventory ordering and holding cost
reorder point~~inventory control~inventory position threshold|stock reaches trigger level;demand during replenishment lead time|initiates purchase order~function=trigger timely replenishment
safety stock~~inventory category~extra inventory buffer|inventory above expected requirement;protects against demand or lead-time uncertainty|reduces stockouts~function=buffer replenishment uncertainty
abc inventory analysis~~inventory technique~classify items by annual dollar usage|inventory value ranking;small high-value group receives more attention|categories a b c~function=prioritize inventory control effort
bullwhip effect~~supply chain phenomenon~order variation amplifies upstream|increasing demand variability up supply chain;small retail demand changes|larger supplier order fluctuations~function=describe upstream forecast amplification
vendor managed inventory~~supply chain strategy~supplier manages customer inventory|supplier makes replenishment decisions;shares demand and inventory data|inventory responsibility shifted to supplier~function=coordinate retailer replenishment
cross docking~~logistics method~incoming goods transferred to outbound vehicles|direct transfer;minimal warehouse storage|sort and dispatch quickly~function=reduce warehouse storage delay
reverse logistics~~logistics activity~products move from customer back upstream|return flow;repair reuse recycling or disposal|post-consumer movement~function=manage returned goods
aggregate planning~~operations planning~medium-term planning horizon|months-long output plan;workforce inventory and production levels|aggregate product families~function=align medium-term capacity and demand
sales and operations planning~s&op~operations planning~cross-functional planning process|sales operations and finance alignment;demand and supply plans reconciled|shared business plan~function=coordinate demand-supply decisions
material requirements planning~mrp~operations planning~bill of materials|product structure;master production schedule and inventory records|time-phased component requirements~function=calculate dependent material requirements
enterprise resource planning~erp~information system~integrated enterprise databases|shared data across business functions;common business processes|finance operations and sales integrated~function=integrate enterprise information
"""),entity_rows("""

"""))
infer=G.infer
