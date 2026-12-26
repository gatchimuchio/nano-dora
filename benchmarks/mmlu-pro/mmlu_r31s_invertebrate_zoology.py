# SPDX-License-Identifier: Apache-2.0
"""Invertebrate phyla, characteristic anatomy, and comparative animal structures."""
from mmlu_r30s_common import make_graph
G=make_graph("invertebrate_zoology_r31","""
porifera^sponges^animal phylum^porous body traversed by water|water canal system;choanocytes capture particles|collar cells filter food^component=choanocytes
cnidaria^^animal phylum^stinging cells called cnidocytes|specialized stinging cells;radial body organization with gastrovascular cavity|single gastrovascular opening^component=cnidocytes
ctenophora^comb jellies^animal phylum^eight rows of ciliary comb plates|locomotory comb rows;adhesive colloblast prey capture|colloblasts capture prey^component=ctenes
platyhelminthes^flatworms^animal phylum^dorsoventrally flattened body|flattened worms;bilateral acoelomate organization|lack true body cavity^characteristic=acoelomate body
nematoda^roundworms^animal phylum^unsegmented cylindrical body|round worm body;molted external cuticle and pseudocoelom|pseudocoelomate organization^component=cuticle
annelida^segmented worms^animal phylum^serial body segmentation|repeated body compartments;true coelom often divided by septa|segmented coelomic chambers^characteristic=segmented coelom
mollusca^mollusks^animal phylum^muscular foot and mantle|mantle covers visceral mass;visceral mass contains organs|visceral organ mass^component=mantle;component=muscular foot
arthropoda^arthropods^animal phylum^jointed appendages|articulated limbs;chitinous exoskeleton molted during growth|exoskeleton with ecdysis^component=exoskeleton
echinodermata^echinoderms^animal phylum^adult pentaradial organization|fivefold adult symmetry;water vascular system operates tube feet|hydraulic tube feet^component=water vascular system
chordata^chordates^animal phylum^notochord present during development|axial notochord;dorsal hollow nerve cord|hollow dorsal neural tube^component=notochord
rotifera^rotifers^animal phylum^ciliated corona near mouth|wheel-like ciliary crown;muscular mastax with jaws|specialized mastax^component=corona
bryozoa^moss animals^animal phylum^colonial aquatic zooids|modular aquatic colonies;lophophore tentacles for suspension feeding|ciliated feeding crown^component=lophophore
brachiopoda^lamp shells^animal phylum^dorsal and ventral shell valves|shell valves above and below body;lophophore suspension feeding|feeding tentacle crown^component=lophophore
hemichordata^^animal phylum^body divided into proboscis collar trunk|three body regions in acorn worms;pharyngeal gill slits|pharyngeal openings^component=proboscis
choanocyte^collar cell^sponge cell^flagellated cell surrounded by collar|collar of microvilli surrounds flagellum;drives water and catches particles|generates filter feeding current^function=filter food particles
spicule^^sponge structure^skeletal elements in mesohyl|embedded mineral spines;composed of silica or calcium carbonate|mineral supporting elements^function=structural support
osculum^^sponge structure^large excurrent opening|main outflow opening;water leaves sponge body through it|spongocoel outflow^function=water exit
cnidocyte^^cnidarian cell^specialized cell containing nematocyst|intracellular stinging capsule;used in prey capture and defense|rapid capsule discharge^component=nematocyst
nematocyst^^cnidarian organelle^capsule with coiled thread|intracellular eversible thread;rapid thread extrusion upon stimulation|stinging discharge^function=prey capture and defense
cnidarian polyp^^cnidarian body form^attached tubular body|sessile cylindrical form;tentacles and mouth directed upward|oral surface away from substrate^characteristic=generally attached body
cnidarian medusa^^cnidarian body form^free swimming bell shape|umbrella-shaped form;mouth directed toward concave underside|oral surface beneath bell^characteristic=free swimming form
gastrovascular cavity^^animal digestive structure^single opening for ingestion and egestion|one digestive opening;digestion and distribution occur in shared cavity|combines digestive with distribution roles^function=digestion and nutrient distribution
acoelomate^^animal body plan^region between gut and body wall filled with tissue|solid mesoderm between gut and wall;absence of fluid-filled body cavity|no coelomic space^characteristic=solid tissue between gut and body wall
pseudocoelomate^^animal body plan^fluid body cavity derived from blastocoel|persistent embryonic cavity;cavity incompletely lined by mesoderm|not fully mesoderm lined^characteristic=incompletely mesoderm lined cavity
coelomate^^animal body plan^fluid filled body cavity|internal coelomic cavity;fully mesoderm lined|complete mesodermal lining^characteristic=fully mesoderm lined cavity
flatworm flame cell^^flatworm organ^ciliated terminal protonephridial cell|cilia beat within bulb;drives fluid through excretory tubule|filters and regulates body fluid^function=osmoregulation
proglottid^^tapeworm structure^repeated segment-like reproductive unit|tapeworm modular section;contains reproductive organs|reproductive unit in strobila^function=reproduction
molluscan mantle^^molluscan structure^tissue fold enclosing visceral mass|fold of body wall around organs;secretes shell in shelled forms|shell producing epithelium^function=shell secretion
radula^^molluscan structure^ribbon bearing rows of teeth|toothed rasping ribbon;scrapes or gathers food|feeding rasp^function=food acquisition
molluscan foot^^molluscan structure^ventral muscular locomotory structure|muscular pedal organ;used for creeping digging or attachment|muscular movement against substrate^function=locomotion or attachment
bivalve^^molluscan class^two hinged shells|paired lateral valves;gills commonly used for filter feeding|suspension feeding gills^component=paired shell valves
gastropod^^molluscan class^developmental torsion|visceral mass rotates during development;uses muscular creeping foot|pedal crawling^characteristic=torsion
cephalopod^^molluscan class^foot modified into arms and funnel|tentacles and siphon;jet propulsion by expelling water|muscular mantle jet^component=funnel
annelid setae^^annelid structure^chitinous bristles on body segments|segmental setae;grip substrate during locomotion|provide traction^function=traction during movement
parapodium^^annelid structure^paired lateral fleshy appendage|lateral segment appendages of polychaete;oar-like movement or gas exchange|locomotory lobes^function=locomotion
ecdysis^^arthropod process^old cuticle shed|shedding external covering;permits growth after exoskeleton restriction|molting allows growth^function=renew external cuticle
tagmatization^^arthropod body organization^body segments grouped into functional units|fusion into tagmata;head and body region specialization|regional division of labor^characteristic=functional grouping of segments
malpighian tubule^^arthropod organ^blind-ended tubules open into gut|excretory tubules attached to digestive tract;active secretion with water conservation|ion and waste transport to gut^function=excretion and osmoregulation
book lung^^arthropod respiratory organ^stacked plate-like lamellae|leaf-like respiratory pages;air spaces adjacent to hemolymph spaces|thin gas exchange surfaces^function=gas exchange
tracheal spiracle^^arthropod respiratory structure^external opening to insect tracheal system|valved respiratory aperture;controls entry and release of gases|air exchange openings^function=regulate tracheal airflow
water vascular system^^echinodermal structure^network of fluid-filled canals|hydraulic canal system;operates tube feet|hydraulic pressure produces movement^function=hydraulic tube foot operation
madreporite^^echinodermal structure^perforated plate on body surface|sieve-like plate;connects stone canal to external seawater|water vascular inlet^component=water vascular system
tube foot^^echinodermal structure^extendable fluid filled appendage|hydraulic podium;controlled by ampulla and water vascular system|hydraulic extension^function=locomotion and attachment
pedicellaria^^echinodermal structure^small pincer-like appendage|minute jaws on body surface;removes debris or captures small organisms|surface cleaning pincer^function=surface cleaning
""")
infer=G.infer
