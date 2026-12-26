# SPDX-License-Identifier: Apache-2.0
"""Independent typed concept knowledge: religious studies."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("r34h_religious_studies",concept_rows("""
orthopraxy~~comparative religious studies~correct practice emphasized in religious life;behavior and ritual observance distinguished from assent to doctrine~function=classify emphasis on practice
orthodoxy in religion~~comparative religious studies~authorized or accepted doctrine emphasized;correct belief distinguished from correctness of ritual behavior~function=classify emphasis on doctrine
apophatic theology~~comparative religious studies~divine reality approached through negation of inadequate predicates;limits of positive conceptual description stressed~function=express theological transcendence through negative language
cataphatic theology~~comparative religious studies~positive predicates and affirmative language used to characterize divine reality;analogical or descriptive statements articulate belief~function=express theological belief through affirmation
soteriology~~comparative religious studies~theological inquiry into salvation liberation or deliverance;examines means and nature of ultimate rescue~function=classify doctrinal study of deliverance
hermeneutics of sacred text~~comparative religious studies~principles of interpretation applied to religious scripture;considers historical linguistic and theological context~function=guide interpretation of sacred texts
ritual liminality~~comparative religious studies~participant occupies transitional status between established roles;separation and reincorporation structure rite of passage~function=describe transitional ritual stage
communitas in ritual~~comparative religious studies~temporary intense social solidarity during liminal experience;ordinary status distinctions may be suspended~function=describe unstructured solidarity in transition
religious monolatry~~comparative religious studies~exclusive worship of one deity while acknowledging existence of others;devotion distinguished from denial of other deities~function=classify exclusive worship without exclusive ontology
religious immanence~~comparative religious studies~divine or sacred understood as present within world;emphasis on nearness rather than separation~function=describe presence of sacred within reality
religious transcendence~~comparative religious studies~divine or ultimate reality understood as beyond ordinary natural categories;exceeds finite empirical experience~function=describe beyond-world conception
votive offering~~comparative religious studies~object or act presented in fulfillment of vow or petition;offering expresses devotional obligation or gratitude~function=classify offering associated with vow
reliquary~~comparative religious studies~container designed to house sacred relics;material object supports preservation and veneration~function=safeguard important religious remains
hagiography~~comparative religious studies~literary account of lives and exemplary deeds of saints or holy persons;religious edification distinguishes purpose from neutral biography~function=classify exemplary sacred biography
"""),())
infer=G.infer
