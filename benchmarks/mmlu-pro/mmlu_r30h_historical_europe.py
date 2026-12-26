# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_historical_europe",concept_rows("""
polis~~ancient political unit~autonomous Greek civic community|self-governing ancient Greek city;citizens participate in civic institutions|Greek city-state~function=organize local Greek political life
helotage~~ancient labor institution~dependent agricultural laborers|helots tied to land;serve Spartan ruling citizens|Spartan forced agrarian labor~function=provide dependent agrarian labor
roman patron-client relationship~~ancient social institution~patron grants protection and favors|socially superior patron;client owes loyalty and services|reciprocal unequal obligations~function=organize asymmetric personal obligation
roman republic senate~~ancient political institution~council of elite Romans|body of senators;advises magistrates on policy|Roman republican government~function=deliberate on republican governance
roman tribune~~ancient political office~plebeian representative|tribune of plebs;protects plebeian interests through veto|sacrosanct magistrate~function=represent plebeian interests
principate~~roman political period~emperor as first citizen|princeps retains republican forms;actual authority concentrated|early imperial arrangement~function=combine imperial authority with republican forms
dominate~~roman political period~openly autocratic emperor|imperial ruler styled lord;centralized late imperial administration|late roman imperial period~function=identify overt late imperial monarchy
pax romana~~roman historical period~relative internal stability|long period of imperial peace;Roman empire under early emperors|comparatively secure commerce~function=describe imperial stability
diocletian tetrarchy~~roman administrative system~four rulers|two augusti and two caesars;divide imperial administration|fourfold imperial leadership~function=coordinate multiple imperial rulers
benefice~~medieval institution~grant provides revenue|office or land income;held in exchange for service|revenue attached to service~function=compensate medieval service
investiture controversy~~medieval political conflict~appointment of church officials|bishop appointment authority;pope and secular rulers dispute|control ecclesiastical offices~function=describe church-state appointment dispute
scholasticism~~medieval intellectual movement~systematic rational disputation|dialectical analysis;reconcile reason with religious authority|medieval universities~function=systematize theological and philosophical reasoning
simony~~ecclesiastical practice~buying or selling ecclesiastical office|trade in spiritual privileges;payment for church office|commercialization of spiritual authority~function=identify improper sale of spiritual office
renaissance humanism~~intellectual movement~study classical texts|Greek and Latin literature;studia humanitatis|cultivation of human excellence~function=revive classical humanities
civic humanism~~intellectual movement~classical republican values|humanist scholarship;active civic participation|public virtue and republican citizenship~function=connect humanist learning with civic life
confessionalization~~early modern political process~state and churches organize confessional identity|religious discipline strengthened;political consolidation|confessional boundaries institutionalized~function=structure early modern religious-political identity
absolutism~~historical political doctrine~centralized monarchical authority|sovereign ruler claims supreme power;limited institutional constraint|royal authority concentrated~function=legitimate concentrated monarchy
enlightened absolutism~~historical political doctrine~absolute monarch retains sovereignty|centralized monarchy;adopts rational administrative reforms|enlightenment-inspired policy~function=combine monarchy with selected rational reforms
balance of power diplomacy~~international political principle~prevent one state domination|counterweight dominant power;alliances or coordination|maintain equilibrium among powers~function=constrain hegemonic dominance
concert of europe~~historical diplomatic system~great-power consultation|European major powers coordinate;post-Napoleonic order|maintain regional stability~function=manage interstate order through consultation
continental system~~historical trade policy~Napoleonic trade restrictions|block British commerce;continental European ports closed|economic pressure on Britain~function=restrict British trade
chartism~~british political movement~working-class mass campaign|Peoples Charter;demands parliamentary electoral reform|nineteenth-century Britain~function=seek wider political representation
corn laws~~british historical policy~tariffs on imported grain|protect domestic grain producers;British trade restrictions|raises domestic grain prices~function=protect domestic agricultural prices
reform act movement~~british historical process~reform parliamentary representation|redistribution of parliamentary seats;expanded voting franchise|nineteenth-century reforms~function=change parliamentary electoral representation
utopian socialism~~historical political doctrine~ideal cooperative communities|social reform through planned communities;pre-Marxian socialist thought|ethical models of cooperation~function=propose cooperative social organization
young italy~~political movement~Italian national unification|republican nationalism;Giuseppe Mazzini|popular national movement~function=promote Italian republican unity
risorgimento~~historical movement~Italian national unification|Italy unified;nineteenth-century nationalist movement|creation of unified Italian state~function=unify Italian territories
realpolitik~~political practice~pragmatic power considerations|practical national interests;strategy based on existing power|rather than ideological commitments~function=prioritize pragmatic political objectives
duma~~russian political institution~representative legislative assembly|Russian parliamentary body;established after 1905 revolution|imperial legislature~function=provide parliamentary representation
zemstvo~~russian historical institution~elected local council|provincial district administration;local services financed|late imperial Russia~function=administer local public services
new economic policy~~historical economic policy~limited private trade permitted|markets partially restored;early Soviet economy|state retained major industries~function=restore limited market activity
collectivization agriculture~~historical economic policy~individual farms consolidated|collective farms formed;state-directed agricultural reorganization|Soviet agricultural policy~function=reorganize farms collectively
welfare consensus~~historical political arrangement~postwar cross-party acceptance|expanded social welfare programs;economic intervention accepted|postwar European settlement~function=maintain broad welfare-state governance
european integration~~historical political process~European states pool authority|institutional economic and political cooperation;common European institutions|shared regional governance~function=coordinate regional European policy
"""),entity_rows("""
cleisthenic reforms~~location=athens
peloponnesian war~~start_year=431 bce;end_year=404 bce;location=greece
battle of chaeronea~~year=338 bce;location=greece
first punic war~~start_year=264 bce;end_year=241 bce;location=western mediterranean
second punic war~~start_year=218 bce;end_year=201 bce;location=western mediterranean
third punic war~~start_year=149 bce;end_year=146 bce;location=carthage
edict of milan~~year=313;location=roman empire
first council of nicaea~~year=325;location=nicaea
division of roman empire 395~~year=395;location=roman empire
end of western roman empire~~year=476;location=western roman empire
coronation of charlemagne~~year=800;location=rome
treaty of verdun~~year=843;location=verdun
founding of university of bologna~~year=1088;location=bologna
norman conquest of england~~year=1066;location=england
domesday book~~year=1086;location=england
concordat of worms~~year=1122;location=worms
founding of kingdom of portugal~~year=1143;location=portugal
hundred years war~~start_year=1337;end_year=1453;location=france
plantagenet dynasty~~start_year=1154;end_year=1485;location=england
tudor dynasty~~start_year=1485;end_year=1603;location=england
stuart dynasty in england~~start_year=1603;end_year=1714;location=england
edict of nantes~~year=1598;location=france
defenestration of prague 1618~~year=1618;location=prague
thirty years war~~start_year=1618;end_year=1648;location=central europe
english civil war begins~~year=1642;location=england
restoration of english monarchy~~year=1660;location=england
acts of union 1707~~year=1707;location=great britain
treaty of utrecht~~year=1713;location=utrecht
seven years war~~start_year=1756;end_year=1763
treaty of paris 1763~~year=1763;location=paris
constitution of poland 1791~~year=1791;location=poland
napoleonic civil code~code napoleon~year=1804;location=france
holy roman empire dissolution~~year=1806;location=central europe
belgian independence declaration~~year=1830;location=belgium
slavery abolition act 1833~~year=1833;location=united kingdom
corn laws repeal~~year=1846;location=united kingdom
crimean war~~start_year=1853;end_year=1856
treaty of paris 1856~~year=1856;location=paris
emancipation reform of russia~~year=1861;location=russian empire
austro-hungarian compromise~~year=1867;location=austria-hungary
third french republic~~start_year=1870;end_year=1940;location=france
german empire constitution 1871~~year=1871;location=german empire
triple alliance 1882~~year=1882;location=europe
entente cordiale~~year=1904;location=europe
finland declaration of independence~~year=1917;location=finland
weimar constitution~~year=1919;location=germany
irish free state establishment~~year=1922;location=ireland
lateran treaty~~year=1929;location=rome
spanish second republic~~start_year=1931;end_year=1939;location=spain
constitution of ireland 1937~~year=1937;location=ireland
benelux customs convention~~year=1944;location=london
constitution of italian republic adoption~~year=1947;location=italy
founding of council of europe~~year=1949;location=london
north atlantic treaty~~year=1949;location=washington dc
schuman declaration~~year=1950;location=paris
european coal and steel community treaty~~year=1951;location=paris
warsaw pact~~year=1955;location=warsaw
european free trade association founding~~year=1960;location=stockholm
helsinki final act~~year=1975;location=helsinki
carnation revolution~~year=1974;location=portugal
spanish constitution 1978~~year=1978;location=spain
single european act signing~~year=1986;location=europe
schengen agreement~~year=1985;location=schengen
german reunification~~year=1990;location=germany
lisbon treaty signing~~year=2007;location=lisbon
"""))
infer=G.infer
