# SPDX-License-Identifier: Apache-2.0
"""Taxonomic identity with explicitly distinguished biological traits."""
from mmlu_r30s_common import make_graph
G=make_graph("bird_species_r32","""
common ostrich^^bird species^scientific name Struthio camelus;large flightless African ratite^characteristic=scientific name Struthio camelus;characteristic=large flightless African ratite
emu^^bird species^scientific name Dromaius novaehollandiae;large flightless Australian ratite^characteristic=scientific name Dromaius novaehollandiae;characteristic=large flightless Australian ratite
southern cassowary^^bird species^scientific name Casuarius casuarius;forest ratite with casque^characteristic=scientific name Casuarius casuarius;characteristic=forest ratite with casque
greater rhea^^bird species^scientific name Rhea americana;large flightless South American ratite^characteristic=scientific name Rhea americana;characteristic=large flightless South American ratite
emperor penguin^^bird species^scientific name Aptenodytes forsteri;largest penguin breeding on Antarctic ice^characteristic=scientific name Aptenodytes forsteri;characteristic=largest penguin breeding on Antarctic ice
king penguin^^bird species^scientific name Aptenodytes patagonicus;large subantarctic penguin with orange neck patches^characteristic=scientific name Aptenodytes patagonicus;characteristic=large subantarctic penguin with orange neck patches
Adelie penguin^^bird species^scientific name Pygoscelis adeliae;Antarctic penguin with white eye ring^characteristic=scientific name Pygoscelis adeliae;characteristic=Antarctic penguin with white eye ring
African penguin^^bird species^scientific name Spheniscus demersus;penguin native to southwestern African coast^characteristic=scientific name Spheniscus demersus;characteristic=penguin native to southwestern African coast
wandering albatross^^bird species^scientific name Diomedea exulans;large pelagic bird with exceptional wingspan^characteristic=scientific name Diomedea exulans;characteristic=large pelagic bird with exceptional wingspan
northern gannet^^bird species^scientific name Morus bassanus;North Atlantic plunge diving seabird^characteristic=scientific name Morus bassanus;characteristic=North Atlantic plunge diving seabird
great cormorant^^bird species^scientific name Phalacrocorax carbo;widespread piscivorous diving bird^characteristic=scientific name Phalacrocorax carbo;characteristic=widespread piscivorous diving bird
brown pelican^^bird species^scientific name Pelecanus occidentalis;American pelican that plunge dives for fish^characteristic=scientific name Pelecanus occidentalis;characteristic=American pelican that plunge dives for fish
bald eagle^^bird species^scientific name Haliaeetus leucocephalus;North American eagle with adult white head^characteristic=scientific name Haliaeetus leucocephalus;characteristic=North American eagle with adult white head
golden eagle^^bird species^scientific name Aquila chrysaetos;large Holarctic eagle with golden nape^characteristic=scientific name Aquila chrysaetos;characteristic=large Holarctic eagle with golden nape
osprey^^bird species^scientific name Pandion haliaetus;specialized fish catching raptor^characteristic=scientific name Pandion haliaetus;characteristic=specialized fish catching raptor
peregrine falcon^^bird species^scientific name Falco peregrinus;widespread raptor with rapid hunting stoop^characteristic=scientific name Falco peregrinus;characteristic=widespread raptor with rapid hunting stoop
common kestrel^^bird species^scientific name Falco tinnunculus;small Eurasian falcon often hovering^characteristic=scientific name Falco tinnunculus;characteristic=small Eurasian falcon often hovering
barn owl^^bird species^scientific name Tyto alba;owl with heart shaped pale facial disc^characteristic=scientific name Tyto alba;characteristic=owl with heart shaped pale facial disc
great horned owl^^bird species^scientific name Bubo virginianus;large American owl with feather tufts^characteristic=scientific name Bubo virginianus;characteristic=large American owl with feather tufts
snowy owl^^bird species^scientific name Bubo scandiacus;large owl adapted to Arctic tundra^characteristic=scientific name Bubo scandiacus;characteristic=large owl adapted to Arctic tundra
rock pigeon^^bird species^scientific name Columba livia;wild ancestor of domestic pigeon^characteristic=scientific name Columba livia;characteristic=wild ancestor of domestic pigeon
mourning dove^^bird species^scientific name Zenaida macroura;North American dove with pointed tail^characteristic=scientific name Zenaida macroura;characteristic=North American dove with pointed tail
mallard^^bird species^scientific name Anas platyrhynchos;dabbling duck ancestral to most domestic ducks^characteristic=scientific name Anas platyrhynchos;characteristic=dabbling duck ancestral to most domestic ducks
mute swan^^bird species^scientific name Cygnus olor;large Eurasian swan with orange bill and black knob^characteristic=scientific name Cygnus olor;characteristic=large Eurasian swan with orange bill and black knob
Canada goose^^bird species^scientific name Branta canadensis;North American goose with white chinstrap^characteristic=scientific name Branta canadensis;characteristic=North American goose with white chinstrap
wild turkey^^bird species^scientific name Meleagris gallopavo;large North American galliform^characteristic=scientific name Meleagris gallopavo;characteristic=large North American galliform
red junglefowl^^bird species^scientific name Gallus gallus;principal wild ancestor of domestic chickens^characteristic=scientific name Gallus gallus;characteristic=principal wild ancestor of domestic chickens
Indian peafowl^^bird species^scientific name Pavo cristatus;Asian galliform with male ornamental train^characteristic=scientific name Pavo cristatus;characteristic=Asian galliform with male ornamental train
common pheasant^^bird species^scientific name Phasianus colchicus;long tailed Eurasian galliform^characteristic=scientific name Phasianus colchicus;characteristic=long tailed Eurasian galliform
blue and yellow macaw^^bird species^scientific name Ara ararauna;South American large parrot with blue upperparts^characteristic=scientific name Ara ararauna;characteristic=South American large parrot with blue upperparts
budgerigar^^bird species^scientific name Melopsittacus undulatus;small Australian grassland parrot^characteristic=scientific name Melopsittacus undulatus;characteristic=small Australian grassland parrot
African grey parrot^^bird species^scientific name Psittacus erithacus;African grey parrot with red tail^characteristic=scientific name Psittacus erithacus;characteristic=African grey parrot with red tail
common raven^^bird species^scientific name Corvus corax;large widespread Northern Hemisphere corvid^characteristic=scientific name Corvus corax;characteristic=large widespread Northern Hemisphere corvid
American crow^^bird species^scientific name Corvus brachyrhynchos;North American social corvid^characteristic=scientific name Corvus brachyrhynchos;characteristic=North American social corvid
Eurasian magpie^^bird species^scientific name Pica pica;black white corvid with long tail^characteristic=scientific name Pica pica;characteristic=black white corvid with long tail
house sparrow^^bird species^scientific name Passer domesticus;commensal passerine with sexual dimorphism^characteristic=scientific name Passer domesticus;characteristic=commensal passerine with sexual dimorphism
European starling^^bird species^scientific name Sturnus vulgaris;gregarious iridescent omnivorous passerine^characteristic=scientific name Sturnus vulgaris;characteristic=gregarious iridescent omnivorous passerine
zebra finch^^bird species^scientific name Taeniopygia guttata;Australian estrildid laboratory model^characteristic=scientific name Taeniopygia guttata;characteristic=Australian estrildid laboratory model
barn swallow^^bird species^scientific name Hirundo rustica;widespread aerial insectivore with forked tail^characteristic=scientific name Hirundo rustica;characteristic=widespread aerial insectivore with forked tail
common cuckoo^^bird species^scientific name Cuculus canorus;Eurasian brood parasitic bird^characteristic=scientific name Cuculus canorus;characteristic=Eurasian brood parasitic bird
great spotted woodpecker^^bird species^scientific name Dendrocopos major;black white woodland excavating bird^characteristic=scientific name Dendrocopos major;characteristic=black white woodland excavating bird
common kingfisher^^bird species^scientific name Alcedo atthis;small Eurasian blue orange piscivore^characteristic=scientific name Alcedo atthis;characteristic=small Eurasian blue orange piscivore
greater flamingo^^bird species^scientific name Phoenicopterus roseus;large filter feeding wader with pink coloration^characteristic=scientific name Phoenicopterus roseus;characteristic=large filter feeding wader with pink coloration
whooping crane^^bird species^scientific name Grus americana;tall endangered North American white crane^characteristic=scientific name Grus americana;characteristic=tall endangered North American white crane
Atlantic puffin^^bird species^scientific name Fratercula arctica;North Atlantic auk with colorful breeding bill^characteristic=scientific name Fratercula arctica;characteristic=North Atlantic auk with colorful breeding bill
""")
infer=G.infer
