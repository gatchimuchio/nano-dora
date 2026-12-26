# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: religious cultural comparison."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_religious_cultural_comparison",concept_rows("""
natural theology~~comparative religious studies concepts~reason and observation alone are used to inquire about divine existence or attributes;argument does not depend solely on particular revelation~function=examine rational grounds of theological claims
revealed theology~~comparative religious studies concepts~authoritative disclosed teaching grounds theological claims;scriptural or revelatory source supplies premises beyond unaided reason~function=describe revelation based inquiry
hermeneutic circle religion~~comparative religious studies concepts~parts of sacred text are interpreted through understanding of whole;whole is revised through interpretation of parts~function=explain iterative contextual interpretation
literal sense scripture~~comparative religious studies concepts~interpretation seeks meaning conveyed through text linguistic and historical expression;figurative devices may still belong to intended meaning~function=analyze textual meaning without arbitrary allegory
allegorical interpretation scripture~~comparative religious studies concepts~narrative elements are read as signifying additional spiritual or doctrinal relationships;meaning extends beyond narrated events~function=describe symbolic theological reading
typological interpretation scripture~~comparative religious studies concepts~earlier person event or institution is understood as pattern fulfilled later;relation connects historically situated textual episodes~function=interpret recurring sacred historical patterns
canon formation religion~~comparative religious studies concepts~community recognizes collection of texts as authoritative;selection and transmission distinguish canonical from other writings~function=explain institutional formation of scriptural corpus
commentarial tradition religion~~comparative religious studies concepts~successive interpreters explain and debate authoritative texts;later traditions develop through accumulated readings~function=trace continuity of religious interpretation
ritual purity classification~~comparative religious studies concepts~symbolic states distinguish eligibility for particular practices or sacred contact;rules need not correspond to biomedical cleanliness~function=analyze religious boundary categories
sacred time ritual~~comparative religious studies concepts~calendar or recurring observance marks time as qualitatively distinguished;ritual repetition connects participants with foundational meaning~function=explain temporal organization of religious life
pilgrimage liminality~~comparative religious studies concepts~journey removes participant temporarily from ordinary social routine;sacred destination and transitional experience shape meaning~function=analyze ritualized journey
millenarian movement~~comparative religious studies concepts~community expects imminent or transformative collective order;expectation motivates present social and religious reorganization~function=describe eschatological social mobilization
"""),entity_rows("""

"""))
infer=G.infer
