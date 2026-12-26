# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: art historical conservation."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_art_historical_conservation",concept_rows("""
underpainting~~art conservation and material analysis~initial paint layer organizes tonal or color groundwork;later layers modify or refine its appearance~function=describe foundational painted construction
glazing in painting~~art conservation and material analysis~thin transparent or translucent layer modifies underlying color;optical interaction produces depth or luminosity~function=analyze layered color effect
scumbling~~art conservation and material analysis~thin broken opaque or semiopaque paint dragged over dry layer;underlying color remains partly visible~function=create textured optical modulation
impasto technique~~art conservation and material analysis~paint applied with appreciable physical thickness;brush and palette knife marks retain relief~function=analyze material surface expression
fresco secco~~art conservation and material analysis~pigment applied to dry plaster surface with binding medium;paint attachment differs from wet plaster reaction~function=distinguish dry wall painting process
buon fresco~~art conservation and material analysis~pigment applied to freshly laid wet lime plaster;carbonation binds pigment as plaster sets~function=identify wet plaster painting technique
sinopia~~art conservation and material analysis~preparatory drawing executed on rough plaster layer before final fresco surface;guide supports transfer of planned composition~function=identify fresco design evidence
cartoon transfer~~art conservation and material analysis~full scale preparatory drawing used to transfer design to final support;pouncing or tracing can reproduce outlines~function=coordinate scaled artwork composition
cupping paint~~art conservation and material analysis~paint flakes curl at edges from stress or adhesion changes;raised flakes risk detachment from support~function=identify deformation requiring conservation assessment
delamination of paint layers~~art conservation and material analysis~adjacent layers separate because adhesion fails;material instability can lead to loss~function=describe structural painting deterioration
inpainting restoration~~art conservation and material analysis~missing image areas receive reversible or distinguishable visual reintegration under conservation approach;work aims to reduce distraction while respecting original~function=restore visual continuity within losses
"""),entity_rows("""

"""))
infer=G.infer
