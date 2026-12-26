# SPDX-License-Identifier: Apache-2.0
"""Comparative public law, constitutional concepts and institutional safeguards."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r31h_public_law",concept_rows("""
rule of law~~constitutional principle~public power constrained by law|government bound by publicly applicable law;legal accountability and predictable rules|opposes arbitrary rule~function=constrain public authority through law
constitutional supremacy~~constitutional principle~constitution superior to ordinary legislation|inconsistent laws invalid or disapplied;constitutional norms govern lower legal rules|hierarchy of constitutional norms~function=establish higher binding constitutional norms
parliamentary sovereignty~~constitutional principle~legislature ultimate lawmaking authority|parliament may make or unmake laws;ordinary courts cannot invalidate primary statutes merely as unconstitutional in classical model|legislative supremacy~function=ground ultimate legislative authority
constitutionalism~~political legal theory~government limited by constitutional rules|public powers subject to fundamental constraints;institutional safeguards against arbitrary authority|not merely possession of written constitution~function=limit exercise of governmental power
due process~~constitutional principle~fair legal procedures before deprivation|notice and opportunity to be heard;lawful adjudication of protected interests|process protection~function=protect fairness of legal deprivation
procedural due process~~due process~adequate notice and opportunity to contest|fair decision procedure before deprivation;process rather than substance of law|impartial hearing safeguards~function=ensure legally fair procedures
substantive due process~~due process~constitutional constraint on content of certain laws|protects substantive liberty against unjustified government interference;independent of adequacy of procedures|substantive rights review~function=review substance of governmental restrictions
equal protection~~constitutional principle~similarly situated persons treated consistently under law|government classifications subject to constitutional review;protection against unjustified discrimination|equal legal protection~function=constrain unjustified legal classifications
strict scrutiny~~constitutional review standard~compelling government interest|narrowly tailored measure;most demanding tier of conventional US constitutional review|high burden of justification~function=review serious rights restrictions or suspect classifications
intermediate scrutiny~~constitutional review standard~important governmental objective|substantial relationship between means and objective;middle tier of conventional US review|stronger than rational basis~function=review specified classifications under intermediate standard
rational basis review~~constitutional review standard~legitimate governmental interest|rational relation to objective;generally deferential review|low threshold of justification~function=review ordinary legal classifications deferentially
proportionality review~~constitutional review standard~legitimate aim and suitable means|necessity and balancing of burdens;assessment of less restrictive alternatives|structured means-end inquiry~function=assess justification of rights limitations
suitability limb~~proportionality review~measure capable of advancing legitimate aim|rational connection between means and objective;initial means-end inquiry|assesses effectiveness of measure~function=test whether measure advances aim
necessity limb~~proportionality review~less restrictive equally effective alternative|least impairing available means;comparison of feasible measures|avoid avoidable rights burdens~function=test whether lesser restriction suffices
proportionality in strict sense~~proportionality review~balance importance of objective and rights burden|weigh competing interests;overall fair balance between benefit and interference|final balancing stage~function=assess balance of justified benefit and burden
habeas corpus~~constitutional remedy~challenge legality of detention|court directs custodian to justify confinement;judicial safeguard of personal liberty|review of detention authority~function=review legality of detention
mandamus~~public law remedy~order public officer to perform mandatory legal duty|compels performance rather than discretionary outcome;extraordinary writ for required action|public duty enforcement~function=compel nondiscretionary legal duty
certiorari~~public law remedy~higher court orders record for review|discretionary review or quashing depending on system;superior tribunal examines lower decision|review writ~function=bring lower decision before reviewing court
quo warranto~~public law remedy~challenge authority to hold public office|asks by what warrant office occupied;tests legal entitlement to public position|officeholding validity inquiry~function=test legal authority to hold office
ultra vires~~administrative law doctrine~act beyond legal powers|authority exceeds statutory or delegated competence;invalidity through lack of legal authorization|acts outside conferred authority~function=identify acts beyond authorized powers
intra vires~~administrative law doctrine~act within granted legal powers|falls inside statutory competence;authority acts within legal scope|within conferred power~function=identify authorized acts
legitimate expectation~~administrative law doctrine~expectation generated by official promise or established practice|administrative fairness when departing from representation;may concern procedure or substantive benefit depending on jurisdiction|public authority induced reliance~function=protect qualifying expectations in administration
natural justice~~administrative law doctrine~fair hearing and unbiased decision maker|right to be heard and rule against bias;procedural fairness in adjudication|common law procedural principles~function=ensure hearing and impartiality
audi alteram partem~~natural justice~hear the other side|give affected party opportunity to respond;no condemnation without hearing|procedural participatory safeguard~function=ensure opportunity to be heard
nemo judex in causa sua~~natural justice~no one judge in own cause|rule against bias or conflicting interest;impartial adjudicator required|disqualifies personal interest in dispute~function=ensure impartial decision maker
administrative exhaustion~~administrative procedure~use available agency remedies before court review|complete prescribed administrative process;allows agency first opportunity to correct matter|prerequisite to some judicial review~function=sequence administrative remedies before review
notice-and-comment rulemaking~~administrative procedure~proposed rule publicly announced|opportunity for affected persons to submit comments;agency considers relevant submissions before final rule|participatory rulemaking~function=permit public input in administrative rules
judicial restraint~~judicial philosophy~courts exercise caution in invalidating elected branches decisions|deference to political branches;avoid broad constitutional rulings when unnecessary|limited judicial intervention~function=limit court displacement of political choices
judicial activism~~judicial philosophy~courts take active role in developing or enforcing constitutional norms|willingness to invalidate government action;expansive judicial interpretation|assertive judicial role~function=characterize assertive judicial review
living constitutionalism~~interpretive theory~constitutional meaning applied in light of changing conditions|evolving social understandings;interpretation responsive to contemporary circumstances|dynamic constitutional interpretation~function=adapt constitutional interpretation over time
originalism~~interpretive theory~constitutional meaning anchored to adoption-era meaning|original public meaning or related originalist account;historical meaning constrains interpretation|fixed original meaning~function=anchor constitutional interpretation historically
textualism~~interpretive theory~legal text ordinary or technical meaning central|interpret wording in context;emphasis on enacted words rather than unexpressed legislative intentions|text-focused interpretation~function=interpret law through enacted language
purposivism~~interpretive theory~interpret legal provision in light of statutory purpose|objective or mischief sought to address;meaning assessed relative to legislative scheme|purpose-focused interpretation~function=interpret law through statutory purpose
ejusdem generis~~interpretive canon~general words following specific list|general category limited to same kind as listed items;shared class inferred from enumerated particulars|same-kind interpretive canon~function=interpret general words by listed class
noscitur a sociis~~interpretive canon~word meaning known by associated words|context of neighboring terms informs meaning;resolve ambiguity through surrounding language|association-based interpretation~function=interpret terms through associated words
expressio unius~~interpretive canon~express inclusion of one may imply exclusion of another|enumerated items treated as deliberate choices;omission may carry significance|express mention inference~function=infer possible exclusion from enumeration
lex specialis~~interpretive principle~specific rule prevails over general rule on same subject|overlapping norms at comparable authority;more targeted provision governs particular case|specificity priority~function=resolve general-specific rule conflicts
lex posterior~~interpretive principle~later rule may supersede earlier conflicting rule|same-level norms inconsistent;later enactment priority under applicable doctrine|temporal priority~function=resolve same-level temporal conflict
lex superior~~interpretive principle~higher legal norm prevails over lower conflicting norm|hierarchical authority conflict;lower rule subordinated to superior law|priority by legal rank~function=resolve conflicts through legal hierarchy
severability~~constitutional remedy~invalid provision removed while remainder survives|remainder independently operable;preserve valid portions of enactment|distinguishes partial from total invalidity~function=retain independently valid legislation
facial challenge~~constitutional litigation~challenge legal provision broadly on its face|asks invalidity beyond particular application;general validity rather than single factual operation|wide scope of constitutional challenge~function=challenge general validity of provision
as-applied challenge~~constitutional litigation~challenge law as applied to given circumstances|specific factual context central;does not necessarily invalidate all applications|case-specific constitutional objection~function=test legality of particular application
constitutional convention~~constitutional practice~nonlegal political rule guiding officeholders|recognized binding political expectation;enforced politically rather than ordinary courts|unwritten constitutional practice~function=guide public office conduct politically
reserved powers~~federalism concept~powers retained by constituent governments|not delegated to central authority;constitutional allocation of residual competence|preservation of subnational authority~function=allocate retained powers
enumerated powers~~federalism concept~powers expressly listed in constitution|central or designated authority limited to specified subjects;textual grant of competence|explicit constitutional authorization~function=identify express governmental powers
implied powers~~federalism concept~powers inferred as necessary to execute express powers|not individually listed;derived from granted authority and constitutional structure|incidental authority~function=enable execution of express competence
preemption doctrine~~federalism concept~higher-level law displaces conflicting lower-level law|central law governs overlapping area;express or implied displacement under governing system|vertical supremacy conflict~function=resolve intergovernmental legal conflict
subsidiarity~~governance principle~decisions made at lowest effective level|higher authority intervenes when objectives cannot adequately achieved locally;balance decentralization with effectiveness|local competence priority~function=allocate decisions to effective local level
sunset clause~~legislative mechanism~law expires after specified date|continuation requires renewal;temporary authorization with automatic termination|time-limited enactment~function=limit duration of legal authority
grandfather clause~~legislative mechanism~existing situations exempt from new requirements|earlier status retains protection;new rule applies prospectively to later cases|transitional exception~function=protect qualifying existing arrangements
ex post facto law~~constitutional concept~retroactive criminal disadvantage|conduct criminalized or punishment increased after occurrence;retrospective penal restriction|constitutional prohibition in some systems~function=identify retrospective penal legislation
bill of attainder~~constitutional concept~legislative punishment of specified persons|punishment without judicial trial;legislature determines targeted guilt or penalty|prohibition in US constitutional law~function=distinguish legislative punishment without trial
"""),entity_rows("""
constitution of norway~~year=1814;location=norway;domain=constitutional law
constitution of belgium~~year=1831;location=belgium;domain=constitutional law
constitution of india~~year=1949;location=india;domain=constitutional law
constitution of japan~~year=1946;location=japan;domain=constitutional law
basic law for the federal republic of germany~~year=1949;location=germany;domain=constitutional law
constitution of the fifth french republic~~year=1958;location=france;domain=constitutional law
constitution of south africa 1996~~year=1996;location=south africa;domain=constitutional law
constitution act 1982~~year=1982;location=canada;domain=constitutional law
canadian charter of rights and freedoms~~year=1982;location=canada;domain=constitutional rights
petition of right~~year=1628;location=united kingdom;domain=constitutional history
act of settlement 1701~~year=1701;location=united kingdom;domain=constitutional history
parliament act 1911~~year=1911;location=united kingdom;domain=constitutional history
human rights act 1998~~year=1998;location=united kingdom;domain=human rights law
administrative procedure act united states~~year=1946;location=united states;domain=administrative law
freedom of information act united states~~year=1966;location=united states;domain=access to government records
european convention on human rights~~year=1950;domain=human rights law
american convention on human rights~~year=1969;domain=human rights law
african charter on human and peoples rights~~year=1981;domain=human rights law
"""))
infer=G.infer
