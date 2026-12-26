# SPDX-License-Identifier: Apache-2.0
"""Named bone landmarks with attachment and location relations."""
from mmlu_r30s_common import make_graph
G=make_graph("musculoskeletal_landmarks_r32","""
foramen magnum^^cranial foramen^large inferior opening in occipital bone;connects cranial cavity with vertebral canal^location=occipital bone
sella turcica^^cranial depression^saddle shaped sphenoid depression;houses hypophysis^location=sphenoid bone;component=pituitary gland
cribriform plate^^cranial bone plate^perforated roof of nasal cavity;transmits olfactory nerve fibers^location=ethmoid bone
mastoid process^^bony projection^posterior to external acoustic meatus;sternocleidomastoid attachment^location=temporal bone
styloid process of temporal bone^^bony projection^slender pointed cranial projection;attachment of stylohyoid muscle^location=temporal bone
mandibular condyle^^articular landmark^rounded superior mandibular process;articulates in temporomandibular joint^location=mandible
coronoid process of mandible^^bony projection^anterior superior mandibular ramus projection;temporalis insertion^location=mandible
mental foramen^^cranial foramen^opening on anterior mandibular body;transmits mental neurovascular bundle^location=mandible
infraorbital foramen^^cranial foramen^below inferior orbital rim;transmits infraorbital nerve^location=maxilla
supraorbital notch^^cranial opening^superior orbital rim interruption;transmits supraorbital nerve^location=frontal bone
glenoid cavity^^articular socket^shallow lateral scapular socket;articulates with humeral head^location=scapula
acromion^^bony projection^lateral continuation of scapular spine;articulates with clavicle^location=scapula
coracoid process^^bony projection^hook shaped anterior scapular process;attachment for short head of biceps^location=scapula
supraspinous fossa^^bony depression^depression above scapular spine;supraspinatus origin^location=scapula
infraspinous fossa^^bony depression^depression below scapular spine;infraspinatus origin^location=scapula
subscapular fossa^^bony depression^anterior costal scapular depression;subscapularis origin^location=scapula
greater tubercle of humerus^^bony projection^lateral proximal humeral prominence;insertion of supraspinatus^location=humerus
lesser tubercle of humerus^^bony projection^anterior proximal humeral prominence;insertion of subscapularis^location=humerus
deltoid tuberosity^^bony projection^rough lateral humeral shaft elevation;deltoid insertion^location=humerus
capitulum of humerus^^articular landmark^lateral distal humeral rounded surface;articulates with radial head^location=humerus
trochlea of humerus^^articular landmark^pulley shaped medial distal humeral surface;articulates with ulna^location=humerus
olecranon^^bony projection^posterior projection of proximal ulna;triceps brachii insertion^location=ulna
radial tuberosity^^bony projection^medial proximal radial surface;biceps brachii insertion^location=radius
acetabulum^^articular socket^hip bone cup shaped depression;receives femoral head^location=hip bone
obturator foramen^^bony opening^large opening between pubis and ischium;largely closed by obturator membrane^location=hip bone
iliac crest^^bony ridge^superior curved iliac border;abdominal muscle attachment region^location=ilium
anterior superior iliac spine^^bony projection^anterior end of iliac crest;sartorius origin^location=ilium
ischial tuberosity^^bony projection^inferior posterior pelvic prominence;proximal hamstring attachment^location=ischium
greater trochanter^^bony projection^large lateral proximal femoral prominence;gluteus medius insertion^location=femur
lesser trochanter^^bony projection^posteromedial proximal femoral prominence;iliopsoas insertion^location=femur
linea aspera^^bony ridge^longitudinal posterior femoral shaft ridge;adductor attachment^location=femur
tibial tuberosity^^bony projection^anterior proximal tibial prominence;patellar ligament insertion^location=tibia
medial malleolus^^bony projection^distal medial tibial process;medial ankle articulation^location=tibia
lateral malleolus^^bony projection^distal fibular prominence;lateral ankle articulation^location=fibula
calcaneal tuberosity^^bony projection^posterior heel bone prominence;calcaneal tendon attachment^location=calcaneus
vertebral pedicle^^vertebral structure^short bridge from vertebral body to arch;forms lateral vertebral foramen wall^part of=vertebra
vertebral lamina^^vertebral structure^posterior arch plate;joins transverse process region to spinous process^part of=vertebra
spinous process^^vertebral structure^posterior midline projection;attachment for spinal muscles and ligaments^part of=vertebra
transverse process^^vertebral structure^lateral extension from vertebral arch;muscle attachment lever^part of=vertebra
dens of axis^odontoid process^vertebral structure^toothlike upward projection from second cervical body;articulates with anterior atlas arch^part of=axis vertebra
""")
infer=G.infer
