# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: innovation technology adoption."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_innovation_technology_adoption",concept_rows("""
disruptive innovation trajectory~~innovation management and technology adoption~initial offering serves foothold segment with simpler or cheaper attributes;performance improvement later challenges established market leaders~function=analyze incumbent displacement path
sustaining innovation~~innovation management and technology adoption~product improvement serves existing mainstream performance demands;incumbents often develop improved offerings for current customers~function=classify continuity with established market trajectory
learning curve effect~~innovation management and technology adoption~cumulative production experience reduces unit labor or resource requirement;repeated activity generates efficiency improvements~function=estimate experience related cost reductions
first mover disadvantage~~innovation management and technology adoption~early entrant bears costs or uncertainties that followers avoid;later firms can exploit established infrastructure or knowledge~function=explain potential benefits of delayed entry
complementary asset~~innovation management and technology adoption~commercializing technology requires distribution service manufacturing or related capabilities;control over complements influences value capture~function=evaluate resources needed for innovation success
technology licensing out~~innovation management and technology adoption~rights holder permits another entity to exploit technology under agreement;royalty or compensation may be exchanged for permission~function=monetize intellectual property without direct production
real options staging~~innovation management and technology adoption~investment proceeds through sequential commitments;small initial expenditure preserves decision to expand after information arrives~function=value managerial flexibility under uncertainty
innovation champion~~innovation management and technology adoption~individual promotes new idea despite organizational resistance;advocacy helps secure resources and support~function=mobilize internal adoption of innovation
lead user innovation~~innovation management and technology adoption~users encounter emerging needs before broad market;some create solutions themselves to address own unmet needs~function=identify promising product concepts from advanced users
"""),entity_rows("""

"""))
infer=G.infer
