# SPDX-License-Identifier: Apache-2.0
"""Historical buildings, archaeological sites and geographical landmarks."""
from mmlu_knowledge_relations import KnowledgeGraph,entity_rows
G=KnowledgeGraph("r31h_world_heritage",(),entity_rows("""
abu simbel~~location=egypt;era=new kingdom
karnak~~location=egypt;era=ancient egypt
philae temple~~location=egypt;era=ptolemaic egypt
step pyramid of djoser~~location=egypt;era=old kingdom
valley of the kings~~location=egypt;era=new kingdom
temple of edfu~~location=egypt;era=ptolemaic egypt
meroe pyramids~~location=sudan;era=kingdom of kush
axum stelae~~location=ethiopia;era=aksumite kingdom
kilwa kisiwani~~location=tanzania;era=swahili city-states
khami ruins~~location=zimbabwe;era=kingdom of butua
leptis magna~~location=libya;era=roman empire
cyrene~~location=libya;era=ancient greece
el jem amphitheatre~~location=tunisia;era=roman empire
dougga~~location=tunisia;era=roman north africa
timgad~~location=algeria;era=roman empire
volubilis~~location=morocco;era=roman empire
sanchi great stupa~~location=india;domain=buddhism
khajuraho temples~~location=india;era=chandela dynasty
brihadisvara temple~~location=india;era=chola dynasty
konark sun temple~~location=india;era=eastern ganga dynasty
mahabalipuram monuments~~location=india;era=pallava dynasty
hampi~~location=india;era=vijayanagara empire
pattadakal~~location=india;era=chalukya dynasty
fatehpur sikri~~location=india;era=mughal empire
sigiriya~~location=sri lanka
polonnaruwa~~location=sri lanka
anuradhapura~~location=sri lanka;domain=buddhism
boudhanath stupa~~location=nepal;domain=buddhism
takht-i-bahi~~location=pakistan;domain=buddhism
taxila~~location=pakistan
shwedagon pagoda~~location=myanmar;domain=buddhism
prambanan~~location=indonesia;domain=hinduism
my son sanctuary~~location=vietnam;era=champa kingdom
imperial city of hue~~location=vietnam;era=nguyen dynasty
wat phou~~location=laos;era=khmer empire
banteay srei~~location=cambodia;era=khmer empire
bayon temple~~location=cambodia;era=khmer empire
sukhothai historical park~~location=thailand;era=sukhothai kingdom
ayutthaya historical park~~location=thailand;era=ayutthaya kingdom
ban chiang~~location=thailand
mogao caves~~location=china;domain=buddhism
yungang grottoes~~location=china;era=northern wei dynasty
longmen grottoes~~location=china;domain=buddhism
leshan giant buddha~~location=china;era=tang dynasty
dazu rock carvings~~location=china;domain=buddhism
potala palace~~location=tibet|china;domain=tibetan buddhism
chengde mountain resort~~location=china;era=qing dynasty
old town of lijiang~~location=china
horyuji~~location=japan;domain=buddhism
todaiji~~location=japan;era=nara period
kinkakuji~~location=japan;era=muromachi period
byodoin~~location=japan;era=heian period
himeji castle~~location=japan
itsukushima shrine~~location=japan;domain=shinto
seokguram grotto~~location=south korea;era=unified silla
bulguksa~~location=south korea;era=unified silla
jongmyo shrine~~location=south korea;era=joseon dynasty
hwaseong fortress~~location=south korea;era=joseon dynasty
gyeongju historic areas~~location=south korea;era=silla kingdom
royal tombs of goguryeo~~location=north korea;era=goguryeo kingdom
samarkand registan~~location=uzbekistan;era=timurid period
poi kalon~~location=uzbekistan
merv~~location=turkmenistan
mausoleum of khoja ahmed yasawi~~location=kazakhstan;era=timurid period
sulaiman-too mountain~~location=kyrgyzstan
gobekli tepe~~location=turkey;era=pre-pottery neolithic
catalhoyuk~~location=turkey;era=neolithic
nemrut dag~~location=turkey;era=kingdom of commagene
ephesus~~location=turkey;era=ancient greek|roman
hattusa~~location=turkey;era=hittite empire
pasargadae~~location=iran;era=achaemenid empire
persepolis~~location=iran;era=achaemenid empire
chogha zanbil~~location=iran;era=elamite civilization
naqsh-e rostam~~location=iran;era=achaemenid empire|sasanian empire
palmyra~~location=syria;era=roman empire
baalbek~~location=lebanon;era=roman empire
jerash~~location=jordan;era=roman empire
madain saleh~hegra~location=saudi arabia;era=nabataean kingdom
al ula old town~~location=saudi arabia
dilmun burial mounds~~location=bahrain;era=dilmun civilization
ur ziggurat~~location=iraq;era=third dynasty of ur
hanging gardens of babylon~~domain=seven wonders of ancient world
caral~~location=peru;era=norte chico civilization
huaca del sol~~location=peru;era=moche civilization
chan chan~~location=peru;era=chimu civilization
chavin de huantar~~location=peru;era=chavin culture
nazca lines~~location=peru;era=nazca culture
san agustin archaeological park~~location=colombia
copan~~location=honduras;era=maya civilization
uxmal~~location=mexico;era=maya civilization
monte alban~~location=mexico;era=zapotec civilization
el tajin~~location=mexico;era=classic veracruz culture
tula~~location=mexico;era=toltec civilization
cahokia~~location=united states;era=mississippian culture
chaco canyon~~location=united states;era=ancestral puebloan culture
mesa verde~~location=united states;era=ancestral puebloan culture
nan madol~~location=micronesia
rapa nui national park~~location=chile
tongariro national park~~location=new zealand
uluru~~location=australia
kakadu national park~~location=australia
budj bim~~location=australia
"""))
infer=G.infer
