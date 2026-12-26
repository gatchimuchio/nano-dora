# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: development number social cognition."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_development_number_social_cognition",concept_rows("""
object individuation~~developmental cognitive and social competence~infant distinguishes objects from continuous perceptual stream;spatiotemporal and property cues support identity~function=study early object number representation
core knowledge hypothesis~~developmental cognitive and social competence~early systems represent objects agents or quantities;systems provide foundations for later learning~function=describe domain specific starting structures
approximate number system~~developmental cognitive and social competence~numerical magnitude represented with ratio dependent imprecision;discrimination depends on relative difference~function=explain nonsymbolic quantity comparison
small number subitizing~~developmental cognitive and social competence~small set enumerated rapidly with high accuracy;differs from slow serial counting of large sets~function=explain fast small set enumeration
one to one counting correspondence~~developmental cognitive and social competence~one number word assigned to each item once;mapping supports accurate counting~function=establish object count coordination
stable order principle of counting~~developmental cognitive and social competence~number words used in consistent sequence;stable order underlies enumeration~function=support reproducible number assignment
cardinality principle~~developmental cognitive and social competence~last number word in correct count represents total size;procedure links to total quantity~function=connect enumeration with cardinality
order irrelevance principle~~developmental cognitive and social competence~count remains same regardless of object selection order;each object counted once with stable sequence~function=recognize invariant quantity
joint attention following~~developmental cognitive and social competence~child directs attention toward another person's indicated target;shared reference supports learning~function=align attention between partners
protoimperative gesture~~developmental cognitive and social competence~infant gestures to obtain desired object or action;gesture functions as request~function=express instrumental communication
protodeclarative gesture~~developmental cognitive and social competence~infant gestures to share interest in event;purpose extends beyond obtaining item~function=express cooperative reference
visual perspective taking level one~~developmental cognitive and social competence~child represents which object another person sees;requires representing line of sight~function=identify difference in visual access
visual perspective taking level two~~developmental cognitive and social competence~child represents same object appearing different from other viewpoint;requires representing orientation relative appearance~function=identify appearance dependent view
epistemic trust development~~developmental cognitive and social competence~child selectively accepts information from credible speakers;past accuracy guides source choice~function=explain selective testimony learning
"""),entity_rows("""

"""))
infer=G.infer
