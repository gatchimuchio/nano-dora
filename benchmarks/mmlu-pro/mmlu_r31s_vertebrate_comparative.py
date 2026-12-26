# SPDX-License-Identifier: Apache-2.0
"""Comparative vertebrate systems, animal development, and structural adaptation."""
from mmlu_r30s_common import make_graph
G=make_graph("vertebrate_comparative_r31","""
agnatha^jawless vertebrates^vertebrate group^absence of jaws|jawless craniates;lampreys and hagfishes|living cyclostomes^characteristic=jawless condition
chondrichthyes^cartilaginous fishes^vertebrate group^predominantly cartilage skeleton|cartilaginous endoskeleton;paired jaws and fins|jawed fish appendages^characteristic=cartilaginous skeleton
osteichthyes^bony fishes^vertebrate group^predominantly ossified skeleton|bony endoskeleton;ray-finned and lobe-finned lineages|includes actinopterygian and sarcopterygian lineages^characteristic=ossified skeleton
actinopterygii^ray finned fishes^vertebrate group^fins supported by bony rays|ray-supported paired fins;fin web lacks fleshy limb-like base|ray fin architecture^characteristic=fin rays
sarcopterygii^lobe finned vertebrates^vertebrate group^paired appendages with muscular fleshy bases|lobed appendages;internal limb-like bony support|appendage internal skeleton^characteristic=fleshy lobed appendages
amphibia^^vertebrate class^tetrapods with glandular permeable skin|moist glandular integument;often aquatic larvae and terrestrial adults|common biphasic life history^characteristic=permeable glandular skin
reptilia^^vertebrate clade^amniote lineage including turtles lizards crocodilians and birds|sauropsid vertebrates;keratinized integument|cornified scales or feathers^characteristic=amniotic development
aves^birds^vertebrate clade^feathered body|feathers unique to living class;forelimbs homologous to wings|wing-shaped forelimbs^component=feathers
mammalia^mammals^vertebrate clade^mammary glands nourish young|milk producing glands;hair characteristic of clade|hair-bearing integument^component=mammary glands
monotreme^^mammalian group^lays eggs|oviparous mammals;milk production without nipples|milk secreted onto skin^characteristic=egg laying mammal
marsupial^^mammalian group^very short placental gestation generally|short prenatal development;young continues development attached to teat|prolonged postnatal development at teat^characteristic=prolonged teat-associated development
eutherian mammal^^mammalian group^well developed chorioallantoic placenta generally|extended placental gestation;prolonged prenatal development relative to marsupials|placental fetal nutrition^characteristic=extended prenatal development
swim bladder^^fish organ^gas-filled dorsal sac|internal gas sac in many bony fish;regulates buoyancy in water|changes body density^function=buoyancy regulation
fish lateral line^^fish sensory system^row of mechanosensory neuromasts|water motion sensitive hair cells;detects local water displacement|senses pressure and vibration changes^function=water movement detection
operculum^^fish structure^bony gill cover|covers branchial chamber;movements assist water ventilation|pumping water across gills^function=gill protection and ventilation
gill filament^^fish respiratory structure^elongated projection from gill arch|gill primary filament;bears numerous secondary lamellae|supports exchange surfaces^component=secondary lamellae
gill lamella^^fish respiratory structure^thin flattened exchange plate|secondary gill lamella;blood and water separated by short diffusion distance|high surface area gas exchange^function=gas exchange
countercurrent gas exchange^^respiratory principle^water and blood flow in opposite directions|opposed flow paths;maintains diffusion gradient along exchange surface|continuous oxygen gradient^characteristic=opposing flow directions
fish single circulation^^vertebrate circulatory plan^heart pumps blood to gills|gill circulation directly after heart;blood passes through systemic tissues before heart again|one heart passage per circuit^characteristic=one heart passage per circuit
double circulation^^vertebrate circulatory plan^pulmonary and systemic circuits|separate lung and body circulations;blood passes through heart twice in complete circuit|two heart passages^component=pulmonary and systemic circuits
avian air sac^^avian respiratory structure^thin-walled compliant respiratory sac|expandable sacs connected to lungs;acts as bellows with little direct gas exchange|ventilates rigid lungs^function=lung ventilation
avian parabronchus^^avian respiratory structure^small tubes within bird lung|parallel parabronchial passages;unidirectional airflow through exchange region|continuous directional airflow^function=avian gas exchange
avian syrinx^^avian organ^sound producing structure at tracheal bifurcation|located near division of trachea;vibrating membranes generate vocal sound|vocalization mechanism^function=sound production
avian crop^^avian digestive structure^expanded segment of esophagus|esophageal pouch;temporarily stores food|storage before stomach^function=temporary food storage
avian proventriculus^^avian digestive structure^glandular stomach region|secretory stomach before gizzard;produces digestive secretions|chemical digestion^function=secrete gastric digestive fluid
avian gizzard^^avian digestive structure^thick walled muscular stomach|muscular ventriculus;mechanically grinds food|physical food processing^function=mechanical food grinding
cloaca^^comparative anatomical structure^shared terminal chamber|common posterior opening;receives digestive urinary and reproductive tracts|common tract outlet^function=common digestive urinary and reproductive outlet
amniotic egg^^vertebrate reproductive structure^extraembryonic amnion surrounds embryo|amniotic protective membranes;allows development in protected aqueous environment|embryo enclosed in fluid^component=amnion;component=chorion
amnion^^extraembryonic membrane^membrane directly surrounding embryo|fluid-filled sac around fetus;amniotic fluid cushions developing organism|protective fluid enclosure^function=embryo cushioning
chorion^^extraembryonic membrane^outer fetal membrane|surrounds other embryonic membranes;contributes to gas exchange or fetal placenta|outer exchange membrane^function=exchange at fetal interface
allantois^^extraembryonic membrane^outgrowth of embryonic hindgut|hindgut associated sac;stores nitrogenous waste or contributes to placental vessels|extraembryonic vascular association^characteristic=hindgut outgrowth
yolk sac^^extraembryonic membrane^membrane associated with yolk|encloses nutritional yolk;transfers nutrients or supports early embryonic hematopoiesis|early extraembryonic nutrient function^function=early nutrient transfer
viviparity^^animal reproductive pattern^embryos develop within maternal body|internal gestation;live young delivered|offspring born alive^characteristic=live birth
oviparity^^animal reproductive pattern^female deposits eggs|eggs laid outside body;embryonic development continues in egg outside parent|external egg development^characteristic=egg laying
ovoviviparity^^animal reproductive pattern^eggs retained inside parental body|internal egg retention;embryos primarily nourished by yolk until hatching|internal hatching with yolk nutrition^characteristic=internal egg retention
ectothermy^^animal thermoregulatory pattern^body temperature largely affected by environmental heat|external heat dependence;behavioral thermoregulation important|heat obtained mainly from surroundings^characteristic=external heat dependence
endothermy^^animal thermoregulatory pattern^metabolic heat maintains body warmth|internal heat production;physiological thermoregulation controls temperature|endogenous heat source^characteristic=metabolic heat production
homeothermy^^animal thermoregulatory pattern^relatively stable body temperature|body temperature maintained in narrow range;independent of short term environmental fluctuations|small daily temperature variation^characteristic=stable body temperature
poikilothermy^^animal thermoregulatory pattern^body temperature varies substantially|variable body temperature;often tracks changing ambient conditions|broad temporal temperature variation^characteristic=variable body temperature
countercurrent heat exchange^^physiological principle^warm outgoing and cooler incoming fluids pass in opposite directions|opposing adjacent blood streams;transfers heat before environmental loss|heat conserved across paired vessels^function=reduce heat loss
torpor^^animal physiological state^temporary metabolic rate reduction|short-term controlled metabolic suppression;body temperature and energy expenditure often decrease|temporary hypometabolic state^function=conserve energy
hibernation^^animal seasonal strategy^prolonged seasonal torpor|repeated or sustained winter metabolic depression;energy expenditure greatly reduced|overwinter energy conservation^function=conserve energy during winter
estivation^^animal seasonal strategy^dormancy during hot dry period|metabolic suppression in arid season;reduces water and energy expenditure|survives heat or drought^function=conserve water and energy
""")
infer=G.infer
