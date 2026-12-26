# SPDX-License-Identifier: Apache-2.0
"""Economic systems, trade institutions, political economy and economic history."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("political_economy_knowledge",concept_rows("""
market economy~~economic system~decentralized decisions|private decentralized decisions;price signals|market prices allocate resources~function=coordinate resource allocation through markets
command economy~centrally planned economy~economic system~central planning authority|government planning body;production and allocation decisions|sets output and resource allocation~function=coordinate allocation through central planning
mixed economy~~economic system~market allocation|private market activity;government regulation and provision|public sector involvement~function=combine markets and public intervention
subsistence economy~~economic system~production for own consumption|produce for household consumption;limited market exchange|little surplus for sale~function=produce for direct use
capitalism~~economic system~private ownership of means of production|private productive property;production for profit|market exchange and profit seeking~function=organize production through private capital
socialism~~economic system~social ownership of means of production|collective ownership of productive assets;economic organization for social purposes|social control over production~function=organize production through social ownership
market socialism~~economic system~social or cooperative ownership|social ownership of productive property;market-based allocation|market prices and exchange~function=combine social ownership with markets
welfare state~~political economic institution~state provides social protection|public provision of social services;social insurance and welfare benefits|income security and services~function=provide social protection
social democracy~~political economic doctrine~democratic political institutions|parliamentary democracy;market economy with welfare protections|regulated markets and redistribution~function=combine democracy with social protections
laissez-faire~~economic policy doctrine~minimal government economic intervention|limited state economic intervention;market forces allocate resources|free private exchange~function=limit state interference in markets
ordoliberalism~~economic policy doctrine~competitive market economy|market competition;strong legal framework|state establishes competition rules~function=maintain competitive economic order
economic liberalization~~economic reform~reduces trade or market restrictions|removes economic controls;greater competition|opens markets to private activity~function=reduce economic restrictions
privatization~~economic reform~state-owned assets|publicly owned enterprise;transfer to private ownership|sold to private investors~function=transfer public assets to private owners
nationalization~~economic reform~private enterprise|privately owned assets;transfer into state ownership|government acquires ownership~function=transfer private assets to state
deregulation~~economic reform~removes government regulations|reduces regulatory restrictions;industry or market|economic sector~function=reduce regulatory controls
industrial policy~~economic policy~government intervention|state support;targeted sectors|specific industries;promote development|enhance productive capacity~function=shape industrial development
import substitution industrialization~isi~development strategy~domestic production replaces imports|substitute domestic products for foreign goods;protective tariffs or quotas|protection of emerging domestic industries~function=build domestic industry behind protection
export-oriented industrialization~~development strategy~production for foreign markets|export manufacturing;integration into world trade|industries compete in external markets~function=industrialize through exports
infant industry argument~~trade policy rationale~new domestic industries|nascent industry;temporary protection|temporary trade barriers;develop economies of scale|gain capability to compete~function=protect emerging industry temporarily
absolute advantage~~trade concept~country produces more output|uses fewer inputs;than another producer at given resources|compared with another country~function=compare absolute productivity
comparative advantage~~trade concept~lower opportunity cost|lower relative cost;specialization and trade|relative production tradeoff~function=identify lower relative production cost
terms of trade~~trade measure~export price index|price of exports;relative to import prices|divided by import price index~function=measure relative export purchasing power
tariff~~trade restriction~tax on imported goods|import duty;raises price of imported goods|levied on cross-border goods~function=tax imported goods
import quota~~trade restriction~quantitative limit|maximum quantity;imports of specific product|foreign goods imported~function=restrict import quantity
voluntary export restraint~~trade restriction~exporting country limits exports|exporter restricts shipment;agreement or pressure from importing country|negotiated with importing country~function=restrict exports by agreement
subsidy~~economic intervention~government financial support|public financial assistance;producer or consumer activity|supports production or consumption~function=reduce private cost or support chosen activity
dumping~~trade practice~export price below normal value|sold abroad below home market price;international trade|exported goods~function=describe below-normal-value export pricing
protectionism~~trade policy~restrict foreign competition|protect domestic producers;tariffs quotas or other barriers|trade restrictions~function=shield domestic production
free trade area~~economic integration type~remove internal trade barriers|duty-free trade between members;members retain separate external tariffs|independent external trade policies~function=liberalize internal trade
customs union~~economic integration type~remove internal trade barriers|free trade among members;common external tariff|shared external trade policy~function=combine free internal trade with common external tariff
common market~~economic integration type~free movement of goods|internal market for goods;free movement of factors|free movement of labor and capital~function=integrate goods and factor markets
economic union~~economic integration type~integrated market|common market;harmonized economic policies|coordination of fiscal and regulatory policies~function=integrate markets and economic policies
monetary union~~economic integration type~shared currency|common currency;shared monetary policy|centralized monetary authority~function=unify currency and monetary policy
trade creation~~economic integration effect~lower-cost member imports|lower cost partner production;replace higher-cost domestic production|displace inefficient domestic output~function=shift production toward lower-cost members
trade diversion~~economic integration effect~higher-cost member imports|higher cost partner goods;replace lower-cost nonmember imports|shift away from efficient nonmember source~function=redirect trade toward less efficient preferred partners
exchange rate peg~~exchange rate regime~currency value tied|maintains fixed exchange rate;to another currency or basket|reference currency basket~function=stabilize exchange rate against anchor
floating exchange rate~~exchange rate regime~currency price determined by supply and demand|market-determined exchange rate;foreign exchange market|exchange market participants~function=allow market exchange-rate determination
managed float~~exchange rate regime~mainly market-determined exchange rate|floating rate;occasional central bank intervention|monetary authority intervenes~function=combine exchange-rate flexibility and intervention
gold standard~~monetary regime~currency convertible into fixed amount of gold|fixed gold parity;monetary system|currency issue linked to gold~function=anchor currency value to gold
bimetallism~~monetary regime~gold and silver|two precious metals;fixed legal ratio|both metals as monetary standard~function=anchor currency to two metals
fiat money~~monetary category~no intrinsic commodity value|not convertible into commodity;accepted by institutional authority|legal tender and public trust~function=serve as institutionally accepted money
commodity money~~monetary category~medium of exchange|used as money;intrinsic use value|commodity has nonmonetary value~function=exchange via valuable commodity
representative money~~monetary category~token or certificate|paper claim;redeemable for commodity|convertible into underlying commodity~function=represent claim to commodity
seigniorage~~public finance concept~revenue from issuing money|gains from money creation;face value exceeds production cost|monetary issuance revenue~function=generate revenue through issuance
capital flight~~international finance process~large outflow of capital|assets transferred abroad;fear of instability or loss|avoid domestic risk~function=move capital away from perceived risk
foreign direct investment~fdi~international investment~investment in foreign enterprise|foreign business investment;lasting control or significant influence|managerial influence~function=obtain lasting stake in foreign production
portfolio investment~~international investment~purchase financial securities|foreign stocks or bonds;without managerial control|no lasting management influence~function=hold financial securities without control
remittances~~international transfer~migrants send money|transfers from migrant workers;households in country of origin|families at home~function=transfer migrant income home
balance of payments~~macroeconomic statement~record of economic transactions|systematic transaction accounts;between residents and nonresidents|rest of world~function=record international economic transactions
current account~~balance of payments component~trade in goods and services|goods and service transactions;primary and secondary income|income and transfers~function=record trade and cross-border income flows
financial account~~balance of payments component~transactions in financial assets and liabilities|cross-border investment flows;between residents and nonresidents|international financial positions~function=record cross-border financial asset transactions
structural adjustment~~economic policy programme~macroeconomic stabilization|policy reform package;market-oriented institutional reforms|liberalization and fiscal adjustment;external financial support|international lending conditions~function=adjust macroeconomic and institutional policy
dependency theory~~development theory~underdevelopment of peripheral economies|peripheral underdevelopment;unequal relationship with core economies|dependence on wealthy core~function=explain uneven development through dependence
world-systems theory~~development theory~core semiperiphery and periphery|core-periphery hierarchy;capitalist world economy|global division of labor~function=analyze world economic hierarchy
modernization theory~~development theory~traditional society transitions|progress from traditional to modern;industrialization and institutional change|stages of development~function=explain development as modernization
human development~~development framework~expanding human capabilities|expands freedoms and opportunities;health education and living standards|broader well-being beyond income~function=evaluate development beyond output
dual economy~~development concept~traditional subsistence sector|low-productivity traditional sector;modern capitalist sector|high-productivity modern sector~function=describe coexisting unequal sectors
lewis turning point~~development concept~surplus rural labor exhausted|depletion of surplus labor;industrial wages begin rising|wages increase in modern sector~function=mark exhaustion of surplus labor
economies of scale~~production concept~increasing output scale|larger production volume;average cost falls|lower unit cost~function=describe cost advantage of scale
economies of scope~~production concept~joint production of different goods|produce multiple products jointly;cost lower than separate production|cost saving from shared production~function=describe cost advantage of joint production
creative destruction~~innovation concept~innovation introduces new products|new technologies;displaces old firms or methods|replaces obsolete structures~function=describe innovation-driven economic turnover
path dependence~~institutional concept~past choices shape current options|historical sequence matters;self-reinforcing processes|increasing returns lock in arrangements~function=explain persistence of prior choices
transaction costs~~institutional concept~costs of arranging exchange|costs of making transactions;search negotiation or enforcement|information and contracting costs~function=measure costs of exchange beyond production
property rights~~institutional concept~recognized rights to resources|rights governing assets;use exclusion or transfer|control and alienation~function=assign control over resources
economic rent~~distribution concept~payment above minimum required|return exceeding opportunity cost;factor supplied|economic resource~function=measure surplus over reservation return
rent seeking~~political economic mechanism~seeks economic rent|pursues privileged returns;through political influence|government protection;without creating corresponding output|without productive activity~function=secure private returns through privilege
"""),entity_rows("""
wealth of nations~an inquiry into the nature and causes of the wealth of nations~creator=adam smith;year=1776;domain=economics
principles of political economy and taxation~on the principles of political economy and taxation~creator=david ricardo;year=1817;domain=economics
an essay on the principle of population~essay on the principle of population~creator=thomas robert malthus|thomas malthus;year=1798;domain=population theory
general theory of employment interest and money~the general theory of employment, interest and money~creator=john maynard keynes|j m keynes;year=1936;domain=macroeconomics
capital volume one~das kapital volume 1~creator=karl marx;year=1867;domain=political economy
capitalism socialism and democracy~capitalism, socialism and democracy~creator=joseph schumpeter;year=1942;domain=political economy
the road to serfdom~road to serfdom~creator=friedrich hayek|f a hayek;year=1944;domain=political economy
the great transformation~great transformation~creator=karl polanyi;year=1944;domain=political economy
capitalism and freedom~~creator=milton friedman;year=1962;domain=economics
the affluent society~affluent society~creator=john kenneth galbraith;year=1958;domain=economics
development as freedom~~creator=amartya sen;year=1999;domain=development economics
governing the commons~~creator=elinor ostrom;year=1990;domain=institutional economics
the nature of the firm~nature of the firm~creator=ronald coase;year=1937;domain=institutional economics
the problem of social cost~problem of social cost~creator=ronald coase;year=1960;domain=institutional economics
bretton woods system~~function=fixed exchange rates anchored to dollar and gold
general agreement on tariffs and trade~gatt~year=1947;domain=international trade
european coal and steel community~ecsc~year=1951;domain=european economic integration
association of southeast asian nations~asean~year=1967;seat=jakarta;domain=regional cooperation
north american free trade agreement~nafta~start_year=1994;end_year=2020;domain=trade integration
organization of the petroleum exporting countries~opec~year=1960;seat=vienna;domain=petroleum cooperation
"""))
infer=G.infer
