# SPDX-License-Identifier: Apache-2.0
"""Head neck trunk and respiratory anatomy."""
from mmlu_r30s_common import make_graph
G=make_graph("head_trunk_muscles_r32","""
frontalis^^facial expression muscle^anterior scalp belly;elevates eyebrows^function=raise eyebrows;innervation=facial nerve
orbicularis oculi^^facial expression muscle^circular muscle around orbital opening;closes eyelids^function=eyelid closure;innervation=facial nerve
orbicularis oris^^facial expression muscle^muscular ring around oral opening;purses lips^function=lip closure;innervation=facial nerve
buccinator^^facial expression muscle^muscular wall of cheek;presses cheek against teeth^function=compress cheek;innervation=facial nerve
zygomaticus major^^facial expression muscle^arises from zygomatic bone;elevates angle of mouth laterally^function=smiling;innervation=facial nerve
platysma^^facial expression muscle^thin superficial neck sheet;tenses anterior neck skin^function=tension neck skin;innervation=facial nerve
masseter^^mastication muscle^lateral mandibular ramus surface;elevates mandible^function=jaw closure;innervation=mandibular nerve
temporalis^^mastication muscle^fan shaped muscle in temporal fossa;inserts coronoid process^function=jaw elevation;innervation=mandibular nerve
medial pterygoid^^mastication muscle^medial surface of mandibular angle insertion;elevates and assists protrusion^function=jaw elevation
lateral pterygoid^^mastication muscle^inserts mandibular neck and articular disc;helps protrude jaw^function=jaw protrusion
digastric muscle^^suprahyoid muscle^two bellies with intermediate tendon;raises hyoid during swallowing^function=hyoid elevation
mylohyoid muscle^^suprahyoid muscle^broad sheet forming oral floor;raises floor of mouth^function=hyoid elevation
geniohyoid^^suprahyoid muscle^genial tubercle origin;pulls hyoid forward and upward^function=hyoid elevation
stylohyoid muscle^^suprahyoid muscle^styloid process origin;splits near digastric tendon^function=hyoid elevation
sternohyoid^^infrahyoid muscle^superficial strap from sternum to hyoid;depresses hyoid^function=hyoid depression
omohyoid^^infrahyoid muscle^scapular origin with intermediate tendon;depresses hyoid^function=hyoid depression
sternothyroid^^infrahyoid muscle^manubrium to thyroid cartilage;depresses larynx^function=laryngeal depression
thyrohyoid^^infrahyoid muscle^thyroid cartilage to hyoid;raises larynx when hyoid fixed^function=laryngeal elevation
sternocleidomastoid^^neck muscle^sternal and clavicular heads;mastoid process insertion^function=contralateral head rotation;innervation=accessory nerve
anterior scalene^^neck muscle^anterior cervical transverse processes origin;inserts scalene tubercle of first rib^function=lateral neck flexion
middle scalene^^neck muscle^posterior cervical transverse processes origin;inserts posterior to subclavian groove on first rib^function=elevate first rib
posterior scalene^^neck muscle^posterior cervical transverse processes origin;inserts on second rib^function=elevate second rib
rectus abdominis^^abdominal muscle^vertical abdominal wall paired strap;tendinous intersections make segmented appearance^function=trunk flexion
external oblique^^abdominal muscle^superficial lateral abdominal sheet;fibers run inferomedially^function=contralateral trunk rotation
internal oblique^^abdominal muscle^intermediate abdominal sheet;fibers generally superomedial^function=ipsilateral trunk rotation
transversus abdominis^^abdominal muscle^deepest lateral abdominal layer;horizontal fibers compress viscera^function=abdominal compression
quadratus lumborum^^posterior abdominal wall muscle^twelfth rib to iliac crest;laterally flexes vertebral column^function=trunk lateral flexion
iliocostalis^^erector spinae muscle^most lateral erector spinae column;rib angle insertions^function=spinal extension
longissimus^^erector spinae muscle^intermediate erector spinae column;long transverse process connections^function=spinal extension
spinalis^^erector spinae muscle^medial erector spinae column;spinous process connections^function=spinal extension
multifidus^^transversospinal muscle^deep segmental vertebral bundles;stabilizes adjacent vertebral levels^function=segmental spinal stability
semispinalis^^transversospinal muscle^spans several vertebral segments;extends head and spine^function=spinal extension
external intercostal muscles^^respiratory muscle^fibers run inferoanteriorly between ribs;generally elevate ribs during inspiration^function=inspiration
internal intercostal muscles^^respiratory muscle^fibers generally run inferoposteriorly;interosseous portion depresses ribs in forced expiration^function=forced expiration
transversus thoracis^^thoracic wall muscle^posterior sternum to costal cartilages;weak rib depression^function=costal cartilage depression
levator ani^^pelvic floor muscle^broad pelvic diaphragm component;supports pelvic viscera^function=pelvic organ support
puborectalis^^pelvic floor muscle^sling around anorectal junction;maintains anorectal angle^function=continence
coccygeus^^pelvic floor muscle^ischial spine to sacrum and coccyx;posterior pelvic diaphragm component^function=pelvic floor support
""")
infer=G.infer
