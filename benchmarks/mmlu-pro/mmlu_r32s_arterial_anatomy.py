# SPDX-License-Identifier: Apache-2.0
"""Educational systemic arterial origins and anatomical supply patterns."""
from mmlu_r30s_common import make_graph
G=make_graph("arterial_anatomy_r32","""
ascending aorta^^large artery^arises from left ventricle;gives origin to coronary arteries^source=left ventricle
aortic arch^^large artery^curved segment after ascending aorta;gives origin to great arteries of upper body^component=brachiocephalic trunk
brachiocephalic trunk^^arterial branch^first major typical aortic arch branch;divides into right common carotid and right subclavian^product=right subclavian artery
common carotid artery^^neck artery^ascends in carotid sheath;divides into internal and external carotids^component=internal carotid artery
internal carotid artery^^neck artery^enters skull through carotid canal;major source of anterior cerebral circulation^target=brain
external carotid artery^^neck artery^gives branches to face and scalp;terminates as superficial temporal and maxillary arteries^target=face
vertebral artery^^neck artery^ascends through cervical transverse foramina;unites to form basilar artery^product=basilar artery
basilar artery^^cerebral artery^formed by union of vertebral arteries;courses along ventral pons^location=ventral brainstem
anterior cerebral artery^^cerebral artery^medial frontal and parietal supply;courses along corpus callosum region^target=medial cerebral hemisphere
middle cerebral artery^^cerebral artery^enters lateral cerebral sulcus;supplies much lateral cerebral hemisphere^target=lateral cerebral cortex
posterior cerebral artery^^cerebral artery^usually terminal branch of basilar artery;supplies occipital cortex^target=occipital lobe
anterior communicating artery^^cerebral artery^connects paired anterior cerebral arteries;anterior link in arterial circle^function=connect anterior cerebral arteries
posterior communicating artery^^cerebral artery^connects internal carotid with posterior cerebral artery;posterior link of arterial circle^function=connect carotid and posterior cerebral circulation
subclavian artery^^upper limb artery^passes under clavicle;continues as axillary artery at first rib^product=axillary artery
axillary artery^^upper limb artery^continuation of subclavian in axilla;becomes brachial artery at inferior teres major border^product=brachial artery
brachial artery^^upper limb artery^main arterial channel of arm;divides into radial and ulnar arteries^component=radial artery
radial artery^^upper limb artery^lateral forearm arterial channel;major contributor to deep palmar arch^target=deep palmar arch
ulnar artery^^upper limb artery^medial forearm arterial channel;major contributor to superficial palmar arch^target=superficial palmar arch
descending thoracic aorta^^large artery^posterior mediastinal aortic segment;passes through diaphragm at aortic hiatus^location=thorax
abdominal aorta^^large artery^aortic segment below diaphragm;bifurcates into common iliac arteries^product=common iliac arteries
celiac trunk^coeliac trunk^abdominal artery^unpaired upper abdominal aortic branch;supplies foregut through three principal branches^target=foregut
left gastric artery^^abdominal artery^branch of celiac trunk;supplies lesser curvature near cardia^target=lesser curvature of stomach
splenic artery^^abdominal artery^tortuous branch along superior pancreas;supplies spleen^target=spleen
common hepatic artery^^abdominal artery^celiac branch toward hepatic region;gives gastroduodenal branch^target=liver region
gastroduodenal artery^^abdominal artery^arises usually from common hepatic artery;supplies proximal duodenal and pancreatic region^target=proximal duodenum
superior mesenteric artery^^abdominal artery^unpaired aortic branch below celiac trunk;supplies midgut^target=midgut
inferior mesenteric artery^^abdominal artery^unpaired lower abdominal aortic branch;supplies hindgut^target=hindgut
renal artery^^abdominal artery^paired lateral aortic branches;deliver blood to kidneys^target=kidneys
gonadal artery^^abdominal artery^paired long vessels from abdominal aorta;supply testes or ovaries^target=gonads
common iliac artery^^pelvic artery^terminal abdominal aortic branch;divides into internal and external iliac vessels^component=external iliac artery
internal iliac artery^^pelvic artery^medial common iliac branch;supplies pelvic viscera and walls^target=pelvis
external iliac artery^^pelvic artery^runs along pelvic brim;continues as femoral artery under inguinal ligament^product=femoral artery
femoral artery^^lower limb artery^continuation of external iliac artery;passes through adductor hiatus to popliteal region^product=popliteal artery
deep femoral artery^profunda femoris artery^lower limb artery^major proximal femoral branch;supplies deep thigh musculature^target=thigh muscles
popliteal artery^^lower limb artery^continuation of femoral artery behind knee;divides into lower leg arterial channels^location=popliteal fossa
anterior tibial artery^^lower limb artery^passes into anterior leg compartment;continues as dorsalis pedis^product=dorsalis pedis artery
posterior tibial artery^^lower limb artery^descends deep posterior leg;passes behind medial malleolus^location=posterior leg
fibular artery^peroneal artery^lower limb artery^deep posterior lateral leg branch;supply near fibula^target=lateral leg
dorsalis pedis artery^^foot artery^continuation of anterior tibial artery;courses along dorsum of foot^location=dorsal foot
""")
infer=G.infer
