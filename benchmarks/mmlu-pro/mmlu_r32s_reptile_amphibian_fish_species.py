# SPDX-License-Identifier: Apache-2.0
"""Taxonomic identity with explicitly distinguished biological traits."""
from mmlu_r30s_common import make_graph
G=make_graph("reptile_amphibian_fish_species_r32","""
green sea turtle^^vertebrate species^scientific name Chelonia mydas;adult largely herbivorous marine turtle^characteristic=scientific name Chelonia mydas;characteristic=adult largely herbivorous marine turtle
loggerhead turtle^^vertebrate species^scientific name Caretta caretta;marine turtle with robust large head^characteristic=scientific name Caretta caretta;characteristic=marine turtle with robust large head
leatherback turtle^^vertebrate species^scientific name Dermochelys coriacea;marine turtle with leathery ridged shell^characteristic=scientific name Dermochelys coriacea;characteristic=marine turtle with leathery ridged shell
hawksbill turtle^^vertebrate species^scientific name Eretmochelys imbricata;reef sea turtle with hooked beak^characteristic=scientific name Eretmochelys imbricata;characteristic=reef sea turtle with hooked beak
Galapagos marine iguana^^vertebrate species^scientific name Amblyrhynchus cristatus;marine alga feeding lizard^characteristic=scientific name Amblyrhynchus cristatus;characteristic=marine alga feeding lizard
green iguana^^vertebrate species^scientific name Iguana iguana;large arboreal herbivorous American lizard^characteristic=scientific name Iguana iguana;characteristic=large arboreal herbivorous American lizard
Komodo dragon^^vertebrate species^scientific name Varanus komodoensis;largest living lizard^characteristic=scientific name Varanus komodoensis;characteristic=largest living lizard
tuatara^^vertebrate species^scientific name Sphenodon punctatus;New Zealand rhynchocephalian^characteristic=scientific name Sphenodon punctatus;characteristic=New Zealand rhynchocephalian
American alligator^^vertebrate species^scientific name Alligator mississippiensis;broad snouted southeastern North American crocodilian^characteristic=scientific name Alligator mississippiensis;characteristic=broad snouted southeastern North American crocodilian
saltwater crocodile^^vertebrate species^scientific name Crocodylus porosus;large Indo Pacific estuarine crocodilian^characteristic=scientific name Crocodylus porosus;characteristic=large Indo Pacific estuarine crocodilian
Nile crocodile^^vertebrate species^scientific name Crocodylus niloticus;large African freshwater crocodilian^characteristic=scientific name Crocodylus niloticus;characteristic=large African freshwater crocodilian
gharial^^vertebrate species^scientific name Gavialis gangeticus;Indian subcontinent narrow snouted crocodilian^characteristic=scientific name Gavialis gangeticus;characteristic=Indian subcontinent narrow snouted crocodilian
ball python^^vertebrate species^scientific name Python regius;African python that coils defensively^characteristic=scientific name Python regius;characteristic=African python that coils defensively
reticulated python^^vertebrate species^scientific name Malayopython reticulatus;long Southeast Asian constrictor^characteristic=scientific name Malayopython reticulatus;characteristic=long Southeast Asian constrictor
corn snake^^vertebrate species^scientific name Pantherophis guttatus;North American ratsnake with orange patterned body^characteristic=scientific name Pantherophis guttatus;characteristic=North American ratsnake with orange patterned body
axolotl^^vertebrate species^scientific name Ambystoma mexicanum;aquatic paedomorphic salamander with external gills^characteristic=scientific name Ambystoma mexicanum;characteristic=aquatic paedomorphic salamander with external gills
fire salamander^^vertebrate species^scientific name Salamandra salamandra;European black yellow terrestrial salamander^characteristic=scientific name Salamandra salamandra;characteristic=European black yellow terrestrial salamander
Japanese giant salamander^^vertebrate species^scientific name Andrias japonicus;large fully aquatic Japanese salamander^characteristic=scientific name Andrias japonicus;characteristic=large fully aquatic Japanese salamander
African clawed frog^^vertebrate species^scientific name Xenopus laevis;aquatic pipid amphibian used in developmental research^characteristic=scientific name Xenopus laevis;characteristic=aquatic pipid amphibian used in developmental research
common frog^^vertebrate species^scientific name Rana temporaria;widespread European ranid frog^characteristic=scientific name Rana temporaria;characteristic=widespread European ranid frog
American bullfrog^^vertebrate species^scientific name Lithobates catesbeianus;large North American aquatic frog^characteristic=scientific name Lithobates catesbeianus;characteristic=large North American aquatic frog
cane toad^^vertebrate species^scientific name Rhinella marina;large terrestrial bufonid from tropical America^characteristic=scientific name Rhinella marina;characteristic=large terrestrial bufonid from tropical America
coelacanth^^vertebrate species^scientific name Latimeria chalumnae;lobe finned deep marine fish^characteristic=scientific name Latimeria chalumnae;characteristic=lobe finned deep marine fish
Australian lungfish^^vertebrate species^scientific name Neoceratodus forsteri;Australian freshwater air breathing sarcopterygian^characteristic=scientific name Neoceratodus forsteri;characteristic=Australian freshwater air breathing sarcopterygian
Atlantic salmon^^vertebrate species^scientific name Salmo salar;anadromous North Atlantic salmonid^characteristic=scientific name Salmo salar;characteristic=anadromous North Atlantic salmonid
rainbow trout^^vertebrate species^scientific name Oncorhynchus mykiss;Pacific basin salmonid with pink lateral stripe^characteristic=scientific name Oncorhynchus mykiss;characteristic=Pacific basin salmonid with pink lateral stripe
zebrafish^^vertebrate species^scientific name Danio rerio;striped freshwater teleost developmental model^characteristic=scientific name Danio rerio;characteristic=striped freshwater teleost developmental model
common carp^^vertebrate species^scientific name Cyprinus carpio;large freshwater cyprinid native to Eurasia^characteristic=scientific name Cyprinus carpio;characteristic=large freshwater cyprinid native to Eurasia
goldfish^^vertebrate species^scientific name Carassius auratus;domesticated East Asian cyprinid^characteristic=scientific name Carassius auratus;characteristic=domesticated East Asian cyprinid
Atlantic cod^^vertebrate species^scientific name Gadus morhua;North Atlantic demersal gadid fish^characteristic=scientific name Gadus morhua;characteristic=North Atlantic demersal gadid fish
Atlantic herring^^vertebrate species^scientific name Clupea harengus;schooling North Atlantic pelagic fish^characteristic=scientific name Clupea harengus;characteristic=schooling North Atlantic pelagic fish
Atlantic bluefin tuna^^vertebrate species^scientific name Thunnus thynnus;large partially endothermic Atlantic tuna^characteristic=scientific name Thunnus thynnus;characteristic=large partially endothermic Atlantic tuna
great white shark^^vertebrate species^scientific name Carcharodon carcharias;large lamnid predatory shark^characteristic=scientific name Carcharodon carcharias;characteristic=large lamnid predatory shark
whale shark^^vertebrate species^scientific name Rhincodon typus;largest living fish and filter feeder^characteristic=scientific name Rhincodon typus;characteristic=largest living fish and filter feeder
basking shark^^vertebrate species^scientific name Cetorhinus maximus;large temperate pelagic filter feeding shark^characteristic=scientific name Cetorhinus maximus;characteristic=large temperate pelagic filter feeding shark
tiger shark^^vertebrate species^scientific name Galeocerdo cuvier;large requiem shark with juvenile vertical stripes^characteristic=scientific name Galeocerdo cuvier;characteristic=large requiem shark with juvenile vertical stripes
ocean sunfish^^vertebrate species^scientific name Mola mola;large laterally compressed pelagic teleost^characteristic=scientific name Mola mola;characteristic=large laterally compressed pelagic teleost
common seahorse^^vertebrate species^scientific name Hippocampus hippocampus;upright pipefish relative with male brood pouch^characteristic=scientific name Hippocampus hippocampus;characteristic=upright pipefish relative with male brood pouch
European eel^^vertebrate species^scientific name Anguilla anguilla;catadromous eel spawning in Sargasso Sea^characteristic=scientific name Anguilla anguilla;characteristic=catadromous eel spawning in Sargasso Sea
electric eel^^vertebrate species^scientific name Electrophorus electricus;South American electric knifefish^characteristic=scientific name Electrophorus electricus;characteristic=South American electric knifefish
Atlantic halibut^^vertebrate species^scientific name Hippoglossus hippoglossus;large North Atlantic flatfish^characteristic=scientific name Hippoglossus hippoglossus;characteristic=large North Atlantic flatfish
mudskipper species^^vertebrate species^scientific name Periophthalmus barbarus;amphibious West African goby^characteristic=scientific name Periophthalmus barbarus;characteristic=amphibious West African goby
giant manta ray^^vertebrate species^scientific name Mobula birostris;large oceanic filter feeding mobulid^characteristic=scientific name Mobula birostris;characteristic=large oceanic filter feeding mobulid
smalltooth sawfish^^vertebrate species^scientific name Pristis pectinata;ray with elongated toothed rostrum^characteristic=scientific name Pristis pectinata;characteristic=ray with elongated toothed rostrum
""")
infer=G.infer
