# SPDX-License-Identifier: Apache-2.0
"""Plant lineages, reproductive structures, and vegetative anatomy."""
from mmlu_r30s_common import make_graph
G=make_graph("botany_diversity_r31","""
bryophyte^^plant group^nonvascular land plant|lacks true vascular tissues;gametophyte dominant life cycle|dominant haploid generation^characteristic=gametophyte dominance
moss^^bryophyte group^leaf-like structures arranged around stem-like axis|leafy gametophyte;capsule on stalk releases spores|sporophyte capsule elevated on seta^component=spore capsule
liverwort^^bryophyte group^flattened thalloid or leafy gametophyte|liverwort gametophytic form;rhizoids anchor nonvascular plant|unicellular rhizoids^characteristic=unicellular rhizoids
hornwort^^bryophyte group^elongate horn-like sporophyte|horn shaped sporangium;sporophyte basal growth region|continued growth near sporophyte base^characteristic=horn-shaped sporophyte
lycophyte^^vascular plant group^microphyll leaves with single vascular strand|microphyll foliage;reproduce by spores rather than seeds|spore producing vascular plant^characteristic=microphyll leaves
fern^^vascular plant group^fronds often unfurl from coiled fiddleheads|circinate leaf emergence;sporangia commonly clustered in sori|sori on fronds^characteristic=spore-bearing fronds
horsetail^^vascular plant group^jointed hollow photosynthetic stems|segmented stems;whorled reduced leaves and terminal strobili|leaf whorls^component=jointed stems
gymnosperm^^seed plant group^ovules not enclosed in ovary|naked ovules;seed development without true fruit|seeds lack ovary-derived fruit^characteristic=exposed ovules
conifer^^gymnosperm group^seed cones and pollen cones|conical reproductive structures;needle-like or scale-like foliage common|reduced leaves common^component=seed cones
cycad^^gymnosperm group^large pinnate compound leaves|palm-like crown of leaves;male and female reproductive cones often separate plants|dioecious cone-bearing plants^characteristic=pinnate leaves
ginkgo^^gymnosperm group^fan-shaped leaves with dichotomous venation|fan-like forked veins;separate male and female individuals|dioecious tree^characteristic=fan-shaped leaves
angiosperm^^seed plant group^ovules enclosed in carpel|ovary encloses ovules;flowers and fruits are characteristic|flowering reproductive structures^component=flowers;component=fruit
monocot^^angiosperm group^one embryonic cotyledon|single seed leaf;parallel leaf venation commonly|parallel vascular arrangement in leaves^characteristic=one cotyledon
eudicot^^angiosperm group^two cotyledons generally|paired embryonic seed leaves;tricolpate pollen or derivatives|pollen with three apertures^characteristic=tricolpate pollen
alternation of generations^^plant life cycle principle^multicellular haploid and diploid stages alternate|alternating multicellular generations;gametophyte produces gametes and sporophyte produces spores|gamete and spore stages^component=gametophyte;component=sporophyte
gametophyte^^plant life stage^haploid multicellular generation|haploid plant stage;produces gametes by mitosis|gamete producing generation^product=gametes
sporophyte^^plant life stage^diploid multicellular generation|diploid plant stage;produces haploid spores by meiosis|spore producing generation^product=spores
homospory^^plant reproductive pattern^one morphological type of spore|single spore type;gametophytes develop from equivalent spores|spores similar in size and form^characteristic=one spore type
heterospory^^plant reproductive pattern^two distinct spore types|microspores and megaspores;male and female gametophytes arise separately|different size spore classes^product=microspores;product=megaspores
sporangium^^plant reproductive structure^spore-producing enclosure|spore bearing sac;meiocytes produce spores inside|sporogenous tissue^function=produce spores
antheridium^^plant reproductive structure^male gametangium|sperm producing gametangium;found in many nonseed plants|produces motile male gametes^product=sperm
archegonium^^plant reproductive structure^female gametangium|egg bearing multicellular organ;contains egg cell at swollen base|neck above egg chamber^component=egg cell
microspore^^plant reproductive cell^smaller spore type|small heterosporous spore;develops into male gametophyte|male gametophytic development^product=male gametophyte
megaspore^^plant reproductive cell^larger spore type|large heterosporous spore;develops into female gametophyte|female gametophytic development^product=female gametophyte
pollen grain^^plant reproductive structure^male gametophyte of seed plant|reduced male gametophyte;transported to ovule vicinity or stigma|pollen tube development^component=male gametophyte
ovule^^seed plant organ^integument surrounds megasporangium|enclosed nucellus and female gametophyte;develops into seed after fertilization|precursor of seed^product=seed
anther^^flower structure^terminal portion of stamen|pollen bearing structure;microsporangia produce pollen|contains pollen sacs^product=pollen
filament of stamen^^flower structure^slender stalk supporting anther|stamen supporting stalk;positions pollen bearing structure|holds anther above floral base^function=support anther
stigma of flower^^flower structure^pollen receptive carpel tip|receptive surface on pistil;pollen hydration and germination occur|captures compatible pollen^function=receive pollen
style of carpel^^flower structure^stalk linking stigma and ovary|connects stigma to ovary;pollen tube traverses tissue|path for pollen tube growth^function=provide pollen tube pathway
carpel^^flower structure^ovule bearing floral organ|female floral organ;comprises stigma style and ovary in typical form|encloses ovules at base^component=ovary
stamen^^flower structure^male reproductive floral organ|pollen producing organ;typically anther and filament|supports pollen sacs^component=anther;component=filament
petal^^flower structure^often conspicuous colored floral leaf|corolla constituent;can assist attraction of pollinators|visual or scent display^characteristic=corolla component
sepal^^flower structure^outer floral leaf|calyx constituent;protects developing flower bud in many species|outer floral whorl^function=bud protection
true botanical fruit^^plant reproductive structure^mature ovary after fertilization|ripened ovarian tissue;encloses or carries seeds|seed protective and dispersal structure^precursor=ovary
dehiscent fruit^^fruit type^splits open at maturity|opens along predetermined seams;releases enclosed seeds|seed shedding through opening^characteristic=opens at maturity
indehiscent fruit^^fruit type^remains closed at maturity|does not naturally split to release seed;entire fruit disperses or decays|closed mature fruit^characteristic=closed at maturity
rhizome^^plant vegetative organ^horizontal underground stem|subterranean stem with nodes;buds produce new shoots|stem based vegetative propagation^characteristic=horizontal subterranean stem
stolon^^plant vegetative organ^horizontal surface creeping stem|aboveground runner;nodes form roots and new plantlets|vegetative spread along substrate^function=vegetative propagation
stem tuber^^plant vegetative organ^swollen underground stem|enlarged stem storage tissue;nodes bear eyes or buds|sprouting buds on storage organ^function=nutrient storage
bulb^^plant vegetative organ^short underground stem base|compressed stem axis;thick fleshy storage leaf bases|fleshy scales surround bud^component=fleshy leaf bases
corm^^plant vegetative organ^swollen solid underground stem base|solid stem storage organ;papery leaf bases cover organ|solid rather than layered storage tissue^function=nutrient storage
rhizoid^^plant attachment structure^threadlike structures anchor nonvascular plants|hairlike anchoring filaments;lacks true root vascular tissue|not vascularized root^function=anchorage
""")
infer=G.infer
