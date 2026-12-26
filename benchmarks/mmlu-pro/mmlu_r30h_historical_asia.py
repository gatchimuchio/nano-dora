# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_historical_asia",concept_rows("""
mandate of heaven~~chinese political doctrine~ruler legitimacy granted by heaven|heaven confers authority;misrule can justify loss of mandate|overthrow of unjust dynasty~function=legitimate and condition dynastic authority
dynastic cycle~~historical model~rise and decline of ruling dynasty|dynasty gains loses rule;replacement after disorder|repeated pattern of Chinese rule~function=describe recurrence of dynastic rise and decline
chinese civil service examinations~~historical institution~selection through competitive examinations|examination-based bureaucracy;confucian classics|recruit imperial officials~function=recruit educated imperial officials
tribute diplomacy~~historical diplomatic institution~formal tribute missions|presents gifts to court;ritualized acknowledgment of hierarchy|reciprocal recognition and trade~function=organize hierarchical diplomatic exchanges
silk road~~historical trade network~overland Eurasian routes|transcontinental caravan routes;exchange goods and ideas|connect east asia and mediterranean~function=facilitate trans-Eurasian trade
sino-japanese tribute mission~~historical diplomatic practice~Japanese envoys to Chinese court|missions from japan;study Chinese institutions|diplomatic exchange~function=transfer institutional and cultural knowledge
shogunate~~japanese political institution~military government|rule by shogun;emperor retained formal position|warrior administration~function=administer warrior-led government
daimyo~~japanese political status~territorial feudal lord|regional domain lord;commands retainers|holds domain in japan~function=govern warrior territorial domain
samurai~~japanese historical status~warrior class|military retainers;service to lord|hereditary military status~function=provide military service
sankin kotai~alternate attendance~japanese historical institution~daimyo alternate residence|lords spend alternating periods;residence in edo and domain|tokugawa control policy~function=control territorial lords
sakoku~~japanese historical policy~restricted overseas exchange|limits foreign contact;regulated trade through particular ports|tokugawa period~function=control international contacts
kokugaku~national learning~japanese intellectual movement~study ancient Japanese texts|Japanese classical scholarship;emphasizes indigenous traditions|critique of foreign intellectual influence~function=study indigenous cultural traditions
rangaku~dutch learning~japanese intellectual movement~western knowledge through dutch sources|study dutch books;limited tokugawa foreign contact|translation of European science~function=transmit Western knowledge
shinto shrine~~religious institution~site of kami worship|enshrines kami;ritual purification|shinto religious place~function=host worship of kami
vedic tradition~~south asian religious historical tradition~ancient Sanskrit hymns|Vedic textual corpus;ritual sacrifice and recitation|priestly tradition~function=transmit Vedic ritual and religious thought
varna~~south asian social classification~four broad social categories|brahmins kshatriyas vaishyas shudras;ideological social classification|traditional Hindu categories~function=classify broad social orders
jati~~south asian social classification~birth-based social group|hereditary community;endogamous localized group|occupational or kin ties~function=organize localized status communities
mauryan administration~~south asian historical institution~large imperial bureaucracy|centralized imperial officials;provincial administration|ancient Indian Mauryan empire~function=administer extensive territorial empire
gupta classical age~~south asian historical period~ancient Indian Gupta dynasty|Gupta period;advances in literature science and art|classical Sanskrit culture~function=identify period of classical cultural flourishing
bhakti movement~~south asian religious movement~personal devotion to deity|devotional worship;vernacular devotional poetry|direct religious attachment~function=emphasize personal devotion
sufi order~~islamic religious institution~spiritual lineage|mystical teachers and disciples;disciplined devotional practice|organized spiritual path~function=transmit devotional spiritual practices
iqta~~islamic fiscal institution~assignment of revenue rights|tax revenue assignment;supports military or administrative service|not necessarily land ownership~function=finance service through revenue assignment
mansabdari system~~mughal administrative institution~graded officer ranks|numerical rank of officials;military and civil obligations|Mughal state service~function=organize imperial service ranks
jagir system~~mughal fiscal institution~assignment of land revenue|revenue from territory assigned;officials compensate through revenue|Mughal fiscal administration~function=compensate officials through revenue assignments
permanent settlement~~colonial fiscal institution~fixed land revenue demand|permanently assessed land tax;recognized zamindars|colonial Bengal revenue system~function=fix revenue assessment through landlords
ryotwari system~~colonial fiscal institution~individual cultivators assessed|direct revenue settlement with cultivator;British colonial land tax|no intermediary landlord required~function=collect revenue directly from cultivators
satyagraha~~south asian political method~truth and nonviolent resistance|nonviolent civil resistance;ethical insistence on truth|peaceful political struggle~function=organize principled nonviolent resistance
swadeshi movement~~south asian political movement~boycott foreign goods|promote domestic production;economic self-reliance|Indian nationalist mobilization~function=promote domestic production and political resistance
pan-asianism~~political movement~solidarity among Asian peoples|Asian unity;response to Western imperial dominance|cross-national Asian cooperation~function=promote Asian regional solidarity
meiji constitutional monarchy~~japanese historical institution~constitution establishes imperial sovereign|Meiji constitution;parliament within imperial sovereignty|constitutional institutional reorganization~function=structure constitutional government under emperor
"""),entity_rows("""
qin unification of china~~year=221 bce;location=china
han dynasty~~start_year=206 bce;end_year=220;location=china
sui dynasty~~start_year=581;end_year=618;location=china
tang dynasty~~start_year=618;end_year=907;location=china
song dynasty~~start_year=960;end_year=1279;location=china
yuan dynasty~~start_year=1271;end_year=1368;location=china
ming dynasty~~start_year=1368;end_year=1644;location=china
qing dynasty~~start_year=1644;end_year=1912;location=china
xinhai revolution~chinese revolution of 1911~year=1911;location=china;effect=end of Qing rule
may fourth movement~~year=1919;location=china
founding of people's republic of china~~year=1949;location=china
treaty of nanking~treaty of nanjing~year=1842;location=china
hundred days' reform~~year=1898;location=china
meiji constitution~~year=1889;location=japan
constitution of japan adoption~postwar constitution of japan~year=1946;location=japan
end of edo shogunate~~year=1867;location=japan
tokugawa shogunate~edo shogunate~start_year=1603;end_year=1867;location=japan
heian period~~start_year=794;end_year=1185;location=japan
nara period~~start_year=710;end_year=794;location=japan
ashikaga shogunate~muromachi shogunate~start_year=1336;end_year=1573;location=japan
taika reform proclamation~taika reforms~year=645;location=japan
treaty of kanagawa~convention of kanagawa~year=1854;location=japan
treaty of shimonoseki~~year=1895;location=japan
japan joins united nations~~year=1956;location=japan
tripitaka koreana woodblocks~~location=south korea
joseon dynasty~choson dynasty~start_year=1392;end_year=1897;location=korea
goryeo dynasty~koryo dynasty~start_year=918;end_year=1392;location=korea
korean proclamation of independence 1919~march first movement declaration~year=1919;location=korea
sultanate of malacca~malacca sultanate~location=malacca
borobudur temple~borobudur~location=indonesia;domain=buddhism
angkor thom~~location=cambodia
angkor wat~~location=cambodia;origin=khmer empire
bagan archaeological city~bagan~location=myanmar
ayutthaya kingdom~~start_year=1351;end_year=1767;location=thailand
founding of bangkok~~year=1782;location=thailand
malaya independence~~year=1957;location=malaya
singapore independence~~year=1965;location=singapore
indonesian proclamation of independence~~year=1945;location=indonesia
philippine declaration of independence 1898~~year=1898;location=philippines
vietnam declaration of independence 1945~~year=1945;location=vietnam
geneva accords 1954~~year=1954;location=geneva
mohenjo-daro~~location=pakistan;era=indus valley civilization
harappa~~location=pakistan;era=indus valley civilization
sanchi stupa~~location=india;domain=buddhism
nalanda mahavihara~ancient nalanda university~location=india
ajanta caves~~location=india;domain=buddhism
ellora caves~~location=india
delhi sultanate~~start_year=1206;end_year=1526;location=india
mughal empire~~start_year=1526;end_year=1858;location=indian subcontinent
founding of indian national congress~~year=1885;location=india
founding of all-india muslim league~~year=1906;location=dhaka
salt march~dandi march~year=1930;location=india
indian independence act~~year=1947;location=united kingdom
constitution of india adoption~~year=1949;location=india
bangladesh independence declaration~~year=1971;location=bangladesh
sri lanka independence~ceylon independence~year=1948;location=sri lanka
first asian games~~year=1951;location=new delhi
association of southeast asian nations founding~asean founding~year=1967;location=bangkok
"""))
infer=G.infer
