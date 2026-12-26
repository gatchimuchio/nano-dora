# SPDX-License-Identifier: Apache-2.0
"""General procedural and evidentiary vocabulary; not case-specific legal advice."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r31h_legal_procedure",concept_rows("""
subject matter jurisdiction~~jurisdiction~authority over type of dispute|power to hear category of case;court competence irrespective of personal consent|legal subject of litigation~function=determine power over case category
personal jurisdiction~~jurisdiction~authority over particular parties|court power over defendant;connection between defendant and forum|binding judgment against person~function=determine power over litigant
venue~~procedure~geographical place of litigation|proper district or location for trial;distinct from power to adjudicate|allocation among competent courts~function=allocate case to proper location
forum non conveniens~~procedure~court declines otherwise permissible jurisdiction|alternative forum more appropriate;balance convenience and interests|discretionary forum dismissal~function=choose appropriate forum
standing~~justiciability~party entitled to seek judicial decision|sufficient interest or concrete injury;relationship between litigant and requested remedy|threshold eligibility to sue~function=determine eligibility to litigate
ripeness~~justiciability~dispute sufficiently developed for review|avoids premature decision;actual or imminent controversy rather than speculation|timing requirement before adjudication~function=screen premature disputes
mootness~~justiciability~live controversy has ceased|events remove effective relief;dispute no longer legally redressable|post-initiation disappearance of controversy~function=screen disputes lacking live controversy
res judicata~claim preclusion~preclusion doctrine~final judgment bars relitigation of same claim|same parties or privies;merits judgment prevents repeated claim|claim-level finality~function=prevent repeated litigation of adjudicated claims
collateral estoppel~issue preclusion~preclusion doctrine~issue actually litigated and necessarily decided|prior final determination;same issue cannot be relitigated under applicable conditions|issue-level finality~function=prevent relitigation of decided issues
stare decisis~~legal reasoning~court follows established precedent|similar cases decided consistently;weight of prior judicial rulings|precedential adherence~function=promote continuity through precedent
ratio decidendi~~precedential reasoning~legal reasoning necessary to decision|ground essential to outcome;binding part of precedent|distinguished from incidental observations~function=identify controlling reasoning
obiter dictum~~precedential reasoning~judicial observation unnecessary to decision|incidental legal remark;not part of essential holding|persuasive rather than binding reasoning~function=identify nonessential judicial remarks
distinguishing precedent~~legal reasoning~prior case differs in material fact|declines application without overruling;explains factual or doctrinal distinction|precedent remains authoritative elsewhere~function=limit precedent through material differences
overruling precedent~~legal reasoning~court rejects prior legal rule as authority|prior decision no longer controlling on rule;change in precedent rather than case disposition|depart from earlier legal doctrine~function=replace prior legal rule
reversal on appeal~~appeal outcome~higher court overturns lower judgment|changes outcome of particular case;may remand for proceedings|appellate correction of case disposition~function=correct lower court judgment
remand~~appeal outcome~case sent back to lower tribunal|further proceedings required;appellate instructions govern next steps|return for reconsideration~function=return case for further proceedings
affirmance~~appeal outcome~higher court upholds lower judgment|appellate court leaves result standing;rejects requested reversal|judgment sustained~function=preserve lower judgment on review
de novo review~~standard of review~review without deference on issue|fresh assessment of legal question;reviewing court independent judgment|no presumption of correctness for reviewed determination~function=review issues independently
abuse of discretion review~~standard of review~review of discretionary decision|reversal for outside permissible range;deference to trial judge choices|examines arbitrariness or improper judgment~function=review discretionary decisions deferentially
clear error review~~standard of review~deference to factual findings|reverse when firm conviction of mistake;reviewing court does not retry facts|clearly erroneous standard~function=review findings of fact deferentially
pleading~~civil procedure~formal statement of claims or defenses|written allegations frame dispute;initiates and responds to legal action|defines litigation issues~function=frame disputed issues formally
discovery~~civil procedure~pretrial exchange of relevant information|parties obtain documents testimony and evidence;reduces surprise at trial|structured disclosure before adjudication~function=obtain information before trial
interrogatories~~discovery device~written questions directed to party|written verified answers;pretrial information request|formal discovery questions~function=obtain written discovery responses
request for admission~~discovery device~ask party to admit specified matter|narrow disputed facts or authenticity;admitted matters need not be proved normally|formal admission request~function=narrow issues for trial
summary judgment~~civil procedure~no genuine dispute of material fact|entitlement to judgment as matter of law;decision without full trial|resolves legally sufficient case from record~function=decide case without trial where material facts undisputed
default judgment~~civil procedure~party fails to respond or defend|court enters judgment due to procedural default;not ordinary contested determination|nonparticipation consequence~function=resolve action upon default
motion to dismiss~~civil procedure~request to terminate claim at threshold|challenge legal sufficiency or procedural defect;decided before full trial|assertion complaint cannot proceed~function=screen legally deficient actions
class action~~civil procedure~representative litigates for defined class|common issues affecting numerous persons;court authorizes collective representation|judgment may bind class members~function=aggregate similar claims representatively
joinder~~civil procedure~combines parties or claims in one proceeding|multiple disputes or participants litigated together;avoids duplicative actions|procedural consolidation of matters~function=combine related claims or parties
intervention~~civil procedure~nonparty enters ongoing action|seeks protection of interest affected by case;court permits participation|addition of interested outsider~function=permit interested nonparty participation
interpleader~~civil procedure~holder faces competing claims to property|stakeholder joins claimants to determine entitlement;avoid multiple inconsistent liabilities|disputed fund or item deposited~function=resolve competing claims to same stake
hearsay~~evidence doctrine~out-of-court statement offered for truth asserted|statement presented to establish its content;exclusion subject to exceptions|depends on purpose of offer~function=classify testimonial statements offered for truth
direct evidence~~evidence type~establishes fact without inferential chain|witness perceived fact directly;proves proposition if believed|contrasted with circumstantial reasoning~function=prove fact directly
circumstantial evidence~~evidence type~facts support inference to another fact|requires inferential reasoning;indirect proof of proposition|observations imply contested fact~function=prove fact through inference
relevance in evidence~~evidence criterion~tendency to make consequential fact more or less probable|logical bearing on disputed matter;fact of consequence to action|logical relationship to proof~function=screen evidence for material probative bearing
prejudicial evidence balancing~~evidence doctrine~probative value weighed against unfair prejudice|court may exclude relevant evidence;risk of improper decision substantially outweighs usefulness|balances benefit and unfair risk~function=protect fair adjudication from improper influence
authentication of evidence~~evidence doctrine~show item is what proponent claims|foundation identifying genuine or accurate item;prerequisite to admission of many exhibits|identity and provenance demonstration~function=establish evidentiary identity
chain of custody~~evidence practice~document possession and transfers of exhibit|trace handling continuously;support integrity and authenticity|records custodians and changes of possession~function=preserve provenance of evidence
best evidence rule~~evidence doctrine~original writing recording or photograph ordinarily required to prove contents|exceptions and duplicates may permit substitution;concerns proving content rather than all evidence|original-content requirement~function=establish content through reliable original evidence
expert testimony~~evidence type~specialized knowledge assists factfinder|qualified witness gives opinion within expertise;requires appropriate basis|scientific technical or specialized reasoning~function=provide specialized evidentiary interpretation
lay opinion~~evidence type~nonexpert opinion based on perception|helpful inference from firsthand observations;not specialized technical opinion|ordinary witness interpretation~function=permit perception-based ordinary opinion
impeachment of witness~~evidence practice~challenge credibility of witness|show inconsistency bias or defects of perception;affects weight of testimony|credibility attack rather than substantive impeachment of official~function=test witness reliability
prior inconsistent statement~~impeachment method~witness made earlier differing statement|contradicts current testimony;used to challenge credibility|comparison across statements~function=expose testimonial inconsistency
cross-examination~~trial procedure~questioning by opposing party|tests testimony through adversarial questions;examines perception and credibility|follows direct examination usually~function=test adverse testimony
leading question~~question form~suggests desired answer|contains implied answer for witness;often restricted on direct examination|question wording directs response~function=identify suggestive questioning
judicial notice~~evidence procedure~court accepts fact without ordinary proof|fact not subject to reasonable dispute under rules;formal recognition of established fact|dispenses with evidentiary presentation~function=recognize indisputable facts
privilege against self-incrimination~~procedural protection~person may refuse compelled incriminating testimony|protects against testimonial self-incrimination;compulsion restriction|personal procedural privilege~function=protect against compelled incrimination
attorney-client privilege~~evidence privilege~confidential communications seeking legal advice|protects disclosure of privileged communications;client and legal adviser relationship|distinct from broader ethical confidentiality~function=protect confidential legal advice communications
work-product protection~~litigation protection~materials prepared in anticipation of litigation|protects lawyer preparation from ordinary discovery;qualified protection for litigation materials|adversarial preparation confidentiality~function=protect litigation preparation
clear and convincing evidence~~proof standard~higher persuasion threshold than preponderance|strong probability or firm belief;below proof beyond reasonable doubt|intermediate proof burden~function=specify elevated civil proof threshold
proof beyond reasonable doubt~~proof standard~very demanding criminal guilt standard|excludes reasonable doubt based on evidence;prosecution bears burden on offense elements|not absolute certainty~function=protect against unjust criminal conviction
"""),entity_rows("""
marbury v madison~~year=1803;domain=judicial review;location=united states
brown v board of education~~year=1954;domain=equal protection;location=united states
gideon v wainwright~~year=1963;domain=right to counsel;location=united states
mapp v ohio~~year=1961;domain=exclusionary rule;location=united states
miranda v arizona~~year=1966;domain=interrogation safeguards;location=united states
terry v ohio~~year=1968;domain=reasonable suspicion;location=united states
new york times co v sullivan~~year=1964;domain=defamation and free expression;location=united states
tinker v des moines~~year=1969;domain=student expression;location=united states
baker v carr~~year=1962;domain=justiciability and apportionment;location=united states
gibbons v ogden~~year=1824;domain=interstate commerce;location=united states
mcculloch v maryland~~year=1819;domain=implied federal powers;location=united states
erie railroad co v tompkins~~year=1938;domain=federal civil procedure;location=united states
international shoe co v washington~~year=1945;domain=personal jurisdiction;location=united states
daubert v merrell dow pharmaceuticals~~year=1993;domain=expert evidence;location=united states
brady v maryland~~year=1963;domain=disclosure of favorable evidence;location=united states
donoghue v stevenson~~year=1932;domain=negligence;location=united kingdom
carlill v carbolic smoke ball co~~year=1892;domain=unilateral contracts;location=united kingdom
hadley v baxendale~~year=1854;domain=contract damages;location=united kingdom
salomon v a salomon and co ltd~~year=1896;domain=separate corporate personality;location=united kingdom
rylands v fletcher~~year=1868;domain=escape and strict liability;location=united kingdom
"""))
infer=G.infer
