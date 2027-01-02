# SPDX-License-Identifier: Apache-2.0
ROWS="""
deductive validity|logical argument property|characteristic=premises cannot be true with false conclusion|target=truth preservation in argument form
sound argument|logical argument property|component=deductive validity and true premises|target=successful deductive justification
inductive strength|inductive argument property|characteristic=premises make conclusion probable rather than entailed|target=probabilistic support relation
abduction|reasoning type|characteristic=infers explanatory hypothesis from observed evidence|target=best explanation among candidates
modus ponens|valid inference form|component=conditional and affirmed antecedent|product=consequent of accepted conditional
modus tollens|valid inference form|component=conditional and negated consequent|product=negation of conditional antecedent
disjunctive syllogism|valid inference form|component=disjunction and negation of one disjunct|product=remaining alternative in binary disjunction
hypothetical syllogism|valid inference form|component=two conditionals with linked intermediate term|product=conditional connecting original and final terms
affirming the consequent|formal fallacy|component=conditional and affirmation of its consequent|characteristic=illicit inference affirming antecedent
denying the antecedent|formal fallacy|component=conditional and negation of its antecedent|characteristic=illicit inference denying consequent
equivocation|informal fallacy|characteristic=term changes meaning within reasoning|target=apparent continuity of argument
straw man fallacy|informal fallacy|characteristic=misrepresents opposing claim before attacking substitute|target=distorted opposing argument
ad hominem fallacy|informal fallacy|characteristic=irrelevant attack on proponent substitutes for argument|target=person rather than claim justification
false dilemma|informal fallacy|characteristic=unjustifiably restricts possible alternatives|target=incomplete option set in reasoning
begging the question|informal fallacy|characteristic=assumes disputed conclusion in justification|target=circular support of proposition
hasty generalization|informal fallacy|characteristic=generalizes beyond inadequate sample support|target=insufficient inductive evidence
composition fallacy|informal fallacy|characteristic=improperly attributes parts property to whole|target=part to aggregate transfer
division fallacy|informal fallacy|characteristic=improperly attributes whole property to parts|target=aggregate to member transfer
appeal to ignorance|informal fallacy|characteristic=infers truth solely from lack of disproof|target=unsupported burden shifting
post hoc fallacy|informal fallacy|characteristic=infers cause from mere temporal precedence|target=sequence mistaken for causal evidence
truth functional connective|propositional logic concept|characteristic=value determined by truth values of operands|target=compound propositional truth conditions
necessary condition|logical relation|characteristic=must hold for specified outcome|target=condition required by another proposition
sufficient condition|logical relation|characteristic=guarantees specified outcome when satisfied|target=condition entailing another proposition
necessary truth|modal concept|characteristic=true across all relevant possible worlds|target=modal status of proposition
contingent truth|modal concept|characteristic=true but could have been false|target=nonnecessary propositional truth
possible world|modal semantic concept|characteristic=represents an alternative complete way things might be|function=models possibility and necessity
rigid designator|philosophy of language concept|characteristic=designates same entity across relevant possible worlds|target=reference under modal variation
definite description|philosophy of language concept|characteristic=purported unique referent described by property|target=reference through descriptive expression
sense and reference|semantic distinction|characteristic=mode of presentation distinguished from referent|target=Fregean account of linguistic meaning
speech act theory|philosophy of language theory|characteristic=utterances can perform communicative actions|target=language beyond descriptive statements
locutionary act|speech act category|characteristic=production of meaningful linguistic utterance|target=what is literally said
illocutionary act|speech act category|characteristic=act performed in uttering words|target=asserting promising requesting and related forces
perlocutionary act|speech act category|characteristic=effect accomplished by utterance on audience|target=persuasion and other communicative consequences
conversational implicature|pragmatic concept|characteristic=communicated meaning beyond literal semantic content|target=inference from conversational cooperation
principle of charity|interpretive principle|function=interprets claims in reasonably coherent plausible way|target=understanding speaker reasoning
verificationism|philosophy of science position|characteristic=ties cognitive significance to verification conditions|target=meaningfulness of propositions
logical positivism|philosophical movement|characteristic=emphasizes logical analysis and empirical verification|target=critique of traditional metaphysical propositions
Popperian critical rationalism|philosophy of science position|characteristic=knowledge develops through conjectures and criticism|target=testing rather than final verification
Lakatos research programme|philosophy of science concept|component=hard core and protective belt|target=development of connected scientific theories
Duhem Quine thesis|philosophy of science thesis|characteristic=hypotheses tested with auxiliary assumptions|target=limits of isolated empirical refutation
theory laden observation|philosophy of science concept|characteristic=observation shaped by conceptual background|target=relation of evidence and theory
pessimistic meta induction|philosophy of science argument|characteristic=historical theory failures motivate realism skepticism|target=confidence in current theoretical entities
constructive empiricism|philosophy of science position|characteristic=aims at empirical adequacy rather than theoretical truth|target=acceptance of scientific theories
scientific explanation covering law model|explanation theory|component=general laws and relevant initial conditions|target=explanation by deductive subsumption
causal theory of reference|philosophy of language theory|characteristic=reference maintained through causal historical chain|target=transmission of names across speakers
dispositional property|metaphysical property type|characteristic=tendency manifests under relevant triggering conditions|target=powers of objects
categorical property|metaphysical property type|characteristic=property characterized independently of manifested tendency|target=non dispositional property concept
supervenience|metaphysical dependence relation|characteristic=no difference at dependent level without base difference|target=relation between sets of properties
emergentism|metaphysical position|characteristic=higher level features arise from lower organization|target=novel systemic properties
mereology|metaphysical field|target=parts wholes and parthood relations|characteristic=formal and philosophical study of composition
four dimensionalism|metaphysical position|characteristic=objects extend through temporal as well as spatial parts|target=persistence through change
endurantism|metaphysical position|characteristic=object wholly present at each time it exists|target=persistence of identity over time
essentialism|metaphysical position|characteristic=some properties necessary to entity identity|target=distinction between essential and accidental features
bundle theory|metaphysical position|characteristic=object constituted by collection of properties|target=ontology without distinct underlying substratum
substance theory|metaphysical position|characteristic=properties attributed to underlying enduring bearer|target=ontology of individual things
transcendental idealism|philosophical position|characteristic=objects of experience shaped by conditions of cognition|target=Kantian distinction of appearances and things in themselves
phenomenology|philosophical method|characteristic=systematic study of structures of lived experience|target=conscious intentional phenomena
hermeneutics|philosophical approach|target=interpretation and understanding of meaning|characteristic=attention to historical context and interpretive structures
existentialism|philosophical movement|characteristic=emphasizes situated individual freedom choice responsibility|target=human existence and meaning
absurdism|philosophical position|characteristic=tension between human search and indifferent world|target=problem of meaning in existence
Stoicism|ancient philosophical school|characteristic=virtue and rational living according to nature|target=ethical flourishing through disciplined judgment
Epicureanism|ancient philosophical school|characteristic=pleasure understood through tranquility and absence of distress|target=ethical cultivation of a peaceful life
Pyrrhonian skepticism|ancient philosophical school|characteristic=suspends judgment amid opposing appearances and arguments|target=avoidance of dogmatic assent
Cynicism ancient school|ancient philosophical school|characteristic=virtue through simplicity and rejection of convention|target=independence from conventional status and possessions
Neoplatonism|ancient philosophical movement|characteristic=reality proceeds from supreme unity in major formulations|target=hierarchical relation of intelligible and sensible reality
Aristotelian hylomorphism|metaphysical theory|component=matter and form of substances|target=constitution of concrete things
eudaimonism|ethical theory family|characteristic=human flourishing provides ethical organizing aim|target=good life and character cultivation
doctrine of double effect|ethical principle|characteristic=distinguishes intended effects from foreseen side effects|target=permissibility of actions with mixed consequences
moral luck|ethical problem|characteristic=moral judgment influenced by factors outside control|target=relationship of responsibility and circumstances
moral sentimentalism|metaethical theory|characteristic=moral judgment grounded partly in sentiments|target=role of emotion in morality
ethical egoism|normative ethical theory|characteristic=prescribes promotion of agents own interests|target=criterion of morally right action
psychological egoism|descriptive motivational theory|characteristic=claims all ultimate motives are self interested|target=actual sources of human motivation
descriptive relativism|ethical anthropology concept|characteristic=moral beliefs vary across cultures|target=empirical diversity of moral norms
error theory|metaethical theory|characteristic=ordinary moral claims systematically fail truth|target=truth status of purported objective values
expressivism|metaethical theory|characteristic=moral language primarily expresses practical attitudes|target=meaning and function of moral discourse
quasi realism|metaethical theory|characteristic=explains realist appearing discourse from nonrealist foundations|target=objectivity appearance in moral language
reflective equilibrium|normative reasoning method|function=adjusts principles and considered judgments for coherence|target=mutual fit of normative commitments
epistemic injustice|social epistemology concept|characteristic=wrong done to person as knower|target=credibility and interpretive resources
testimonial injustice|epistemic injustice type|characteristic=credibility unfairly diminished through prejudice|target=speaker as source of knowledge
hermeneutical injustice|epistemic injustice type|characteristic=shared interpretive resources unfairly inadequate for experience|target=unequal capacity to understand social experience
"""
