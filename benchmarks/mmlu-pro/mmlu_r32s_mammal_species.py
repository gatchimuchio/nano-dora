# SPDX-License-Identifier: Apache-2.0
"""Taxonomic identity with explicitly distinguished biological traits."""
from mmlu_r30s_common import make_graph
G=make_graph("mammal_species_r32","""
human^^mammal species^scientific name Homo sapiens;extant bipedal hominin^characteristic=scientific name Homo sapiens;characteristic=extant bipedal hominin
chimpanzee^^mammal species^scientific name Pan troglodytes;great ape native to equatorial Africa^characteristic=scientific name Pan troglodytes;characteristic=great ape native to equatorial Africa
bonobo^^mammal species^scientific name Pan paniscus;great ape south of Congo River^characteristic=scientific name Pan paniscus;characteristic=great ape south of Congo River
western gorilla^^mammal species^scientific name Gorilla gorilla;western African great ape^characteristic=scientific name Gorilla gorilla;characteristic=western African great ape
eastern gorilla^^mammal species^scientific name Gorilla beringei;eastern African great ape^characteristic=scientific name Gorilla beringei;characteristic=eastern African great ape
Sumatran orangutan^^mammal species^scientific name Pongo abelii;great ape native to northern Sumatra^characteristic=scientific name Pongo abelii;characteristic=great ape native to northern Sumatra
Bornean orangutan^^mammal species^scientific name Pongo pygmaeus;great ape native to Borneo^characteristic=scientific name Pongo pygmaeus;characteristic=great ape native to Borneo
lion^^mammal species^scientific name Panthera leo;social big cat with adult male mane^characteristic=scientific name Panthera leo;characteristic=social big cat with adult male mane
tiger^^mammal species^scientific name Panthera tigris;striped large Asian cat^characteristic=scientific name Panthera tigris;characteristic=striped large Asian cat
leopard^^mammal species^scientific name Panthera pardus;rosette spotted large African and Asian cat^characteristic=scientific name Panthera pardus;characteristic=rosette spotted large African and Asian cat
jaguar^^mammal species^scientific name Panthera onca;large rosette spotted American cat^characteristic=scientific name Panthera onca;characteristic=large rosette spotted American cat
snow leopard^^mammal species^scientific name Panthera uncia;high altitude Asian mountain cat^characteristic=scientific name Panthera uncia;characteristic=high altitude Asian mountain cat
cheetah^^mammal species^scientific name Acinonyx jubatus;cursorial spotted cat with nonfully retractile claws^characteristic=scientific name Acinonyx jubatus;characteristic=cursorial spotted cat with nonfully retractile claws
cougar^^mammal species^scientific name Puma concolor;large typically uniform colored American cat^characteristic=scientific name Puma concolor;characteristic=large typically uniform colored American cat
domestic cat^^mammal species^scientific name Felis catus;domesticated small felid^characteristic=scientific name Felis catus;characteristic=domesticated small felid
gray wolf^^mammal species^scientific name Canis lupus;social pack living canid^characteristic=scientific name Canis lupus;characteristic=social pack living canid
coyote^^mammal species^scientific name Canis latrans;medium sized North American canid^characteristic=scientific name Canis latrans;characteristic=medium sized North American canid
red fox^^mammal species^scientific name Vulpes vulpes;large widespread true fox^characteristic=scientific name Vulpes vulpes;characteristic=large widespread true fox
arctic fox^^mammal species^scientific name Vulpes lagopus;tundra fox with seasonal coat changes^characteristic=scientific name Vulpes lagopus;characteristic=tundra fox with seasonal coat changes
raccoon^^mammal species^scientific name Procyon lotor;North American procyonid with facial mask^characteristic=scientific name Procyon lotor;characteristic=North American procyonid with facial mask
giant panda^^mammal species^scientific name Ailuropoda melanoleuca;bamboo feeding black white bear^characteristic=scientific name Ailuropoda melanoleuca;characteristic=bamboo feeding black white bear
polar bear^^mammal species^scientific name Ursus maritimus;marine adapted Arctic bear^characteristic=scientific name Ursus maritimus;characteristic=marine adapted Arctic bear
brown bear^^mammal species^scientific name Ursus arctos;large widespread Holarctic bear^characteristic=scientific name Ursus arctos;characteristic=large widespread Holarctic bear
American black bear^^mammal species^scientific name Ursus americanus;North American bear usually smaller than brown bear^characteristic=scientific name Ursus americanus;characteristic=North American bear usually smaller than brown bear
sea otter^^mammal species^scientific name Enhydra lutris;marine mustelid with extremely dense fur^characteristic=scientific name Enhydra lutris;characteristic=marine mustelid with extremely dense fur
European rabbit^^mammal species^scientific name Oryctolagus cuniculus;burrow dwelling lagomorph ancestral to domestic rabbit^characteristic=scientific name Oryctolagus cuniculus;characteristic=burrow dwelling lagomorph ancestral to domestic rabbit
house mouse^^mammal species^scientific name Mus musculus;small cosmopolitan commensal rodent^characteristic=scientific name Mus musculus;characteristic=small cosmopolitan commensal rodent
brown rat^^mammal species^scientific name Rattus norvegicus;large cosmopolitan commensal rat^characteristic=scientific name Rattus norvegicus;characteristic=large cosmopolitan commensal rat
capybara^^mammal species^scientific name Hydrochoerus hydrochaeris;largest living rodent^characteristic=scientific name Hydrochoerus hydrochaeris;characteristic=largest living rodent
North American beaver^^mammal species^scientific name Castor canadensis;North American aquatic dam building rodent^characteristic=scientific name Castor canadensis;characteristic=North American aquatic dam building rodent
red kangaroo^^mammal species^scientific name Osphranter rufus;largest living marsupial^characteristic=scientific name Osphranter rufus;characteristic=largest living marsupial
koala^^mammal species^scientific name Phascolarctos cinereus;arboreal Australian eucalyptus feeding marsupial^characteristic=scientific name Phascolarctos cinereus;characteristic=arboreal Australian eucalyptus feeding marsupial
Tasmanian devil^^mammal species^scientific name Sarcophilus harrisii;carnivorous Tasmanian marsupial^characteristic=scientific name Sarcophilus harrisii;characteristic=carnivorous Tasmanian marsupial
platypus^^mammal species^scientific name Ornithorhynchus anatinus;duck billed aquatic monotreme^characteristic=scientific name Ornithorhynchus anatinus;characteristic=duck billed aquatic monotreme
short beaked echidna^^mammal species^scientific name Tachyglossus aculeatus;spiny ant eating monotreme^characteristic=scientific name Tachyglossus aculeatus;characteristic=spiny ant eating monotreme
African bush elephant^^mammal species^scientific name Loxodonta africana;largest living land mammal^characteristic=scientific name Loxodonta africana;characteristic=largest living land mammal
Asian elephant^^mammal species^scientific name Elephas maximus;extant Asian elephant lineage^characteristic=scientific name Elephas maximus;characteristic=extant Asian elephant lineage
white rhinoceros^^mammal species^scientific name Ceratotherium simum;broad lipped grazing African rhinoceros^characteristic=scientific name Ceratotherium simum;characteristic=broad lipped grazing African rhinoceros
black rhinoceros^^mammal species^scientific name Diceros bicornis;prehensile lipped browsing African rhinoceros^characteristic=scientific name Diceros bicornis;characteristic=prehensile lipped browsing African rhinoceros
common hippopotamus^^mammal species^scientific name Hippopotamus amphibius;large amphibious African even toed ungulate^characteristic=scientific name Hippopotamus amphibius;characteristic=large amphibious African even toed ungulate
wild boar^^mammal species^scientific name Sus scrofa;Eurasian pig ancestral to domestic swine^characteristic=scientific name Sus scrofa;characteristic=Eurasian pig ancestral to domestic swine
blue whale^^mammal species^scientific name Balaenoptera musculus;largest living animal^characteristic=scientific name Balaenoptera musculus;characteristic=largest living animal
humpback whale^^mammal species^scientific name Megaptera novaeangliae;baleen whale with long pectoral flippers^characteristic=scientific name Megaptera novaeangliae;characteristic=baleen whale with long pectoral flippers
sperm whale^^mammal species^scientific name Physeter macrocephalus;largest toothed whale^characteristic=scientific name Physeter macrocephalus;characteristic=largest toothed whale
orca^^mammal species^scientific name Orcinus orca;large black white oceanic dolphin^characteristic=scientific name Orcinus orca;characteristic=large black white oceanic dolphin
common bottlenose dolphin^^mammal species^scientific name Tursiops truncatus;coastal dolphin with prominent rostrum^characteristic=scientific name Tursiops truncatus;characteristic=coastal dolphin with prominent rostrum
harbor seal^^mammal species^scientific name Phoca vitulina;widespread temperate northern true seal^characteristic=scientific name Phoca vitulina;characteristic=widespread temperate northern true seal
walrus^^mammal species^scientific name Odobenus rosmarus;Arctic pinniped with tusks^characteristic=scientific name Odobenus rosmarus;characteristic=Arctic pinniped with tusks
""")
infer=G.infer
