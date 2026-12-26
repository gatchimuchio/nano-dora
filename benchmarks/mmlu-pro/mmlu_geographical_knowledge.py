# SPDX-License-Identifier: Apache-2.0
"""Human and physical geographic processes, regions and stable capitals."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("geographical_knowledge",concept_rows("""
absolute location~~geographic relation~exact position|fixed position;latitude and longitude|geographic coordinates~function=specify coordinates
relative location~~geographic relation~position of place|location of place;in relation to another place|direction and distance from landmark~function=specify location relative to another
formal region~uniform region~geographic region~area with shared characteristic|common measurable characteristic;defined by uniform attribute|relatively homogeneous area~function=classify area by common attribute
functional region~nodal region~geographic region~central node|focal point;surrounding area connected|organized around interactions|flows to center~function=classify area by functional interactions
perceptual region~vernacular region~geographic region~people's perceptions|shared popular perception;informal boundaries|subjective regional identity~function=classify area by perceived identity
site~~settlement geography~physical characteristics|physical attributes;particular place|location itself~function=describe physical local attributes
situation~~settlement geography~position relative to surrounding areas|relative position;transport connections|access to other places|relationships with other places~function=describe regional connectivity
cartogram~~map type~distorts area|resizes geographic areas;according to statistical variable|proportional to quantitative data~function=represent data by area distortion
choropleth map~~map type~shading geographic regions|colors administrative areas;according to data values|rate or density by area~function=represent quantitative variations in regions
isoline map~contour map~map type~lines connect points|lines connecting points|lines joining locations;equal values|same measured value~function=connect equal-valued points
dot density map~~map type~dots represent quantities|dots indicate counts;spatial distribution|distributed over geographic area~function=display distribution using dots
equal-area projection~~map projection~preserves relative area|maintains area proportions;distorts shapes|may distort angles or shapes~function=preserve areas
conformal projection~~map projection~preserves local angles|maintains local shape;distorts area|area distortion~function=preserve local angles
azimuthal projection~~map projection~plane projection|projects onto plane;directions from center preserved|true bearings from center~function=preserve bearings from center
great circle~~geographic geometry~intersection with sphere center|plane cuts center of sphere;shortest surface path|shortest distance along globe~function=shortest spherical route
latitude~~coordinate~angular distance north or south|north-south angular distance;from equator|measured relative to equator~source=equator
longitude~~coordinate~angular distance east or west|east-west angular distance;prime meridian|greenwich meridian~source=prime meridian
equinox~~astronomical calendar~sun over equator|solar declination zero;nearly equal day and night|day and night approximately equal~function=mark equatorial solar crossing
solstice~~astronomical calendar~solar declination extreme|sun reaches northernmost or southernmost declination;longest or shortest daylight|maximum or minimum daylight~function=mark extreme solar declination
population density~~demographic measure~number of inhabitants|population count;per unit area|divided by land area~function=measure persons per area
arithmetic density~~population density~total population|population count;divided by total land area|per total land area~function=measure people per total land area
physiological density~~population density~total population|population count;per unit of arable land|divided by arable land area~function=measure people per arable area
agricultural density~~population density~number of farmers|agricultural population;per arable land area|per unit of arable land~function=measure farmers per arable area
dependency ratio~~demographic measure~non-working-age population|dependent age groups;relative to working-age population|divided by working-age population~function=compare dependent and working age groups
demographic transition~~demographic model~high birth and death rates|high fertility and mortality;transition to low birth and death rates|fall in mortality then fertility~function=describe changing vital rates
net migration~~demographic measure~number of immigrants|immigration;minus number of emigrants|minus emigration~function=measure migration balance
push factor~~migration mechanism~adverse condition at origin|unfavorable conditions in home region;encourages departure|drives people away~function=encourage emigration
pull factor~~migration mechanism~attractive condition at destination|opportunity at destination;encourages arrival|attracts migrants~function=encourage immigration
chain migration~~migration mechanism~prior migrants|established migrant relatives;later migration follows social networks|family or community connections facilitate movement~function=facilitate migration through networks
distance decay~~spatial mechanism~interaction decreases|frequency of interaction declines;with increasing distance|as distance grows~function=reduce interaction with distance
time-space compression~~spatial mechanism~transport and communication improvements|faster transport and communication;reduces effective distance|reduces travel time and communication barriers~function=reduce effective spatial separation
hierarchical diffusion~~diffusion pattern~ideas spread from major nodes|spread from larger centers;to smaller centers|down hierarchy~function=spread through ranked nodes
contagious diffusion~~diffusion pattern~rapid spread person to person|spreads through contact;adjacent places|neighboring people|nearby locations~function=spread through proximity
relocation diffusion~~diffusion pattern~people carry culture|migrants carry ideas;move to new location|physical migration~function=spread culture by movement
stimulus diffusion~~diffusion pattern~underlying idea spreads|general principle adopted;adapted into new form|modified to suit local conditions~function=spread principle with adaptation
central place theory~~settlement model~settlements as market centers|services provided by towns;hierarchy based on range and threshold|hexagonal market areas~function=explain distribution of service centers
primate city~~urban geography~one city disproportionately large|dominant largest city;relative to other cities|dominates national urban system~function=describe disproportionate urban dominance
rank-size rule~~urban model~city population proportional to inverse rank|population inversely proportional to rank;urban hierarchy|ranked city sizes~function=describe rank-size distribution
conurbation~~urban geography~multiple adjacent urban areas|neighboring towns;merge into continuous built-up area|coalesce physically~function=describe contiguous urban settlement
suburbanization~~urban process~movement from central city|outward movement from core;to suburban areas|growth of suburbs~function=shift population to suburbs
gentrification~~urban process~investment in lower-income urban neighborhood|higher-income residents enter lower-income area;rising property values|rising housing costs;displacement pressure|changing socioeconomic composition~function=transform neighborhood socioeconomic composition
urban sprawl~~urban process~low-density development|dispersed development;outward expansion of urban area|expands at urban fringe~function=expand low-density urban footprint
agglomeration economies~~economic geography~firms cluster geographically|industries concentrate in one location;benefits from proximity|shared labor and suppliers~function=reduce costs through clustering
break-of-bulk point~~transport geography~cargo transferred|goods transferred;between transport modes|change of transport mode~function=transfer freight between modes
exclusive economic zone~eez~maritime zone~coastal state sovereign rights|coastal resource rights;marine natural resources|exploration and exploitation;up to 200 nautical miles|200 nautical miles from baselines~function=govern offshore resource rights
landlocked country~landlocked state~geographic category~country or state|sovereign territory;without coastline|no direct access to sea~function=classify inland country
archipelago~~landform~group of islands|chain of islands;sea or ocean|surrounding water~component=islands
isthmus~~landform~narrow strip of land|narrow land bridge;connects two larger land areas|joins larger landmasses~function=connect landmasses
strait~~waterway~narrow natural waterway|narrow passage of water;connects two larger bodies of water|joins two seas~function=connect bodies of water
delta~~fluvial landform~river deposits sediment|sediment accumulates;at river mouth|where river enters standing water~location=river mouth
estuary~~coastal landform~tidal mouth of river|partly enclosed coastal water;fresh water mixes with salt water|brackish water~location=river mouth
fjord~~coastal landform~long narrow inlet|deep narrow inlet;glacial erosion|glacier-carved valley;steep sides|steep cliffs~source=glacial valley
atoll~~coastal landform~ring-shaped coral reef|ring of coral islands;encloses lagoon|central lagoon~component=lagoon
"""),entity_rows("""
japan~~capital=tokyo;location=asia
china~~capital=beijing;location=asia
south korea~republic of korea~capital=seoul;location=asia
mongolia~~capital=ulaanbaatar;location=asia
vietnam~~capital=hanoi;location=asia
thailand~~capital=bangkok;location=asia
cambodia~~capital=phnom penh;location=asia
laos~~capital=vientiane;location=asia
philippines~~capital=manila;location=asia
malaysia~~capital=kuala lumpur;location=asia
singapore~~capital=singapore;location=asia
brunei~~capital=bandar seri begawan;location=asia
india~~capital=new delhi;location=asia
pakistan~~capital=islamabad;location=asia
bangladesh~~capital=dhaka;location=asia
bhutan~~capital=thimphu;location=asia
nepal~~capital=kathmandu;location=asia
maldives~~capital=male|malé;location=asia
iran~~capital=tehran;location=asia
iraq~~capital=baghdad;location=asia
saudi arabia~~capital=riyadh;location=asia
oman~~capital=muscat;location=asia
jordan~~capital=amman;location=asia
armenia~~capital=yerevan
georgia country~~capital=tbilisi
azerbaijan~~capital=baku
turkey~türkiye~capital=ankara
kazakhstan~~capital=astana;location=asia
uzbekistan~~capital=tashkent;location=asia
kyrgyzstan~~capital=bishkek;location=asia
tajikistan~~capital=dushanbe;location=asia
turkmenistan~~capital=ashgabat;location=asia
egypt~~capital=cairo;location=africa
morocco~~capital=rabat;location=africa
algeria~~capital=algiers;location=africa
tunisia~~capital=tunis;location=africa
ghana~~capital=accra;location=africa
nigeria~~capital=abuja;location=africa
senegal~~capital=dakar;location=africa
ethiopia~~capital=addis ababa;location=africa
kenya~~capital=nairobi;location=africa
uganda~~capital=kampala;location=africa
tanzania~~capital=dodoma;location=africa
rwanda~~capital=kigali;location=africa
madagascar~~capital=antananarivo;location=africa
mozambique~~capital=maputo;location=africa
zambia~~capital=lusaka;location=africa
zimbabwe~~capital=harare;location=africa
namibia~~capital=windhoek;location=africa
botswana~~capital=gaborone;location=africa
angola~~capital=luanda;location=africa
united kingdom~uk~capital=london;location=europe
ireland~~capital=dublin;location=europe
france~~capital=paris;location=europe
germany~~capital=berlin;location=europe
italy~~capital=rome;location=europe
spain~~capital=madrid;location=europe
portugal~~capital=lisbon;location=europe
belgium~~capital=brussels;location=europe
netherlands~~capital=amsterdam;location=europe
switzerland~~seat=bern;location=europe
austria~~capital=vienna;location=europe
norway~~capital=oslo;location=europe
sweden~~capital=stockholm;location=europe
finland~~capital=helsinki;location=europe
denmark~~capital=copenhagen;location=europe
iceland~~capital=reykjavik;location=europe
poland~~capital=warsaw;location=europe
czechia~czech republic~capital=prague;location=europe
slovakia~~capital=bratislava;location=europe
hungary~~capital=budapest;location=europe
romania~~capital=bucharest;location=europe
bulgaria~~capital=sofia;location=europe
greece~~capital=athens;location=europe
croatia~~capital=zagreb;location=europe
slovenia~~capital=ljubljana;location=europe
serbia~~capital=belgrade;location=europe
montenegro~~capital=podgorica;location=europe
estonia~~capital=tallinn;location=europe
latvia~~capital=riga;location=europe
lithuania~~capital=vilnius;location=europe
ukraine~~capital=kyiv|kiev;location=europe
canada~~capital=ottawa;location=north america
united states~united states of america|usa~capital=washington, d.c.|washington dc;location=north america
mexico~~capital=mexico city;location=north america
guatemala~~capital=guatemala city;location=north america
costa rica~~capital=san jose|san josé;location=north america
panama~~capital=panama city;location=north america
cuba~~capital=havana;location=north america
jamaica~~capital=kingston;location=north america
colombia~~capital=bogota|bogotá;location=south america
venezuela~~capital=caracas;location=south america
ecuador~~capital=quito;location=south america
peru~~capital=lima;location=south america
bolivia~~capital=sucre;seat=la paz;location=south america
brazil~~capital=brasilia|brasília;location=south america
argentina~~capital=buenos aires;location=south america
chile~~capital=santiago;location=south america
paraguay~~capital=asuncion|asunción;location=south america
uruguay~~capital=montevideo;location=south america
australia~~capital=canberra;location=oceania
new zealand~~capital=wellington;location=oceania
fiji~~capital=suva;location=oceania
papua new guinea~~capital=port moresby;location=oceania
andes~~location=south america
himalayas~~location=asia
alps~~location=europe
rocky mountains~~location=north america
atlas mountains~~location=africa
drakensberg~~location=africa
mount kilimanjaro~kilimanjaro~location=tanzania|africa
mount fuji~fuji~location=japan|asia
mount aconcagua~aconcagua~location=argentina|south america
sahara desert~sahara~location=africa
gobi desert~gobi~location=asia
atacama desert~atacama~location=chile|south america
kalahari desert~kalahari~location=africa
lake baikal~~location=russia|asia
lake titicaca~~location=south america
lake victoria~~location=africa
amazon river~amazon~location=south america
nile river~nile~location=africa
danube river~danube~location=europe
rhine river~rhine~location=europe
yangtze river~yangtze~location=china|asia
mekong river~mekong~location=asia
mississippi river~mississippi~location=united states|north america
murray river~murray~location=australia|oceania
suez canal~~location=egypt|africa
panama canal~~location=panama|north america
strait of gibraltar~~location=between europe and africa
great barrier reef~~location=australia|oceania
mona passage~~location=caribbean
"""))
infer=G.infer
