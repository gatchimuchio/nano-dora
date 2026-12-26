# SPDX-License-Identifier: Apache-2.0
"""Taxonomic identity with explicitly distinguished biological traits."""
from mmlu_r30s_common import make_graph
G=make_graph("plant_crop_model_species_r32","""
Arabidopsis^^plant species^scientific name Arabidopsis thaliana;small brassicaceous plant genetic model^characteristic=scientific name Arabidopsis thaliana;characteristic=small brassicaceous plant genetic model
rice^^plant species^scientific name Oryza sativa;Asian domesticated cereal^characteristic=scientific name Oryza sativa;characteristic=Asian domesticated cereal
maize^^plant species^scientific name Zea mays;American domesticated cereal with c4 photosynthesis^characteristic=scientific name Zea mays;characteristic=American domesticated cereal with c4 photosynthesis
bread wheat^^plant species^scientific name Triticum aestivum;hexaploid staple cereal^characteristic=scientific name Triticum aestivum;characteristic=hexaploid staple cereal
durum wheat^^plant species^scientific name Triticum durum;tetraploid wheat used for semolina^characteristic=scientific name Triticum durum;characteristic=tetraploid wheat used for semolina
barley^^plant species^scientific name Hordeum vulgare;temperate cereal commonly malted^characteristic=scientific name Hordeum vulgare;characteristic=temperate cereal commonly malted
rye^^plant species^scientific name Secale cereale;temperate cereal tolerant of poor soils^characteristic=scientific name Secale cereale;characteristic=temperate cereal tolerant of poor soils
oat^^plant species^scientific name Avena sativa;temperate cereal with bran rich grain^characteristic=scientific name Avena sativa;characteristic=temperate cereal with bran rich grain
sorghum^^plant species^scientific name Sorghum bicolor;drought tolerant c4 grain crop^characteristic=scientific name Sorghum bicolor;characteristic=drought tolerant c4 grain crop
pearl millet^^plant species^scientific name Cenchrus americanus;drought adapted African cereal^characteristic=scientific name Cenchrus americanus;characteristic=drought adapted African cereal
foxtail millet^^plant species^scientific name Setaria italica;small seeded Asian c4 cereal^characteristic=scientific name Setaria italica;characteristic=small seeded Asian c4 cereal
sugarcane^^plant species^scientific name Saccharum officinarum;tropical grass cultivated for sugary stems^characteristic=scientific name Saccharum officinarum;characteristic=tropical grass cultivated for sugary stems
sugar beet^^plant species^scientific name Beta vulgaris;root crop cultivated for sucrose^characteristic=scientific name Beta vulgaris;characteristic=root crop cultivated for sucrose
potato^^plant species^scientific name Solanum tuberosum;Andean crop cultivated for tubers^characteristic=scientific name Solanum tuberosum;characteristic=Andean crop cultivated for tubers
tomato^^plant species^scientific name Solanum lycopersicum;American nightshade cultivated for fleshy berries^characteristic=scientific name Solanum lycopersicum;characteristic=American nightshade cultivated for fleshy berries
eggplant^^plant species^scientific name Solanum melongena;nightshade cultivated for edible fruit^characteristic=scientific name Solanum melongena;characteristic=nightshade cultivated for edible fruit
tobacco^^plant species^scientific name Nicotiana tabacum;cultivated nightshade with large leaves^characteristic=scientific name Nicotiana tabacum;characteristic=cultivated nightshade with large leaves
pepper plant^^plant species^scientific name Capsicum annuum;nightshade producing many sweet and hot pepper cultivars^characteristic=scientific name Capsicum annuum;characteristic=nightshade producing many sweet and hot pepper cultivars
soybean^^plant species^scientific name Glycine max;Asian oilseed legume^characteristic=scientific name Glycine max;characteristic=Asian oilseed legume
garden pea^^plant species^scientific name Pisum sativum;legume used in Mendelian experiments^characteristic=scientific name Pisum sativum;characteristic=legume used in Mendelian experiments
common bean^^plant species^scientific name Phaseolus vulgaris;American domesticated pulse crop^characteristic=scientific name Phaseolus vulgaris;characteristic=American domesticated pulse crop
chickpea^^plant species^scientific name Cicer arietinum;Southwest Asian domesticated pulse^characteristic=scientific name Cicer arietinum;characteristic=Southwest Asian domesticated pulse
lentil^^plant species^scientific name Lens culinaris;pulse with lens shaped seeds^characteristic=scientific name Lens culinaris;characteristic=pulse with lens shaped seeds
peanut^^plant species^scientific name Arachis hypogaea;legume with subterranean fruit development^characteristic=scientific name Arachis hypogaea;characteristic=legume with subterranean fruit development
alfalfa^^plant species^scientific name Medicago sativa;perennial forage legume^characteristic=scientific name Medicago sativa;characteristic=perennial forage legume
red clover^^plant species^scientific name Trifolium pratense;perennial forage legume with reddish flower heads^characteristic=scientific name Trifolium pratense;characteristic=perennial forage legume with reddish flower heads
sunflower^^plant species^scientific name Helianthus annuus;American oilseed with large composite flower heads^characteristic=scientific name Helianthus annuus;characteristic=American oilseed with large composite flower heads
rapeseed^^plant species^scientific name Brassica napus;brassicaceous oilseed crop^characteristic=scientific name Brassica napus;characteristic=brassicaceous oilseed crop
cabbage^^plant species^scientific name Brassica oleracea;species containing many cole vegetable cultivars^characteristic=scientific name Brassica oleracea;characteristic=species containing many cole vegetable cultivars
Chinese cabbage^^plant species^scientific name Brassica rapa;species including turnip and napa cabbage^characteristic=scientific name Brassica rapa;characteristic=species including turnip and napa cabbage
radish^^plant species^scientific name Raphanus sativus;brassicaceous swollen root crop^characteristic=scientific name Raphanus sativus;characteristic=brassicaceous swollen root crop
carrot^^plant species^scientific name Daucus carota;apiaceous cultivated taproot^characteristic=scientific name Daucus carota;characteristic=apiaceous cultivated taproot
onion^^plant species^scientific name Allium cepa;allium crop cultivated for bulbs^characteristic=scientific name Allium cepa;characteristic=allium crop cultivated for bulbs
garlic^^plant species^scientific name Allium sativum;allium crop with segmented bulb cloves^characteristic=scientific name Allium sativum;characteristic=allium crop with segmented bulb cloves
asparagus^^plant species^scientific name Asparagus officinalis;perennial crop cultivated for young shoots^characteristic=scientific name Asparagus officinalis;characteristic=perennial crop cultivated for young shoots
cassava^^plant species^scientific name Manihot esculenta;tropical starch root crop^characteristic=scientific name Manihot esculenta;characteristic=tropical starch root crop
sweet potato^^plant species^scientific name Ipomoea batatas;morning glory relative with storage roots^characteristic=scientific name Ipomoea batatas;characteristic=morning glory relative with storage roots
banana^^plant species^scientific name Musa acuminata;wild ancestor of many cultivated edible bananas^characteristic=scientific name Musa acuminata;characteristic=wild ancestor of many cultivated edible bananas
pineapple^^plant species^scientific name Ananas comosus;terrestrial bromeliad bearing multiple fruit^characteristic=scientific name Ananas comosus;characteristic=terrestrial bromeliad bearing multiple fruit
apple^^plant species^scientific name Malus domestica;temperate rosaceous pome crop^characteristic=scientific name Malus domestica;characteristic=temperate rosaceous pome crop
grapevine^^plant species^scientific name Vitis vinifera;Eurasian woody vine cultivated for grapes^characteristic=scientific name Vitis vinifera;characteristic=Eurasian woody vine cultivated for grapes
European olive^^plant species^scientific name Olea europaea;Mediterranean tree cultivated for oil rich drupes^characteristic=scientific name Olea europaea;characteristic=Mediterranean tree cultivated for oil rich drupes
coffee arabica^^plant species^scientific name Coffea arabica;Ethiopian origin coffee species^characteristic=scientific name Coffea arabica;characteristic=Ethiopian origin coffee species
tea plant^^plant species^scientific name Camellia sinensis;evergreen shrub cultivated for beverage leaves^characteristic=scientific name Camellia sinensis;characteristic=evergreen shrub cultivated for beverage leaves
cacao^^plant species^scientific name Theobroma cacao;tropical tree producing cocoa seeds^characteristic=scientific name Theobroma cacao;characteristic=tropical tree producing cocoa seeds
upland cotton^^plant species^scientific name Gossypium hirsutum;major cultivated textile fiber crop^characteristic=scientific name Gossypium hirsutum;characteristic=major cultivated textile fiber crop
rubber tree^^plant species^scientific name Hevea brasiliensis;Amazonian tree cultivated for latex^characteristic=scientific name Hevea brasiliensis;characteristic=Amazonian tree cultivated for latex
Scots pine^^plant species^scientific name Pinus sylvestris;widespread Eurasian two needle conifer^characteristic=scientific name Pinus sylvestris;characteristic=widespread Eurasian two needle conifer
Norway spruce^^plant species^scientific name Picea abies;European conifer with pendant cones^characteristic=scientific name Picea abies;characteristic=European conifer with pendant cones
""")
infer=G.infer
