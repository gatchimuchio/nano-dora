# SPDX-License-Identifier: Apache-2.0
"""Typed independent biology knowledge, not benchmark material."""

from mmlu_r30s_common import make_graph

G = make_graph("r38k_biology", """
RNA thermosensor^RNA thermometer|RNA thermoswitch^biological mechanism^temperature-dependent folding of untranslated messenger RNA|RNA secondary structure changes with temperature;modulates accessibility of ribosome binding sites|changes translation initiation^function=regulate translation in response to temperature;characteristic=temperature-dependent RNA secondary structure
transvection^transvection effect^biological mechanism^allelic interaction across paired homologous chromosomes;modification of transcription by regulatory sequence in trans^function=regulate expression through homolog pairing;characteristic=interallelic chromosomal interaction
paramutation^^biological mechanism^heritable modification of expression by interaction of alleles;altered expression state persists in subsequent generations^function=transmit epigenetic regulatory state;characteristic=allelic interaction without sequence replacement
synthetic lethality^^biological mechanism^joint perturbation of two genes causes loss of viability;single perturbations are individually compatible with survival^effect=loss of viability under combined perturbation;characteristic=nonadditive genetic interaction
dosage compensation complex^^biological mechanism^chromosome-wide regulation of gene transcription;equalizes expression despite different chromosome copy numbers^function=balance sex chromosome expression;characteristic=chromosome-wide transcription adjustment
intercalary meristem^^biological mechanism^dividing tissue at bases of internodes or leaves;allows elongation after distal tissue loss^location=bases of internodes or leaves;function=enable continued elongation
hydathode^^biological mechanism^specialized leaf structure associated with water pores;releases liquid through guttation^function=release guttation liquid;location=leaf margins and tips
velamen radicum^root velamen^biological mechanism^multilayered dead epidermal tissue surrounding aerial roots;rapidly absorbs water and prevents loss^location=aerial orchid roots;function=absorb water around aerial roots
haustorial interface^^biological mechanism^specialized interface between symbiont or parasite and host cells;transfers nutrients across host derived membrane boundary^function=exchange nutrients with host;characteristic=host interface
sieve plate^^biological mechanism^perforated end wall of a sieve tube element;permits movement of phloem sap between adjacent elements^location=phloem sieve tubes;function=permit axial phloem transport
pericycle lateral root initiation^^biological mechanism^cell divisions in the pericycle of a parent root;creates endogenous lateral root primordia^origin=root pericycle;product=lateral root primordium
heteroblasty^^biological mechanism^developmental change in leaf morphology at different shoot ages;juvenile and adult leaves differ in form^characteristic=phase-dependent variation in leaf form;effect=distinct juvenile and adult shoot morphology
statocyte^^biological mechanism^specialized gravity-sensing plant cell;contains sedimentable dense organelles as gravity indicators^function=detect direction of gravity;component=sedimentable statolith
chemiosmotic coupling^chemiosmotic energy coupling^biological mechanism^electrochemical proton gradient across membrane;gradient drives ATP formation through membrane ATP synthase^input=electrochemical proton gradient;product=ATP
nonsense mediated decay^^biological mechanism^premature termination codon in messenger RNA;target transcript undergoes selective degradation^target=messenger RNA carrying premature termination codon;effect=selective transcript degradation
ribosome associated quality control^^biological mechanism^stalled translation complex is recognized;nascent polypeptide is targeted for degradation^target=stalled nascent polypeptide;function=resolve stalled translation products
chaperone mediated autophagy^^biological mechanism^soluble proteins bearing targeting motif recognized by chaperone;individual proteins cross lysosomal membrane for degradation^location=lysosomal membrane;function=selective soluble protein degradation
nuclear lamina associated domain^^biological mechanism^genomic region physically associates with nuclear lamina;often exhibits reduced transcriptional activity^location=nuclear periphery;characteristic=lamina-associated chromatin region
endoreduplication^^biological mechanism^genome replication occurs without intervening cell division;cell acquires elevated nuclear DNA content^effect=increased ploidy within cell;characteristic=DNA replication without cell division
heterochronic gene^^biological mechanism^regulatory gene determines timing of developmental events;mutations shift temporal ordering of differentiation^function=control developmental timing;effect=alter stage-specific differentiation
ecological fitting^ecological fitting hypothesis^biological mechanism^species colonizes niche using preexisting traits;interaction arises without prior coevolution with new partner^characteristic=novel ecological association using existing adaptations;function=explain colonization without new adaptation
priority effect in ecology^^biological mechanism^arrival order of species alters community assembly;early occupants change resources or conditions for later arrivals^cause=variation in order of species establishment;effect=variation in final community composition
ecological stoichiometry^^biological mechanism^studies balance of carbon nitrogen phosphorus and other elements;elemental requirements constrain organism interactions^function=explain nutrient limitation and exchange;characteristic=elemental balance in ecological systems
enemy release hypothesis^^biological mechanism^introduced species experiences reduced pressure from specialized natural enemies;reduced enemy pressure can favor invasion success^cause=reduced specialized enemy pressure;effect=increased potential invasion success
""")
infer = G.infer
