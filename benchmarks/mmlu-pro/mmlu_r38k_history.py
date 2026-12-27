# SPDX-License-Identifier: Apache-2.0
"""Typed independent history knowledge, not benchmark material."""

from mmlu_r30s_common import make_graph

G = make_graph("r38k_history", """
open field agriculture^^historical concept^arable land divided into strips managed within shared field system;crop rotation and common practices coordinated among cultivators^characteristic=interspersed strips and coordinated cultivation;function=organize communal agricultural production
assarting^assart^historical concept^woodland or waste converted into cultivable agricultural land;formal or informal clearing expanded settlement cultivation^effect=expansion of cultivation;cause=clearance of previously uncultivated land
feudal wardship^^historical concept^lord or royal authority held guardianship rights over minor heir of tenure;control of estate during minority could provide income^characteristic=guardianship attached to feudal tenure;function=administer minor heir estate
burgage tenure^^historical concept^urban plot held under borough tenure often with fixed rent;arrangement associated with medieval town property^location=medieval boroughs;characteristic=urban tenure with specified rent
tallage levy^^historical concept^medieval authority imposes levy on dependent communities or tenants;assessment tied to lordship claims rather than modern uniform taxation^function=raise revenue from dependent populations;characteristic=lordship-based fiscal levy
pannage right^^historical concept^right to allow swine forage in woodland;seasonal use exploits acorns and other mast^function=permit pigs to feed in woodland;location=woodland common resources
bannal lordship rights^^historical concept^lord exercises coercive local authority beyond ownership of specific plots;monopoly facilities and judicial powers may generate revenues^characteristic=territorial command rights;function=exercise local jurisdiction and monopolies
transhumance pastoralism^^historical concept^livestock moved seasonally between distinct grazing zones;movement follows seasonal pasture availability^function=exploit seasonal grazing resources;characteristic=cyclical movement between seasonal pastures
efendi title^^historical concept^Ottoman title of respect used for educated or official persons;usage reflected social and bureaucratic status^location=Ottoman society;characteristic=honorific for learned or official status
devshirme levying^devşirme^historical concept^Ottoman authorities recruited boys from certain Christian populations;recruits trained into service institutions including elite military and administration^location=Ottoman Empire;function=supply selected state service personnel
iltizam tax farming^iltizam^historical concept^Ottoman revenue collection rights granted to intermediaries for agreed payment;tax farmer retained collections according to contract^location=Ottoman Empire;characteristic=contracted revenue collection
malikane tax farm^malikâne^historical concept^Ottoman lifetime tax-farming arrangement developed in late seventeenth century;contractors paid initial lump sum and continuing obligations^location=Ottoman Empire;characteristic=lifetime revenue-right grant
ayyan provincial notables^ayan notables^historical concept^local influential households mediated Ottoman provincial governance;fiscal and administrative authority connected center with regional society^location=Ottoman provinces;function=mediate local power and imperial administration
mulk land^^historical concept^category denotes private property in Islamic and Ottoman land contexts;ownership differs from state-administered revenue land^characteristic=private property category;location=Islamic land tenure systems
beylik frontier principality^^historical concept^regional Turkish polity governed by bey in late medieval Anatolia;political fragmentation accompanied frontier consolidation^location=Anatolian principalities;characteristic=rule by regional bey
iqta assignment^^historical concept^right to revenues assigned in medieval Islamic governance;recipient obligations differed by period and jurisdiction^characteristic=revenue assignment rather than uniform private landownership;function=support military or administrative service
jagirdari assignment^jagir assignment^historical concept^Mughal administrative revenue assignment allocated to holders;revenue rights supported rank and service obligations^location=Mughal Empire;function=remunerate service through assessed revenues
mansabdari ranking^^historical concept^Mughal officials assigned numerical service rank;rank connected personal status and obligations to maintain cavalry^location=Mughal administration;function=organize hierarchy and service obligations
inams revenue grants^^historical concept^South Asian grants assigned revenue or land privileges;recipients could include religious or service institutions^location=South Asian historical land systems;characteristic=grant of fiscal privilege
patronage literary salon^^historical concept^gatherings organized by hosts facilitated intellectual and artistic exchange;informal networks linked writers patrons and elites^characteristic=hosted intellectual sociability;function=facilitate exchange and patronage relationships
""")
infer = G.infer
