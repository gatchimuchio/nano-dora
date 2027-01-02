# SPDX-License-Identifier: Apache-2.0
ROWS="""
ATP synthase|membrane enzyme|function=uses proton motive force to synthesize ATP|location=energy transducing membranes
proton motive force|electrochemical gradient|component=charge gradient and proton concentration gradient|function=drives coupled ion dependent processes
glycolysis|metabolic pathway|input=glucose in initial reaction|product=two pyruvate molecules per glucose
citric acid cycle|metabolic pathway|function=oxidizes acetyl units for reducing equivalents|location=mitochondrial matrix in eukaryotes
oxidative phosphorylation|energy metabolism pathway|function=couples respiratory electron transfer to ATP production|component=respiratory chain and ATP synthesis
substrate level phosphorylation|phosphorylation mechanism|characteristic=phosphate transferred directly from metabolic substrate|product=phosphorylated nucleotide energy carrier
lactic fermentation|fermentation pathway|product=lactate from pyruvate|function=regenerates NAD for glycolysis
alcoholic fermentation|fermentation pathway|product=ethanol and carbon dioxide|function=regenerates NAD from reduced coenzyme
Calvin cycle|carbon fixation pathway|input=carbon dioxide reducing power and ATP|product=triose phosphate for biosynthesis
light dependent reactions|photosynthetic process|product=ATP and reduced NADP|location=thylakoid membrane system
photorespiration|plant metabolic process|cause=oxygenation reaction catalyzed by Rubisco|effect=energy expenditure and carbon loss
C4 photosynthesis|carbon fixation strategy|component=spatial division of carbon fixation activities|effect=concentrates carbon dioxide around Rubisco
CAM photosynthesis|carbon fixation strategy|component=nighttime initial carbon fixation|effect=reduces daytime stomatal water loss
Rubisco|carbon fixation enzyme|function=catalyzes carboxylation of ribulose bisphosphate|input=carbon dioxide and ribulose bisphosphate
chlorophyll|photosynthetic pigment|function=absorbs light for photochemistry|component=magnesium containing tetrapyrrole chromophore
carotenoid|photosynthetic pigment|function=accessory light absorption and photoprotection|characteristic=conjugated polyene molecular framework
thylakoid|chloroplast structure|location=inside chloroplast membrane envelope|function=hosts light driven electron transport
stroma|chloroplast region|location=fluid outside chloroplast thylakoids|function=hosts carbon assimilation enzymes
endosymbiotic theory|evolutionary theory|characteristic=some organelles descend from internalized bacteria|target=mitochondrial and plastid evolutionary origins
autotroph|nutritional mode|characteristic=assimilates inorganic carbon into organic compounds|target=source of cellular carbon
heterotroph|nutritional mode|input=organic carbon from external sources|target=source of biomass carbon
chemoautotroph|autotrophic organism category|function=obtains energy through chemical reactions|input=inorganic carbon for biosynthesis
phototroph|energy acquisition category|input=light as energy source|target=energy rather than carbon origin
DNA replication|nucleic acid process|function=duplicates hereditary DNA sequence|product=DNA duplex copies
semiconservative replication|DNA replication mechanism|characteristic=each daughter duplex retains one parental strand|component=parental and newly synthesized strands
DNA polymerase|nucleic acid enzyme|function=extends DNA using complementary template|input=deoxyribonucleotide triphosphate substrates
DNA ligase|nucleic acid enzyme|function=seals DNA backbone discontinuities|target=adjacent nucleic acid ends
DNA helicase|nucleic acid enzyme|function=unwinds paired nucleic acid strands|target=double stranded nucleic acid structure
primase|nucleic acid enzyme|product=short initiating RNA primer|function=provides starting end for DNA synthesis
Okazaki fragment|replication intermediate|location=discontinuously copied lagging DNA strand|characteristic=short DNA segment made during replication
RNA polymerase|nucleic acid enzyme|function=synthesizes RNA from template|input=ribonucleotide triphosphate substrates
transcription|gene expression process|product=RNA copied from nucleotide template|target=sequence information in DNA
translation|gene expression process|product=polypeptide based on messenger codons|component=ribosomal decoding of messenger RNA
messenger RNA|RNA type|function=conveys protein coding sequence to ribosome|component=ordered nucleotide codons
transfer RNA|RNA type|function=adapts codon recognition to amino acids|component=anticodon and amino acid attachment end
ribosomal RNA|RNA type|function=structural and catalytic ribosome roles|location=small and large ribosomal subunits
spliceosome|RNA processing complex|function=removes introns from precursor messenger RNA|component=small nuclear ribonucleoproteins
intron|gene sequence region|characteristic=removed from a processed RNA transcript|target=discontinuous gene transcript structure
exon|gene sequence region|characteristic=retained after transcript splicing|target=sequence in mature RNA
alternative splicing|RNA processing mechanism|effect=multiple mature RNA isoforms from precursor|characteristic=selective inclusion of transcript regions
promoter|gene regulatory region|function=recruits transcription machinery for initiation|location=near transcription start site
enhancer|gene regulatory region|function=increases transcription through regulatory proteins|characteristic=can act at genomic distance
silencer|gene regulatory region|function=reduces transcription through regulatory interactions|target=expression of associated gene
operator|prokaryotic regulatory sequence|function=binds regulatory protein influencing transcription|location=operon regulatory region
operon|gene regulation unit|component=multiple genes under coordinated transcriptional control|characteristic=common messenger transcript in typical bacterial example
epigenetic regulation|gene expression control|characteristic=expression regulation without sequence alteration|component=chromatin modification and regulatory mechanisms
DNA methylation|epigenetic modification|component=methyl groups attached to DNA bases|function=participates in genomic regulation
histone acetylation|chromatin modification|target=lysine residues of histone proteins|effect=commonly associated with accessible chromatin
nucleosome|chromatin structural unit|component=DNA wrapped around histone core|function=packages chromosomal DNA
telomere|chromosome region|location=ends of linear chromosomes|function=protects chromosome termini
telomerase|nucleic acid enzyme|function=extends chromosome end repeat sequences|component=reverse transcriptase with RNA template
centromere|chromosome region|function=organizes kinetochore assembly|target=chromosome segregation machinery
kinetochore|chromosome segregation structure|location=assembled on centromeric chromatin|function=connects chromosomes to spindle microtubules
synaptonemal complex|meiotic chromosome structure|function=aligns paired homologous chromosomes|location=between meiotic homologs
nondisjunction|chromosome segregation error|characteristic=chromosomes fail normal separation|effect=daughter cells with abnormal chromosome number
aneuploidy|chromosome number variation|characteristic=gain or loss of individual chromosomes|target=individual chromosome copy number
polyploidy|chromosome number variation|characteristic=additional complete chromosome sets|target=whole genome chromosome sets
point mutation|sequence variation|characteristic=localized single nucleotide change|target=DNA nucleotide sequence
frameshift mutation|coding sequence variation|cause=insertion or deletion alters reading frame|effect=changes downstream codon grouping
silent mutation|coding sequence variation|characteristic=codon change retaining encoded amino acid|target=protein coding nucleotide sequence
missense mutation|coding sequence variation|effect=codon specifies different amino acid|target=translated protein residue
nonsense mutation|coding sequence variation|effect=codon becomes termination signal|target=protein translation reading frame
penetrance|genetic phenotype concept|characteristic=fraction of genotype carriers expressing phenotype|target=presence of associated trait
expressivity|genetic phenotype concept|characteristic=degree of trait expression among individuals|target=variation in phenotype severity
Hardy Weinberg equilibrium|population genetics model|characteristic=allele and genotype frequencies stable under assumptions|target=idealized randomly mating population
inclusive fitness|evolutionary fitness concept|component=direct and relatedness weighted indirect contributions|target=genetic propagation through reproductive effects
kin selection|evolutionary mechanism|characteristic=selection via effects on genetic relatives|target=fitness consequences to related organisms
reciprocal altruism|social evolution concept|characteristic=costly help potentially returned later|target=cooperation among interacting individuals
r selected strategy|life history concept|characteristic=relatively rapid reproduction in classical model|target=population growth in variable environments
K selected strategy|life history concept|characteristic=investment in competitive persistence near capacity|target=population persistence in classical model
ecological pyramid|ecosystem representation|function=displays trophic level quantities|component=stacked trophic categories
biomagnification|ecological transfer process|characteristic=concentration increases across trophic levels|target=persistent accumulated environmental substances
bioaccumulation|ecological transfer process|characteristic=organism accumulates substance over exposure|target=internal substance burden over time
eutrophication|aquatic ecosystem process|cause=excessive nutrient enrichment of water|effect=elevated biological production and potential oxygen depletion
nitrogen assimilation|biogeochemical process|function=incorporates inorganic nitrogen into biomolecules|product=organic nitrogen containing compounds
ammonification|biogeochemical process|product=ammonia or ammonium from organic nitrogen|function=recycles organic nitrogen during decomposition
sustainable yield|resource ecology concept|characteristic=harvest compatible with long term regeneration|target=renewable resource population
ecotone|ecological region|location=transition between ecological communities|characteristic=overlap of adjacent community influences
edge effect|landscape ecology concept|characteristic=conditions change near habitat boundaries|target=species and ecological processes at interfaces
habitat fragmentation|landscape ecology process|effect=habitat divided into separated patches|target=formerly continuous habitat area
"""
