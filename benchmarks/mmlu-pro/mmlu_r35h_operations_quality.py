# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: operations quality."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_operations_quality",concept_rows("""
juran trilogy~~operations and quality management~quality planning control and improvement are integrated;quality management spans three complementary processes~function=organize managerial quality responsibilities
quality function deployment~~operations and quality management~customer requirements are translated into design attributes;house of quality matrices prioritize technical responses~function=incorporate customer needs into product design
affinity diagram~~operations and quality management~unstructured ideas are clustered by thematic similarity;categories emerge from observed relationships~function=organize qualitative problem information
interrelationship diagram~~operations and quality management~arrows link interacting causal factors;incoming and outgoing relationships distinguish priorities~function=map interdependent causes
tree diagram quality~~operations and quality management~broad objective is decomposed into narrower tasks;hierarchical levels reveal needed actions~function=translate abstract objectives into executable steps
process decision program chart~~operations and quality management~potential problems accompany proposed process steps;countermeasures are identified before implementation~function=anticipate failure during planning
activity network diagram~~operations and quality management~tasks and dependencies form a project graph;ordering reveals time-sensitive paths~function=organize project dependencies
matrix diagram quality~~operations and quality management~relationships between categories form a rectangular table;strength indicators quantify connections~function=compare several dimensions of requirements
scatter diagram~~operations and quality management~paired observations are plotted on coordinate axes;visual patterns suggest association~function=explore empirical relationships between variables
stratification quality~~operations and quality management~observations are separated by relevant source categories;subgroups reveal otherwise hidden patterns~function=identify variation associated with distinct sources
check sheet quality~~operations and quality management~standardized tally collects event occurrences;observations are recorded where production occurs~function=capture structured frequency information
poka yoke~~operations and quality management~process design prevents common erroneous actions;physical or procedural mechanisms catch mistakes early~function=reduce defects through prevention
jidoka~~operations and quality management~equipment or worker detects abnormal condition;production stops to address problem~function=integrate autonomous quality control
heijunka~~operations and quality management~production quantity and variety are leveled;short mixed batches reduce demand fluctuation~function=smooth manufacturing workload
one piece flow~~operations and quality management~single units move between successive workstations;large waiting batches are minimized~function=reduce work in process and delay
supermarket pull system~~operations and quality management~downstream withdrawal triggers replenishment;buffer stock mediates adjacent processes~function=coordinate replenishment with actual consumption
kanban replenishment~~operations and quality management~visual instruction authorizes production or withdrawal;quantity is limited by circulating signals~function=limit inventory using pull control
total productive maintenance~~operations and quality management~operators and maintenance share responsibility;equipment reliability and availability are systematically improved~function=maximize productive asset effectiveness
autonomous maintenance~~operations and quality management~operators perform routine equipment care;early abnormality detection accompanies cleaning and inspection~function=build daily reliability responsibility
single minute exchange of die~~operations and quality management~setup steps are separated into internal and external activities;changeover duration is systematically shortened~function=reduce setup penalties for smaller batches
overall equipment effectiveness~~operations and quality management~availability performance and quality factors are multiplied;losses across three dimensions affect productive output~function=measure equipment effectiveness
constraint buffer management~~operations and quality management~strategic buffers protect bottleneck operation;buffer consumption indicates priority~function=manage throughput against process variability
drum buffer rope~~operations and quality management~bottleneck sets system rhythm;buffer and release signals synchronize flow~function=control production around limiting resource
"""),entity_rows("""

"""))
infer=G.infer
