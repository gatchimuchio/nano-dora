# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: visual design material culture."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_visual_design_material_culture",concept_rows("""
sfumato painting~~visual art and design analysis concepts~tonal edges blend through gradual transitions;forms emerge without sharply delineated contours~function=describe softly modeled pictorial effects
tenebrism painting~~visual art and design analysis concepts~extreme dark ground contrasts with concentrated illuminated forms;dramatic light isolates selected figures~function=describe intensified light dark composition
chiaroscuro modeling~~visual art and design analysis concepts~light and shadow gradation represents volume;tonal contrast creates three dimensional appearance~function=analyze pictorial modeling
orthogonal perspective line~~visual art and design analysis concepts~receding line appears directed toward vanishing point;line represents parallel depth direction in projected view~function=analyze linear perspective construction
transversal perspective line~~visual art and design analysis concepts~line runs across orthogonals in projected depth grid;spacing changes with recession under perspective geometry~function=construct scale intervals in pictorial space
anamorphic projection~~visual art and design analysis concepts~image is deliberately distorted for ordinary viewpoint;correct appearance emerges from special angle or optical device~function=produce viewpoint dependent pictorial legibility
trompe loeil illusion~~visual art and design analysis concepts~painted representation mimics real object or architectural space;viewer may momentarily misidentify representation as actuality~function=analyze deceptive spatial representation
grisaille painting~~visual art and design analysis concepts~image is executed predominantly in gray monochromatic values;tonal modeling can imitate sculpture or serve preparatory role~function=describe monochrome pictorial technique
impasto painting~~visual art and design analysis concepts~paint is applied with substantial visible thickness;surface relief records texture and gesture~function=create tactile and reflective paint surface
scumbling painting~~visual art and design analysis concepts~thin opaque or semiopaque lighter paint is dragged over darker layer;underlayer shows through broken brush application~function=produce softened texture or optical tonal effect
glazing painting~~visual art and design analysis concepts~transparent or translucent colored layer is applied over dry underlying paint;light interacts optically with successive layers~function=build color depth and modify hue
pentimento painting~~visual art and design analysis concepts~visible trace of earlier compositional decision survives beneath revised image;change indicates artist revision during production~function=identify alteration in work process
underdrawing art~~visual art and design analysis concepts~preliminary drawn design lies beneath final paint layer;technical examination may reveal construction and revisions~function=study planning of pictorial composition
hatching technique~~visual art and design analysis concepts~parallel strokes create areas of tonal density;spacing and thickness determine value~function=represent shade through line pattern
"""),entity_rows("""

"""))
infer=G.infer
