# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: strategic interorganizational relations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_strategic_interorganizational_relations",concept_rows("""
strategic fit~~strategy and interorganizational design concepts~organizational activities reinforce one another;advantage depends on coherent system rather than isolated practices~function=analyze alignment of strategic choices
activity system mapping~~strategy and interorganizational design concepts~interdependent organizational actions are diagrammed;relationships show reinforcement or tradeoffs among choices~function=visualize sources of strategic coherence
resource orchestration~~strategy and interorganizational design concepts~manager structures bundles and leverages organizational resources;advantage emerges through coordinated resource deployment~function=explain active management of resource base
dynamic capability sensing~~strategy and interorganizational design concepts~firm identifies changing environment opportunities and threats;signals are interpreted before resource commitment~function=enable anticipation of strategic change
dynamic capability seizing~~strategy and interorganizational design concepts~identified opportunity is converted into business decisions and resource commitments;investment and value proposition shape exploitation~function=mobilize resources toward opportunity
dynamic capability transforming~~strategy and interorganizational design concepts~existing assets and routines are reconfigured as conditions change;organizational renewal replaces obsolete combinations~function=sustain adaptation across environmental shifts
complementary assets theory~~strategy and interorganizational design concepts~innovation returns depend on access to specialized manufacturing distribution or service resources;technical invention alone need not capture commercial value~function=explain appropriation of innovation returns
co specialization~~strategy and interorganizational design concepts~two assets achieve higher combined value than separate redeployment;mutual adaptation increases joint productivity and dependence~function=identify complementarity requiring coordination
strategic alliance portfolio~~strategy and interorganizational design concepts~organization maintains multiple distinct collaborative agreements;interdependence among partners creates coordination and diversification issues~function=manage combined external partnership system
relational rent~~strategy and interorganizational design concepts~collaboration generates surplus unavailable to participating firms independently;relation specific assets and knowledge sharing contribute~function=explain interfirm joint advantage
open innovation inbound~~strategy and interorganizational design concepts~organization sources ideas technology or expertise outside internal boundaries;external inputs complement internal development~function=expand innovation search and capability access
open innovation outbound~~strategy and interorganizational design concepts~internally developed knowledge is commercialized through external partners;licensing or alternative pathways capture otherwise unused value~function=broaden routes to innovation returns
real options strategy~~strategy and interorganizational design concepts~staged commitments retain ability to expand defer or abandon;uncertainty and reversibility shape investment sequencing~function=value strategic flexibility before full commitment
"""),entity_rows("""

"""))
infer=G.infer
