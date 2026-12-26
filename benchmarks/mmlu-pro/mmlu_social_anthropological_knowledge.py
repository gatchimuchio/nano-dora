# SPDX-License-Identifier: Apache-2.0
"""Sociology and anthropology of institutions, identity, social ties and culture."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("social_anthropological_knowledge",concept_rows("""
social stratification~~social structure~hierarchical ranking of groups|social hierarchy;unequal access to resources|unequal distribution of status and wealth~function=structure social inequality
social class~~stratification system~economic position|relationship to resources;shared social status|similar opportunities and economic interests~function=classify socioeconomic positions
caste system~~stratification system~hereditary social groups|status fixed at birth;restricted mobility|endogamous groups~function=maintain inherited social rank
estate system~~stratification system~legally defined social orders|feudal estates;different rights and obligations|legal privileges by order~function=allocate hereditary legal privileges
social closure~~stratification mechanism~group restricts entry|excludes outsiders;monopolizes resources|preserves opportunities for members~function=restrict access to advantages
intersectionality~~social analytical framework~overlapping social identities|intersecting identities;interacting systems of inequality|multiple dimensions of oppression~function=analyze interacting social inequalities
cultural capital~~social resource~culturally valued knowledge and skills|valued tastes and credentials;confers social advantages|reproduces social position~function=convert valued dispositions into advantage
social capital~~social resource~social networks|relationships and trust;access to resources|facilitates cooperation and opportunities~function=provide resources through ties
symbolic capital~~social resource~prestige or honor|recognized legitimacy;social recognition|recognition of valued status~function=turn recognition into social power
habitus~~social concept~durable dispositions|internalized dispositions;formed through social experience|shaped by social conditions;guides practices|guide practices|shapes perception and action~function=link social history and practice
social reproduction~~stratification process~inequalities persist across generations|intergenerational transmission of inequality;institutions and practices|education and family reproduce position~function=transmit social structures
meritocracy~~allocation principle~positions allocated by merit|rewards based on achievement;ability and effort|talent and performance~function=allocate positions by achievement
status group~~social group~ shared prestige|shared social honor;common lifestyle|social esteem and lifestyle~function=organize groups by social honor
primary group~~social group~intimate face-to-face ties|close personal ties;enduring emotional relationships|long-term affective bonds~function=provide intimate social relationships
secondary group~~social group~impersonal task-oriented ties|formal goal-oriented relationships;limited emotional attachment|instrumental association~function=organize task-focused relationships
reference group~~social group~group used as standard|comparison group;self-evaluation|guides attitudes and aspirations~function=provide standard of comparison
in-group~~social identity category~group identified as us|own group;feeling of belonging|group loyalty~function=define membership identity
out-group~~social identity category~group perceived as them|external group;not identified as own group|excluded from group membership~function=define external group identity
gemeinschaft~~social relationship type~close personal ties|communal ties;tradition and shared belonging|personal enduring community relationships~function=describe community-based relationships
gesellschaft~~social relationship type~impersonal contractual relationships|instrumental associations;individual goals|rational interest-based ties~function=describe association-based relationships
mechanical solidarity~~social cohesion type~similarity among members|shared beliefs and lifestyles;low division of labor|homogeneous society~function=derive cohesion from likeness
organic solidarity~~social cohesion type~specialized division of labor|functional differentiation;interdependence of roles|mutual dependence among specialized roles~function=derive cohesion from interdependence
social norm~~cultural element~shared expectation|collective expectation;appropriate behavior|guides social conduct~function=regulate member conduct
folkway~~social norm category~everyday customary behavior|ordinary customs;minor sanctions|informal mild disapproval~function=guide routine customs
mores~~social norm category~strong moral significance|serious moral expectations;strong social sanctions|severe disapproval for violation~function=uphold moral norms
taboo~~social norm category~strong prohibition|forbidden behavior;deep cultural or moral sanction|severe social condemnation~function=prohibit strongly proscribed conduct
sanction~~social control mechanism~reaction to behavior|response to conformity or deviation;reward or punishment|positive or negative consequences~function=reinforce social norms
formal social control~~social control mechanism~official rules|codified standards;sanctions by authorized institutions|legal or organizational enforcement~function=enforce norms institutionally
informal social control~~social control mechanism~everyday interpersonal reactions|peer reactions;praise ridicule or disapproval|unofficial sanctions~function=enforce norms through interaction
stigma~~social identity mechanism~discrediting attribute|devalued social characteristic;social disapproval|negative social categorization~function=mark socially devalued identity
moral panic~~collective social phenomenon~perceived threat to social values|alleged threat to moral order;disproportionate public alarm|exaggerated societal reaction~function=amplify perceived threat
deviance amplification~~social mechanism~social reaction to deviance|official response to perceived deviance;increases behavior categorized deviant|escalates deviance through reaction~function=amplify deviance through reaction
medicalization~~social process~nonmedical problem|previously nonmedical condition;defined as medical condition|reframed in medical terms~function=shift issue into medical framework
social construction of reality~~social theory concept~shared interpretations|collective meaning;institutionalized through interaction|socially produced taken-for-granted reality~function=explain socially produced meanings
symbolic interactionism~~social theory~social interaction|everyday interpersonal interaction;shared symbols and meanings|meaning negotiated through interaction~function=explain action through symbolic meaning
ethnomethodology~~social research tradition~everyday practices|ordinary social practices;produce sense of social order|members make interaction intelligible~function=study production of everyday order
dramaturgical analysis~~social theory~social life as performance|interaction as theatrical performance;front stage and back stage|management of impressions~function=analyze interaction as performance
front stage~~dramaturgical concept~public performance|audience-facing interaction;maintain desired impression|present social role~function=present identity before audience
back stage~~dramaturgical concept~away from audience|private performance area;drop public performance|prepare or relax role~function=prepare or relax public role
looking-glass self~~social theory concept~imagine how others see us|perceptions of others' judgments;self-concept develops|self-image shaped by imagined evaluation~function=shape self through reflected appraisal
generalized other~~social theory concept~internalized expectations of community|general social attitudes;guides individual conduct|viewpoint of society~function=guide action by collective expectations
total institution~~social institution type~activities conducted in same enclosed setting|all aspects of life organized together;single authority|administrative control;separated from wider society|restricted contact with outside~function=organize comprehensive institutional life
bureaucracy~~organizational form~formal hierarchy|hierarchy of offices;written rules and procedures|codified rules;specialized roles|division of labor~function=organize administration through rules
rationalization~~social process~increasing calculation and efficiency|systematic calculability;replace traditional or emotional modes|supplant customary decision practices~function=organize conduct by calculative means
carceral institution~~social institution type~confinement of persons|custodial enclosure;administrative surveillance|formal custodial authority~function=organize custodial confinement
kinship~~anthropological concept~social relationships recognized through descent|ties through descent or marriage;organizes family and obligations|socially recognized family ties~function=organize relatedness
patrilineal descent~~descent system~descent traced through male line|ancestry through father;kin group membership|inheritance of lineage membership~function=trace descent through paternal line
matrilineal descent~~descent system~descent traced through female line|ancestry through mother;kin group membership|inheritance of lineage membership~function=trace descent through maternal line
bilateral descent~~descent system~descent traced through both parents|kinship through mother and father;relatives on both sides|both maternal and paternal relatives recognized~function=trace kinship bilaterally
patrilocal residence~virilocal residence~residence pattern~married couple lives|married couple living|postmarital residence;near husband's family|near the husband's family|with groom's relatives~function=locate couple near husband's relatives
matrilocal residence~uxorilocal residence~residence pattern~married couple lives|married couple living|postmarital residence;near wife's family|near the wife's family|with bride's relatives~function=locate couple near wife's relatives
neolocal residence~~residence pattern~married couple establishes|postmarital residence;new independent household|apart from both families~function=locate couple independently
endogamy~~marriage pattern~marriage within group|marry inside group;socially defined group|own caste or group~function=maintain marriage within group
exogamy~~marriage pattern~marriage outside group|marry outside group;socially defined group|own kin group~function=establish marriage across groups
monogamy~~marriage pattern~one spouse|single spouse;at a time|at any one time~function=limit marriage to one spouse at a time
polygyny~~marriage pattern~one husband|one man;multiple wives|more than one wife simultaneously~function=describe one husband with multiple wives
polyandry~~marriage pattern~one wife|one woman;multiple husbands|more than one husband simultaneously~function=describe one wife with multiple husbands
nuclear family~~family form~parents and dependent children|couple and children;household unit|immediate family household~function=organize immediate family
extended family~~family form~multiple generations|relatives beyond parents and children;family network or household|broader kin household~function=organize broader kin network
cultural assimilation~~cultural process~adopts culture of another group|adopts dominant culture;loss of distinct cultural practices|declining distinct group identity~function=reduce cultural distinctiveness
acculturation~~cultural process~continuous cultural contact|sustained contact between groups;changes cultural practices|adopts elements of other culture;retains possibility of distinct identity|need not lose identity~function=change practices through contact
syncretism~~cultural process~combines elements of distinct traditions|blends cultural traditions;new integrated form|hybrid practice~function=combine traditions into hybrid forms
cultural appropriation~~cultural process~takes cultural elements|adopts elements of another culture;unequal power relations|without acknowledgment or contextual respect~function=describe contested cultural borrowing
participant observation~~anthropological method~researcher participates|researcher joins daily activities;observes social life|records behavior in natural setting~function=study activity through participation
ethnography~~anthropological method~detailed study of culture|in-depth description of social group;long-term fieldwork|immersive field research~function=describe social life from fieldwork
emic perspective~~anthropological approach~insider viewpoint|participants' own categories;meanings within culture|local interpretation~function=interpret from participant viewpoint
etic perspective~~anthropological approach~outsider analytical viewpoint|researcher's comparative categories;cross-cultural comparison|external analytical framework~function=analyze using external categories
reciprocity~~anthropological exchange system~exchange of goods or services|mutual giving;social obligation to return|expectation of reciprocation~function=organize mutual exchange
redistribution~~anthropological exchange system~goods gathered at central authority|resources collected centrally;allocated back among members|dispersed from center~function=collect and reallocate resources
market exchange~~anthropological exchange system~goods exchanged through market|transaction using prices;price determined by supply and demand|monetary transaction~function=organize exchange through markets
"""),entity_rows("""
the division of labor in society~division of labour in society~creator=emile durkheim|émile durkheim;year=1893;domain=sociology
suicide by durkheim~durkheim's suicide~creator=emile durkheim|émile durkheim;year=1897;domain=sociology
the elementary forms of religious life~elementary forms of the religious life~creator=emile durkheim|émile durkheim;year=1912;domain=sociology of religion
the protestant ethic and the spirit of capitalism~protestant ethic and spirit of capitalism~creator=max weber;domain=economic sociology
economy and society~~creator=max weber;domain=sociology
the presentation of self in everyday life~presentation of self in everyday life~creator=erving goffman;domain=sociology
asylums by goffman~goffman's asylums~creator=erving goffman;year=1961;domain=sociology
mind self and society~mind, self, and society~creator=george herbert mead|g h mead;year=1934;domain=social psychology
the social construction of reality~~creator=peter berger|thomas luckmann;year=1966;domain=sociology
distinction by bourdieu~bourdieu's distinction~creator=pierre bourdieu;year=1979;domain=sociology
the sociological imagination~sociological imagination~creator=c. wright mills|c wright mills;year=1959;domain=sociology
the power elite~power elite~creator=c. wright mills|c wright mills;year=1956;domain=political sociology
the gift by mauss~mauss the gift~creator=marcel mauss;domain=anthropology
argonauts of the western pacific~~creator=bronislaw malinowski|bronisław malinowski;year=1922;domain=anthropology
coming of age in samoa~~creator=margaret mead;year=1928;domain=anthropology
patterns of culture~~creator=ruth benedict;year=1934;domain=anthropology
"""))
infer=G.infer
