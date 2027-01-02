# SPDX-License-Identifier: Apache-2.0
"""Independent disciplinary concept and directional relation declarations.

One line per concept: identity ^ explicit aliases ^ direct category ^ two or
more jointly sufficient observation windows ^ directional role witnesses.
No benchmark questions, options, labels, scored predictions, item identifiers
or item-specific adaptations are stored. References identify public educational
corpora for audit; the wording of each row is independently authored.
"""
# A source is an audit destination, not a claim that each individual row has
# already undergone source-by-source human verification.
SOURCES = {
    "biology": ("OpenStax Biology 2e", "https://openstax.org/details/books/biology-2e"),
    "business": ("OpenStax Principles of Management; Principles of Finance", "https://openstax.org/subjects/business"),
    "chemistry": ("OpenStax Chemistry 2e; Organic Chemistry", "https://openstax.org/subjects/science"),
    "computer science": ("NIST Dictionary of Algorithms and Data Structures", "https://xlinux.nist.gov/dads/"),
    "economics": ("OpenStax Principles of Economics 3e", "https://openstax.org/details/books/principles-economics-3e"),
    "engineering": ("MIT OpenCourseWare Mechanics & Materials I; Thermodynamics and Kinetics of Materials", "https://ocw.mit.edu/courses/3-205-thermodynamics-and-kinetics-of-materials-fall-2006/"),
    "health": ("OpenStax Anatomy and Physiology 2e", "https://openstax.org/details/books/anatomy-and-physiology-2e"),
    "history": ("OpenStax World History", "https://openstax.org/subjects/humanities"),
    "law": ("Cornell Legal Information Institute Wex (US legal terminology)", "https://www.law.cornell.edu/wex"),
    "mathematics": ("OpenStax Calculus and Introductory Statistics", "https://openstax.org/subjects/math"),
    "other": ("OpenStax Introduction to Anthropology; Introduction to Sociology", "https://openstax.org/details/books/introduction-anthropology"),
    "philosophy": ("Stanford Encyclopedia of Philosophy", "https://plato.stanford.edu/"),
    "physics": ("OpenStax University Physics, volumes 1–3", "https://openstax.org/details/books/university-physics-volume-1"),
    "psychology": ("OpenStax Psychology 2e", "https://openstax.org/details/books/psychology-2e"),
}

ROWS = {
"biology": """
aposematism^warning coloration^antipredator adaptation^conspicuous signal advertises a defense;potential predators can learn to avoid the signaled prey^function=advertise defense;target=potential predators
Batesian mimicry^^mimicry^harmless species resembles a defended species;resemblance reduces attack by predators familiar with the defended model^characteristic=harmless mimic of defended model;effect=predator avoidance
Mullerian mimicry^Müllerian mimicry^mimicry^multiple defended species share warning signals;predator learning is shared among defended species^characteristic=shared signal among defended species;effect=shared predator learning
ecological succession^^community ecology process^community composition changes through time;earlier communities are replaced by later assemblages^characteristic=temporal replacement of communities;target=ecological community
primary succession^^ecological succession^colonization begins on substrate lacking developed soil;soil and ecological communities develop over time^location=newly exposed substrate;characteristic=initial absence of developed soil
secondary succession^^ecological succession^disturbance disrupts a previously occupied community;soil persists after disturbance^characteristic=soil remains after disturbance;cause=community disturbance
niche partitioning^resource partitioning^community ecology process^coexisting species differentiate use of limiting resources;overlap in resource use decreases^effect=reduced resource overlap;target=limiting resources
keystone species^^ecological role^species has disproportionately large community effects relative to abundance;removal can substantially alter community structure^characteristic=disproportionate ecological effect;target=community structure
competitive exclusion principle^^ecological principle^species compete for same limiting resource under constant conditions;stable coexistence is unavailable for identical niches under the model^target=competing species;characteristic=exclusion under identical limiting niches
metapopulation^^population ecology concept^spatially separated local populations persist in habitat patches;dispersal links local populations and enables recolonization^component=linked local populations;characteristic=dispersal among patches
allopatric speciation^^speciation mechanism^geographic barrier separates gene pools;reproductive isolation evolves during separation^cause=geographic separation;effect=reproductive isolation
sympatric speciation^^speciation mechanism^reproductive isolation develops within shared geographic area;gene flow is reduced despite geographic overlap^characteristic=speciation within shared area;effect=reproductive isolation
cladogenesis^^evolutionary process^ancestral lineage branches into distinct lineages;lineage diversity increases through evolutionary splitting^effect=branching of lineages;target=ancestral lineage
anagenesis^^evolutionary process^single lineage changes over time;change occurs along lineage without branching^characteristic=change without lineage splitting;target=single lineage
"""
,
"business": """
working capital^^financial measure^current assets are compared with current liabilities;difference represents net short term financial resources^component=current assets minus current liabilities;function=measure net short term resources
cash conversion cycle^^operating finance metric^inventory and receivables occupy cash for a time;payables defer cash outflow and shorten net cycle^component=inventory receivable and payable intervals;function=measure net cash tie up interval
discounted cash flow^DCF^valuation method^expected future cash flows are projected;cash flows are converted to present values using discount rate^function=estimate present value of future cash flows;input=forecast cash flows
internal rate of return^IRR^investment appraisal measure^project cash flows are discounted at candidate rate;net present value equals zero at the defining rate^characteristic=discount rate yielding zero net present value;function=characterize investment return
payback period^^investment appraisal measure^cumulative project cash inflows recover original investment;elapsed time to recovery is measured^function=measure recovery time of initial outlay;input=initial investment and cash inflows
economic value added^EVA^performance measure^after tax operating profit is assessed;capital charge is subtracted from operating profit^component=operating profit less capital charge;function=measure economic profit after capital charge
balanced scorecard^^performance management framework^financial measures are combined with nonfinancial perspectives;performance measures are linked to strategic objectives^component=multiple strategic perspectives;function=translate strategy into performance measures
benchmarking^^management practice^process performance is compared with an external or internal reference;differences guide improvement opportunities^function=identify improvement from comparison;input=reference performance
span of control^^organizational design measure^manager has direct reporting relationships;number of direct reports characterizes scope of supervision^function=measure number of direct reports;target=manager
matrix organization^^organizational structure^people report along more than one formal authority dimension;functional and project responsibilities intersect^characteristic=multiple reporting dimensions;component=functional and project authority
job enrichment^^job design method^job gains greater responsibility and decision discretion;work design increases depth of task ownership^effect=greater task responsibility;target=job design
job rotation^^job design method^employee periodically moves among different assignments;varied assignments provide exposure to several work roles^function=broaden work experience;target=employee assignments
break even point^^cost volume profit concept^total revenue equals total cost;profit is zero at that sales volume^characteristic=zero profit sales volume;function=identify no profit no loss volume
inventory turnover^^operating finance metric^cost of goods sold is compared with average inventory;ratio represents replenishment and sales frequency over a period^function=measure inventory turnover frequency;component=cost of goods sold divided by average inventory
"""
,
"chemistry": """
amphiprotic species^^acid base concept^species can donate proton in one reaction;species can accept proton in another reaction^characteristic=ability to donate and accept protons;target=proton
diprotic acid^^acid class^one acid molecule has two ionizable protons;successive proton dissociations can occur^characteristic=two ionizable protons;product=successive conjugate bases
autoprotolysis^^acid base process^two molecules of same solvent exchange a proton;one molecule forms conjugate acid and the other conjugate base^product=solvent conjugate acid and base;characteristic=proton exchange between identical solvent species
standard enthalpy of formation^^thermochemical quantity^one mole of compound is formed;constituent elements begin in their reference states under standard conditions^function=characterize formation enthalpy from reference elements;unit=kilojoules per mole
Hess law^^thermochemical principle^enthalpy is a state function;reaction enthalpy is sum of enthalpies along component reaction steps^function=combine reaction enthalpies;characteristic=path independence of enthalpy change
homolytic bond cleavage^^bond cleavage^covalent bond is broken;each bonded atom retains one electron from the bonding pair^product=two radical fragments;characteristic=equal division of bond electron pair
heterolytic bond cleavage^^bond cleavage^covalent bond is broken;one fragment receives both bonding electrons^characteristic=unequal division of bond electron pair;product=ionic fragments in neutral bond example
nucleophile^^organic reaction role^reacting species supplies an electron pair;electron pair is used to form a bond to electron deficient center^function=donate electron pair in bond formation;target=electrophile
electrophile^^organic reaction role^reacting species accepts an electron pair;electron pair donation forms a bond to the species^function=accept electron pair in bond formation;target=nucleophile
tautomerism^^isomerization phenomenon^constitutional isomers interconvert;proton transfer and relocation of a double bond accompany common prototropic forms^characteristic=interconversion of constitutional isomers;effect=redistribution of proton and bond position
diastereomers^^stereoisomer category^compounds have same atomic connectivity and different spatial arrangements;compounds are not mirror images^characteristic=nonmirror image stereoisomers;target=stereoisomer comparison
enantiomers^^stereoisomer category^molecular structures are mirror images;mirror images cannot be superimposed^characteristic=nonsuperimposable mirror images;target=stereoisomer comparison
racemic mixture^^stereochemical mixture^both enantiomers are present in equal amounts;opposite optical rotations cancel in achiral conditions^component=equal amounts of enantiomers;effect=zero net optical rotation under matching conditions
steric hindrance^^molecular interaction^bulky groups obstruct close spatial approach;geometric obstruction can reduce accessibility or reaction rate^cause=spatial crowding;effect=reduced accessibility
"""
,
"computer science": """
union find^disjoint set union^data structure^elements are partitioned into disjoint sets;union and representative lookup operations maintain partition^function=maintain disjoint set partition;component=union and find operations
binary heap^^priority data structure^tree satisfies heap ordering property;complete binary tree shape supports efficient priority updates^function=maintain priority order;component=complete binary tree
Bloom filter^^probabilistic data structure^membership is represented by a bit array updated with multiple hash positions;membership queries can give false positives but standard insertion-only filter does not give false negatives^characteristic=possible false positives;component=bit array and hash functions
skip list^^ordered data structure^linked list elements are indexed across multiple levels;higher levels permit bypassing many nodes during search^function=accelerate ordered search;component=layered linked lists
red black tree^^balanced search tree^nodes carry one of two color labels;color constraints bound path lengths to leaves^characteristic=color constrained balance;function=maintain logarithmic search height
strongly connected component^^directed graph concept^every vertex can reach every other vertex within the group;group is maximal under mutual reachability^characteristic=maximal mutually reachable vertices;target=directed graph
articulation point^cut vertex^undirected graph concept^vertex is deleted from graph with incident edges;number of connected components increases^effect=increased component count on removal;target=undirected graph
bridge edge^cut edge^undirected graph concept^edge is removed while vertices remain;number of connected components increases^effect=increased component count on edge removal;target=undirected graph
minimum cut^^graph optimization problem^vertices are partitioned into two sets;sum of crossing edge capacities is minimized^function=minimize crossing capacity;target=graph partition
edit distance^^string measure^strings are transformed by allowed elementary edits;minimum cost of transformation is sought^function=measure minimum edit cost;target=string pair
lower bound complexity^^algorithm analysis concept^resource requirement is bounded from below for specified problem and model;bound applies to all algorithms or stated class^function=limit achievable efficiency from below;target=algorithm class
amortized analysis^^algorithm analysis method^resource cost is accumulated over a sequence of operations;average guarantee is obtained without needing random input^function=bound operation sequence cost;characteristic=sequence wide guarantee
memoization^^algorithm design technique^results of repeated subproblems are stored;later calls with same input reuse stored result^function=avoid repeated computation;component=stored subproblem results
iterative deepening depth first search^IDDFS^graph search method^depth limited search is repeated at increasing limits;memory use resembles depth first exploration^characteristic=increasing depth cutoffs;function=search progressively deeper layers
"""
,
"economics": """
monopsony^^market structure^one buyer faces numerous sellers in relevant market;buyer can exert purchasing market power^characteristic=single dominant buyer;target=input market
oligopsony^^market structure^few buyers account for purchases in relevant market;buyers can influence purchasing terms^characteristic=few dominant buyers;target=input market
monopolistic competition^^market structure^many firms sell differentiated products;firms face downward sloping demand for individual products^characteristic=many differentiated sellers;component=product differentiation
cartel^^market coordination structure^independent sellers agree to coordinate competitive conduct;agreement can restrict output or coordinate prices^function=coordinate seller conduct;characteristic=agreement among separate sellers
price discrimination^^pricing practice^seller charges different prices for comparable products;price differences cannot be fully explained by cost differences^characteristic=price differentiation beyond cost differences;target=customer or market segments
two part tariff^^pricing practice^buyer pays fixed access charge;usage is charged separately at per unit price^component=fixed fee and usage fee;function=price access and consumption separately
consumer surplus^^welfare measure^willingness to pay exceeds actual payment;difference measures net benefit to buyer^component=willingness to pay minus payment;target=buyers
producer surplus^^welfare measure^receipt exceeds minimum acceptable marginal amount;difference measures net benefit to seller^component=receipt minus minimum acceptable amount;target=sellers
terms of trade^^international economics measure^export prices are compared with import prices;ratio expresses purchasing power of exports over imports^component=export price index divided by import price index;function=measure relative export purchasing power
trade creation^^trade integration effect^integration replaces higher cost domestic supply with lower cost member imports;resource allocation can become more efficient^effect=replacement of higher cost domestic supply;cause=preferential trade integration
trade diversion^^trade integration effect^preferential agreement shifts purchases away from lower cost nonmember;imports instead come from higher cost member^effect=switch to higher cost member supplier;cause=discriminatory tariff preference
nominal interest rate^^financial quantity^loan return is expressed in monetary terms;rate is not adjusted for price level changes^characteristic=unadjusted for inflation;target=monetary return
real interest rate^^financial quantity^interest return is adjusted for price level changes;rate reflects change in purchasing power^characteristic=inflation adjusted return;target=purchasing power
natural monopoly^^market structure^single firm can supply entire relevant demand at lower cost than multiple firms;cost structure exhibits relevant scale advantage or subadditivity^characteristic=single supplier cost advantage;cause=subadditive cost over relevant output
"""
,
"engineering": """
shear stress^^mechanical quantity^force component acts tangential to a surface;force per area measures intensity of tangential traction^unit=pascal;characteristic=tangential force per area
normal stress^^mechanical quantity^force component acts perpendicular to a surface;force per area measures intensity of normal traction^unit=pascal;characteristic=normal force per area
engineering strain^^deformation quantity^change in reference length is measured;length change is divided by original length^component=length change divided by original length;unit=dimensionless
ductility^^material property^material undergoes appreciable plastic deformation before fracture;elongation or area reduction can characterize this capacity^function=characterize plastic deformation before fracture;target=material
toughness^^material property^material absorbs mechanical energy before fracture;stress strain curve area represents energy absorption per volume in tensile test^function=characterize energy absorption to fracture;unit=joules per cubic meter
fatigue^^material damage mechanism^repeated or fluctuating loading produces cumulative damage;cracks can propagate under repeated cycles^cause=cyclic loading;effect=progressive crack growth
plastic deformation^^material deformation mode^material experiences irreversible shape change;part of deformation remains after unloading^characteristic=permanent strain after unloading;target=material
elastic deformation^^material deformation mode^material changes shape while loaded;shape recovers upon removal of load within elastic regime^characteristic=recoverable deformation;target=material
yield strength^^material property^material begins specified permanent deformation under load;stress marks a defined onset of yielding^function=characterize onset of permanent strain;unit=pascal
thermal diffusivity^^transport property^thermal conductivity is compared with volumetric heat capacity;property controls rate of equilibration of temperature disturbances^component=thermal conductivity divided by volumetric heat capacity;unit=square meters per second
heat exchanger^^thermal device^fluids at different temperatures exchange thermal energy;streams can be separated by a conducting wall^function=transfer thermal energy between streams;component=heat transfer surface
regenerative braking^^energy recovery mechanism^vehicle kinetic energy is converted into electrical energy during deceleration;recovered energy is stored or reused where system permits^function=recover braking energy;effect=electrical energy recovery
flywheel energy storage^^energy storage technology^rotating mass stores mechanical kinetic energy;energy can be extracted by slowing rotation^component=rotating mass;function=store rotational kinetic energy
strain gauge^^measurement device^electrical resistance changes as sensing element is deformed;calibrated resistance change indicates strain^function=measure strain;target=mechanical deformation
"""
,
"health": """
ventilation perfusion ratio^VQ ratio^respiratory physiology measure^alveolar ventilation is compared with pulmonary blood flow;ratio reflects matching of air and blood supply^component=alveolar ventilation divided by perfusion;target=gas exchange matching
Bohr effect^^respiratory physiology mechanism^increased carbon dioxide or reduced pH alters hemoglobin binding;oxygen affinity decreases under these changes^effect=reduced hemoglobin oxygen affinity;cause=increased carbon dioxide or reduced pH
Haldane effect^^respiratory physiology mechanism^hemoglobin oxygenation changes blood carbon dioxide carrying capacity;oxygenated blood carries less carbon dioxide under equivalent conditions^effect=reduced carbon dioxide carriage upon oxygenation;target=hemoglobin
hypothalamic pituitary portal circulation^^endocrine anatomy concept^hypothalamic releasing signals enter portal vessels;blood carries signals to anterior pituitary^function=deliver hypothalamic regulatory hormones;target=anterior pituitary
juxtaglomerular apparatus^^renal anatomy concept^specialized nephron cells sense tubular salt or vascular pressure signals;renin release and local feedback participate in regulation^function=coordinate renal feedback and renin signaling;component=macula densa and juxtaglomerular cells
macula densa^^renal sensory structure^specialized tubular epithelium senses sodium chloride delivery;signals affect nearby glomerular arterioles and renin regulation^target=distal tubular sodium chloride;function=sense tubular salt delivery
myogenic response^^vascular autoregulation mechanism^vascular smooth muscle responds to increased vessel stretch;contraction helps resist pressure driven changes in flow^cause=vascular smooth muscle stretch;effect=pressure responsive constriction
sinoatrial node^SA node^cardiac conduction structure^specialized cardiac cells depolarize spontaneously;impulses normally initiate atrial activation^function=initiate normal heartbeat rhythm;location=right atrium
atrioventricular node^AV node^cardiac conduction structure^electrical impulses pass from atria toward ventricles;conduction delay permits coordinated ventricular filling^function=delay atrioventricular conduction;location=atrioventricular junction
motor end plate^^neuromuscular structure^postsynaptic region of skeletal muscle membrane contains acetylcholine receptors;transmitter from motor neuron initiates end plate depolarization^location=skeletal muscle neuromuscular junction;component=postsynaptic acetylcholine receptors
Golgi tendon organ^^sensory receptor^sensory endings respond to tension generated in tendon;afferent information represents muscle force^function=sense muscle tendon tension;location=musculotendinous region
muscle spindle^^sensory receptor^specialized intrafusal fibers respond to muscle stretch;afferents encode muscle length and change in length^function=sense muscle length and stretch;component=intrafusal muscle fibers
MHC class I^^immune presentation molecule^intracellular peptide material is displayed at cell surface;CD8 positive T cells recognize peptide complexes^target=CD8 positive T cells;characteristic=presentation of intracellular peptides
MHC class II^^immune presentation molecule^processed extracellular protein material is displayed by antigen presenting cells;CD4 positive T cells recognize peptide complexes^target=CD4 positive T cells;characteristic=presentation of exogenous peptides
"""
,
"history": """
Hellenistic period^^historical era^Greek cultural forms spread across successor kingdoms after Alexander;new centers combined Greek and regional traditions^characteristic=interaction of Greek and regional traditions;cause=division of Alexanders empire
Silk Roads^^historical trade network^overland and maritime routes linked distant regions of Eurasia;merchants carried goods and cultural practices through multiple hubs^function=connect interregional exchange;target=Eurasian trade
trans Saharan trade^^historical trade network^caravan routes connected North Africa and regions south of Sahara;commodities and beliefs moved through desert networks^function=connect exchange across Sahara;location=Sahara
Columbian exchange^^historical exchange process^organisms and crops moved between Old and New Worlds after transatlantic contact;movement transformed ecosystems and societies^characteristic=interhemispheric biological exchange;cause=transatlantic contact
Atlantic triangular trade^^historical trade pattern^commercial routes linked Europe Africa and Americas;different commodities and coerced human labor moved along connected routes^characteristic=three region Atlantic exchange;location=Atlantic basin
putting out system^^historical production system^merchants distribute materials to dispersed household workers;completed goods are collected for sale^characteristic=domestic dispersed production organized by merchants;target=household production
guild system^^historical economic institution^craft or merchant associations organize membership;rules govern training and commercial practice^function=regulate trade and apprenticeship;component=organized craft or merchant membership
feudal tenure^^historical landholding arrangement^landholding is linked to obligations between lord and tenant;rights in land are conditioned by specified service or duties^characteristic=landholding tied to obligations;target=land tenure
mercantilist tariff^^historical policy instrument^state imposes duties supporting favored domestic trade interests;trade policy is linked to accumulation and national economic strength^function=protect favored trade interests;target=international trade
printing press diffusion^^historical technological process^mechanized text reproduction enables greater circulation of written material;books and pamphlets reach expanding readerships^effect=expanded circulation of written material;cause=mechanized text reproduction
agrarian reform^^historical policy process^land ownership or tenure arrangements are changed by intervention;distribution of agricultural property rights is affected^target=agricultural land tenure;function=change landholding arrangements
enlightened absolutism^^historical political approach^monarchical concentration of authority is retained;selected reform ideas are applied from above^characteristic=top down reform under monarchy;target=state governance
constitutional monarchy^^political institution^monarch remains head of state;governmental power is limited by constitutional rules^characteristic=monarchy under constitutional constraints;component=monarch and constitutional framework
suffrage expansion^^historical political process^eligibility for participation in elections is broadened;previously excluded groups obtain voting rights^effect=broader voting eligibility;target=political electorate
"""
,
"law": """
standing doctrine^^US procedural concept^claimant must demonstrate an appropriate stake in dispute;constitutional federal standing requires injury causation and redressability^function=determine claimant eligibility;target=access to adjudication
mootness doctrine^^US justiciability doctrine^live legal controversy ceases to exist;court ordinarily cannot resolve issues lacking ongoing controversy subject to exceptions^characteristic=absence of ongoing controversy;function=screen disputes for live controversy
ripeness doctrine^^US justiciability doctrine^dispute is alleged before factual or legal issues have sufficiently developed;review may be premature under applicable doctrine^characteristic=premature adjudication;function=assess timing of review
subject matter jurisdiction^^US procedural concept^court authority depends on class of case;parties cannot create federal subject matter jurisdiction merely by consent^target=category of proceeding;characteristic=authority over type of case
personal jurisdiction^^US procedural concept^court authority is directed toward a particular party;basis for exercising authority is assessed under applicable rules^target=particular litigant;characteristic=authority over person
voir dire^^US trial procedure^prospective jurors are questioned;process assesses potential juror eligibility and impartiality^target=prospective jurors;function=assess juror suitability
amicus curiae^^US litigation role^person or organization is not party to litigation;submission can assist court with relevant perspective or legal argument^function=offer information or perspective to court;characteristic=nonparty participation
habeas corpus^^US remedial concept^detained person seeks judicial review of legality of detention;court assesses authority for custody^target=legality of detention;function=permit judicial review of custody
interpleader^^US procedural concept^stakeholder faces competing claims to same property or obligation;claimants can be joined to resolve competing entitlements^target=competing claims to same stake;function=resolve competing claims in one proceeding
declaratory judgment^^US judicial remedy^court determines rights or legal relations of parties;judgment can state rights without ordering coercive relief^function=declare legal rights or relations;characteristic=noncoercive declaration
parol evidence rule^^US contract doctrine^parties have adopted a writing as final expression;prior or contemporaneous extrinsic terms may be restricted by integration doctrine and exceptions^target=extrinsic agreement evidence;characteristic=restriction tied to final written agreement
unjust enrichment^^US restitution concept^one party receives benefit at expense of another;retention may be unjust under applicable legal principles^target=unjustly retained benefit;function=assess restitutionary liability
fiduciary duty^^legal obligation concept^relationship imposes duties arising from entrusted authority or confidence;actor must comply with applicable duties such as loyalty^target=entrusted relationship;component=duty of loyalty
mens rea^^criminal law concept^legal inquiry concerns culpable mental state;required state depends on offense definition^target=culpability requirement;characteristic=offense specific mental state
"""
,
"mathematics": """
kernel of linear map^null space^linear algebra concept^linear map sends certain domain vectors to zero vector;those vectors form a linear subspace of domain^target=zero vector preimages;characteristic=domain subspace
image of linear map^range of linear map^linear algebra concept^outputs arise by applying linear map to domain vectors;output set forms subspace of codomain^target=attainable output vectors;characteristic=codomain subspace
direct sum^^linear algebra construction^space is formed from component subspaces;each element has unique representation as sum of components^characteristic=unique component decomposition;component=component subspaces
quotient space^^linear algebra construction^vectors are grouped into cosets of subspace;operations on cosets induce vector space structure^component=cosets of subspace;target=equivalence classes
Gram Schmidt process^^linear algebra algorithm^linearly independent list of vectors is transformed;successive orthogonal components are obtained by subtracting projections^product=orthogonal basis;function=orthogonalize independent vectors
singular value decomposition^SVD^matrix decomposition^matrix is represented by orthogonal or unitary factors and diagonal rectangular factor;diagonal entries are nonnegative singular values^component=orthonormal factors and nonnegative singular values;target=matrix
spectral theorem for real symmetric matrices^^linear algebra theorem^matrix is real and symmetric;orthonormal eigenbasis diagonalizes matrix^characteristic=orthogonal diagonalization;target=real symmetric matrix
triangle inequality^^metric property^distance between two endpoints is bounded by a route through intermediate point;distance bound is sum of intermediate segment distances^characteristic=direct distance at most route length;target=metric
separable metric space^^metric space property^space admits countable dense subset;every nonempty open ball intersects that subset^characteristic=countable dense subset;target=metric space
connected space^^topological property^space cannot be partitioned into two disjoint nonempty relatively open sets;no separation of entire space exists^characteristic=absence of topological separation;target=topological space
Bolzano Weierstrass theorem for sequences^^analysis theorem^sequence of real numbers is bounded;there exists a convergent subsequence^characteristic=bounded sequence has convergent subsequence;target=bounded real sequence
intermediate value theorem^^analysis theorem^function is continuous on closed interval;every value between endpoint function values is attained^characteristic=attainment of intermediate values;target=continuous function
Rolle theorem^^analysis theorem^function continuous on interval and differentiable in interior has equal endpoint values;derivative vanishes at some interior point^characteristic=interior zero derivative under equal endpoints;target=differentiable function
Bayes theorem^^probability theorem^conditional probabilities are related in opposite conditioning directions;prior probability is updated using likelihood and marginal evidence^function=reverse conditional probability;component=prior likelihood and evidence
"""
,
"other": """
participant observation^^anthropological method^researcher participates in ordinary activities in community;observations are recorded to understand social practices in context^function=study practices through situated participation;target=social activities
ethnography^^anthropological method^researcher conducts systematic study of cultural life;written or other account interprets practices and meanings in context^product=contextual cultural account;function=document cultural practices
ethnocentrism^^cultural interpretation concept^evaluation uses standards of own cultural group;other cultures are judged through those standards^characteristic=judgment through own culture;target=other cultural practices
cultural relativism^^anthropological approach^cultural practices are interpreted in context of their own society;analysis avoids assuming one cultures categories are universally applicable^function=interpret practices in cultural context;target=cultural practices
enculturation^^anthropological learning process^individual learns norms and practices of surrounding culture;social experience transmits cultural knowledge^function=transmit cultural knowledge;effect=learning of cultural practices
acculturation^^anthropological change process^groups experience sustained cultural contact;patterns of behavior or cultural practice can change through contact^cause=sustained intercultural contact;effect=cultural pattern change
kinship system^^anthropological social structure^socially recognized relationships organize descent or alliance;relationships guide obligations and roles^function=organize socially recognized relationships;component=descent or alliance ties
exogamy^^marriage rule^marriage is expected outside designated social group;group boundary determines eligibility under the rule^target=marriage eligibility;characteristic=marriage beyond designated group
endogamy^^marriage rule^marriage is expected within designated social group;group boundary determines eligibility under the rule^target=marriage eligibility;characteristic=marriage within designated group
matrilineal descent^^kinship structure^descent membership follows maternal line;kin group affiliation passes through female links^characteristic=descent through maternal line;target=descent membership
patrilineal descent^^kinship structure^descent membership follows paternal line;kin group affiliation passes through male links^characteristic=descent through paternal line;target=descent membership
bilateral kinship^^kinship structure^kinship ties are recognized through maternal relatives and paternal relatives;both parental sides contribute to recognized kindred^characteristic=kinship recognition on both parental sides;component=maternal and paternal ties
iconography^^art analysis method^visual symbols and motifs are identified;conventional meanings of depicted subjects are interpreted^target=visual symbols and motifs;function=interpret conventional image meanings
ethnomusicology^^anthropological discipline^musical practices are studied in cultural and social context;research relates performance and meaning to communities^target=music in cultural context;function=study cultural meanings of musical practices
"""
,
"philosophy": """
externalism about justification^^epistemological theory^epistemic justification can depend on factors outside reflective access;reliability or objective relations can matter even when not internally accessible^characteristic=justification can depend on external factors;target=epistemic justification
reliabilism^^epistemological theory^belief arises from epistemically relevant process;reliability of belief forming process contributes to justification^target=belief forming process;characteristic=reliability based justification
fallibilism^^epistemological position^knowledge or justified belief can be compatible with possibility of error;certainty is not required in ordinary cases^characteristic=knowledge compatible with possibility of error;target=epistemic certainty
skepticism about external world^^epistemological position^possibility of skeptical alternatives challenges ordinary external world claims;questions whether justification establishes external world knowledge^target=external world knowledge;characteristic=challenge from skeptical alternatives
physicalism^^metaphysical thesis^all concrete entities or properties are physical or suitably dependent on physical reality;physical facts have fundamental ontological status^characteristic=physical ontological fundamentality;target=ontology
substance dualism^^philosophy of mind theory^mental and physical reality involve distinct kinds of substance;mind is not identical to bodily substance^characteristic=distinct mental and physical substances;target=mind body relation
property dualism^^philosophy of mind theory^mental properties differ fundamentally from physical properties;position need not posit two separate substances^characteristic=distinct mental properties;target=mind body relation
functionalism about mind^^philosophy of mind theory^mental states are individuated through causal roles;role relates inputs other states and behavioral outputs^characteristic=causal role individuation;target=mental states
compatibilism^^free will position^free will can coexist with causal determinism;freedom is not defined by absence of all deterministic causation^characteristic=compatibility of freedom and determinism;target=free will
incompatibilism^^free will position^free will and determinism cannot both obtain;determinism excludes the relevant conception of freedom^characteristic=incompatibility of freedom and determinism;target=free will
libertarianism about free will^^free will position^free will exists;determinism is incompatible with that freedom^component=free will and incompatibilism;target=free will
consequentialism^^normative ethical theory^rightness of action depends on consequences;comparison evaluates resulting states or outcomes under specified criterion^characteristic=rightness assessed by consequences;target=action evaluation
ethical particularism^^normative ethical theory^moral relevance of a feature can vary with context;general exceptionless principles are not required to explain moral judgment^characteristic=context dependent reasons;target=moral judgment
contractualism^^normative ethical theory^moral justification is related to principles others could reasonably accept;wrongness can depend on reasonable rejection of principles^characteristic=reasonable rejectability of principles;target=interpersonal moral justification
"""
,
"physics": """
angular impulse^^mechanical quantity^torque acts through a time interval;integral of torque equals change in angular momentum under stated conditions^component=time integral of torque;unit=newton meter seconds
moment of inertia^^rotational mechanical quantity^mass distribution is weighted by squared distance from rotation axis;quantity characterizes resistance to change in angular velocity for rigid body^component=mass weighted squared distances;unit=kilogram square meters
parallel axis theorem^^mechanical theorem^moment of inertia about center of mass axis is known;parallel displaced axis moment adds mass times squared axis separation^function=calculate inertia about parallel shifted axis;target=moment of inertia
center of pressure^^fluid mechanical concept^distributed pressure acts on surface;resultant pressure force has representative point of application^function=locate resultant pressure force;target=distributed pressure
Archimedes principle^^fluid mechanical principle^immersed body displaces fluid;buoyant force equals weight of displaced fluid under hydrostatic conditions^characteristic=buoyancy equals displaced fluid weight;target=immersed object
Pascal principle^^fluid mechanical principle^pressure increment is applied to confined static fluid;increment is transmitted through fluid under ideal conditions^effect=transmission of pressure increment;target=confined fluid
equipotential surface^^electrostatic concept^electric potential is constant across surface;electrostatic displacement along surface performs zero work by field^characteristic=constant electric potential;target=electric potential
electric dipole moment^^electromagnetic quantity^opposite charges are spatially separated;dipole moment depends on magnitude of charge and separation vector^unit=coulomb meter;component=charge times displacement vector
magnetic susceptibility^^material electromagnetic property^material magnetization is induced by applied magnetic field;ratio characterizes linear magnetization response^function=characterize magnetic response;target=magnetization
dielectric polarization^^electromagnetic phenomenon^electric field displaces bound charges or reorients dipoles;material develops electric dipole moment per volume^effect=electric polarization;target=bound charges or dipoles
Poynting vector^^electromagnetic quantity^electric and magnetic fields determine electromagnetic power flow;vector gives energy flux through unit area^unit=watts per square meter;function=represent electromagnetic energy flux
Lorentz transformation^^relativistic transformation^inertial coordinates are related in special relativity;spacetime interval is invariant under transformation^characteristic=invariant spacetime interval;target=inertial spacetime coordinates
proper time^^relativistic quantity^clock follows worldline between events;time recorded along that clock is measured in its local frame^characteristic=time recorded along worldline;unit=second
Planck radiation law^^radiation physics law^thermal equilibrium blackbody spectrum is specified;energy distribution depends on frequency and temperature through quantum statistics^target=blackbody radiation spectrum;input=frequency and temperature
"""
,
"psychology": """
habituation^^nonassociative learning^repeated presentation of same benign stimulus occurs;response to stimulus declines without sensory exhaustion^effect=reduced response to repeated stimulation;cause=repeated stimulation
sensitization^^nonassociative learning^exposure to significant stimulation increases responsiveness;later responses to stimuli can be enhanced^effect=increased responsiveness;cause=prior significant stimulation
spontaneous recovery^^associative learning phenomenon^conditioned response has declined through extinction;response returns after rest interval without new training^effect=reappearance after extinction and rest;characteristic=return without new conditioning
shaping^^operant learning technique^successive approximations to target behavior are reinforced;response criteria become progressively closer to target^function=build target behavior through approximations;target=target behavior
observational learning^^learning mechanism^learner observes behavior of another individual;learning occurs through modeled actions or observed consequences^characteristic=learning from observed models;input=observed behavior
vicarious reinforcement^^observational learning mechanism^observer sees another person receive reinforcing consequence;likelihood of copying modeled behavior may increase^cause=observed reinforcement of model;effect=increased likelihood of imitation
mere exposure effect^^social psychology phenomenon^person encounters stimulus repeatedly;familiarity can increase liking for that stimulus^cause=repeated exposure;effect=increased liking under suitable conditions
illusory correlation^^cognitive bias^observer perceives covariation between events;perceived association exceeds actual relationship or exists despite independence^characteristic=perceived unsupported association;target=relationship between events
hindsight bias^^cognitive bias^outcome becomes known after event;person retrospectively believes outcome was more predictable beforehand^cause=knowledge of outcome;effect=increased perceived prior predictability
self serving bias^^attribution bias^person attributes successes to internal factors;failures are more readily attributed to external circumstances^characteristic=asymmetric attribution of success and failure;target=causal attribution
actor observer bias^^attribution bias^explanations for own behavior emphasize situational factors;explanations for others behavior more readily emphasize dispositional factors in classic formulation^characteristic=actor observer attribution asymmetry;target=causal attribution
social loafing^^group behavior phenomenon^individual works collectively with other people;individual effort may decline when contributions are pooled or less identifiable^cause=pooled or less identifiable effort;effect=reduced individual effort
group polarization^^group decision phenomenon^members discuss an issue with initially leaning positions;group average position can become more extreme in initial direction^effect=stronger initial directional tendency;cause=group discussion
deindividuation^^social psychology concept^self awareness or individual identifiability can be reduced in group context;behavior becomes more guided by contextual group cues^characteristic=reduced individual identifiability;target=group behavior
"""
}
# Explicit, scope-preserving subtype graph; no general transitivity for
# causal, part-of, effect, association or role relations.
PARENT_ROWS = {
    "mimicry": "antipredator adaptation",
    "ecological succession": "community ecology process",
    "speciation mechanism": "evolutionary process",
    "investment appraisal measure": "financial measure",
    "investment appraisal method": "valuation method",
    "operating finance metric": "financial measure",
    "priority data structure": "data structure",
    "probabilistic data structure": "data structure",
    "ordered data structure": "data structure",
    "balanced search tree": "ordered data structure",
    "undirected graph concept": "graph concept",
    "directed graph concept": "graph concept",
    "algorithm analysis method": "computing method",
    "algorithm design technique": "computing method",
    "graph search method": "computing method",
    "acid class": "acid base concept",
    "bond cleavage": "chemical process",
    "isomerization phenomenon": "chemical process",
    "stereoisomer category": "stereochemical concept",
    "transport property": "material property",
    "renal sensory structure": "renal anatomy concept",
    "cardiac conduction structure": "cardiac anatomy concept",
    "US justiciability doctrine": "US procedural concept",
    "US trial procedure": "US procedural concept",
    "US judicial remedy": "US remedial concept",
    "topological property": "mathematical property",
    "metric property": "mathematical property",
    "analysis theorem": "mathematical theorem",
    "linear algebra theorem": "mathematical theorem",
    "kinship structure": "anthropological social structure",
    "free will position": "philosophical position",
    "epistemological theory": "epistemological position",
    "normative ethical theory": "ethical theory",
    "rotational mechanical quantity": "mechanical quantity",
    "mechanical theorem": "physical theorem",
    "electromagnetic quantity": "physical quantity",
    "relativistic quantity": "physical quantity",
    "mechanical quantity": "physical quantity",
    "nonassociative learning": "learning mechanism",
    "operant learning technique": "learning technique",
    "observational learning mechanism": "learning mechanism",
    "attribution bias": "cognitive bias",
}
