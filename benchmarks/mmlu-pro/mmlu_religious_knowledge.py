# SPDX-License-Identifier: Apache-2.0
"""Comparative religious concepts and text/tradition relations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("religious_knowledge",concept_rows("""
monotheism~~theological position~belief in one god|one deity exists;exclusive divine unity|single supreme deity~function=affirm one deity
polytheism~~theological position~multiple gods|many deities;belief in their existence|worship of multiple deities~function=affirm multiple deities
henotheism~~theological position~worship of one deity|devotion to one god;recognition of other gods|acceptance of other deities~function=focus worship on one among multiple deities
pantheism~~theological position~god and universe identical|divine synonymous with cosmos;all reality is divine|everything is divine~function=identify divine with reality
panentheism~~theological position~world exists within god|cosmos contained in divine;divine exceeds world|god transcends universe~function=affirm divine inclusion and transcendence
deism~~theological position~creator establishes universe|god creates universe;without subsequent miraculous intervention|no continuing supernatural intervention|does not intervene through miracles~function=affirm creation without revelatory intervention
animism~~religious worldview~spiritual agency|spirit or soul;natural objects and beings|animals plants and natural phenomena~function=attribute spiritual significance to nature
ancestor veneration~~religious practice~deceased ancestors|deceased family lineage members;ritual honor|offerings and remembrance|ritual respect~function=honor deceased lineage members
ritual~~religious practice~prescribed actions|formalized sequence of actions;symbolic or sacred significance|religious meaning~function=enact symbolic order
pilgrimage~~religious practice~journey to sacred place|travel to holy site;religious devotion|spiritual purpose~function=visit sacred places devotionally
asceticism~~religious practice~self-denial|voluntary renunciation;spiritual discipline|religious perfection|spiritual development~function=cultivate spiritual discipline through renunciation
monasticism~~religious institution~organized religious community|communal religious life;renunciation of ordinary worldly pursuits|vowed religious life|monastic vows~function=organize dedicated religious life
sacrament~~christian ritual~outward sacred sign|visible ritual sign;divine grace|spiritual grace~function=mediate or signify divine grace
eucharist~holy communion|lord's supper~christian sacrament~bread and wine|bread and cup;remembrance of last supper|commemoration of christ's last supper~component=bread and wine
baptism~~christian ritual~ritual use of water|washing with water;initiation into christian community|christian initiation~component=water
trinity~~christian theological doctrine~one god|one divine essence;three persons|father son and holy spirit~component=father son and holy spirit
incarnation~~christian theological doctrine~word became flesh|divine becomes human;jesus christ|christ assumes human nature~function=affirm divine embodiment in christ
atonement~~theological doctrine~reconciliation between humanity and god|reconciliation with god;sin|human estrangement~function=reconcile humanity and divine
resurrection~~religious doctrine~return from death|rising from the dead;restored bodily life|life after death|bodily rising~function=affirm rising from death
hijra~hegira~islamic historical event~migration of muhammad|prophet's migration;from mecca to medina|journey from mecca to medina;622 ce|622 ad|begins islamic calendar~location=arabian peninsula
shahada~shahadah~pillar of islam~profession of faith|declaration of faith;one god and muhammad as messenger|allah and muhammad his messenger~function=declare faith
salat~salah~pillar of islam~ritual prayer|prescribed prayers;five daily prayers|five times a day~function=perform prescribed prayers
zakat~zakah~pillar of islam~obligatory almsgiving|required charitable giving;purification of wealth|distribution to eligible recipients~function=obligatory charity
sawm~~pillar of islam~fasting from dawn to sunset|daytime fasting;month of ramadan|during ramadan~function=observe ramadan fasting
hajj~~pillar of islam~pilgrimage to mecca|journey to mecca;prescribed rites|ability to undertake pilgrimage|once in lifetime if able~location=mecca
tawhid~~islamic theological doctrine~oneness of god|absolute unity of god;allah has no partners|rejects partnership with god|indivisibility of divine unity~function=affirm divine oneness
hadith~~islamic textual category~reports of sayings and deeds|narrations of actions and sayings;prophet muhammad|the prophet~source=transmitted reports
sunnah~sunna~islamic religious norm~normative example|exemplary practice;prophet muhammad's conduct|prophet's practice~source=prophetic example
sharia~shari'a~islamic normative concept~religious moral and legal path|divinely guided normative path;islamic tradition|quran and prophetic example~function=guide religious conduct
fiqh~~islamic scholarly discipline~human juristic interpretation|jurisprudential reasoning;islamic legal principles|islamic law~function=derive practical jurisprudence
karma~~dharmic religious doctrine~intentional actions|moral actions;consequences of actions|future consequences shaped by action~function=connect action with consequence
samsara~~dharmic religious doctrine~cycle of birth and death|repeated rebirth;conditioned existence|rebirth and suffering~function=describe recurring existence
moksha~~hindu religious goal~liberation from rebirth|release from samsara;spiritual liberation|freedom from cycle of birth and death~function=release from samsara
dharma~~dharmic religious concept~duty and right conduct|moral order;religious obligation|cosmic and social order~function=guide conduct
nirvana~~buddhist religious goal~cessation of craving|extinction of greed hatred and delusion;release from suffering|release from samsara~function=cessation of craving and suffering
anatta~anatman~buddhist doctrine~absence of permanent self|no enduring self|no permanent soul;conditioned aggregates|changing constituents of person~function=deny permanent inherent self
anicca~anitya~buddhist doctrine~impermanence|all conditioned things change;conditioned phenomena|transient formations~function=affirm impermanence
dukkha~~buddhist doctrine~unsatisfactoriness|suffering or dissatisfaction;conditioned existence|impermanent experiences~function=characterize conditioned unsatisfactoriness
dependent origination~pratityasamutpada~buddhist doctrine~phenomena arise dependent on conditions|conditioned arising;causal interdependence|arising and ceasing with conditions~function=explain conditioned arising
bodhisattva~~buddhist religious ideal~seeks awakening|aspires to buddhahood;benefit of all beings|liberation of sentient beings~function=seek awakening for beings
middle way~~buddhist religious principle~avoids extremes|avoid extremes;self-indulgence and severe asceticism|sensual indulgence and self-mortification~function=avoid extremes in practice
sangha~~buddhist religious community~community of buddhist practitioners|buddhist monastic community;monks and nuns|community of ordained disciples~function=maintain religious community
ahimsa~~dharmic ethical principle~nonviolence|non-harming;living beings|all living creatures~function=avoid harm to beings
puja~~religious ritual~ritual offerings|reverential offerings;deity or sacred image|honors a deity~function=express ritual devotion
bhakti~~hindu religious path~loving devotion|personal devotion;personal deity|god as personal object of worship~function=cultivate devotion
yoga~~indian religious discipline~systematic spiritual discipline|mental and physical discipline;integration of mind and practice|liberation through disciplined practice~function=cultivate disciplined integration
seva~~sikh religious principle~selfless service|voluntary service;benefit of others|community welfare~function=serve others selflessly
langar~~sikh religious institution~community kitchen|communal meal;open to all regardless of status|all eat together equally~function=provide egalitarian communal meals
ren~jen~confucian virtue~humaneness|benevolence;compassion toward others|ethical human relationships~function=cultivate humane conduct
li~ritual propriety~confucian concept~ritual propriety|proper ritual conduct;social relationships|social harmony~function=regulate appropriate conduct
filial piety~xiao~confucian virtue~respect for parents|devotion to parents;care for elders|family duties~function=honor parents and elders
wu wei~wuwei~daoist principle~effortless action|non-forcing action;alignment with natural course|accord with dao~function=act without coercive forcing
yin and yang~yin-yang~chinese philosophical concept~complementary forces|opposing yet complementary qualities;dynamic interdependence|mutual transformation~function=describe complementary dynamics
kami~~shinto religious concept~sacred presence|sacred spirits;natural phenomena or ancestors|natural beings and revered beings~function=refer to sacred presences
"""),entity_rows("""
torah~~domain=judaism;genre=sacred teaching;language=hebrew
talmud~~domain=judaism;genre=rabbinic literature
mishnah~~domain=judaism;genre=rabbinic oral law;language=hebrew
quran~koran~domain=islam;language=arabic
rig veda~rigveda~domain=hinduism;language=vedic sanskrit
upanishads~~domain=hinduism;language=sanskrit
bhagavad gita~~domain=hinduism;language=sanskrit
ramayana~~domain=hindu tradition;language=sanskrit
mahabharata~~domain=hindu tradition;language=sanskrit
tripitaka~tipitaka|pali canon~domain=theravada buddhism;language=pali
dhammapada~~domain=buddhism;language=pali
heart sutra~~domain=mahayana buddhism
lotus sutra~~domain=mahayana buddhism
guru granth sahib~adi granth~domain=sikhism
analects~lunyu~domain=confucianism;language=classical chinese
tao te ching~dao de jing|daodejing~domain=daoism;language=classical chinese
zhuangzi~~domain=daoism;language=classical chinese
avesta~~domain=zoroastrianism;language=avestan
kojiki~~domain=japanese mythology;year=712
nihon shoki~nihongi~domain=japanese mythology;year=720
mecca~~location=saudi arabia;domain=islam
medina~~location=saudi arabia;domain=islam
bodh gaya~~location=india;domain=buddhism
sarnath~~location=india;domain=buddhism
amritsar~~location=india;domain=sikhism
lumbini~~location=nepal;domain=buddhism
"""))
infer=G.infer
