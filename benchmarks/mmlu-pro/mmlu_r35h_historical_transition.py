# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: historical transition."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_historical_transition",concept_rows("""
Neolithic transition~~Historical transformations~domestication of plants or animals;expanding sedentary food production~function=describe major changes toward agricultural subsistence
Axial Age~~Historical transformations~roughly first millennium BCE;emergence of major intellectual traditions~function=compare transformations in moral and philosophical thought
Bronze Age collapse~~Historical transformations~eastern Mediterranean systems;end of late Bronze Age palace societies~function=describe interconnected political and economic disruptions
Hellenistic period~~Historical transformations~after Alexander's conquests;Greek and local cultural interactions~function=describe an expanded postclassical Mediterranean cultural world
Carolingian Renaissance~~Historical transformations~Frankish court patronage;revival of Latin learning~function=promote education and manuscript culture
Second Industrial Revolution~~Historical transformations~steel chemicals and electricity;large-scale industrial systems~function=describe later industrial technological expansion
Great Divergence~~Historical transformations~differential industrial growth;comparative global economic history~function=explain widening income differences between regions
Atlantic slave trade~~Historical transformations~forced transatlantic transport;racialized hereditary enslavement~function=link coerced labor markets to Atlantic economies
nonalignment~~Historical transformations~independent foreign policy;Cold War bloc rivalry~function=pursue autonomy from major power blocs
cultural revolution concept~~Historical transformations~radical reorganization of norms;politicized cultural institutions~function=describe fundamental conflict over cultural authority
diaspora formation~~Historical transformations~dispersal from a homeland;durable translocal identity~function=explain formation of communities across territories
"""),entity_rows("""

"""))
infer=G.infer
