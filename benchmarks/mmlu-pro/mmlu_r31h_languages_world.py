# SPDX-License-Identifier: Apache-2.0
"""Comparative language family relations and historical linguistics."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r31h_languages_world",concept_rows("""
cognate~~historical linguistics~words inherited from common ancestral form|shared historical origin;not simply similar sound or borrowed resemblance|genetic lexical relationship~function=identify inherited related words
loanword~~historical linguistics~word borrowed from another language|lexical material transferred through language contact;form may adapt to recipient language|borrowing rather than common inheritance~function=describe lexical borrowing
calque~~historical linguistics~foreign expression translated constituent by constituent|loan translation;native morphemes reproduce foreign structural pattern|semantic construction borrowed~function=simulate foreign expression by translation
false friend~~historical linguistics~similar forms in different languages with different meanings|misleading cross-language resemblance;translation error from semantic divergence|appearance of equivalent word not actual equivalence~function=identify misleading cross-language word resemblance
semantic broadening~~semantic change~word meaning extends to wider category|generalization over former narrower meaning;greater range of referents|expansion of semantic scope~function=broaden semantic range
semantic narrowing~~semantic change~word meaning restricted to smaller category|specialization of former broad meaning;fewer kinds of referent covered|contraction of semantic scope~function=narrow semantic range
amelioration~~semantic change~word meaning becomes more positive|improvement of evaluative connotation;formerly neutral or negative term gains favorable sense|positive semantic shift~function=improve evaluative meaning
pejoration~~semantic change~word meaning becomes more negative|deterioration of evaluative connotation;formerly neutral or positive term gains unfavorable sense|negative semantic shift~function=worsen evaluative meaning
grammaticalization~~language change~lexical item develops grammatical function|content word becomes marker or affix;semantic bleaching and structural dependence often occur|lexical to grammatical change~function=develop grammatical markers
lexicalization~~language change~phrase or productive form becomes stored lexical item|conventionalized expression treated as unit;individual meaning not fully determined by productive rules|fixed lexical unit development~function=form conventional lexical item
sound correspondence~~historical linguistics~regular relation between sounds in related languages|consistent phonological matches across cognate sets;systematic comparison rather than random resemblance|historical sound patterns~function=identify regular inherited sound relations
comparative method~~historical linguistics~compare systematic correspondences among related languages|reconstruct forms of common ancestor;uses cognate sets and regular sound changes|historical reconstruction across languages~function=reconstruct ancestral language
internal reconstruction~~historical linguistics~infer earlier forms from alternations within one language|systematic irregularities reflect older patterns;reconstruction without comparing sister languages|single-language historical reconstruction~function=derive earlier forms from internal evidence
proto-language~~historical linguistics~reconstructed common ancestor of related languages|historical source of language family;forms inferred from systematic correspondences|ancestral linguistic system~function=represent genealogical common ancestor
language family~~historical linguistics~languages descend from common ancestor|genetically related linguistic varieties;systematic shared innovations distinguish relationship|genealogical grouping~function=classify languages by common descent
language isolate~~historical linguistics~language lacking demonstrated genealogical relatives|no established family connection;not absence of contact or borrowing|unclassified independent lineage~function=identify lineage without established related languages
linguistic area~~historical linguistics~languages share features through geographical contact|areal diffusion rather than necessary common ancestry;neighboring languages converge structurally|sprachbund~function=classify contact-driven shared features
substrate influence~~contact linguistics~earlier local language influences incoming dominant language|language shift leaves structural traces;features reflect replaced language|underlying language influence~function=explain influence from displaced language
superstrate influence~~contact linguistics~socially dominant incoming language influences existing language|prestige or ruling language contributes features;higher-status contact source|dominant contact influence~function=explain influence from prestigious incoming language
adstrate influence~~contact linguistics~neighboring languages influence each other|contact without straightforward replacement or dominance;mutual borrowing between communities|parallel language contact~function=explain neighboring language convergence
"""),entity_rows("""
english language~english~family=indo-european;domain=germanic
german language~german~family=indo-european;domain=germanic
dutch language~dutch~family=indo-european;domain=germanic
afrikaans language~afrikaans~family=indo-european;domain=germanic
swedish language~swedish~family=indo-european;domain=germanic
norwegian language~norwegian~family=indo-european;domain=germanic
danish language~danish~family=indo-european;domain=germanic
icelandic language~icelandic~family=indo-european;domain=germanic
faroese language~faroese~family=indo-european;domain=germanic
yiddish language~yiddish~family=indo-european;domain=germanic
spanish language~spanish~family=indo-european;domain=romance
portuguese language~portuguese~family=indo-european;domain=romance
french language~french~family=indo-european;domain=romance
italian language~italian~family=indo-european;domain=romance
romanian language~romanian~family=indo-european;domain=romance
catalan language~catalan~family=indo-european;domain=romance
galician language~galician~family=indo-european;domain=romance
occitan language~occitan~family=indo-european;domain=romance
latin language~latin~family=indo-european;domain=italic
irish language~irish gaelic~family=indo-european;domain=celtic
welsh language~welsh~family=indo-european;domain=celtic
breton language~breton~family=indo-european;domain=celtic
scottish gaelic~~family=indo-european;domain=celtic
russian language~russian~family=indo-european;domain=slavic
ukrainian language~ukrainian~family=indo-european;domain=slavic
polish language~polish~family=indo-european;domain=slavic
czech language~czech~family=indo-european;domain=slavic
serbian language~serbian~family=indo-european;domain=slavic
croatian language~croatian~family=indo-european;domain=slavic
bulgarian language~bulgarian~family=indo-european;domain=slavic
slovenian language~slovenian~family=indo-european;domain=slavic
lithuanian language~lithuanian~family=indo-european;domain=baltic
latvian language~latvian~family=indo-european;domain=baltic
greek language~greek~family=indo-european;domain=hellenic
armenian language~armenian~family=indo-european;domain=armenian
albanian language~albanian~family=indo-european;domain=albanian
persian language~persian|farsi~family=indo-european;domain=iranian
kurdish language~kurdish~family=indo-european;domain=iranian
pashto language~pashto~family=indo-european;domain=iranian
hindi language~hindi~family=indo-european;domain=indo-aryan
urdu language~urdu~family=indo-european;domain=indo-aryan
bengali language~bengali|bangla~family=indo-european;domain=indo-aryan
punjabi language~punjabi~family=indo-european;domain=indo-aryan
marathi language~marathi~family=indo-european;domain=indo-aryan
nepali language~nepali~family=indo-european;domain=indo-aryan
sinhala language~sinhala~family=indo-european;domain=indo-aryan
sanskrit language~sanskrit~family=indo-european;domain=indo-aryan
tamil language~tamil~family=dravidian
telugu language~telugu~family=dravidian
kannada language~kannada~family=dravidian
malayalam language~malayalam~family=dravidian
arabic language~arabic~family=afro-asiatic;domain=semitic
hebrew language~hebrew~family=afro-asiatic;domain=semitic
amharic language~amharic~family=afro-asiatic;domain=semitic
tigrinya language~tigrinya~family=afro-asiatic;domain=semitic
somali language~somali~family=afro-asiatic;domain=cushitic
hausa language~hausa~family=afro-asiatic;domain=chadic
oromo language~oromo~family=afro-asiatic;domain=cushitic
finnish language~finnish~family=uralic
estonian language~estonian~family=uralic
hungarian language~hungarian~family=uralic
turkish language~turkish~family=turkic
azerbaijani language~azerbaijani~family=turkic
uzbek language~uzbek~family=turkic
kazakh language~kazakh~family=turkic
kyrgyz language~kyrgyz~family=turkic
mongolian language~mongolian~family=mongolic
georgian language~georgian~family=kartvelian
basque language~basque~family=language isolate
ainu language~ainu~family=ainuic
japanese language~japanese~family=japonic
okinawan language~okinawan~family=japonic
korean language~korean~family=koreanic
mandarin chinese~~family=sino-tibetan;domain=sinitic
cantonese language~cantonese~family=sino-tibetan;domain=sinitic
tibetan language~tibetan~family=sino-tibetan
burmese language~burmese~family=sino-tibetan
thai language~thai~family=kra-dai
lao language~lao~family=kra-dai
vietnamese language~vietnamese~family=austroasiatic
khmer language~khmer~family=austroasiatic
malay language~malay~family=austronesian
indonesian language~indonesian~family=austronesian
javanese language~javanese~family=austronesian
tagalog language~tagalog~family=austronesian
maori language~maori~family=austronesian;domain=polynesian
hawaiian language~hawaiian~family=austronesian;domain=polynesian
malagasy language~malagasy~family=austronesian
swahili language~swahili~family=niger-congo;domain=bantu
zulu language~zulu~family=niger-congo;domain=bantu
xhosa language~xhosa~family=niger-congo;domain=bantu
shona language~shona~family=niger-congo;domain=bantu
yoruba language~yoruba~family=niger-congo
igbo language~igbo~family=niger-congo
wolof language~wolof~family=niger-congo
guarani language~guarani~family=tupian
navajo language~navajo~family=na-dene;domain=athabaskan
cherokee language~cherokee~family=iroquoian
mohawk language~mohawk~family=iroquoian
quechua languages~quechua~family=quechuan
aymara language~aymara~family=aymaran
nahuatl language~nahuatl~family=uto-aztecan
yucatec maya~~family=mayan
"""))
infer=G.infer
