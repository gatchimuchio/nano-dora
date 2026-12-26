# SPDX-License-Identifier: Apache-2.0
"""Independent ethics distinctions and historical works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r31h_ethics",concept_rows("""
consequentialism~consequentialist ethics~normative ethics~moral rightness assessed solely by outcomes|rightness determined by consequences;action compared by resulting states of affairs|outcome-based moral judgment~function=assess action by consequences
act consequentialism~~consequentialism~individual act evaluated by consequences|each action judged directly by its outcome;alternative acts compared individually|direct evaluation without rule mediation~function=evaluate each act by its consequences
rule consequentialism~~consequentialism~rules chosen by consequences of general acceptance|evaluates rules by their overall results;action judged against justified rules|rule-mediated consequential evaluation~function=assess actions by consequence-justified rules
hedonistic utilitarianism~~consequentialism~pleasure and pain as ultimate values|wellbeing measured by happiness;aggregate benefits and harms|maximize total net pleasure~function=maximize aggregate hedonic wellbeing
preference utilitarianism~~consequentialism~satisfaction of preferences|fulfillment of desires;aggregate preference fulfillment|impartial aggregation of interests~function=maximize preference satisfaction
negative utilitarianism~~consequentialism~priority given to reducing suffering|minimize suffering;aggregate reduction of negative welfare|suffering weighed more strongly than happiness~function=prioritize reduction of suffering
average utilitarianism~~consequentialism~mean utility per person|average welfare;maximizing average rather than total welfare|population size affects assessment through average~function=maximize mean wellbeing
deontological ethics~deontology~normative ethics~moral duties and constraints|obligations govern action;rightness not solely determined by consequences|certain acts prohibited independently of aggregate outcome~function=evaluate action through moral duties
agent-centered deontology~~deontological ethics~constraints governing what agent may do|agent-relative duties;prohibition on own action even to prevent comparable violations|focus on agent responsibility~function=constrain agent conduct
patient-centered deontology~~deontological ethics~rights of persons affected|claims of moral patients;others may not be used merely as means|focus on treatment of rights bearers~function=protect moral patients rights
virtue ethics~~normative ethics~moral character central|focus on excellences of character;good action linked to virtuous disposition|flourishing through virtues~function=assess conduct through character
eudaimonia~~ethical ideal~human flourishing|living well as a whole;activity in accordance with virtue|ethical final human good~function=characterize flourishing life
phronesis~practical wisdom~virtue~judgment about appropriate action|discernment in particular situations;integrates ethical aims with circumstances|practical reasoning in conduct~function=guide action in particular circumstances
arete~~ethical concept~excellence or virtue|excellence in characteristic activity;fulfillment of good functioning|Greek account of virtue~function=characterize excellence
doctrine of the mean~~virtue ethics~virtue between excess and deficiency|appropriate intermediate disposition;mean relative to person and situation|not simple arithmetic average~function=identify appropriate virtuous disposition
ethical egoism~~normative ethics~one ought to promote own interests|prescriptive self-interest;criterion of right action is personal good|normative rather than descriptive claim~function=judge conduct by agent self-interest
psychological egoism~~descriptive theory~all human actions ultimately self-interested|universal claim about motivation;descriptive explanation of motives|not moral prescription~function=explain conduct through self-interest
ethical altruism~~normative ethics~moral concern for others welfare|others interests provide reasons;self-sacrifice may be required|benefit beyond agent self-interest~function=direct conduct toward others good
prima facie duty~~moral requirement~duty applying unless outweighed|defeasible moral obligation;conflicting duties assessed in context|pro tanto normative force~function=represent defeasible obligations
supererogation~~moral action~morally admirable beyond duty|exceeds moral obligation;omission not blameworthy|optional moral excellence~function=distinguish optional moral excellence
moral luck~~moral evaluation~moral assessment influenced by factors beyond control|evaluation depends on luck;identical intentions can receive different judgment|tension with control principle~function=expose dependence of judgment on luck
resultant moral luck~~moral luck~outcomes outside control|different actual consequences;different blame despite similar chosen conduct|luck in result rather than decision~function=distinguish outcome-related moral luck
constitutive moral luck~~moral luck~character shaped by unchosen factors|temperament beyond control;moral assessment affected by inherited or formative dispositions|luck in agent constitution~function=distinguish character-related moral luck
moral dilemma~~moral conflict~competing moral requirements|incompatible obligations;cannot satisfy all moral demands|unavoidable conflict in action~function=describe unresolved moral obligation conflict
moral demandingness~~ethical objection~moral theory imposes extensive sacrifices|obligations consume personal projects;criticizes extraordinary requirements|conflict of morality and personal life~function=evaluate burdens of moral requirements
doing allowing distinction~~ethical distinction~actively causing harm|doing harm;permitting harm to occur|allowing harm distinguished from commission~function=distinguish bringing harm about from allowing it
intention foresight distinction~~ethical distinction~intended effect|aimed-at consequence;foreseen side effect not intended|separates aim from prediction~function=distinguish intended results from anticipated side effects
moral desert~~normative concept~treatment deserved because of conduct|merit or blameworthiness;responds to past action|basis for proportionate recognition~function=relate treatment to deserved status
retributive justice~~justice theory~deserved response to wrongdoing|punishment justified by past wrongdoing;proportional desert|backward-looking justification~function=justify response through desert
restorative justice~~justice theory~repair harm caused by wrongdoing|restoration of affected relationships;participation of affected parties|focus on accountability and repair~function=repair harm and relationships
distributive justice~~justice theory~fair allocation of benefits and burdens|distribution of resources opportunities or welfare;criteria for justified distribution|concern with social holdings~function=assess fairness of distributions
procedural justice~~justice theory~fairness of decision procedures|impartial process;consistent rules and opportunity to be heard|distinguishes procedure from outcome~function=assess fairness of process
corrective justice~~justice theory~rectifying wrongful loss|restoring balance between parties;wrongdoer owes correction to injured party|bilateral correction~function=redress wrongful imbalance
sufficientarianism~~distribution principle~everyone reaches adequate threshold|priority to having enough;inequality above threshold not inherently central|sufficiency rather than equal shares~function=ensure sufficient holdings
prioritarianism~~distribution principle~benefits to worse-off matter more|weighted gains for disadvantaged;diminishing moral weight as wellbeing rises|priority independent of inequality itself~function=weight benefits toward worse-off
luck egalitarianism~~distribution principle~neutralize consequences of brute luck|compensate unchosen disadvantage;distinguishes choice and circumstance|responsibility-sensitive equality~function=offset disadvantages due to brute luck
relational egalitarianism~~distribution principle~equal standing among persons|opposition to domination or social hierarchy;justice as equal social relationships|not solely distributive pattern~function=secure equal social standing
capability approach~~justice theory~substantive opportunities to do and be|real freedoms;assessment through capabilities rather than only resources|functioning possibilities~function=evaluate wellbeing through substantive opportunity
paternalism~~political ethics~interference with persons choices|restricts autonomy for persons own good;welfare-based justification of restriction|intervention without full consent~function=intervene for persons perceived welfare
hard paternalism~~paternalism~interferes with informed voluntary choice|competent voluntary decision overridden;justified by persons own welfare|beyond correcting impaired consent~function=override voluntary choice for welfare
soft paternalism~~paternalism~intervention to verify voluntariness|impaired or uninformed decision;protects authentic choice|restriction limited to lack of valid choice~function=protect conditions of voluntary decision
moral standing~~ethical status~entity matters for its own sake|direct moral considerability;interests provide direct moral reasons|not merely instrumental value~function=identify bearers of direct moral consideration
sentientism~~moral standing theory~capacity for conscious experience|ability to suffer or feel pleasure;criterion of direct moral standing|extends concern beyond rational agents~function=ground moral consideration in sentience
biocentrism~~environmental ethics~living organisms have inherent moral worth|intrinsic value of living individuals;life itself grounds consideration|extends standing beyond sentience~function=ground concern in life
ecocentrism~~environmental ethics~ecological wholes possess moral significance|ecosystems and communities valued;concern with integrity of ecological systems|holistic rather than solely individual focus~function=protect ecological wholes
intergenerational justice~~justice theory~obligations across generations|fairness to future persons;distribution of resources through time|long-term impacts central~function=assess responsibilities to future generations
nonidentity problem~~population ethics~choices change identities of future persons|different future people exist under alternatives;difficulty claiming person made worse off|identity-dependent harm problem~function=analyze harms when identities depend on choices
repugnant conclusion~~population ethics~very large population with lives barely worth living|aggregate welfare exceeds smaller high-welfare population;counterintuitive total utilitarian comparison|population quantity trades off quality~function=expose ethical population aggregation dilemma
moral relativism~~metaethics~truth of moral judgments relative to framework|morality relative to cultural or individual standards;rejects universal framework-independent correctness|relative normative truth~function=interpret moral truth relative to framework
ethical conventionalism~~metaethics~moral standards grounded in social conventions|normative rules derived from accepted practices;variation with social agreement|social convention provides authority~function=ground standards in convention
ethical intuitionism~~metaethics~some moral truths known noninferentially|basic moral intuition;independent of deductive derivation|self-evident moral principles~function=ground moral knowledge in direct intuition
constructivism in ethics~~metaethics~normative principles constructed through rational procedure|practical reasoning generates normative standards;rejects simply discovering independent moral entities|justification through deliberative construction~function=derive normative standards by rational procedure
"""),entity_rows("""
principia ethica~~creator=g e moore;year=1903;domain=metaethics
the right and the good~~creator=w d ross;year=1930;domain=normative ethics
practical ethics~~creator=peter singer;year=1979;domain=applied ethics
after virtue~~creator=alasdair macintyre;year=1981;domain=virtue ethics
ethics and the limits of philosophy~~creator=bernard williams;year=1985;domain=ethics
reasons and persons~~creator=derek parfit;year=1984;domain=ethics
the possibility of altruism~~creator=thomas nagel;year=1970;domain=ethics
in a different voice~~creator=carol gilligan;year=1982;domain=moral psychology
the ethics of care~~creator=virginia held;year=2006;domain=care ethics
animal liberation~~creator=peter singer;year=1975;domain=animal ethics
the case for animal rights~~creator=tom regan;year=1983;domain=animal ethics
creating capabilities~~creator=martha nussbaum;year=2011;domain=capability approach
the idea of justice~~creator=amartya sen;year=2009;domain=justice
spheres of justice~~creator=michael walzer;year=1983;domain=distributive justice
justice as fairness a restatement~~creator=john rawls;year=2001;domain=political philosophy
what we owe to each other~~creator=t m scanlon;year=1998;domain=normative ethics
the methods of ethics~~creator=henry sidgwick;year=1874;domain=normative ethics
the varieties of goodness~~creator=georg henrik von wright;year=1963;domain=value theory
the human condition~~creator=hannah arendt;year=1958;domain=political philosophy
on what matters~~creator=derek parfit;year=2011;domain=ethics
"""))
infer=G.infer
