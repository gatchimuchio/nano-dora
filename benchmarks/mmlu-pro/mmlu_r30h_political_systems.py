# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_political_systems",concept_rows("""
unitary state~~state structure~ultimate authority centralized|central government retains sovereignty;subnational powers delegated|central authority can alter local powers~function=centralize constitutional authority
federal state~~state structure~constitution divides powers|constitutionally protected national and regional powers;multiple levels of government|regional autonomy guaranteed~function=allocate constitutional authority across levels
confederation~~state structure~sovereign member states|independent states retain ultimate authority;weak common central body|delegated limited powers~function=coordinate independent states
parliamentary system~~government system~executive drawn from legislature|cabinet dependent on legislative confidence;head of government can lose confidence|fusion of executive and legislative authority~function=make executive dependent on parliament
presidential system~~government system~separately elected executive|executive separate from legislature;fixed presidential term|independent legislative mandate~function=separate executive electoral authority
semi-presidential system~~government system~directly elected president|popularly elected president;prime minister responsible to legislature|dual executive structure~function=combine presidential and parliamentary executive features
constitutional monarchy~~government type~hereditary monarch|monarch as head of state;power limited by constitutional rules|constitutional constraints on monarch~function=combine monarchy with constitutional limits
absolute monarchy~~government type~hereditary ruler|monarch as sovereign;power not effectively constrained by representative institutions|concentrated authority~function=concentrate authority in monarch
direct democracy~~democratic system~citizens vote directly on policies|direct citizen lawmaking;referenda or assemblies|decisions made without elected representatives~function=enable direct collective decision
representative democracy~~democratic system~citizens elect representatives|elected lawmakers;representatives make public decisions|periodic elections~function=delegate public decisions to elected representatives
liberal democracy~~democratic system~competitive elections|representative electoral government;protected civil liberties and rule of law|constitutional protection of rights~function=combine elections with rights protections
deliberative democracy~~democratic theory~public reason-giving|open reasoned discussion;political preferences formed through deliberation|collective decision legitimacy~function=ground legitimacy in public deliberation
participatory democracy~~democratic theory~broad direct citizen involvement|citizens actively participate;decision making beyond elections|ongoing community engagement~function=expand citizen participation
pluralist theory~~political theory~competing organized interest groups|multiple centers of influence;power distributed across groups|policy emerges through bargaining~function=explain politics through group competition
elite theory~~political theory~small dominant minority|concentrated decision-making power;political influence of privileged elite|majority limited influence~function=explain disproportionate elite influence
corporatism~~political arrangement~recognized peak interest associations|organized labor and employer bodies;formal bargaining with government|structured policy representation~function=coordinate policy through organized interests
clientelism~~political exchange~targeted material benefits|personalized patronage;conditional political support|exchange benefits for loyalty~function=link selective benefits to political support
patronage~~political practice~public appointments allocated|jobs or favors distributed;reward political supporters|political loyalty criterion~function=reward supporters through discretionary benefits
gerrymandering~~electoral practice~electoral boundaries redrawn|district lines manipulated;advantage party or group|strategic boundary design~function=alter electoral advantage by geography
malapportionment~~electoral problem~districts unequal population|unequal constituency sizes;same number of representatives|unequal voting weight~function=identify representation inequality
proportional representation~~electoral system~seats proportional to votes|allocation reflects party vote shares;multi-member representation|party proportionality~function=translate vote shares into seat shares
single member plurality~~electoral system~one seat per district|single representative constituency;candidate with most votes wins|no majority required~function=select district plurality winner
majority runoff~~electoral system~winning requires majority|majority threshold;second round if no initial winner|top candidates compete again~function=produce majority-supported winner
ranked choice voting~~electoral system~voters rank candidates|ordinal candidate preferences;preferences transferred after elimination|instant runoff~function=use ranked preferences to select winner
single transferable vote~~electoral system~multi-member districts|several seats in constituency;ranked preferences transferred|quota for election~function=elect multiple candidates proportionally
mixed member proportional~~electoral system~district representatives combined with party lists|two components of representation;list seats compensate disproportionality|overall proportional allocation~function=combine local seats with proportional correction
electoral threshold~~electoral rule~minimum vote share|party needs minimum percentage;eligibility for seat allocation|exclusion below threshold~function=set minimum representation requirement
coalition government~~government arrangement~multiple political parties|more than one party;share executive governing responsibility|joint cabinet agreement~function=assemble multi-party government
minority government~~government arrangement~governing parties lack legislative majority|cabinet without majority of seats;depends on outside support|confidence and supply support~function=govern without own seat majority
vote of no confidence~~parliamentary mechanism~legislature withdraws confidence|parliament rejects support for government;government may resign or election follow|executive tenure at stake~function=test parliamentary government support
question time~~parliamentary procedure~legislators ask ministers questions|parliamentary questioning session;ministerial accountability|public answers on policy~function=scrutinize executive actions
filibuster~~legislative tactic~prolong debate or procedure|delay legislative action;prevent or postpone vote|obstruction through extended consideration~function=delay legislative decision
cloture~~legislative procedure~vote to end debate|procedural closure;overcomes prolonged debate|permits final consideration~function=terminate debate
bicameralism~~legislative structure~two legislative chambers|upper and lower houses;legislative power divided|two bodies participate~function=structure legislature into two chambers
unicameralism~~legislative structure~single legislative chamber|one legislative house;all legislative representation in one body|no second chamber~function=structure legislature as one chamber
delegated legislation~~law-making mechanism~executive or agency makes rules|subordinate legal instruments;authority granted by statute|legislature delegates authority~function=implement statutes through authorized rules
judicial review~~constitutional mechanism~court evaluates legality of government action|judicial assessment of constitutionality;may invalidate incompatible action|review of legislation or executive acts~function=enforce legal limits through courts
constitutional amendment~~constitutional mechanism~formal constitutional change|changes constitutional text;special procedure beyond ordinary legislation|higher adoption threshold~function=alter constitutional provisions
popular sovereignty~~constitutional principle~ultimate political authority derives from people|political legitimacy based on citizens;government exercises delegated power|people as source of authority~function=locate legitimacy in citizen authority
separation of powers~~constitutional principle~distinct branches of government|legislative executive judicial functions divided;institutional separation|limits concentration of governmental power~function=distribute state functions across institutions
checks and balances~~constitutional principle~branches constrain each other|institutional counterweights;oversight or veto powers|prevent unilateral concentration~function=make governmental institutions mutually accountable
ministerial responsibility~~government doctrine~minister accountable to parliament|answerable for department;responsibility for government actions|parliamentary accountability~function=make ministers politically accountable
civil service neutrality~~administrative principle~nonpartisan administration|public servants serve elected government;professional impartiality|political preferences do not govern administration~function=maintain impartial public administration
merit system~~administrative principle~appointment based on competence|competitive qualifications;public positions independent of political patronage|selection by demonstrated ability~function=staff administration by qualifications
ombudsman~~accountability institution~independent complaint investigator|investigates maladministration;receives citizen grievances|recommends remedies~function=investigate public administration complaints
administrative discretion~~administrative concept~law permits choice among alternatives|official judgment within legal bounds;individualized implementation decisions|not mechanically predetermined~function=allow bounded administrative judgment
regulatory capture~~administrative problem~regulator favors regulated industry|industry influence over agency;public interest displaced by private interests|agency becomes aligned with subjects~function=identify regulated-interest influence
agenda setting~~policy process~select issues for governmental attention|problems attain political salience;prioritize matters for decisions|limited attention allocation~function=determine issues receiving policy consideration
policy implementation~~policy process~put adopted policy into effect|administrative execution;translate decision into programs|deliver governmental action~function=execute adopted public policy
policy evaluation~~policy process~assess outcomes of policy|evaluate program effects;compare results with objectives|evidence of effectiveness~function=determine policy performance
punctuated equilibrium policy~~policy theory~long periods of policy stability|extended incremental continuity;short bursts of dramatic change|attention and institutional shifts~function=explain irregular policy change
multiple streams framework~~policy theory~problem policy politics streams|three independent streams;couple during policy window|policy entrepreneur connects streams~function=explain agenda opportunities
advocacy coalition framework~~policy theory~coalitions with shared policy beliefs|actors across organizations;compete in policy subsystem|learning and external shocks~function=explain long-term policy competition
"""),entity_rows("""

"""))
infer=G.infer
