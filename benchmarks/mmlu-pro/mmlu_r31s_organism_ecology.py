# SPDX-License-Identifier: Apache-2.0
"""Ecological interactions, community structure, succession and adaptation."""
from mmlu_r30s_common import make_graph
G=make_graph("organism_ecology_r31","""
ecological succession^^community process^community composition changes through time|directional replacement of species assemblages;follows newly exposed habitat or disturbance|temporal species turnover^effect=community turnover
pioneer species^^succession role^early colonizer of newly exposed habitat|first establishment on disturbed site;tolerates harsh early conditions|colonizes initial substrate^function=initiate colonization
facilitation model of succession^^succession model^early colonists modify environment|pioneer species change substrate;modification benefits later colonists|enables subsequent species^effect=benefits later colonists
tolerance model of succession^^succession model^later species tolerate low remaining resources|late colonists persist under resource limitation;early species do not need improve habitat|later establishment independent of facilitation^characteristic=resource tolerance determines replacement
inhibition model of succession^^succession model^established species impede additional colonization|occupants inhibit recruits;replacement occurs when occupants die or damaged|priority limits newcomers^characteristic=established species inhibit colonists
character displacement^^evolutionary ecological process^traits diverge in sympatry|differences larger where species coexist;competition selects resource differentiation|reduced overlap through trait evolution^effect=trait divergence in coexistence
amensalism^^species interaction^one species harmed|negative effect on one partner;other partner unaffected|zero effect on other species^characteristic=one harmed other unaffected
parasitoidism^^species interaction^offspring develops on or within host|immature parasitoid exploits individual host;host killed by end of development|eventual host death^characteristic=host eventually killed
predation^^species interaction^consumer kills prey organism|predator captures prey;uses prey as food|prey consumed^characteristic=predator benefits prey killed
herbivory^^species interaction^consumer eats plant or algal tissue|animal consumes photosynthetic organism material;often removes tissue without killing whole producer|partial plant consumption^input=plant or algal material
detritivory^^feeding strategy^consumes dead particulate organic matter|ingests organic debris;feeds on nonliving plant and animal remains|detritus ingestion^input=detritus
decomposer^^ecosystem role^externally breaks down dead organic matter|extracellular decomposition;returns inorganic nutrients to environment|mineralizes organic residues^function=nutrient recycling
autotroph^^trophic role^builds organic carbon from inorganic carbon|carbon fixation;energy obtained from light or inorganic oxidation|not dependent on preformed organic carbon^input=inorganic carbon
heterotroph^^trophic role^requires preformed organic carbon|obtains carbon from organic molecules;consumes or absorbs organic matter|organic carbon source^input=organic carbon
mixotroph^^trophic role^combines autotrophic and heterotrophic nutrition|both carbon acquisition modes;can fix carbon and consume organic resources|flexible nutrient strategy^characteristic=combined trophic strategies
food chain^^trophic model^linear feeding sequence|single pathway of who consumes whom;transfers energy from producers through consumers|one trophic route^characteristic=linear trophic pathway
food web^^trophic model^network of interconnected feeding links|multiple trophic chains linked;organisms have multiple feeding relationships|branched trophic relations^characteristic=network of trophic pathways
trophic level^^ecosystem classification^position in feeding hierarchy|feeding position relative to producer;represents number of feeding transfers|based on food pathway^characteristic=feeding hierarchy position
ecological efficiency^^ecosystem quantity^energy production at higher trophic level|higher level production;divided by production at lower level|fraction transferred between trophic levels^unit=dimensionless
energy pyramid^^ecosystem representation^energy flow per area per time across trophic levels|trophic energy flux displayed;decreases across higher levels through energy losses|upright trophic energy representation^characteristic=energy flow decreases upward
biomass pyramid^^ecosystem representation^standing biomass by trophic level|living mass plotted across feeding levels;can invert in rapidly renewing aquatic producers|standing stock rather than production flux^characteristic=standing biomass distribution
biological nitrogen fixation^^nutrient cycling process^atmospheric dinitrogen converted to ammonia|converts nitrogen gas into reduced nitrogen;nitrogenase enzyme catalyzes reaction|biological nitrogenase activity^product=ammonia
ecosystem carbon sink^^biogeochemical role^net carbon uptake exceeds carbon release|absorbs more carbon than emits;increases stored carbon over interval|net positive carbon storage^characteristic=net carbon storage increase
ecosystem carbon source^^biogeochemical role^net carbon release exceeds carbon uptake|emits more carbon than absorbs;stored carbon declines over interval|net negative carbon storage^characteristic=net carbon storage decrease
biological oxygen demand^^water quality quantity^oxygen consumed by microbial degradation|oxygen used in breakdown of biodegradable organic matter;measured over specified interval|indicator of organic loading^characteristic=biodegradable organic load
chemical oxygen demand^cod^water quality quantity^oxygen equivalent of chemical oxidant consumption|chemical oxidation demand;measures oxidizable substances in water|oxygen equivalent of chemically oxidizable load^characteristic=chemical oxidizable load
aquatic hypoxic zone^^aquatic ecological state^dissolved oxygen severely depleted|low oxygen water region;respiration and stratification can exceed oxygen supply|limited oxygen available for organisms^characteristic=low dissolved oxygen
indicator species^^conservation monitoring role^occurrence tracks environmental condition|species presence reflects habitat quality;used to infer ecosystem status|signals environmental condition^function=indicate environmental conditions
umbrella species^^conservation role^requires extensive habitat|large habitat requirements;protecting habitat benefits many co-occurring species|habitat conservation umbrella effect^function=protect co-occurring species via habitat conservation
flagship species^^conservation role^charismatic representative for conservation campaign|species selected as public symbol;raises awareness or funding for protection|promotional conservation focus^function=build public conservation support
""")
infer=G.infer
