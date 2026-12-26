# SPDX-License-Identifier: Apache-2.0
"""Typed cranial microanatomy 1 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("cranial_microanatomy_1_r34","""
crista galli^^human anatomical structure^midline ethmoid projection;anchors anterior falx cerebri^characteristic=midline ethmoid projection;function=anchors anterior falx cerebri
lamina papyracea^^human anatomical structure^thin lateral ethmoid plate;forms medial orbital wall^characteristic=thin lateral ethmoid plate;function=forms medial orbital wall
inferior orbital fissure^^human anatomical structure^orbital floor gap;transmits infraorbital and zygomatic nerves^characteristic=orbital floor gap;function=transmits infraorbital and zygomatic nerves
superior orbital fissure^^human anatomical structure^sphenoid opening;transmits oculomotor trochlear ophthalmic and abducens nerves^characteristic=sphenoid opening;function=transmits oculomotor trochlear ophthalmic and abducens nerves
foramen rotundum^^human anatomical structure^sphenoid cranial opening;transmits maxillary nerve^characteristic=sphenoid cranial opening;function=transmits maxillary nerve
foramen ovale of sphenoid^^human anatomical structure^oval sphenoid opening;transmits mandibular nerve^characteristic=oval sphenoid opening;function=transmits mandibular nerve
foramen spinosum^^human anatomical structure^small sphenoid opening;transmits middle meningeal vessels^characteristic=small sphenoid opening;function=transmits middle meningeal vessels
jugular foramen^^human anatomical structure^temporal occipital opening;transmits glossopharyngeal vagus and accessory nerves^characteristic=temporal occipital opening;function=transmits glossopharyngeal vagus and accessory nerves
hypoglossal canal^^human anatomical structure^occipital bony channel;transmits hypoglossal nerve^characteristic=occipital bony channel;function=transmits hypoglossal nerve
stylomastoid foramen^^human anatomical structure^opening between styloid and mastoid processes;allows facial nerve to emerge^characteristic=opening between styloid and mastoid processes;function=allows facial nerve to emerge
internal acoustic meatus^^human anatomical structure^petrous temporal canal;conducts facial and vestibulocochlear nerves^characteristic=petrous temporal canal;function=conducts facial and vestibulocochlear nerves
pterygoid canal^^human anatomical structure^intrasphenoid channel;transmits nerve of pterygoid canal^characteristic=intrasphenoid channel;function=transmits nerve of pterygoid canal
incisive canal^^human anatomical structure^anterior palate canal;transmits nasopalatine nerve^characteristic=anterior palate canal;function=transmits nasopalatine nerve
greater palatine foramen^^human anatomical structure^posterior palate opening;transmits greater palatine neurovascular bundle^characteristic=posterior palate opening;function=transmits greater palatine neurovascular bundle
mandibular foramen^^human anatomical structure^medial ramus opening;admits inferior alveolar nerve^characteristic=medial ramus opening;function=admits inferior alveolar nerve
pterygopalatine fossa^^human anatomical structure^space posterior to maxilla;contains pterygopalatine ganglion^characteristic=space posterior to maxilla;function=contains pterygopalatine ganglion
infratemporal fossa^^human anatomical structure^space deep to mandibular ramus;contains pterygoid muscles and mandibular nerve branches^characteristic=space deep to mandibular ramus;function=contains pterygoid muscles and mandibular nerve branches
dorsum sellae^^human anatomical structure^posterior hypophyseal fossa boundary;supports posterior clinoid processes^characteristic=posterior hypophyseal fossa boundary;function=supports posterior clinoid processes
clivus^^human anatomical structure^sloping posterior cranial base;lies anterior to brainstem^characteristic=sloping posterior cranial base;function=lies anterior to brainstem
pterion^^human anatomical structure^frontal parietal temporal sphenoid junction;overlies anterior middle meningeal artery branch^characteristic=frontal parietal temporal sphenoid junction;function=overlies anterior middle meningeal artery branch
asterion^^human anatomical structure^parietal occipital mastoid junction;marks area near transverse sigmoid sinus junction^characteristic=parietal occipital mastoid junction;function=marks area near transverse sigmoid sinus junction
dentinal tubule^^human anatomical structure^microscopic dentin channel;contains odontoblastic process^characteristic=microscopic dentin channel;function=contains odontoblastic process
cementoenamel junction^^human anatomical structure^tooth enamel and cementum boundary;marks anatomical neck of tooth^characteristic=tooth enamel and cementum boundary;function=marks anatomical neck of tooth
periodontal ligament^^human anatomical structure^fibrous tissue around tooth root;anchors cementum to alveolar bone^characteristic=fibrous tissue around tooth root;function=anchors cementum to alveolar bone
alveolar crest^^human anatomical structure^coronal tooth supporting bone region;forms margin of alveolar socket^characteristic=coronal tooth supporting bone region;function=forms margin of alveolar socket
interdental papilla^^human anatomical structure^gingiva between teeth;fills gingival embrasure^characteristic=gingiva between teeth;function=fills gingival embrasure
junctional epithelium^^human anatomical structure^gingival attachment epithelium;attaches gingiva to tooth surface^characteristic=gingival attachment epithelium;function=attaches gingiva to tooth surface
enamel prism^^human anatomical structure^rod shaped mineralized enamel unit;organizes hydroxyapatite crystallites^characteristic=rod shaped mineralized enamel unit;function=organizes hydroxyapatite crystallites
""")
infer=G.infer
