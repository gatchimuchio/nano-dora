# SPDX-License-Identifier: Apache-2.0
"""Philosophy of science, metaethics and historical philosophical traditions."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("philosophical_traditions_knowledge",concept_rows("""
deductive reasoning~~inferential method~premises guarantee conclusion|conclusion necessarily follows;valid argument|logical necessity~function=derive necessary conclusion
inductive reasoning~~inferential method~observations of particular cases|individual observations;general conclusion|generalization beyond observed cases;probabilistic support|conclusion not guaranteed~function=generalize from observations
abductive reasoning~inference to the best explanation|abduction~inferential method~observed phenomenon|observed evidence;best explanation|most explanatory hypothesis~function=select explanatory hypothesis
reductio ad absurdum~proof by contradiction~inferential method~assume negation of conclusion|suppose contrary;derive contradiction|leads to impossibility~function=prove by contradiction
falsifiability~~philosophy of science concept~possible observations could refute|can be tested and shown false|potential empirical refutation;scientific claim|hypothesis as scientific~function=distinguish empirically testable claims
verificationism~~philosophy of language doctrine~meaningfulness of statement|cognitive meaning;empirically verifiable|verification by experience;analytic statements|analytic exception~function=connect meaning to verification
logical positivism~~philosophical movement~logical analysis|formal logic;empirical verification|verifiability criterion;rejects speculative metaphysics|scientific language~function=analyze meaningful scientific claims
scientific realism~~philosophy of science doctrine~successful scientific theories|mature scientific theories;approximately true descriptions|mind-independent reality;unobservable entities|theoretical entities~function=interpret successful theories realistically
instrumentalism~~philosophy of science doctrine~scientific theory|scientific theories;predictive tool|instrument for prediction;without literal truth about unobservables|not committed to theoretical entities~function=treat theory as predictive instrument
constructive empiricism~~philosophy of science doctrine~empirical adequacy|save observable phenomena;agnostic about unobservable entities|withhold belief about unobservables~function=accept empirically adequate theory
underdetermination~~philosophy of science problem~same evidence|identical observational evidence;supports multiple incompatible theories|competing theories equally compatible~function=identify insufficient evidential discrimination
theory-ladenness of observation~theory laden observation~philosophy of science concept~observation reports|empirical observations;influenced by theoretical assumptions|depend on background theories~function=relate observation to prior theory
paradigm shift~~philosophy of science concept~established scientific framework|existing paradigm;replaced by new framework|revolutionary change of paradigm~function=describe discontinuous theoretical change
normal science~~philosophy of science concept~accepted paradigm|shared scientific framework;puzzle solving|routine puzzle-solving research~function=conduct research within established paradigm
scientific revolution in kuhn~kuhnian scientific revolution~philosophy of science concept~anomalies accumulate|crisis in established paradigm;replacement of paradigm|new incompatible framework;scientific community|community changes standards~function=describe paradigm change after crisis
incommensurability~~philosophy of science concept~different paradigms|rival theoretical frameworks;lack shared measure|no common neutral standard|different meanings and standards~function=describe absence of common comparison measure
research programme~~philosophy of science concept~hard core of assumptions|protected hard core;protective belt of auxiliary hypotheses|changeable peripheral hypotheses~function=organize sequence of related theories
principle of parsimony~occam's razor|ockham's razor~methodological principle~competing explanations|alternative hypotheses;prefer fewer assumptions|minimize unnecessary entities;other things equal|equal explanatory adequacy~function=prefer simpler adequate explanation
thought experiment~~philosophical method~imagined hypothetical scenario|stipulated hypothetical case;reason through consequences|test implications of principle~function=explore consequences of assumptions
conceptual analysis~~philosophical method~clarify concepts|analyze meaning of concepts;necessary and sufficient conditions|distinguish conceptual components~function=clarify concept structure
phenomenology~~philosophical movement~description of experience|lived experience;first-person structures|intentional consciousness;bracket assumptions|describe appearances~function=study structures of experience
hermeneutics~~philosophical tradition~interpretation of meaning|understanding texts and practices;historical context|interpretive context~function=interpret meaning in context
hermeneutic circle~~interpretive concept~understand parts through whole|meaning of part depends on whole;whole understood through parts|whole depends on parts~function=describe reciprocal interpretive dependence
existentialism~~philosophical movement~individual freedom and responsibility|human freedom;authentic existence|personal choice;meaning through action|existence precedes essence~function=examine lived freedom and choice
absurdism~~philosophical position~human search for meaning|desire for ultimate meaning;indifferent universe|world provides no inherent meaning;conflict between desire and world|tension between search and silence~function=describe conflict of meaning seeking
pragmatism~~philosophical tradition~practical consequences|practical bearings;meaning of ideas|evaluate beliefs through practice~function=connect meaning and practice
stoicism~~ancient philosophical school~virtue as highest good|virtue sufficient for good life;distinguish what is within control|accept what lies beyond control;reason in accordance with nature|living according to reason~function=cultivate rational virtue
epicureanism~~ancient philosophical school~pleasure as good|pleasure as goal;absence of bodily pain|freedom from mental disturbance|tranquility;moderation of desires|prudent choice of desires~function=seek tranquility through prudent pleasure
cynicism~~ancient philosophical school~reject conventional wealth and status|reject social conventions;simple life according to nature|self-sufficiency and simplicity~function=seek virtue through simplicity
platonism~~philosophical tradition~abstract eternal forms|unchanging ideal forms;particular sensible things participate|sensible objects imperfectly instantiate forms~function=distinguish forms from particulars
aristotelian hylomorphism~hylomorphism~metaphysical doctrine~individual substances|concrete substances;matter and form|composition of matter and form~function=explain substances as matter-form composites
teleology~~explanatory framework~explanation in terms of ends| explanation by purpose;goal or final cause|purpose toward which directed~function=explain by ends
final cause~~aristotelian cause~that for the sake of which|purpose or end;explains why something occurs|explanatory cause~function=explain by purpose
efficient cause~~aristotelian cause~source of change|source of movement;agent or process produces effect|initiates change~function=explain source of change
material cause~~aristotelian cause~what something is made of|underlying material;explains composition|constituent stuff~function=explain material composition
formal cause~~aristotelian cause~form or structure|defining essence;explains what thing is|organizing principle~function=explain organizing form
supervenience~~philosophical relation~no difference in higher-level properties|higher-level difference entails lower-level difference|cannot vary higher-level properties;without lower-level difference|without difference in base properties~function=express dependence of property variation
mereology~~philosophy branch~parts and wholes|part-whole relations;formal study|theory of composition~function=study part-whole structure
modal logic~~logic branch~necessity and possibility|possible and necessary propositions;formal logical operators|modal operators~function=study modality
possible worlds semantics~~semantic framework~truth across possible worlds|evaluate propositions at worlds;necessity true in all accessible worlds|possibility true in at least one accessible world~function=interpret modal propositions
moral realism~~metaethical position~moral propositions truth-apt|moral claims are truth-apt;moral facts independent of attitudes|objective moral facts~function=affirm objective moral truths
moral anti-realism~~metaethical position~denies stance-independent moral facts|rejects objective moral facts;moral judgments|moral discourse~function=deny stance-independent moral facts
moral cognitivism~~metaethical position~moral judgments express beliefs|moral statements express propositions;capable of truth or falsity|truth-apt~function=interpret moral judgments as truth-apt
moral noncognitivism~~metaethical position~moral judgments do not express truth-apt propositions|moral claims not truth-apt;express attitudes or prescriptions|express emotion or directives~function=interpret moral judgments as non-propositional
emotivism~~metaethical position~moral utterances express emotions|express approval or disapproval;not factual descriptions|do not state moral facts~function=express moral attitudes
prescriptivism~~metaethical position~moral language functions as prescription|moral claims issue prescriptions;guides conduct|action-guiding imperatives~function=prescribe conduct
error theory~~metaethical position~moral discourse purports to state objective facts|moral statements claim objective truth;no such objective moral facts|objective moral properties do not exist;ordinary positive moral claims systematically mistaken|systematically in error~function=explain moral discourse as systematically mistaken
naturalistic fallacy~~metaethical concept~defines moral good|identifies goodness;with natural property|in terms of natural properties;illegitimate reduction|fallacious definition~function=criticize reduction of good to natural properties
is-ought problem~~metaethical concept~descriptive premises|purely factual premises;normative conclusion|ought conclusion;cannot derive without normative premise|requires bridging normative premise~function=distinguish descriptive and normative inference
categorical imperative~~kantian ethics concept~unconditional moral command|unconditional obligation;applies regardless of desires|independent of contingent ends~function=command unconditionally
hypothetical imperative~~kantian ethics concept~conditional command|instrumental requirement;depends on desired end|if one wills a goal~function=direct action toward chosen end
veil of ignorance~~justice thought experiment~choose principles of justice|choosing principles of justice|select social principles;without knowledge of own social position|ignorant of class talents and circumstances~function=promote impartial choice of principles
difference principle~~justice principle~social and economic inequalities|unequal distribution;greatest benefit of least advantaged|benefit worst-off~function=constrain inequality to benefit least advantaged
negative liberty~~political philosophy concept~freedom from interference|absence of external interference;others or state|coercion by others~function=define liberty as noninterference
positive liberty~~political philosophy concept~capacity for self-direction|self-mastery;ability to realize purposes|control over own life~function=define liberty as self-direction
social contract theory~~political philosophy doctrine~political legitimacy|authority of state;agreement among individuals|hypothetical consent of governed~function=ground authority in agreement
civil disobedience~~political philosophy concept~public conscientious breach of law|public deliberate lawbreaking;aim to change policy or law|protest injustice;nonviolent action|nonviolent protest~function=challenge law through conscientious protest
care ethics~~ethical framework~relationships and interdependence|human relationships;contextual care and responsibility|responsiveness to particular needs~function=prioritize relational care
moral particularism~~ethical framework~reasons vary with context|moral relevance depends on circumstances;rejects fixed universal moral principles|no invariant principles required~function=evaluate moral reasons contextually
principle of double effect~~ethical principle~intended good effect|intention to bring good;foreseen harmful side effect|bad effect not intended;proportionate reason|harm not means to good~function=distinguish intended and foreseen side effects
"""),entity_rows("""
republic by plato~plato's republic~creator=plato;language=ancient greek;domain=political philosophy
symposium by plato~plato's symposium~creator=plato;language=ancient greek;domain=philosophy of love
nicomachean ethics~~creator=aristotle;language=ancient greek;domain=ethics
politics by aristotle~aristotle's politics~creator=aristotle;language=ancient greek;domain=political philosophy
meditations by marcus aurelius~marcus aurelius meditations~creator=marcus aurelius;language=ancient greek;domain=stoicism
confessions by augustine~augustine's confessions~creator=augustine of hippo|saint augustine;language=latin
summa theologica~summa theologiae~creator=thomas aquinas;language=latin
the prince~prince by machiavelli~creator=niccolo machiavelli|niccolò machiavelli;language=italian;domain=political philosophy
discourse on method~~creator=rene descartes|rené descartes;language=french;year=1637
meditations on first philosophy~~creator=rene descartes|rené descartes;language=latin;year=1641
leviathan by hobbes~hobbes leviathan~creator=thomas hobbes;language=english;year=1651
ethics by spinoza~spinoza's ethics~creator=baruch spinoza;language=latin;year=1677
essay concerning human understanding~an essay concerning human understanding~creator=john locke;language=english
two treatises of government~~creator=john locke;language=english;domain=political philosophy
a treatise of human nature~treatise of human nature~creator=david hume;language=english
an enquiry concerning human understanding~enquiry concerning human understanding~creator=david hume;language=english;year=1748
the social contract~social contract by rousseau~creator=jean-jacques rousseau|rousseau;language=french;year=1762
critique of pure reason~~creator=immanuel kant;language=german;year=1781
groundwork of the metaphysics of morals~groundwork for the metaphysics of morals~creator=immanuel kant;language=german;year=1785
phenomenology of spirit~~creator=georg wilhelm friedrich hegel|g w f hegel|hegel;language=german;year=1807
the world as will and representation~world as will and representation~creator=arthur schopenhauer;language=german
on liberty~~creator=john stuart mill|j s mill;language=english;year=1859
utilitarianism by mill~mill's utilitarianism~creator=john stuart mill|j s mill;language=english
beyond good and evil~~creator=friedrich nietzsche;language=german;year=1886
the genealogy of morals~on the genealogy of morality~creator=friedrich nietzsche;language=german;year=1887
tractatus logico-philosophicus~tractatus~creator=ludwig wittgenstein;language=german
being and time~~creator=martin heidegger;language=german;year=1927
being and nothingness~~creator=jean-paul sartre;language=french;year=1943
the second sex~second sex~creator=simone de beauvoir;language=french;year=1949
philosophical investigations~~creator=ludwig wittgenstein;language=german;year=1953
the structure of scientific revolutions~structure of scientific revolutions~creator=thomas kuhn;language=english;year=1962
a theory of justice~theory of justice~creator=john rawls;language=english;year=1971
anarchy state and utopia~anarchy, state and utopia~creator=robert nozick;language=english;year=1974
"""))
infer=G.infer
