# SPDX-License-Identifier: Apache-2.0
"""Independent metaphysics, identity and philosophy of mind."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r31h_metaphysics",concept_rows("""
ontological commitment~~metaphysical concept~entities a theory must posit|what must exist for theory to be true;existential commitments of theory|inventory of required beings~function=identify required entities of theories
substance dualism~~mind-body theory~mind and body distinct substances|immaterial mental substance and material body;mental existence independent of physical substrate|two kinds of substances~function=distinguish mental and physical substances
property dualism~~mind-body theory~single physical substance has irreducible mental properties|distinct mental and physical properties;mental properties not reducible to physical descriptions|no separate mental substance required~function=distinguish irreducible mental properties
interactionist dualism~~substance dualism~mental and physical states causally interact|mind affects body and body affects mind;two-way causal connection despite distinct substances|cross-domain causation~function=explain interaction of mental and physical substance
epiphenomenalism~~mind-body theory~mental events caused by physical events|mental states lack physical causal efficacy;one-way causation from physical to mental|consciousness as byproduct~function=deny mental-to-physical causal influence
mind-brain identity theory~~mind-body theory~mental state identical to brain state|psychological state and neural state same event;identity rather than correlation|mental types identified with physical types~function=identify mental states with brain states
token physicalism~~mind-body theory~every particular mental event is physical|each mental token has physical identity;mental types may have different physical realizations|token not type reduction~function=assert physical identity of individual events
functionalism in mind~~mind-body theory~mental state defined by causal role|inputs outputs and relations to other mental states;multiple realizability of mental functions|function rather than material determines state~function=characterize mental states by causal function
eliminative materialism~~physicalist theory~folk psychological categories may fail to refer|scientific neuroscience replaces ordinary mental concepts;some commonsense mental states rejected|elimination rather than reduction~function=replace inadequate folk psychological ontology
reductive physicalism~~physicalist theory~mental properties reducible to physical properties|mental facts explained entirely physically;identity or reduction across levels|physical base exhausts mental nature~function=reduce mental properties to physical properties
nonreductive physicalism~~physicalist theory~mental properties depend on physical base|mental descriptions retain explanatory autonomy;rejects straightforward reduction to physical types|physical dependence with autonomy~function=reconcile physical dependence and mental autonomy
anomalous monism~~mind-body theory~mental events identical to physical events|token monism;no strict psychophysical laws governing mental descriptions|mental anomalism~function=combine event identity and mental lawlessness
panpsychism~~mind-body theory~mentality fundamental and widespread|experiential properties present in fundamental reality;not limited to complex brains|mentality as basic feature~function=ground mind in fundamental features
idealism in metaphysics~~metaphysical position~reality fundamentally mental|mind or experience ontologically basic;physical objects dependent on mind|mind-first account~function=ground reality in mind
neutral monism~~mind-body theory~underlying entities neither intrinsically mental nor physical|mental and physical manifestations of neutral basis;both derive from common substrate|neutral fundamental elements~function=unify mental and physical through neutral basis
emergentism~~metaphysical position~higher-level properties arise from lower-level organization|novel features of complex systems;properties depend on constituents yet exhibit new patterns|emergent higher-level phenomena~function=explain higher-level novelty
multiple realizability~~mind-body concept~same functional state implemented by different substrates|different physical realizations of one type;mental role independent of particular material implementation|one function many realizers~function=distinguish function from physical realization
qualia~~consciousness concept~subjective qualitative character|what experience feels like;intrinsic phenomenal aspect of experience|felt quality~function=characterize subjective experience
phenomenal consciousness~~consciousness concept~what it is like to experience|felt subjective quality;experiential aspect distinct from cognitive availability|phenomenality~function=identify subjective character of awareness
access consciousness~~consciousness concept~information available for reasoning and report|global access for deliberate control;information usable by cognition|functional accessibility rather than felt quality~function=characterize cognitive availability
intentionality~~philosophy of mind concept~mental states directed at objects|aboutness of thoughts and beliefs;content representing something|object-directedness~function=explain mental aboutness
propositional attitude~~mental state~attitude toward proposition|believing hoping or desiring that content;relation between subject and truth-apt content|sentence with that clause~function=characterize attitudes toward propositions
extended mind thesis~~mind-body theory~cognitive process extends into external environment|external artifact functions as part of cognition;reliable coupled resources participate in cognitive system|boundary beyond brain and body~function=explain externally distributed cognition
enactivism~~cognitive theory~cognition arises through embodied action|organism actively engages environment;meaning constituted through sensorimotor engagement|action-centered cognition~function=explain cognition through active coupling
embodied cognition~~cognitive theory~bodily structures shape cognitive processes|perception and thought grounded in bodily interaction;rejects fully disembodied computation|body-dependent cognition~function=explain cognitive dependence on body
philosophical zombie~~thought experiment~physically identical being without conscious experience|no phenomenal consciousness despite physical duplicate;tests entailment of consciousness from physics|conceivability challenge~function=test physical sufficiency for consciousness
marys room~~thought experiment~scientist knows all physical facts about color|has never experienced color;first color experience may provide new knowledge|knowledge argument~function=test completeness of physical knowledge of experience
chinese room argument~~thought experiment~manipulates symbols by rule without understanding|responds appropriately in unfamiliar language;syntactic processing differs from semantics|challenge to computational sufficiency~function=distinguish formal manipulation from understanding
inverted spectrum~~thought experiment~different experiences with identical discriminatory behavior|qualitative color experiences systematically swapped;functional equivalence with phenomenal divergence|tests functionalism~function=examine independent phenomenal properties
teletransportation paradox~~identity problem~person reconstructed elsewhere|original destroyed and copy created;question whether resulting person is same individual|continuity versus copying~function=test criteria of personal identity
ship of theseus~~identity problem~artifact components gradually replaced|identity through complete material replacement;original parts may form second artifact|persistence puzzle~function=test material and continuity criteria
psychological continuity theory~~identity theory~personal identity depends on connected mental life|continuity of memories intentions character;psychological links across time|not identity solely of body~function=ground personal persistence in psychological continuity
animalism~~personal identity theory~human persons are biological organisms|persistence of living animal;personal identity follows organism rather than psychology|biological continuity~function=ground human identity in organism persistence
endurantism~~persistence theory~object wholly present at each moment|same complete entity persists through time;temporal parts not required|three-dimensional persistence~function=explain identity by whole-object persistence
perdurantism~~persistence theory~object extends through time with temporal parts|four-dimensional spacetime entity;different temporal stages compose persisting whole|temporal-parts ontology~function=explain persistence by temporal parts
stage theory~~persistence theory~ordinary object identified with temporal stage|momentary stage related to other stages;counterpart relation explains persistence talk|distinct stages rather than whole continuant~function=explain persistence through stage relations
presentism~~philosophy of time~only present entities exist|past and future objects lack existence;present alone ontologically real|restricted temporal ontology~function=restrict existence to present
eternalism~~philosophy of time~past present future equally exist|all times ontologically real;spacetime block account|no unique ontological present~function=affirm existence across all times
growing block theory~~philosophy of time~past and present exist but not future|reality accumulates as events occur;future portion not yet real|expanding temporal block~function=explain temporal becoming by accumulation
a-theory of time~~philosophy of time~objective passage and tensed facts|past present future irreducibly distinct;presentness has metaphysical significance|dynamic account of time~function=ground objective temporal becoming
b-theory of time~~philosophy of time~tenseless earlier and later relations|time described through permanent ordering;no objective moving present required|static temporal ordering~function=explain time through tenseless relations
modal realism~~modal metaphysics~possible worlds concretely exist|other possible worlds as real as actual;actuality indexical to world inhabited|plural universe ontology~function=ground possibilities in concrete worlds
actualism~~modal metaphysics~only actual entities exist|possible individuals need not concretely exist;modal truths explained through actual resources|rejects nonactual concrete worlds~function=explain modality without nonactual entities
nominalism~~universals theory~denies independently existing universals|particular things or names suffice;shared predicates not separate universal objects|particularist ontology~function=explain resemblance without universals
trope theory~~universals theory~properties are particularized instances|each object's redness distinct trope;qualitative similarities without shared universal|property particulars~function=ground properties in particular instances
bundle theory~~substance theory~objects consist of bundles of properties|no additional bare substratum;unity through compresent qualities|property collection ontology~function=explain objects as property bundles
substratum theory~~substance theory~properties borne by underlying subject|bare particular supports attributes;bearer distinct from collection of properties|underlying substrate ontology~function=explain unity through property bearer
essential property~~modal property~object cannot lose property while remaining itself|property necessary for object identity;holds in all possible situations where object exists|essential attribute~function=distinguish identity-grounding properties
accidental property~~modal property~object may lack property and remain same|contingent characteristic;could differ without loss of identity|nonessential attribute~function=distinguish contingent attributes
principle of sufficient reason~~metaphysical principle~every contingent fact has adequate explanation|nothing occurs without sufficient reason;requires account why rather than otherwise|universal explanatory demand~function=require reasons for contingent facts
"""),entity_rows("""
naming and necessity~~creator=saul kripke;year=1980;domain=metaphysics
on the plurality of worlds~~creator=david lewis;year=1986;domain=modal metaphysics
counterfactuals by lewis~~creator=david lewis;year=1973;domain=modal logic
individuals~~creator=p f strawson;year=1959;domain=metaphysics
the conscious mind~~creator=david chalmers;year=1996;domain=philosophy of mind
consciousness explained~~creator=daniel dennett;year=1991;domain=philosophy of mind
the rediscovery of the mind~~creator=john searle;year=1992;domain=philosophy of mind
mind and world~~creator=john mcdowell;year=1994;domain=philosophy of mind
the language of thought~~creator=jerry fodor;year=1975;domain=philosophy of mind
the mind and its place in nature~~creator=c d broad;year=1925;domain=philosophy of mind
the extended mind article~~creator=andy clark|david chalmers;year=1998;domain=philosophy of mind
what is it like to be a bat~~creator=thomas nagel;year=1974;domain=philosophy of mind
mental events davidson~~creator=donald davidson;year=1970;domain=philosophy of mind
philosophy and the mirror of nature~~creator=richard rorty;year=1979;domain=philosophy
process and reality~~creator=alfred north whitehead;year=1929;domain=metaphysics
the structure of appearance~~creator=nelson goodman;year=1951;domain=metaphysics
matter and memory~~creator=henri bergson;year=1896;domain=philosophy of mind
"""))
infer=G.infer
