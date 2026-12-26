# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: south asian oceanic literature."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_south_asian_oceanic_literature",concept_rows("""

"""),entity_rows("""
The Vendor of Sweets~~creator=R K Narayan;genre=novel
The Financial Expert (Narayan novel)~~creator=R K Narayan;genre=novel
The English Teacher (Narayan novel)~~creator=R K Narayan;genre=novel
The Dark Room (Narayan novel)~~creator=R K Narayan;genre=novel
The Painter of Signs~~creator=R K Narayan;genre=novel
The Shadow Lines~~creator=Amitav Ghosh;genre=novel
The Circle of Reason~~creator=Amitav Ghosh;genre=novel
The Glass Palace~~creator=Amitav Ghosh;genre=novel
The Hungry Tide~~creator=Amitav Ghosh;genre=novel
Sea of Poppies~~creator=Amitav Ghosh;genre=novel
River of Smoke~~creator=Amitav Ghosh;genre=novel
Flood of Fire~~creator=Amitav Ghosh;genre=novel
The Calcutta Chromosome~~creator=Amitav Ghosh;genre=novel
A Fine Balance~~creator=Rohinton Mistry;genre=novel
Such a Long Journey~~creator=Rohinton Mistry;genre=novel
Family Matters (Mistry novel)~~creator=Rohinton Mistry;genre=novel
A Suitable Boy~~creator=Vikram Seth;genre=novel
An Equal Music~~creator=Vikram Seth;genre=novel
A Fraction of the Whole~~creator=Steve Toltz;genre=novel
Voss~~creator=Patrick White;genre=novel
The Tree of Man~~creator=Patrick White;genre=novel
The Vivisector~~creator=Patrick White;genre=novel
Riders in the Chariot~~creator=Patrick White;genre=novel
The Eye of the Storm~~creator=Patrick White;genre=novel
Cloudstreet~~creator=Tim Winton;genre=novel
Dirt Music~~creator=Tim Winton;genre=novel
The Bone People~~creator=Keri Hulme;genre=novel
Once Were Warriors~~creator=Alan Duff;genre=novel
Whale Rider (novel)~~creator=Witi Ihimaera;genre=novel
"""))
infer=G.infer
