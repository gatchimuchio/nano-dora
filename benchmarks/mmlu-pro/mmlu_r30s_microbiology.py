# SPDX-License-Identifier: Apache-2.0
"""Comparative microbiology and microbial ecology; taxonomy and concepts only."""
from mmlu_r30s_common import make_graph
G=make_graph("microbiology_r30","""
prokaryotic cell^^cell type^lacks membrane-bound nucleus|no membrane enclosed nucleus;genetic material in nucleoid|dna located in nucleoid^location=nucleoid
eukaryotic cell^^cell type^membrane-bound nucleus|nucleus surrounded by nuclear envelope;membrane-bound organelles|organized internal organelles^component=nucleus
gram-positive bacterium^^bacterial cell type^thick peptidoglycan layer|thick cell wall peptidoglycan;outer membrane absent|lacks outer membrane^component=thick peptidoglycan
gram-negative bacterium^^bacterial cell type^thin peptidoglycan layer|thin peptidoglycan;lipopolysaccharide outer membrane|outer membrane with lipopolysaccharide^component=lipopolysaccharide
archaeal membrane^^microbial structure^ether-linked lipids|ether-linked membrane lipids;isoprenoid hydrocarbon chains|branched isoprenoid chains^component=ether lipids
bacterial nucleoid^^microbial structure^chromosomal dna region|bacterial chromosome localization;not membrane bounded|lacks delimiting membrane^component=chromosomal dna
plasmid^^genetic element^extrachromosomal replicon|extrachromosomal dna;independent replication|replicates separately from chromosome^component=dna
bacterial capsule^^microbial structure^organized extracellular layer|well-defined external layer;usually polysaccharide|often polysaccharide coat^location=outside cell wall
bacterial flagellum^^microbial structure^rotating helical filament|helical rotating appendage;driven by ion gradient|ion-motive force^function=motility
fimbria^^microbial structure^short surface appendages|numerous short projections;adherence to surfaces|attachment to host surfaces^function=surface adhesion
endospore^^microbial structure^dormant resistant structure|metabolically inactive survival form;resistant to environmental stress|resists adverse conditions^function=survival during adverse conditions
peptidoglycan^^microbial wall polymer^alternating nag and nam sugars|n-acetylglucosamine and n-acetylmuramic acid;crosslinked peptide chains|peptide crosslinks^function=maintain bacterial wall rigidity
lipopolysaccharide^^microbial membrane molecule^lipid a region|lipid a moiety;polysaccharide chain|o antigen^location=outer membrane of gram-negative bacteria
teichoic acid^^microbial wall polymer^anionic phosphate-rich polymer|glycerol or ribitol phosphate;gram-positive cell wall|gram-positive cell envelope^location=gram-positive bacterial cell wall
binary fission^^microbial reproduction^one cell splits into two|one becomes two cells;chromosome replication followed by segregation|duplicated bacterial chromosome separates^function=asexual reproduction
bacterial conjugation^^horizontal gene transfer^direct cell contact|contact between bacterial cells;transfer of genetic material|transfer of plasmid dna^function=horizontal gene transfer
bacterial transformation^^horizontal gene transfer^uptake of extracellular dna|uptake of free dna;competent recipient cell|naturally competent bacterium^input=extracellular dna
bacterial transduction^^horizontal gene transfer^bacteriophage-mediated transfer|virus-mediated bacterial gene transfer;bacterial dna moves between cells|dna carried by phage^carrier=bacteriophage
bacteriophage^phage^virus^infects bacteria|bacterial host;replicates using host machinery|viral replication in bacteria^target=bacteria
viral capsid^^viral structure^protein shell|protein coat;encloses viral genome|surrounds viral nucleic acid^function=protect viral genome
viral envelope^^viral structure^lipid membrane|lipid bilayer;derived from host membrane|acquired host membrane^component=lipid bilayer
lytic cycle^^viral life cycle^viral replication makes progeny|production of phage particles;host cell lysis|rupture of infected bacterial cell^effect=host cell lysis
lysogenic cycle^^viral life cycle^phage genome maintained in host|persistent phage genome;replicated along with bacteria|inherited with bacterial cell division^characteristic=viral genome persistence
prophage^^viral genome state^bacteriophage genome in bacterial host|phage dna in bacterium;lysogenic state|maintained during lysogeny^part of=lysogenic cycle
viroid^^infectious agent class^small circular rna|circular single-stranded rna;no protein capsid|lacks capsid^component=rna
fungal hypha^^fungal structure^branching filament|threadlike fungal filament;tubular growth|elongation at tips^function=filamentous growth
mycelium^^fungal structure^interconnected hyphae|network of hyphae;vegetative fungal body|fungal biomass network^component=hyphae
fungal cell wall^^fungal structure^chitin-rich material|contains chitin;glucan polymers|beta-glucans^component=chitin
yeast growth form^^fungal morphology^unicellular fungal form|single-celled fungus;often reproduces by budding|often budding^characteristic=unicellular growth
lichen^^symbiotic association^fungal partner|mycobiont;photosynthetic partner|alga or cyanobacterium^component=fungus;component=photosynthetic partner
obligate aerobe^^microbial oxygen class^requires oxygen for growth|oxygen required;uses aerobic respiration|oxygen-dependent metabolism^input=oxygen
obligate anaerobe^^microbial oxygen class^unable to grow in oxygen|oxygen is harmful to growth;requires oxygen-free environment|anaerobic growth only^characteristic=oxygen-sensitive growth
facultative anaerobe^^microbial oxygen class^grows with or without oxygen|growth in either oxygen condition;can switch metabolic pathways|flexible energy metabolism^characteristic=optional oxygen
microaerophile^^microbial oxygen class^requires oxygen for growth|needs oxygen;below atmospheric oxygen level|low oxygen concentration^characteristic=low oxygen requirement
aerotolerant anaerobe^^microbial oxygen class^does not use oxygen for energy|fermentative metabolism;can tolerate oxygen|unharmed by oxygen^characteristic=oxygen tolerance without respiration
photoautotroph^^metabolic class^light energy|energy from light;inorganic carbon source|carbon dioxide as carbon source^source=light
chemoautotroph^^metabolic class^chemical oxidation provides energy|energy from chemical oxidation;inorganic carbon source|carbon dioxide fixation^source=chemical energy
chemoheterotroph^^metabolic class^chemical compounds as energy source|chemical energy;organic carbon source|uses organic carbon^source=organic compounds
biofilm^^microbial community^surface-associated microorganisms|microbial community attached to surface;extracellular polymeric matrix|self-produced matrix^component=extracellular polymeric substances
quorum sensing^^microbial communication^population density-dependent regulation|responds to cell density;diffusible signaling molecules|autoinducer signals^function=coordinate density-dependent gene expression
""")
infer=G.infer
