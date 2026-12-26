# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_history_americas_africa",concept_rows("""
tributary empire mesoamerica~~historical political institution~subject communities pay tribute|conquered polities owe goods;dominant imperial center|local rulers retain some authority~function=extract resources from subordinate communities
ayllu~~andean social institution~kinship-based community|collective kin group;shared land and labor obligations|Andean social organization~function=organize kinship and communal production
mita~~andean labor institution~rotational labor obligation|periodic compulsory labor;Inca state projects or colonial exploitation|community members assigned labor~function=mobilize labor through rotational obligation
quipu~khipu~andean record system~knotted cords|knots in colored strings;record numerical information|Andean administration~function=record numerical and administrative data
chinampa~~mesoamerican farming method~raised agricultural beds|artificial cultivated islands;shallow lake or wetland|intensive cultivation~function=produce crops in wetland settings
encomienda~~colonial labor institution~colonist receives tribute or labor rights|Spanish grant of indigenous labor;obligation to provide protection and religious instruction|colonial exploitation~function=allocate colonial tribute or labor rights
repartimiento~~colonial labor institution~allocated temporary indigenous labor|rotating compulsory labor;colonial officials assign workers|labor draft in Spanish America~function=allocate compulsory labor periods
hacienda~~colonial economic institution~large landed estate|agricultural estate;landowner controls labor and production|Spanish American economy~function=organize large landed production
mission system~~colonial institution~religious missionary settlement|Christian mission communities;conversion and settlement|colonial frontier institution~function=organize religious conversion and settlement
creole colonial elite~~colonial social category~European ancestry born in Americas|American-born descendants of Europeans;colonial intermediate status|distinct from peninsular-born officials~function=classify American-born colonial elites
peninsulares~~colonial social category~born in Iberian Peninsula|Spanish or Portuguese born;highest colonial offices often held|migrated to Americas~function=classify Iberian-born colonists
maroon community~~historical social institution~escaped enslaved people|self-established communities of formerly enslaved;independent settlements|resistance to enslavement~function=maintain autonomous communities
plantation economy~~historical economic system~large estates grow cash crops|export-oriented monocrop production;coerced labor historically common|economy centered on plantations~function=organize export agricultural production
cash crop~~agricultural concept~crops grown for sale|market-oriented crop;cultivation for income|rather than direct household consumption~function=generate agricultural income
indentured servitude~~historical labor institution~labor under fixed-term contract|works for specified years;passage or support in exchange|limited-term service obligation~function=exchange labor for contracted consideration
headright system~~colonial land policy~land grants for paid passage|acres granted for transporting settlers;encourage immigration|early colonial land allocation~function=incentivize colonial settlement
mercantile navigation laws~~colonial trade policy~trade carried in designated ships|colonial commerce restricted;metropolitan trade advantage|shipping restrictions~function=channel colonial trade
salutary neglect~~colonial policy term~loose enforcement of imperial trade laws|limited British colonial oversight;colonies exercise autonomy|relaxed imperial enforcement~function=describe informal colonial autonomy
republican virtue~~historical political idea~citizens prioritize public good|civic responsibility;subordinate private interests to common good|republican political culture~function=promote civic commitment
manifest destiny~~historical political doctrine~perceived inevitable territorial expansion|United States expansion westward;ideological justification for expansion|nineteenth-century American doctrine~function=justify territorial expansion
popular sovereignty territorial slavery~~historical political policy~territorial settlers decide slavery question|local popular vote;determine whether slavery permitted|antebellum territorial policy~function=delegate slavery decision to settlers
reconstruction era~~historical period~after American Civil War|reintegration former Confederate states;citizenship and political rights redefined|federal reconstruction policies~function=reorganize post-Civil War governance
sharecropping~~agrarian labor system~tenant farms land|landowner receives share of crop;farmer pays in harvest share|post-emancipation agricultural arrangement~function=exchange land use for crop shares
progressive era~~historical period~American reform movements|late nineteenth early twentieth century;address industrialization corruption and social problems|political and social reforms~function=identify American reform era
muckraking~~journalistic practice~investigative journalism|exposes corruption and social abuses;Progressive Era reform context|publicize hidden wrongdoing~function=expose social and political abuses
settlement house~~social reform institution~community center in impoverished neighborhood|social services and education;residents and volunteers work with neighborhood|urban reform institution~function=provide local support and civic education
new deal~~historical policy programme~Great Depression response|American economic crisis;relief recovery and reform programs|Franklin Roosevelt administration~function=respond to Depression through public programs
great society~~historical policy programme~American anti-poverty and civil rights programs|1960s reform agenda;Lyndon Johnson administration|expanded domestic social programs~function=address poverty and inequality through policy
black consciousness movement~~political social movement~psychological liberation|black self-affirmation;opposition to racial subordination|South African activism~function=promote self-affirmation against racial oppression
apartheid~~historical political system~institutionalized racial segregation|racial classification;unequal political and social rights|state-enforced South African segregation~function=impose racial hierarchy
indirect rule~~colonial governance model~govern through existing local authorities|colonial officials use indigenous rulers;local institutions mediate administration|limited direct staffing~function=administer colonies through local authorities
direct colonial rule~~colonial governance model~colonial officials administer directly|metropolitan appointed officials;indigenous authorities subordinated|centralized colonial bureaucracy~function=administer colonies through appointed officials
pan-africanism~~political movement~solidarity among Africans and diaspora|African unity;opposition to colonialism and racial oppression|transnational cooperation~function=promote African and diaspora solidarity
negritude~~cultural movement~affirm African and Black cultural identity|Francophone Black intellectuals;resist colonial cultural assimilation|literary and cultural reclamation~function=affirm African cultural identity
"""),entity_rows("""
olmec civilization~~location=mesoamerica
teotihuacan~~location=mexico
tikal~~location=guatemala
chichen itza~~location=mexico
palenque~~location=mexico
machu picchu~~location=peru;era=inca empire
tiwanaku~~location=bolivia
cusco inca capital~cusco~location=peru
great zimbabwe~~location=zimbabwe
axum obelisks~~location=ethiopia
lalibela rock-hewn churches~~location=ethiopia;domain=christianity
timbuktu~~location=mali
djenné great mosque~great mosque of djenne~location=mali;domain=islam
kingdom of aksum~~location=horn of africa
songhai empire~~location=west africa
mali empire~~location=west africa
kingdom of kongo~~location=central africa
benin bronze tradition~~origin=kingdom of benin;location=nigeria
treaty of tordesillas~~year=1494;location=tordesillas
founding of jamestown~~year=1607;location=virginia
mayflower compact~~year=1620;location=plymouth
founding of quebec city~~year=1608;location=quebec
navigation act of 1651~~year=1651;location=england
stamp act 1765~~year=1765;location=great britain
boston tea party~~year=1773;location=boston
articles of confederation adoption~~year=1781;location=united states
u.s. constitution ratification~united states constitution ratification~year=1788;location=united states
louisiana purchase~~year=1803;location=united states
mexican declaration of independence~~year=1821;location=mexico
brazilian declaration of independence~~year=1822;location=brazil
monroe doctrine~~year=1823;location=united states
seneca falls convention~~year=1848;location=new york
treaty of guadalupe hidalgo~~year=1848;location=mexico
canadian confederation~~year=1867;location=canada
emancipation proclamation~~year=1863;location=united states
u.s. fifteenth amendment ratification~~year=1870;location=united states
mexican constitution 1917~~year=1917;location=mexico
passage of u.s. nineteenth amendment~~year=1920;location=united states
social security act 1935~~year=1935;location=united states
organization of american states charter~~year=1948;location=bogota
brown v. board of education decision~~year=1954;location=united states
civil rights act of 1964~~year=1964;location=united states
voting rights act of 1965~~year=1965;location=united states
nafta entry into force~~year=1994;location=north america
treaty of asuncion~~year=1991;location=asuncion
ghana independence~~year=1957;location=ghana
nigeria independence~~year=1960;location=nigeria
kenya independence~~year=1963;location=kenya
organization of african unity founding~~year=1963;location=addis ababa
algerian independence~~year=1962;location=algeria
angola independence~~year=1975;location=angola
mozambique independence~~year=1975;location=mozambique
zimbabwe independence~~year=1980;location=zimbabwe
namibia independence~~year=1990;location=namibia
eritrea independence~~year=1993;location=eritrea
south african constitution adoption~~year=1996;location=south africa
african union founding~~year=2002;location=durban
south sudan independence~~year=2011;location=south sudan
"""))
infer=G.infer
