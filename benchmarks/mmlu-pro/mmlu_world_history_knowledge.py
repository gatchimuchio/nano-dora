# SPDX-License-Identifier: Apache-2.0
"""Historical transformations, institutions and stable calendar witnesses."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("world_history_knowledge",concept_rows("""
agricultural revolution~neolithic revolution~historical transition~domestication of plants and animals|domesticated crops and livestock;settled farming|transition to agriculture|permanent agricultural settlements~function=shift to food production
sedentism~sedentary settlement~settlement pattern~permanent settlement|permanent dwellings;reside in one place|settle in one location~opposite=nomadism
city-state~~political unit~independent city|autonomous city;surrounding territory|political sovereignty|self-governing community~component=city
tributary system~~historical institution~subordinate states|dependent polities;tribute payments|pay tribute;recognition of superior authority|acknowledgment of overlordship~function=organize hierarchical interstate relations
feudalism~feudal system~historical institution~land tenure|fiefs|grant of land;military service|obligation of service;lord and vassal|vassalage|personal loyalty~function=bind land tenure to service
manorialism~manor system~historical economic institution~landed estate|manor;peasant labor|serf labor;local agricultural production|self-sufficient agriculture~function=organize agrarian estate production
serfdom~~historical labor system~peasants bound to land|laborers tied to land;obligations to landlord|labor dues|obligatory service~function=bind agricultural labor to estate
guild system~medieval guild~historical economic institution~craftsmen or merchants|artisans and merchants|trade association;regulates entry|controls apprenticeship|sets standards of quality~function=regulate a trade
commercial revolution~~historical transition~expansion of long-distance trade|growth of international commerce;banking and credit|financial institutions;late medieval or early modern|early modern europe~function=expand commercial networks
mercantilism~~historical economic doctrine~state regulation of trade|government directs commerce;favorable balance of trade|trade surplus;accumulation of bullion|gold and silver reserves~function=increase national economic power through trade
enclosure movement~~historical economic transition~common land|shared agricultural fields;privatized land|fenced into private holdings|consolidation of fields~location=britain
industrial revolution~~historical transition~mechanized production|machine manufacturing;factory system|large-scale factories;steam power|fossil fuel energy~function=industrialize production;location=britain
proto-industrialization~protoindustrialization~historical transition~rural households|domestic production;merchant capital|putting-out system;market-oriented production|production for distant markets~function=organize pre-factory manufacturing
putting-out system~domestic system~historical production institution~merchant supplies raw materials|merchant distributes materials;workers produce at home|cottage workers;merchant collects finished goods|goods returned to merchant~function=organize dispersed household production
columbian exchange~~historical interchange~old world and new world|eastern and western hemispheres;transmission of crops|exchange of plants and animals|exchange of organisms;after european contact|after transatlantic contact~function=transfer organisms across Atlantic
triangular trade~~historical trade pattern~atlantic trade|transatlantic commerce;three linked regions|three corners|three-legged routes;africa|europe|americas~location=atlantic ocean
renaissance~~cultural movement~revival of classical learning|revival of greek and roman learning;humanism|humanist scholarship;early modern europe|italian city-states~origin=italy
protestant reformation~reformation~religious transition~challenge to catholic church authority|criticism of papal authority;religious reform|protestant churches;sixteenth-century europe|16th-century europe~location=europe
counter-reformation~catholic reformation~religious transition~catholic reform|renewal of catholic church;response to protestant reformation|reaction to protestantism~location=europe
enlightenment~age of enlightenment~intellectual movement~reason and empirical inquiry|emphasis on human reason;criticism of traditional authority|questioning established authority;eighteenth century|18th century~function=advance rational inquiry
scientific revolution~~intellectual transition~systematic observation and experiment|experimental method;mathematical natural laws|mathematical explanation of nature;early modern europe|16th and 17th centuries~function=transform study of nature
abolitionism~~social movement~ending slavery|abolition of slavery;organized political advocacy|campaign to eliminate slavery~function=end slavery
nationalism~~political doctrine~shared national identity|common national identity;political self-determination|loyalty to nation|national sovereignty~function=assert national political identity
imperialism~~political practice~extension of political control|extension of empire;other territories|foreign peoples|external territories~function=extend political dominance
colonialism~~political practice~foreign territory|colonized territory;settlement by external power|administrative control by colonial power|metropolitan rule~function=control territory through colonial rule
decolonization~~historical transition~colonial rule|foreign colonial administration;independence of colonies|transfer of sovereignty to local peoples|ending colonial rule~function=end colonial political control
partition~~territorial process~division of territory|territory divided;separate political units|separate states|new borders~function=divide territory politically
urbanization~~demographic process~growth of cities|urban population increases;rising share of population in cities|people move from rural to urban areas~function=increase urban population share
diaspora~~demographic pattern~dispersion from homeland|population dispersed;maintains cultural identity|retains ties to homeland~function=maintain dispersed cultural community
mass production~~production system~standardized goods|standardized products;large quantities|high-volume output;repetitive production processes|assembly line~function=produce standardized goods at scale
total war~~historical conflict category~mobilization of entire society|whole economy directed toward war;resources and civilians affected|civilian economic mobilization~function=mobilize society for war
cold war~~historical geopolitical condition~ideological rivalry|opposing ideological blocs;united states and soviet union|us and ussr;without direct large-scale war between superpowers|indirect confrontation~location=global
nonaligned movement~~historical political movement~states outside opposing blocs|countries seek independence from major power blocs;cold war|us-soviet rivalry~function=retain independent foreign policy
"""),entity_rows("""
magna carta~great charter~year=1215;location=england
printing of the gutenberg bible~gutenberg bible~location=mainz
fall of constantinople~~year=1453;location=constantinople
first voyage of columbus~columbus first voyage~year=1492;location=atlantic ocean
ninety-five theses~95 theses~year=1517;creator=martin luther;location=holy roman empire
council of trent~~start_year=1545;end_year=1563;location=trento
treaty of westphalia~peace of westphalia~year=1648;location=holy roman empire
glorious revolution~~year=1688;location=england
english bill of rights~bill of rights 1689~year=1689;location=england
american declaration of independence~declaration of independence~year=1776;location=philadelphia
constitutional convention of 1787~philadelphia convention~year=1787;location=philadelphia
french revolution~~start_year=1789;location=france
declaration of the rights of man and of the citizen~declaration of the rights of man~year=1789;location=france
haitian declaration of independence~~year=1804;location=haiti
congress of vienna~~start_year=1814;end_year=1815;location=vienna
revolutions of 1848~springtime of the peoples~year=1848;location=europe
publication of the communist manifesto~communist manifesto~year=1848;creator=karl marx|friedrich engels
italian unification proclamation~proclamation of the kingdom of italy~year=1861;location=italy
meiji restoration~~year=1868;location=japan
proclamation of the german empire~german unification 1871~year=1871;location=versailles
berlin conference~~start_year=1884;end_year=1885;location=berlin
treaty of portsmouth~~year=1905;location=portsmouth
first world war~world war i~start_year=1914;end_year=1918
league of nations~~start_year=1920;seat=geneva;function=promote international cooperation and peace
treaty of versailles~~year=1919;location=versailles
wall street crash of 1929~stock market crash of 1929~year=1929;location=united states
bretton woods conference~~year=1944;location=united states
united nations charter~un charter~year=1945;location=san francisco
universal declaration of human rights~udhr~year=1948;location=paris
bandung conference~~year=1955;location=indonesia
treaties of rome~treaty of rome~year=1957;location=rome
berlin wall~~start_year=1961;end_year=1989;location=berlin
apollo 11 moon landing~first crewed lunar landing~year=1969;location=moon
fall of the berlin wall~~year=1989;location=berlin
dissolution of the soviet union~dissolution of ussr~year=1991;location=soviet union
maastricht treaty~treaty on european union~year=1992;location=maastricht
year of the first olympiad~first recorded ancient olympic games~year=776 bce;location=olympia
battle of marathon~~year=490 bce;location=greece
founding of the roman republic~roman republic established~location=rome
building of the colosseum completion~inauguration of the colosseum~year=80;location=rome
"""))
infer=G.infer
