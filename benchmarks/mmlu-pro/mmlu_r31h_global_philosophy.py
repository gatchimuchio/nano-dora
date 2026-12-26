# SPDX-License-Identifier: Apache-2.0
"""Independent philosophical traditions, concepts and texts."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r31h_global_philosophy",concept_rows("""
advaita vedanta~~indian philosophy~nondual interpretation of ultimate reality|brahman alone ultimately real;individual self identical with brahman|liberation through knowledge of nonduality~origin=india
vishishtadvaita~~indian philosophy~qualified nondualism|unity of brahman with real distinctions;individual selves and world dependent aspects of brahman|ramanuja qualified nondualism~origin=india
dvaita vedanta~~indian philosophy~dualistic distinction between god and individual soul|real distinction among god souls and matter;madhva emphasizes eternally distinct beings|dependent selves distinct from supreme being~origin=india
samkhya~~indian philosophy~conscious purusha distinct from prakriti|duality of consciousness and nature;liberation through discriminative knowledge|enumeration of fundamental principles~origin=india
nyaya~~indian philosophy~valid cognition and reasoning as central concerns|systematic theory of pramanas;logic and inference for liberation|analysis of knowledge instruments~origin=india
vaisheshika~~indian philosophy~classification of categories of reality|realism involving substances qualities actions;atomistic account of physical reality|padarthas as categories~origin=india
purva mimamsa~~indian philosophy~interpretation of Vedic injunctions|ritual duties derived from Vedic texts;emphasis on authoritative injunction and sacrifice|hermeneutics of ritual scripture~origin=india
charvaka~~indian philosophy~materialist rejection of afterlife|perception privileged as knowledge;rejects Vedic authority and supernatural liberation|lokayata materialism~origin=india
pramana~~indian epistemology~means of valid knowledge|instrument of veridical cognition;ways beliefs gain epistemic warrant|perception inference testimony as examples~function=classify means of valid knowledge
pratyaksha~~pramana~direct perception as knowledge source|sensory apprehension;immediate cognition through perception|one recognized pramana~function=ground cognition in perception
anumana~~pramana~inference from sign to conclusion|knowledge through reasoning;relationship between inferential mark and property|inference as valid knowledge means~function=derive knowledge by inference
shabda pramana~~pramana~authoritative testimony as knowledge source|reliable verbal communication;cognition grounded in trusted speech or text|knowledge from words~function=ground cognition in testimony
anekantavada~~jain philosophy~reality has multiple aspects|partial standpoints cannot exhaust truth;many-sided nature of reality|non-one-sidedness~function=recognize multidimensional truth
syadvada~~jain philosophy~conditional predication|statements qualified from particular standpoints;sevenfold scheme of qualified assertions|assertions framed as in some respect~function=express standpoint-conditioned assertions
shunyata~~buddhist philosophy~emptiness of intrinsic existence|phenomena lack independent self-nature;arise dependently|emptiness not simple nothingness~function=characterize absence of inherent existence
madhyamaka~~buddhist philosophy~middle way philosophy of emptiness|critique of inherent existence;nagarjuna argues dependent origination and emptiness|avoids absolutism and nihilism~origin=india
yogacara~~buddhist philosophy~analysis of consciousness and representation|mind-only or cognition-only approach;storehouse consciousness and transformations|focus on experience construction~origin=india
alaya-vijnana~~yogacara~storehouse consciousness|repository of karmic seeds;basis for continuity of experience|latent impressions mature into cognition~function=explain continuity through stored dispositions
tathagatagarbha~~buddhist philosophy~buddha nature or potential|intrinsic possibility of awakening;sentient beings capable of buddhahood|embryo or womb of tathagata~function=characterize potential for awakening
dependent designation~~buddhist philosophy~objects established through conceptual designation|designation depends on bases and conventions;denial of independently established essence|conventional construction of identity~function=explain conventionally designated entities
two truths doctrine~~buddhist philosophy~conventional and ultimate truth distinguished|ordinary transactional truth and ultimate emptiness;different levels of understanding reality|conventional validity alongside ultimate analysis~function=distinguish levels of truth
five aggregates~~buddhist philosophy~form feeling perception formations consciousness|five constituents of experienced person;analysis of apparently unified person|skandhas~component=consciousness;function=analyze experienced personal existence
satori~~zen buddhism~awakening or insight|direct realization;not merely intellectual acquisition of doctrinal knowledge|Zen experiential insight~function=characterize awakening
koan~~zen buddhism~paradoxical statement or encounter used in practice|Zen case for contemplation;disrupts ordinary conceptual patterns|practice directed toward insight~function=facilitate contemplative insight
zazen~~zen buddhism~seated meditation|upright sitting practice;central disciplined Zen meditative practice|meditation in seated posture~function=cultivate meditation through sitting
junzi~~confucian philosophy~exemplary cultivated person|morally noble character;practices propriety humaneness and self-cultivation|Confucian ideal of gentleman~function=characterize cultivated exemplary person
rectification of names~~confucian philosophy~proper correspondence of names and social roles|roles require behavior appropriate to names;order through correct designations|language conduct alignment~function=align designation with conduct
xin in confucianism~~confucian philosophy~trustworthiness and fidelity|reliability of speech and conduct;honesty as moral virtue|trust cultivated in relationships~function=maintain trust in conduct
yi in confucianism~~confucian philosophy~righteousness and moral appropriateness|right action prioritized over profit;conduct appropriate to duty and context|moral sense of fittingness~function=guide morally appropriate action
mencian moral sprouts~~confucian philosophy~innate beginnings of virtue|compassion shame deference right-wrong discernment;cultivate four moral beginnings|human goodness develops through practice~function=explain moral development from innate tendencies
xunzian self-cultivation~~confucian philosophy~untrained human desires lead to disorder|ritual and education reshape conduct;virtue acquired through conscious effort|natural tendencies require cultivation~function=develop virtue through learning and ritual
mohism~~chinese philosophy~impartial concern for others|inclusive care beyond kin;assesses practices through public benefit|opposition to wasteful ritual and aggressive war~origin=china
legalism in chinese philosophy~~chinese philosophy~government through publicly enforced standards|rewards and penalties rather than ruler personal virtue;strong centralized administration|fa shu shi in ancient political theory~origin=china
ziran~~daoist philosophy~natural spontaneity|being so of itself;unforced natural development|spontaneous accordance with way~function=characterize self-so naturalness
pu daoism~~daoist philosophy~uncarved block symbolizes simplicity|unworked potential before artificial distinctions;ideal of natural simplicity|Daoist metaphor~function=express simplicity and uncontrived nature
qi~~chinese philosophy~vital material energy|dynamic psychophysical stuff of world;transformation and circulation compose phenomena|classical Chinese cosmological concept~function=explain dynamic transformation
li in neo-confucianism~~neo-confucian philosophy~principle or pattern of reality|ordering principle inherent in phenomena;distinct from material force qi|moral and cosmological order~function=characterize ordering principle
school of principle~~neo-confucian philosophy~investigation of things to grasp principle|zhu xi emphasizes li and learning;cultivation through study of patterns|Cheng-Zhu tradition~origin=china
school of mind~~neo-confucian philosophy~principle identified with mind|innate knowing of good;wang yangming unity of knowledge and action|direct cultivation of moral awareness~origin=china
kyoto school~~japanese philosophy~dialogue between Buddhist thought and Western philosophy|modern Japanese philosophical movement;nishida and absolute nothingness|modern Japanese metaphysics~origin=japan
ubuntu ethics~~african philosophy~personhood constituted through relationships|humanity toward others;communal interdependence central to moral life|relational conception of personhood~function=ground ethics in human relationships
communitarian personhood~~african philosophy~personhood developed through communal participation|moral standing expressed through social obligations;community shapes personal identity|relational moral development~function=explain socially constituted personhood
eschatology~~religious philosophy~ultimate destiny of world and humanity|last things death judgment or final transformation;doctrine of ultimate events|religious account of final outcomes~function=explain ultimate destiny
theodicy~~philosophy of religion~reconcile existence of evil with divine goodness|justification of God despite suffering;addresses problem of evil|logical or evidential challenge of evil~function=reconcile evil and divine attributes
fideism~~religious epistemology~faith independent of rational proof|religious commitment need not rest on evidence;faith rather than demonstration grounds religion|limits of rational argument for faith~function=ground religious belief in faith
"""),entity_rows("""
brahma sutras~~creator=badarayana;domain=vedanta
samkhya karika~~creator=ishvarakrishna;domain=samkhya
nyaya sutras~~creator=akshapada gautama;domain=nyaya
mimamsa sutras~~creator=jaimini;domain=mimamsa
mulamadhyamakakarika~the fundamental wisdom of the middle way~creator=nagarjuna;domain=madhyamaka;language=sanskrit
tattvartha sutra~~creator=umassvati;domain=jainism;language=sanskrit
the guide to the bodhisattvas way of life~~creator=shantideva;domain=buddhist philosophy
shobogenzo~~creator=dogen;domain=zen buddhism;language=japanese
the gateless gate~~creator=wumen huikai;domain=zen buddhism;language=chinese
the blue cliff record~~creator=yuanwu keqin;domain=zen buddhism
mozi text~mozi book~domain=mohism;language=classical chinese
han feizi text~han feizi~creator=han fei;domain=legalism
xunzi text~xunzi~domain=confucian philosophy;language=classical chinese
mengzi text~mencius book~domain=confucian philosophy;language=classical chinese
the great learning~~domain=confucian philosophy;language=classical chinese
doctrine of the mean confucian text~zhongyong~domain=confucian philosophy
the four books~~domain=confucian philosophy
inquiry into the good~~creator=kitaro nishida;year=1911;domain=japanese philosophy
religion and nothingness~~creator=keiji nishitani;year=1961;domain=japanese philosophy
the guide for the perplexed~~creator=moses maimonides;domain=philosophy of religion;language=judeo-arabic
the incoherence of the philosophers~~creator=al-ghazali;domain=islamic philosophy
the incoherence of the incoherence~~creator=averroes;domain=islamic philosophy
the book of healing~~creator=avicenna;domain=philosophy
the virtuous city~~creator=al-farabi;domain=political philosophy
hayy ibn yaqzan~~creator=ibn tufayl;domain=philosophy;language=arabic
the muqaddimah~~creator=ibn khaldun;year=1377;domain=philosophy of history
african religions and philosophy~~creator=john mbiti;year=1969;domain=philosophy of religion
philosophy and an african culture~~creator=kwasi wiredu;year=1980;domain=african philosophy
"""))
infer=G.infer
