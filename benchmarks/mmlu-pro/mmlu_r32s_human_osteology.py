# SPDX-License-Identifier: Apache-2.0
"""Named human skeletal structures and articulations."""
from mmlu_r30s_common import make_graph
G=make_graph("human_osteology_r32","""
frontal bone^^cranial bone^forms forehead;forms superior orbital roofs^location=anterior cranium
parietal bone^^cranial bone^paired flat cranial plates;forms superior and lateral skull vault^location=cranial vault
temporal bone^^cranial bone^houses middle and inner ear;forms mandibular fossa^location=lateral skull
occipital bone^^cranial bone^surrounds foramen magnum;forms posterior cranial base^location=posterior skull
sphenoid bone^^cranial bone^central cranial base;houses sella turcica^location=middle cranial fossa
ethmoid bone^^cranial bone^contains cribriform plate;contributes medial orbital wall^location=anterior cranial base
zygomatic bone^^facial bone^forms cheek prominence;lateral orbital margin^location=face
lacrimal bone^^facial bone^small medial orbital plate;contributes lacrimal sac fossa^location=medial orbit
palatine bone^^facial bone^forms posterior hard palate;l shaped paired bone^location=posterior oral roof
vomer^^facial bone^thin midline plate;forms inferior posterior nasal septum^location=nasal cavity
maxilla^^facial bone^supports upper teeth;forms anterior hard palate^location=upper jaw
mandible^^facial bone^supports lower teeth;articulates with temporal bone^location=lower jaw
nasal bone^^facial bone^paired bony bridge;above nasal cartilage^location=nasal bridge
inferior nasal concha^^facial bone^curved independent turbinate;projects from lateral nasal wall^location=nasal cavity
ossicular malleus^malleus^auditory ossicle^handle attaches tympanic membrane;articulates with incus^location=middle ear;target=incus
ossicular incus^incus^auditory ossicle^intermediate auditory bone;articulates with stapes and malleus^location=middle ear
ossicular stapes^stapes^auditory ossicle^footplate contacts oval window;transmits motion from incus^location=middle ear;target=oval window
hyoid bone^^axial bone^supports tongue muscles;does not articulate directly with another bone^location=anterior neck
atlas vertebra^atlas c1^cervical vertebra^ring with anterior and posterior arches;supports occipital condyles^location=first cervical level
axis vertebra^axis c2^cervical vertebra^odontoid process projects upward;permits axial rotation of atlas^location=second cervical level
cervical vertebra^^vertebral bone^transverse foramina;neck segment of spine^location=cervical spine
thoracic vertebra^^vertebral bone^costal articular facets;rib articulation^location=thoracic spine
lumbar vertebra^^vertebral bone^large weight bearing body;short broad spinous process^location=lumbar spine
sacrum^^vertebral bone^fused sacral segments;articulates with ilia^location=posterior pelvis
coccyx^^vertebral bone^small fused terminal vertebrae;anchors pelvic floor attachments^location=caudal spine
sternal manubrium^^sternum component^superior segment of breastbone;clavicular articulation^part of=sternum
sternal body^^sternum component^long central breastbone segment;receives most true rib cartilages^part of=sternum
xiphoid process^^sternum component^small inferior breastbone projection;diaphragm attachment^part of=sternum
clavicle^^pectoral girdle bone^s shaped strut;connects sternum to scapula^location=shoulder girdle
scapula^^pectoral girdle bone^triangular dorsal shoulder blade;contains glenoid cavity^location=posterior thorax
humerus^^upper limb bone^long bone of upper arm;articulates with glenoid cavity^location=upper arm
ulna^^forearm bone^medial forearm bone;forms olecranon^location=forearm
radius bone^radius^forearm bone^lateral forearm bone;rotates around ulna in pronation^location=forearm
scaphoid carpal^^carpal bone^radial proximal wrist row;palpable anatomical snuffbox floor^location=wrist
lunate carpal^^carpal bone^crescent shaped proximal row wrist bone;articulates with distal radius^location=wrist
triquetrum^^carpal bone^pyramidal proximal ulnar carpal;articulates with pisiform^location=wrist
pisiform^^carpal bone^sesamoid within flexor carpi ulnaris;palmar aspect of triquetrum^location=wrist
trapezium carpal^^carpal bone^distal radial wrist bone;thumb saddle articulation^location=wrist
trapezoid carpal^^carpal bone^small distal wrist wedge;articulates with second metacarpal^location=wrist
capitate^^carpal bone^largest carpal bone;central distal row^location=wrist
hamate^^carpal bone^hook on palmar surface;distal ulnar wrist row^location=wrist
ilium^^pelvic bone^broad superior hip bone portion;iliac crest^part of=hip bone
ischium^^pelvic bone^posteroinferior pelvic portion;ischial tuberosity bears seated weight^part of=hip bone
pubis^^pelvic bone^anterior pelvic bone portion;forms pubic symphysis^part of=hip bone
femur^^lower limb bone^long thigh bone;spherical head articulates with acetabulum^location=thigh
patella^^sesamoid bone^embedded within quadriceps tendon;increases knee extensor moment arm^location=anterior knee
tibia^^leg bone^medial weight bearing lower leg bone;forms medial malleolus^location=lower leg
fibula^^leg bone^slender lateral lower leg bone;forms lateral malleolus^location=lower leg
calcaneus^^tarsal bone^largest tarsal bone;achilles tendon insertion^location=heel
navicular tarsal^^tarsal bone^medial midfoot bone anterior to talus;articulates with cuneiforms^location=midfoot
cuboid tarsal^^tarsal bone^lateral foot bone anterior to calcaneus;articulates with fourth and fifth metatarsals^location=midfoot
""")
infer=G.infer
