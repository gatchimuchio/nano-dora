# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_civil_law",concept_rows("""
offer in contract law~~contract formation element~definite proposed terms|specific promise terms;intent to be bound upon acceptance|invites assent~function=propose enforceable agreement terms
acceptance in contract law~~contract formation element~assent to offer terms|agrees to proposed terms;communicated acceptance|manifests agreement~function=manifest assent to exchange
consideration in contract law~~contract formation element~bargained-for exchange|reciprocal bargain;legal benefit or detriment|promise exchanged for performance~function=support bargain enforcement
promissory estoppel~~contract doctrine~promise reasonably relied upon|foreseeable reliance;detrimental change of position|injustice without enforcement~function=protect reasonable detrimental reliance
unilateral contract~~contract type~promise in exchange for performance|offer accepted by completed act;requested act performed|acceptance through performance~function=exchange promise for performed act
bilateral contract~~contract type~exchange of promises|promise for promise;each party undertakes obligation|reciprocal commitments~function=exchange mutual promises
void agreement~~contract status~no legal effect from outset|invalid from beginning;cannot be enforced by either party|never valid~function=identify legally ineffective agreement
voidable contract~~contract status~valid unless avoided|binding until rescinded;one protected party may cancel|power to avoid contract~function=permit protected party to avoid contract
express contract~~contract type~agreement stated in words|written or oral terms;explicit assent|terms directly expressed~function=record agreement through expressed terms
implied-in-fact contract~~contract type~agreement inferred from conduct|behavior manifests mutual assent;not expressed in words|actions establish bargain~function=infer agreement from conduct
unjust enrichment~~restitution doctrine~benefit retained at expense of another|received benefit from claimant;retention unjust without compensation|no justification for retained benefit~function=restore unjustly retained benefits
contract rescission~~contract remedy~unwinds agreement|cancels contract;restores parties to prior positions|undoes exchange~function=restore precontract position
expectation damages~~contract remedy~position if contract performed|benefit of bargain;compensate for promised performance|lost contractual value~function=protect expected contractual benefit
reliance damages~~contract remedy~expenses incurred in reliance|costs because of agreement;position if no contract made|restore preagreement economic position~function=reimburse detrimental reliance costs
restitution damages~~contract remedy~benefit transferred to defendant|value conferred;restore unjustly retained benefit|compensation for benefit received~function=restore value transferred
specific performance~~equitable remedy~court orders promised performance|compels contractual act;monetary damages inadequate|enforce actual obligation~function=compel promised performance
liquidated damages clause~~contract clause~predetermined sum payable upon breach|damages specified in agreement;reasonable forecast of loss|agreed damages amount~function=predetermine breach compensation
anticipatory repudiation~~contract doctrine~before performance due|prior to due date;clear refusal to perform|definite declaration of nonperformance~function=identify advance refusal of contractual performance
material breach~~contract doctrine~substantial failure of performance|significant contractual failure;goes to essential bargain|deprives expected contractual benefit~function=identify fundamental nonperformance
contract assignment~~contract transfer~transfer of contractual rights|assigns right to receive performance;assignor to assignee|third party receives entitlement~function=transfer contractual entitlement
delegation of duties~~contract transfer~transfer responsibility to perform|delegate performance duty;original obligor may remain liable|third party performs duty~function=transfer performance responsibility
novation~~contract doctrine~new obligation substituted|replacement contract or party;consent of relevant parties|prior obligation discharged~function=replace and discharge prior obligation
agency relationship~~private law relationship~agent acts on behalf of principal|acts for another;subject to principals control|consent to representation~function=enable authorized representation
actual authority~~agency doctrine~principal communicates permission to agent|principal authorizes conduct;agent reasonably believes authorized|direct manifestation to agent~function=authorize agent conduct through principal
apparent authority~~agency doctrine~principal manifestation to third party|representation by principal;third party reasonably believes agent authorized|reasonable third-party reliance~function=protect reasonable belief in agent authority
ratification in agency~~agency doctrine~principal later affirms act|adopts previously unauthorized act;knowledge of material facts|retroactive approval~function=adopt previously unauthorized act
fiduciary duty~~private law doctrine~position of trust|entrusted discretionary power;loyalty to beneficiary|acts in beneficiaries interest~function=protect entrusted beneficiary interests
tort negligence~~tort doctrine~failure to exercise reasonable care|breach of duty of care;causation and harm|injury caused by breach~function=impose liability for unreasonable harmful conduct
duty of care~~negligence element~legal obligation to exercise reasonable care|obligation owed to another;foreseeable risk of harm|standard of care~function=establish legally relevant care obligation
proximate cause~~causation doctrine~legal scope of liability|limits causal responsibility;foreseeable type of harm|not all factual consequences~function=limit liability to legally relevant consequences
actual cause~cause in fact~causation doctrine~but-for test|without defendants conduct;harm would not have occurred|factual causal connection~function=establish factual causal link
comparative negligence~~tort doctrine~plaintiff shares fault|claimant partly negligent;damages reduced proportionately|allocation by relative responsibility~function=adjust recovery according to fault
contributory negligence~~tort defense~plaintiff own negligence contributed|claimant contributed to injury;complete bar in traditional regime|traditional all-or-nothing defense~function=bar recovery under traditional rule
strict products liability~~tort doctrine~defective product|product defect causes harm;liability without proving seller negligence|commercial product distribution~function=impose liability for product defects
res ipsa loquitur~~evidentiary negligence doctrine~event ordinarily does not occur absent negligence|accident implies negligence;instrumentality under defendants control|circumstantial inference of fault~function=permit inference of negligence
defamation~~intentional tort~untrue factual statement about person|untrue reputation-harming statement;communicated to third party|reputational harm~function=protect reputation against wrongful statements
libel~~defamation type~written defamatory statement|defamation in durable form;publication to third party|reputational harm~function=address written defamation
slander~~defamation type~spoken defamatory statement|oral defamation;communicated to another person|reputational harm~function=address spoken defamation
false imprisonment~~intentional tort~intentional confinement|restricts freedom of movement;without lawful privilege|unconsented bounded confinement~function=protect liberty of movement
conversion in tort~~intentional tort~serious interference with personal property|wrongful dominion over chattel;deprives owner of control|substantial property interference~function=protect possessory rights in personal property
private nuisance~~property tort~substantial interference with use and enjoyment of land|unreasonable interference with land use;nonpossessory invasion|neighboring property interference~function=protect use and enjoyment of land
public nuisance~~property tort~interference with public right|harm to community-wide common right;affects general public|unreasonable interference with public interests~function=protect shared public rights
vicarious liability~~tort doctrine~employer liable for employees conduct|responsibility for another actors tort;within scope of employment|employment relationship~function=attribute qualifying employee liability to employer
easement~~property interest~nonpossessory right to use land|right over another persons land;limited specified use|without possession of land~function=allow limited use of another parcel
leasehold estate~~property interest~right to possess land for period|tenant possessory interest;landlord retains superior title|term of occupancy~function=confer temporary possessory interest
life estate~~property interest~property interest measured by life|duration of persons life;ends upon death of measuring life|future interest follows~function=limit estate to measuring life
fee simple absolute~~property interest~potentially indefinite duration|full inheritable estate;no future terminating condition|broad ownership rights~function=provide potentially perpetual ownership
joint tenancy~~co-ownership form~co-owners hold concurrent interests|joint owners;right of survivorship|deceased share passes to surviving tenants~function=provide survivorship co-ownership
tenancy in common~~co-ownership form~co-owners undivided shares|concurrent property ownership;no automatic survivorship|interest descends separately~function=allow independently inheritable shares
adverse possession~~property doctrine~actual open continuous possession|visible exclusive possession;hostile to titleholders interest|required statutory period~function=recognize title after qualifying possession
bailment~~property relationship~possession of personal property delivered|temporary custody of chattel;ownership remains with bailor|return or disposition expected~function=transfer custody without title
lien~~security interest~claim against property|encumbrance on asset;secures payment of debt|creditor security~function=secure obligation with property claim
mortgage~~property security interest~real property used as security|land secures debt;borrower grants security rights|repayment obligation~function=secure debt with real property
injunction~~equitable remedy~court order prohibits or requires conduct|judicial order to act or refrain;prevent or address ongoing harm|equitable relief~function=direct specific conduct
declaratory judgment~~civil remedy~court determines legal rights|declares legal relationship;without ordering damages or coercive relief|clarifies parties obligations~function=resolve rights uncertainty
statute of limitations~~procedural doctrine~deadline to commence claim|fixed filing period;time runs from qualifying accrual|bars untimely action~function=limit time for legal claims
burden of production~~evidentiary doctrine~introduce enough evidence|produce supporting evidence;threshold for issue to proceed|prima facie evidentiary showing~function=require evidence sufficient to raise issue
burden of persuasion~~evidentiary doctrine~convince factfinder|persuasion of trier of fact;applicable proof standard|risk of nonpersuasion~function=allocate obligation to establish issue
preponderance of evidence~~proof standard~more likely than not|greater probability of truth;ordinary civil standard|tips balance of probabilities~function=establish ordinary civil proof threshold
"""),entity_rows("""

"""))
infer=G.infer
