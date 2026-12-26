# SPDX-License-Identifier: Apache-2.0
"""Independent political geography, additional countries and capitals."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r31h_comparative_geography",concept_rows("""
enclave~~political geography~territory entirely surrounded by one other territory|enclosed within another state;complete land encirclement|separated political jurisdiction~function=describe territorially enclosed jurisdiction
exclave~~political geography~part of state separated from main territory|intervening foreign territory;territorial discontinuity|portion detached from state core~function=describe detached territory
perforated state~~political geography~state completely surrounds another sovereign state|territory contains enclave state;hole within national territory|surrounding state~function=classify state territorial morphology
fragmented state~~political geography~national territory divided into separated components|multiple discontinuous territorial pieces;islands or foreign land separate components|spatially disconnected national area~function=classify discontinuous state morphology
compact state~~political geography~distance from center to boundaries relatively uniform|territory approximates round shape;relatively small perimeter for area|limited elongation~function=classify compact territorial morphology
elongated state~~political geography~long narrow territory|length greatly exceeds width;linear territorial structure|distances along longitudinal axis~function=classify elongated territorial morphology
prorupted state~~political geography~otherwise compact territory with narrow extension|projecting territorial corridor;irregular protrusion from state body|panhandle-like feature~function=classify protruding territorial morphology
shatterbelt~~political geography~region subject to competing external powers|internal fragmentation and rivalry;pressures from major geopolitical actors|politically unstable contested region~function=describe geopolitical fragmentation
buffer state~~political geography~state between rival powers|separates major adversaries geographically;may reduce direct contact|interposed sovereign territory~function=separate rival geopolitical powers
antecedent boundary~~political geography~boundary established before major cultural landscape development|predates settlement pattern;not primarily imposed on already evolved cultural divisions|prior territorial demarcation~function=describe boundary preceding settlement landscape
subsequent boundary~~political geography~boundary formed after cultural landscape developed|reflects preexisting cultural divisions;later political delimitation based on social geography|boundary follows established distinctions~function=describe boundary following cultural landscape
superimposed boundary~~political geography~boundary imposed regardless of existing cultural divisions|external decision cuts established communities;limited reflection of local settlement patterns|territory partition by imposed lines~function=describe imposed boundary
relict boundary~~political geography~former boundary no longer official|visible historical traces persist;previous division leaves cultural landscape effects|obsolete political delimitation~function=describe persistent traces of defunct boundary
geometric boundary~~political geography~boundary follows regular mathematical line|straight line or latitude longitude;not based on natural or cultural feature necessarily|abstract territorial demarcation~function=classify mathematically defined boundaries
irredentism~~political geography~claim to territory beyond existing borders|seeks union with related population or historical homeland;revision of political boundaries|nationalist territorial claim~function=describe transborder territorial reunification claim
devolution~~governance~transfer of authority from center to subnational units|delegation or decentralization of powers;regional institutions gain functions|internal redistribution of authority~function=transfer governmental functions to regions
territoriality~~political geography~control of defined geographic space|assertion of access and jurisdiction over territory;spatial organization of authority|boundary-based influence~function=describe control through territorial space
centrifugal force~~political geography~factor divides population or state|weakens political integration;promotes separatism or fragmentation|opposes cohesion~function=undermine territorial unity
geopolitical chokepoint~~political geography~narrow passage carrying significant trade or movement|alternative routes limited;strategic importance from concentrated transit|restricted route geometry~function=identify strategic transit bottleneck
"""),entity_rows("""
north korea~democratic peoples republic of korea|dprk~capital=pyongyang;location=asia
taiwan~~location=asia
afghanistan~~capital=kabul;location=asia
sri lanka~~capital=sri jayawardenepura kotte;location=asia
timor-leste~east timor~capital=dili;location=asia
myanmar~burma~capital=naypyidaw;location=asia
lebanon~~capital=beirut;location=asia
syria~~location=asia
kuwait~~capital=kuwait city;location=asia
bahrain~~capital=manama;location=asia
qatar~~capital=doha;location=asia
united arab emirates~uae~capital=abu dhabi;location=asia
yemen~~location=asia
cyprus~~capital=nicosia;location=asia
moldova~~capital=chisinau;location=europe
belarus~~capital=minsk;location=europe
bosnia and herzegovina~~capital=sarajevo;location=europe
north macedonia~~capital=skopje;location=europe
albania~~capital=tirana;location=europe
kosovo~~capital=pristina;location=europe
luxembourg country~~capital=luxembourg city;location=europe
liechtenstein~~capital=vaduz;location=europe
monaco~~capital=monaco;location=europe
andorra~~capital=andorra la vella;location=europe
san marino~~capital=city of san marino;location=europe
vatican city~~capital=vatican city;location=europe
malta~~capital=valletta;location=europe
russia~~capital=moscow;location=europe|asia
libya~~capital=tripoli;location=africa
sudan~~location=africa
south sudan~~capital=juba;location=africa
eritrea~~capital=asmara;location=africa
djibouti~~capital=djibouti city;location=africa
somalia~~capital=mogadishu;location=africa
burundi~~capital=gitega;location=africa
malawi~~capital=lilongwe;location=africa
lesotho~~capital=maseru;location=africa
eswatini~swaziland~capital=mbabane|lobamba;location=africa
south africa~~capital=pretoria|cape town|bloemfontein;location=africa
seychelles~~capital=victoria;location=africa
mauritius~~capital=port louis;location=africa
comoros~~capital=moroni;location=africa
equatorial guinea~~location=africa
gabon~~capital=libreville;location=africa
republic of the congo~congo brazzaville~capital=brazzaville;location=africa
democratic republic of the congo~congo kinshasa|drc~capital=kinshasa;location=africa
central african republic~~capital=bangui;location=africa
cameroon~~capital=yaounde;location=africa
chad~~capital=ndjamena;location=africa
niger~~capital=niamey;location=africa
mali~~capital=bamako;location=africa
burkina faso~~capital=ouagadougou;location=africa
benin~~capital=porto-novo;location=africa
togo~~capital=lome;location=africa
cote divoire~ivory coast~capital=yamoussoukro;location=africa
liberia~~capital=monrovia;location=africa
sierra leone~~capital=freetown;location=africa
guinea~~capital=conakry;location=africa
guinea-bissau~~capital=bissau;location=africa
gambia~~capital=banjul;location=africa
mauritania~~capital=nouakchott;location=africa
cabo verde~cape verde~capital=praia;location=africa
sao tome and principe~~capital=sao tome;location=africa
belize~~capital=belmopan;location=central america
honduras~~capital=tegucigalpa;location=central america
el salvador~~capital=san salvador;location=central america
nicaragua~~capital=managua;location=central america
haiti~~capital=port-au-prince;location=caribbean
dominican republic~~capital=santo domingo;location=caribbean
bahamas~~capital=nassau;location=caribbean
barbados~~capital=bridgetown;location=caribbean
trinidad and tobago~~capital=port of spain;location=caribbean
grenada~~capital=saint georges;location=caribbean
saint lucia~~capital=castries;location=caribbean
saint vincent and the grenadines~~capital=kingstown;location=caribbean
antigua and barbuda~~capital=saint johns;location=caribbean
saint kitts and nevis~~capital=basseterre;location=caribbean
dominica~~capital=roseau;location=caribbean
guyana~~capital=georgetown;location=south america
suriname~~capital=paramaribo;location=south america
solomon islands~~capital=honiara;location=oceania
vanuatu~~capital=port vila;location=oceania
samoa~~capital=apia;location=oceania
tonga~~capital=nukualofa;location=oceania
tuvalu~~capital=funafuti;location=oceania
kiribati~~capital=south tarawa;location=oceania
marshall islands~~capital=majuro;location=oceania
federated states of micronesia~~capital=palikir;location=oceania
palau~~capital=ngerulmud;location=oceania
nauru~~location=oceania
"""))
infer=G.infer
