# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: art visual analysis."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_art_visual_analysis",concept_rows("""
glazing~~Visual art techniques~translucent paint layers;underlying dried colors~function=modify color and luminosity optically
fresco buon~~Visual art techniques~pigment applied to wet plaster;color fixed during drying~function=integrate pigment into a plaster wall surface
aquatint~~Visual art techniques~acid-resistant granular resin;etched tonal areas~function=produce tonal fields in intaglio printmaking
drypoint~~Visual art techniques~incised metal plate;raised burr retaining ink~function=make soft-edged intaglio printed lines
mezzotint~~Visual art techniques~roughened printing plate;smoothed regions lighten tones~function=produce gradual dark-to-light tonal images
collagraph~~Visual art techniques~assembled textured printing plate;inked relief or recessed surfaces~function=print from collaged plate textures
lost-wax casting~~Visual art techniques~sacrificial wax model;molten metal fills resulting mold~function=cast complex metal forms
"""),entity_rows("""

"""))
infer=G.infer
