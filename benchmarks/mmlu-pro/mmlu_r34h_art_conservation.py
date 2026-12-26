# SPDX-License-Identifier: Apache-2.0
"""Independent typed concept knowledge: art conservation."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("r34h_art_conservation",concept_rows("""
pentimento~~visual art materials and conservation~earlier element of a painting becomes visible through subsequent layers;reveals revision of original composition~function=identify evidence of artist revision
underdrawing~~visual art materials and conservation~preparatory lines drawn beneath paint layers;composition planned before application of visible color~function=identify preliminary design under painting
imprimatura~~visual art materials and conservation~thin initial colored layer applied over prepared ground;sets overall tonal value before main paint application~function=establish initial painting tone
grisaille underpainting~~visual art materials and conservation~monochrome painting establishes forms and tonal relationships;colored layers may later be applied over it~function=model light and shade before color
scumbling technique~~visual art materials and conservation~thin opaque or semiopaque paint dragged over underlying layer;broken surface lets lower color show through~function=modify surface tone and texture
glazing technique painting~~visual art materials and conservation~thin transparent colored layer placed over dried underlying paint;light passes through layers to alter optical color~function=build transparent color effects
sgraffito technique~~visual art materials and conservation~upper layer scratched to reveal differently colored underlying surface;incised design formed through selective removal~function=create contrast through exposed lower layer
buon fresco technique~~visual art materials and conservation~aqueous pigment applied to fresh wet lime plaster;pigment incorporated as plaster carbonates~function=integrate color into setting plaster
fresco secco technique~~visual art materials and conservation~pigment applied to dried plaster with suitable binding medium;paint adheres to dry surface rather than wet carbonation~function=apply wall color to already set plaster
hatching technique drawing~~visual art materials and conservation~parallel repeated strokes create areas of tone;stroke spacing influences perceived darkness~function=render shading through linear marks
cross hatching technique~~visual art materials and conservation~multiple intersecting sets of strokes build tone;overlaid directions increase density of marks~function=render richer shading through crossed lines
stippling technique~~visual art materials and conservation~many discrete small dots create pattern or tonal gradation;dot density controls visual texture~function=render tonal variation through points
craquelure~~visual art materials and conservation~network of fine cracks develops in painting or glazed surface;patterns associated with material behavior and aging~function=describe cracking morphology of surface
varnish discoloration~~visual art materials and conservation~protective coating changes color during aging;altered coating can distort perceived original colors~function=identify color shift due to coating
conservation reversibility principle~~visual art materials and conservation~treatment designed so future intervention remains possible where feasible;preservation avoids unnecessarily irreversible alterations~function=guide responsible conservation choices
"""),())
infer=G.infer
