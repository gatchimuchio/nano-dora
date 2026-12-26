# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: art cultural history."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_art_cultural_history",concept_rows("""
Arts and Crafts movement~~Art and cultural movements~critique of industrial production;craftsmanship and design ethics~function=promote integrated handcraft and design
Orphism~~Art and cultural movements~abstract color rhythms;interaction of light and hue~function=express movement through color relations
Precisionism~~Art and cultural movements~geometric clarity;industrial and architectural subjects~function=depict modern structures in sharply organized forms
Social Realism~~Art and cultural movements~ordinary working people;depiction of social conditions~function=articulate social experience through representational art
Color Field painting~~Art and cultural movements~broad areas of color;reduced compositional structure~function=explore immersive chromatic experience
Land art~~Art and cultural movements~natural landscape as medium;large-scale site-specific intervention~function=integrate artworks with terrain
Situationist dérive~~Art and cultural movements~unplanned urban drifting;attention to environmental affects~function=investigate psychogeography through movement
"""),entity_rows("""

"""))
infer=G.infer
