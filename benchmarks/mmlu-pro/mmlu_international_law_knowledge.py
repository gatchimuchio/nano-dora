# SPDX-License-Identifier: Apache-2.0
"""Educational public-international-law and comparative governance vocabulary.

General doctrinal mechanisms are described; the reader does not allocate legal
rights in actual cases or infer current treaty status.
"""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("international_law_knowledge",concept_rows("""
treaty~~international law source~written agreement|international agreement;governed by international law|between states and governed by international law~function=create international legal commitments
customary international law~international custom~international law source~general practice of states|consistent state practice;accepted as law|sense of legal obligation|opinio juris~component=state practice and opinio juris
opinio juris~~international custom element~state practice|conduct of states;belief that practice is legally required|sense of legal obligation~function=distinguish legal custom from habit
pacta sunt servanda~~treaty law principle~treaty in force|binding treaty;performed in good faith|good-faith performance~function=require good-faith performance of treaties
jus cogens~peremptory norm~international law norm~accepted by international community as a whole|accepted and recognized by community of states;no derogation permitted|non-derogable norm~function=limit derogation by agreement
erga omnes obligations~obligations erga omnes~international law norm~obligations owed to international community as a whole|owed toward all states;all states have legal interest|shared legal interest~function=express obligations toward international community
sovereign immunity~state immunity~international law doctrine~one state|foreign state;immunity from jurisdiction of courts|cannot generally be sued before foreign courts;another state's courts|domestic courts of another state~function=limit foreign judicial jurisdiction
diplomatic immunity~~international law doctrine~diplomatic agent|accredited diplomat;receiving state's jurisdiction|courts of receiving state;immunity from legal process|immunity from criminal jurisdiction~function=protect diplomatic functions
persona non grata~~diplomatic law concept~receiving state declares|host government declares;diplomat unacceptable|diplomatic agent no longer acceptable;recall of diplomat|mission withdraws diplomat~function=allow rejection of diplomatic agent
territorial jurisdiction~~jurisdiction basis~conduct within state territory|acts occurring in territory;state exercises jurisdiction|assertion of state legal authority~function=connect jurisdiction to conduct location
nationality jurisdiction~active personality principle~jurisdiction basis~conduct abroad|acts outside territory;person is national of state|offender's nationality;state exercises jurisdiction|assertion of state's legal authority~function=connect jurisdiction to nationality of actor
passive personality jurisdiction~~jurisdiction basis~conduct abroad|acts outside territory;victim is national of state|victim's nationality;state exercises jurisdiction|assertion of state's legal authority~function=connect jurisdiction to victim nationality
protective principle~~jurisdiction basis~conduct abroad|acts outside territory;threatens essential state interests|threatens state security;assertion of state jurisdiction|state exercises jurisdiction~function=protect vital state interests
universal jurisdiction~~jurisdiction basis~certain grave international crimes|specified crimes under international law;without territorial or nationality link|no traditional territorial link required~function=allow jurisdiction over specified international crimes
extradition~~international cooperation mechanism~formal surrender of person|transfer of accused or convicted person;requesting state|another state;criminal prosecution or punishment|criminal proceedings~function=transfer person for criminal process
mutual legal assistance~~international cooperation mechanism~states assist each other|cross-border cooperation;gather evidence|obtain documents and testimony;criminal proceedings|criminal investigation~function=facilitate cross-border evidence gathering
reservation~~treaty law concept~unilateral statement|statement made by state;when consenting to treaty|at ratification or accession;exclude or modify legal effect|modify application of provisions~function=limit effect of specified treaty provisions
ratification~~treaty law step~formal international act|international confirmation;expresses consent to be bound|establishes consent to treaty~function=express consent to treaty
accession~~treaty law step~state joins existing treaty|adheres to established treaty;without prior signature|through act of accession~function=join an existing treaty
denunciation~~treaty law step~state withdraws from treaty|termination of participation;notification of withdrawal|formal notice~function=terminate treaty participation where allowed
diplomatic protection~~international law mechanism~state invokes responsibility|state asserts international claim;injury to its national|wrong to its citizen;by another state|internationally wrongful act~function=invoke responsibility for injury to national
state responsibility~~international law doctrine~internationally wrongful act|breach of international obligation;attributable to state|state attribution~function=determine consequences of wrongful state conduct
reparation~~state responsibility remedy~internationally wrongful act|breach of obligation;make good injury|remedy harm caused~function=remedy injury from wrongful act
restitution in international law~~state responsibility remedy~restore situation|reestablish prior situation;before wrongful act|status quo ante~function=restore prior situation
compensation in international law~~state responsibility remedy~financially assessable damage|measurable economic loss;monetary payment|financial compensation;not made good by restitution|unrepaired injury~function=repair financially assessable harm
satisfaction~~state responsibility remedy~non-material injury|injury not financially compensable;acknowledgment of breach|apology|formal recognition of wrong~function=remedy non-material injury
adjudication~~dispute resolution mechanism~judicial body|international court;binding judgment|legal decision;dispute submitted|jurisdiction established~function=resolve dispute judicially
arbitration~~dispute resolution mechanism~parties select arbitrators|chosen arbitral tribunal;binding award|binding arbitral decision~function=resolve dispute through agreed tribunal
mediation~~dispute resolution mechanism~neutral third party|intermediary;facilitates negotiations|helps parties reach agreement;no imposed binding decision|without imposed binding decision|nonbinding process~function=facilitate negotiated agreement
conciliation~~dispute resolution mechanism~commission investigates dispute|conciliation commission;proposes terms of settlement|recommendation;nonbinding recommendation|proposal not binding~function=propose nonbinding settlement
good offices~~dispute resolution mechanism~third party establishes contact|intermediary brings parties together;does not propose substantive settlement|facilitates opening of talks~function=bring disputing parties together
territorial sea~~maritime zone~coastal state sovereignty|sovereignty over waters;up to 12 nautical miles|12 nautical miles from baselines~function=extend coastal sovereignty to adjacent sea
contiguous zone~~maritime zone~up to 24 nautical miles|24 nautical miles from baselines;customs fiscal immigration or sanitary laws|enforce specified laws~function=prevent or punish specified coastal-law infringements
continental shelf~~maritime zone~seabed and subsoil|submerged prolongation;sovereign rights over natural resources|exploration and exploitation of seabed resources~function=allocate seabed resource rights
high seas~~maritime zone~beyond national jurisdiction|outside territorial and exclusive economic zones;freedom of navigation|freedoms of all states~function=preserve maritime freedoms
innocent passage~~maritime navigation right~passage through territorial sea|navigation through territorial waters;continuous and expeditious|without prejudice to peace good order or security~function=permit qualifying maritime transit
refugee status~~international protection category~well-founded fear of persecution|well-founded persecution fear;outside country of nationality|outside habitual residence;protected grounds|race religion nationality particular social group or political opinion~function=recognize international protection
non-refoulement~~international protection principle~prohibits return|must not return person;to territory where persecution or specified serious harm threatens|risk to life or freedom~function=prevent prohibited return to danger
stateless person~~international legal status~not considered a national|no state recognizes as national;under operation of its law|under nationality law~function=identify absence of nationality
diplomatic recognition~~international political-legal mechanism~formal acknowledgment|acknowledges;state or government|international legal or political status~function=acknowledge state or government
international organization~~international institution~established by states or treaty|constituted by international agreement;permanent organs|institutional structure;common purposes|joint functions~function=coordinate collective international purposes
collective self-defense~~international security concept~armed attack against state|victim state suffers armed attack;other state assists at request|collective assistance requested~function=assist victim state against armed attack
"""),entity_rows("""
united nations~~seat=new york city;year=1945;function=maintain international peace and security
international court of justice~icj~seat=the hague;function=settle legal disputes between states
international criminal court~icc~seat=the hague;function=try individuals for crimes within its jurisdiction
permanent court of arbitration~pca~seat=the hague;year=1899;function=facilitate international arbitration
international labour organization~ilo|international labor organization~seat=geneva;year=1919;function=promote international labor standards
world health organization~who~seat=geneva;year=1948;function=coordinate international public health
international maritime organization~imo~seat=london;function=promote maritime safety and pollution prevention
international civil aviation organization~icao~seat=montreal;function=develop international civil aviation standards
world intellectual property organization~wipo~seat=geneva;function=promote international intellectual property cooperation
united nations educational scientific and cultural organization~unesco~seat=paris;year=1945;function=promote education science and culture
international monetary fund~imf~seat=washington, d.c.;function=promote international monetary cooperation
world trade organization~wto~seat=geneva;year=1995;function=administer multilateral trade rules
international atomic energy agency~iaea~seat=vienna;year=1957;function=promote peaceful nuclear cooperation and safeguards
council of europe~~seat=strasbourg;year=1949;function=promote human rights and rule of law
european court of human rights~ecthr~seat=strasbourg;function=adjudicate alleged violations of european convention on human rights
vienna convention on the law of treaties~vclt~year=1969;domain=treaty law
vienna convention on diplomatic relations~vcdr~year=1961;domain=diplomatic law
rome statute~~year=1998;domain=international criminal law
united nations convention on the law of the sea~unclos~year=1982;domain=law of the sea
convention relating to the status of refugees~1951 refugee convention|refugee convention~year=1951;domain=refugee law
convention on the rights of the child~crc~year=1989;domain=human rights
international covenant on civil and political rights~iccpr~year=1966;domain=human rights
international covenant on economic social and cultural rights~icescr~year=1966;domain=human rights
paris agreement~~year=2015;domain=climate change
montreal protocol~~year=1987;domain=ozone layer protection
"""))
infer=G.infer
