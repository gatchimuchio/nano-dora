# SPDX-License-Identifier: Apache-2.0
"""Veins and lymphatic structures and drainage relations."""
from mmlu_r30s_common import make_graph
G=make_graph("venous_lymphatic_anatomy_r32","""
superior vena cava^^central vein^formed from brachiocephalic veins;returns upper body blood to right atrium^drainage=right atrium
inferior vena cava^^central vein^formed from common iliac veins;returns lower body blood to right atrium^drainage=right atrium
internal jugular vein^^neck vein^continuation of sigmoid sinus;drains intracranial blood toward brachiocephalic vein^drainage=brachiocephalic vein
external jugular vein^^neck vein^superficial course over sternocleidomastoid;drains into subclavian vein^drainage=subclavian vein
brachiocephalic vein^^central vein^union of internal jugular and subclavian vein;contributes to superior vena cava^drainage=superior vena cava
subclavian vein^^central vein^continuation of axillary vein;joins internal jugular vein^drainage=brachiocephalic vein
axillary vein^^upper limb vein^major deep venous channel in axilla;continues as subclavian vein^drainage=subclavian vein
cephalic vein^^superficial upper limb vein^lateral superficial arm vein;courses through deltopectoral groove^drainage=axillary vein
basilic vein^^superficial upper limb vein^medial superficial arm vein;joins deep brachial veins^drainage=axillary vein
median cubital vein^^superficial upper limb vein^variable superficial antecubital connection;links cephalic and basilic veins^function=superficial venous connection
azygos vein^^thoracic vein^right paravertebral thoracic channel;arches into superior vena cava^drainage=superior vena cava
hemiazygos vein^^thoracic vein^left lower thoracic paravertebral channel;crosses to azygos vein^drainage=azygos vein
accessory hemiazygos vein^^thoracic vein^left upper thoracic paravertebral channel;usually crosses to azygos system^drainage=azygos vein
splenic vein^^abdominal vein^courses behind pancreas;joins superior mesenteric vein to form portal vein^drainage=hepatic portal vein
superior mesenteric vein^^abdominal vein^drains small intestine and much proximal colon;joins splenic vein^drainage=hepatic portal vein
inferior mesenteric vein^^abdominal vein^drains distal colon and upper rectum;usually joins splenic vein^drainage=splenic vein
hepatic veins^^abdominal veins^drain hepatic sinusoids;empty into inferior vena cava^drainage=inferior vena cava
renal vein^^abdominal vein^drains kidney;empties into inferior vena cava^drainage=inferior vena cava
common iliac vein^^pelvic vein^formed from internal and external iliac veins;joins contralateral vessel to form inferior vena cava^drainage=inferior vena cava
femoral vein^^lower limb vein^deep venous channel of thigh;continues as external iliac vein^drainage=external iliac vein
popliteal vein^^lower limb vein^deep venous channel behind knee;continues as femoral vein^drainage=femoral vein
great saphenous vein^^superficial lower limb vein^long medial superficial leg vein;passes anterior to medial malleolus^drainage=femoral vein
small saphenous vein^^superficial lower limb vein^posterior superficial calf vein;typically enters popliteal vein^drainage=popliteal vein
thoracic duct^^lymphatic trunk^drains most body regions;empties near left venous angle^drainage=left venous angle
right lymphatic duct^^lymphatic trunk^drains right upper quadrant lymph;empties near right venous angle^drainage=right venous angle
cisterna chyli^^lymphatic structure^dilated origin of thoracic duct when present;receives intestinal and lumbar lymph^drainage=thoracic duct
intestinal lacteal^^lymphatic capillary^blind ended vessel in intestinal villus;absorbs dietary lipid chylomicrons^function=lipid absorption
axillary lymph nodes^^lymph node group^located in axillary region;drain upper limb and much breast^location=axilla
inguinal lymph nodes^^lymph node group^located near inguinal ligament;drain superficial lower limb and external genital region^location=groin
mesenteric lymph nodes^^lymph node group^distributed in intestinal mesentery;receive lymph from gut^location=mesentery
mediastinal lymph nodes^^lymph node group^located between pleural cavities;receive thoracic lymph^location=mediastinum
palatine tonsil^^lymphoid tissue^paired oropharyngeal lymphoid masses;located between palatal arches^location=oropharynx
pharyngeal tonsil^adenoid^lymphoid tissue^lymphoid tissue in nasopharyngeal roof;part of pharyngeal lymphoid ring^location=nasopharynx
lingual tonsil^^lymphoid tissue^aggregated follicles at tongue base;part of pharyngeal lymphoid ring^location=posterior tongue
""")
infer=G.infer
