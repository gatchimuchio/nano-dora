# SPDX-License-Identifier: Apache-2.0
"""Read-only scientific method concepts, observation types and distinctions."""
from mmlu_r30s_common import make_graph
G=make_graph("molecular_methods_r30","""
southern blot^^molecular observation method^detects specific dna sequence|identifies dna fragments;hybridization with labeled nucleic acid probe|sequence-specific hybridization^target=dna
northern blot^^molecular observation method^detects specific rna|measures rna transcripts;hybridization with labeled nucleic acid probe|sequence-specific hybridization^target=rna
western blot^^molecular observation method^detects specific protein|protein identification;antibody recognition|immunodetection^target=protein
enzyme-linked immunosorbent assay^elisa^immunological observation method^antigen-antibody binding|antibody specificity;enzyme-linked signal|enzyme-generated color signal^characteristic=enzyme-linked detection
immunofluorescence^^immunological observation method^fluorescently labeled antibodies|fluorophore-linked antibody;localizes cellular antigen|visualizes protein location^function=localize antigens
immunohistochemistry^ihc^immunological observation method^antibody-specific detection|antibody staining;tissue section architecture|localization in tissue section^location=tissue sections
flow cytometry^^cell observation method^cell-by-cell measurements|individual cells in stream;light scatter and fluorescence|laser-based optical signal^function=measure cellular properties
fluorescence activated cell sorting^facs^cell separation method^flow cytometric analysis|flow cytometry;sorts cells into populations|physical cell sorting^effect=separated cell populations
confocal microscopy^^microscopy method^spatial pinhole|pinhole rejects out-of-focus light;optical sectioning|thin optical sections^function=optical sectioning
transmission electron microscopy^tem^microscopy method^electrons transmitted through specimen|electrons pass through sample;internal ultrastructure|visualizes interior detail^function=image internal ultrastructure
scanning electron microscopy^sem^microscopy method^scans specimen surface|surface electron beam scanning;surface topography|three-dimensional surface appearance^function=image surface topography
atomic force microscopy^afm^microscopy method^scanning probe cantilever|cantilever tip;surface interaction forces|force between tip and surface^function=map surface topography
phase contrast microscopy^^microscopy method^phase differences in transmitted light|optical phase shifts;converts phase shifts to brightness|contrast without staining^function=image transparent specimens
fluorescence microscopy^^microscopy method^excitation of fluorophores|excitation light;longer wavelength emission|detects fluorescent emission^function=visualize fluorophores
brightfield microscopy^^microscopy method^transmitted visible light|passes light through specimen;absorption creates image contrast|dark specimen on bright background^characteristic=bright background
differential interference contrast microscopy^dic microscopy^microscopy method^polarized sheared light beams|split polarized beams;optical path difference gradient|interference contrast^function=visualize optical path gradients
polymerase chain reaction^pcr^molecular observation method^amplification of defined dna segment|selective dna amplification;sequence-specific primers|pairs of oligonucleotide primers^target=dna
reverse transcription pcr^rt-pcr^molecular observation method^rna-derived complementary dna|converts rna to cdna;subsequent dna amplification|amplification of complementary dna^target=rna
quantitative pcr^qpcr^molecular observation method^tracks fluorescence during amplification|monitors amplification in real time;quantification of initial dna input|quantitative template comparison^function=quantify initial template
dna sequencing^^molecular observation method^determines nucleotide order|reads base sequence;dna polymer or fragments|dna molecules^function=determine base order
sanger sequencing^^molecular observation method^chain-terminating nucleotides|dideoxynucleotides;length-resolved dna fragments|fragment length differences^characteristic=chain termination
rna sequencing^rna-seq^molecular observation method^sequences transcript-derived molecules|sequencing rna-derived cdna;transcript abundance|gene expression profile^function=assess transcript abundance
chromatin immunoprecipitation^chip^molecular observation method^antibody isolates chromatin-associated protein|antibody enrichment of protein-bound chromatin;identifies associated dna region|protein occupancy on dna^function=observe protein-dna association
electrophoretic mobility shift assay^emsa^molecular observation method^protein-nucleic acid binding|protein-dna complex;mobility shift on gel|altered electrophoretic migration^function=observe nucleic acid binding
co-immunoprecipitation^co-ip^molecular observation method^antibody captures protein complex|target-specific immunoprecipitation;associated proteins recovered|co-purified interaction partner^function=observe protein association
fluorescence in situ hybridization^fish^molecular observation method^fluorescent nucleic acid probe|fluorophore-labeled probe;sequence localization in cells|chromosome location^function=localize nucleic acid sequence
dna microarray^^molecular observation method^immobilized array of probes|many surface-bound oligonucleotides;hybridization intensity|sequence-specific fluorescence signals^component=nucleic acid probes
proteomics^^molecular observation field^large-scale protein analysis|systematic protein profiling;abundance or modification patterns|protein identities and abundances^target=proteins
transcriptomics^^molecular observation field^large-scale rna transcript profiling|global rna expression;transcript abundances|rna expression patterns^target=rna transcripts
metabolomics^^molecular observation field^small-molecule metabolite profiling|large-scale metabolite analysis;metabolic state|metabolite concentration patterns^target=metabolites
genomics^^molecular observation field^whole genome analysis|genome-wide approach;genetic composition|dna sequence architecture^target=genome
scintillation counting^^measurement method^ionizing radiation excites scintillator|excitation of scintillation material;light pulse detection|photons counted by detector^function=detect ionizing radiation
spectrophotometer^^measurement device^light intensity measurement|measures transmitted light;wavelength-dependent absorbance|absorbance at selected wavelengths^function=measure optical absorbance
centrifugation^^separation method^rotational acceleration|centrifugal acceleration;sedimentation of particles|density-dependent sedimentation^function=separate particles by sedimentation
differential centrifugation^^separation method^successive sedimentation fractions|sequential sedimentation;particles differ in sedimentation rate|different sedimentation rates^function=fractionate cellular components
density gradient centrifugation^^separation method^gradient of medium density|density gradient;band formation at different positions|separation by sedimentation or buoyancy^function=separate particles in density gradient
dialysis^^separation method^semipermeable membrane|selectively permeable membrane;small solutes diffuse across|retention of macromolecules^function=separate small solutes from macromolecules
ultrafiltration^^separation method^pressure driven membrane filtration|pressure across membrane;molecular size cutoff|retains larger solutes^function=separate molecules by membrane cutoff
""")
infer=G.infer
