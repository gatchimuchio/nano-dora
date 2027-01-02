# SPDX-License-Identifier: Apache-2.0
ROWS = """
cell membrane|cell structure|component=phospholipid bilayer with proteins|function=regulates passage across cell boundary
nucleus|cell organelle|location=inside eukaryotic cell|function=houses most nuclear genetic material
nucleolus|nuclear structure|location=within the nucleus|function=assembles precursor ribosomal subunits
mitochondrion|cell organelle|component=double membrane with internal cristae|function=supports aerobic cellular respiration
chloroplast|plant cell organelle|component=thylakoid membrane containing chlorophyll|function=converts light energy into chemical energy
rough endoplasmic reticulum|cell organelle|characteristic=surface carries attached ribosomes|function=processes newly synthesized secretory proteins
smooth endoplasmic reticulum|cell organelle|characteristic=lacks attached surface ribosomes|function=synthesizes membrane lipid molecules
Golgi apparatus|cell organelle|component=stacked flattened membrane compartments|function=modifies and sorts cellular cargo
lysosome|cell organelle|component=acidic hydrolytic enzyme compartment|function=degrades material within cells
peroxisome|cell organelle|component=oxidative enzymes including catalase|function=metabolizes certain fatty acid molecules
ribosome|cellular molecular machine|component=ribosomal RNA and proteins|function=translates messenger RNA into polypeptide
centriole|cytoskeletal organizing structure|component=nine triplets of microtubules|location=animal cell centrosome
microtubule|cytoskeletal filament|component=polymerized alpha and beta tubulin|function=provides tracks for intracellular transport
actin filament|cytoskeletal filament|component=polymerized globular actin subunits|function=supports cell shape and movement
intermediate filament|cytoskeletal filament|characteristic=rope like fibrous protein assembly|function=provides mechanical resistance to stretching
cell wall|cell boundary structure|location=outside the plasma membrane|function=provides mechanical support and protection
plasmodesmata|plant cell junction|characteristic=channels cross adjacent cell walls|function=enable intercellular symplastic transport
gap junction|animal cell junction|component=aligned connexon protein channels|function=allows direct small molecule exchange
tight junction|animal cell junction|location=near apical epithelial boundaries|function=restricts passage between adjacent cells
desmosome|animal cell junction|component=adhesion proteins linked to intermediate filaments|function=provides strong intercellular mechanical attachment
osmosis|passive transport process|characteristic=water moves across selective membrane|cause=difference in water chemical potential
facilitated diffusion|passive transport process|component=membrane channel or carrier protein|characteristic=movement down electrochemical gradient
primary active transport|membrane transport process|input=energy from direct chemical reaction|function=moves solute against electrochemical gradient
secondary active transport|membrane transport process|input=energy stored in ion gradient|function=couples uphill and downhill transport
endocytosis|vesicular transport process|characteristic=plasma membrane invaginates around cargo|effect=internalization into membrane enclosed vesicles
exocytosis|vesicular transport process|characteristic=intracellular vesicle fuses with plasma membrane|effect=releases vesicular contents outside cell
phagocytosis|endocytosis type|target=large solid extracellular particles|product=internal membrane enclosed phagosome
pinocytosis|endocytosis type|target=extracellular fluid with dissolved molecules|product=small fluid filled vesicles
mitosis|eukaryotic nuclear division|characteristic=segregates duplicated sister chromatids|effect=produces genetically similar daughter nuclei
meiosis|eukaryotic nuclear division|characteristic=two divisions follow one replication|effect=reduces chromosome number by half
crossing over|meiotic recombination process|location=between paired homologous chromosome chromatids|effect=creates recombinant chromosome segments
independent assortment|Mendelian inheritance mechanism|characteristic=homologous chromosome pairs orient independently|effect=generates different parental chromosome combinations
codominance|inheritance pattern|characteristic=both heterozygous alleles are expressed|effect=distinct parental phenotypes appear together
incomplete dominance|inheritance pattern|characteristic=heterozygous phenotype appears intermediate|effect=neither allele fully dominates phenotype
polygenic inheritance|inheritance pattern|characteristic=multiple genes influence single trait|effect=often yields quantitatively varying phenotypes
epistasis|gene interaction pattern|characteristic=one locus modifies another phenotype|effect=disrupts simple independent allelic effects
pleiotropy|gene influence pattern|characteristic=one gene affects multiple traits|target=several distinct phenotypic properties
linkage disequilibrium|population genetic association|characteristic=alleles at loci associate nonrandomly|target=joint distribution of allele combinations
genetic drift|evolutionary mechanism|cause=random sampling of allele copies|effect=stochastic change in allele frequencies
gene flow|evolutionary mechanism|cause=migration followed by genetic exchange|effect=transfers alleles among populations
founder effect|genetic drift mechanism|cause=new population established by few individuals|effect=allele frequencies differ by sampling
bottleneck effect|genetic drift mechanism|cause=population size declines drastically|effect=loss of genetic diversity through sampling
directional selection|natural selection pattern|target=one extreme phenotypic value|effect=shifts distribution toward favored extreme
stabilizing selection|natural selection pattern|target=intermediate phenotypic values|effect=reduces prevalence of extreme variants
disruptive selection|natural selection pattern|target=opposing extreme phenotypic values|effect=favors extremes over intermediate forms
sexual selection|evolutionary mechanism|cause=variation in mating success|target=traits affecting reproduction through mating
homologous structures|comparative anatomy concept|cause=inheritance from common ancestor|characteristic=shared underlying anatomical origin
analogous structures|comparative anatomy concept|cause=independent convergent evolutionary change|characteristic=similar function without shared structural origin
vestigial structure|comparative anatomy concept|characteristic=reduced ancestral anatomical feature|target=structure derived from evolutionary history
phylogenetic tree|evolutionary representation|component=branching lineages and nodes|function=represents hypothesized ancestry relationships
monophyletic group|phylogenetic grouping|component=common ancestor and all descendants|characteristic=includes entire ancestral clade
paraphyletic group|phylogenetic grouping|component=common ancestor and some descendants|characteristic=excludes part of ancestral clade
polyphyletic group|phylogenetic grouping|characteristic=members drawn from separate lineages|component=does not include nearest common ancestor
food chain|ecological trophic representation|component=linear sequence of feeding relations|function=traces transfer of matter and energy
food web|ecological trophic representation|component=interconnected network of feeding relations|function=represents complex trophic interactions
primary producer|ecological trophic role|characteristic=converts inorganic carbon into biomass|function=supplies organic material to food webs
decomposer|ecological trophic role|target=dead organic biological material|function=recycles nutrients into available forms
detritivore|ecological trophic role|target=dead particulate organic material|function=ingests and processes detrital matter
mutualism|interspecies interaction|characteristic=both interacting species benefit|effect=positive effects for both partners
commensalism|interspecies interaction|characteristic=one benefits without detectable partner effect|effect=benefit to one interacting species
parasitism|interspecies interaction|characteristic=one benefits at host expense|target=resources obtained from host organism
predation|interspecies interaction|characteristic=predator consumes another organism|target=prey organisms in food network
herbivory|interspecies interaction|target=living plant or algal material|characteristic=animal consumes producer tissues
carrying capacity|population ecology quantity|characteristic=environment sustainably supports population size|target=population under specified resource constraints
density dependent regulation|population ecology mechanism|cause=changing abundance alters per capita factors|effect=population growth responds to density
density independent factor|population ecology mechanism|characteristic=effect does not systematically depend on density|target=population affected by environmental variation
net primary productivity|ecosystem energy quantity|component=gross production minus autotrophic respiration|function=measures new available producer biomass
nitrogen fixation|biogeochemical process|input=atmospheric molecular nitrogen|product=biologically available ammonia compounds
nitrification|biogeochemical process|input=reduced inorganic nitrogen compounds|product=oxidized nitrite or nitrate
denitrification|biogeochemical process|input=oxidized nitrogen compounds such as nitrate|product=gaseous nitrogen forms
transpiration|plant physiological process|location=primarily leaf stomatal openings|effect=water vapor leaves plant
xylem|vascular plant tissue|function=transports water and dissolved minerals|component=conducting tracheary cell elements
phloem|vascular plant tissue|function=transports organic photosynthetic products|component=sieve elements and companion cells
stoma|plant epidermal structure|component=pore surrounded by guard cells|function=regulates gas exchange and water loss
mesophyll|leaf tissue|location=between upper and lower epidermis|function=performs much leaf photosynthesis
"""
