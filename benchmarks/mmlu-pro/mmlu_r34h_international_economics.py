# SPDX-License-Identifier: Apache-2.0
"""Independent typed concept knowledge: international economics."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("r34h_international_economics",concept_rows("""
effective rate of protection~~international economics~tariff applied to value added rather than final price;accounts for tariffs on intermediate inputs~function=measure protection of domestic value added
j curve effect~~international economics~trade balance initially deteriorates after currency depreciation;quantities adjust more slowly than import and export prices~function=describe lagged trade balance adjustment
marshall lerner condition~~international economics~long run trade balance response to depreciation;sum of absolute import and export demand elasticities exceeds unity~function=evaluate trade balance improvement under standard assumptions
impossible trinity~~international economics~fixed exchange rate independent monetary policy and unrestricted capital mobility;at most two can be jointly sustained~function=describe exchange regime constraints
exchange rate pass through~~international economics~changes in exchange rates transmitted to traded goods prices;domestic import prices respond to exchange rate movements~function=measure international price transmission
real effective exchange rate~~international economics~trade weighted currency value adjusted for relative price levels;combines bilateral exchange rates with inflation differentials~function=compare aggregate international price competitiveness
nominal effective exchange rate~~international economics~trade weighted index of bilateral currency exchange rates;not adjusted for relative prices~function=measure currency movement against trading partners
covered interest arbitrage~~international economics~forward currency contract removes exchange rate uncertainty;interest differential compared to forward premium~function=evaluate hedged cross currency return
uncovered interest parity~~international economics~expected exchange rate change offsets interest differential under risk neutrality;future spot exchange rate remains uncertain~function=describe expected interest differential relation
expenditure switching policy~~international economics~relative price change redirects spending between domestic and foreign goods;adjustment shifts composition rather than total expenditure~function=redirect expenditure toward domestic output
expenditure changing policy~~international economics~aggregate demand altered through fiscal or monetary actions;changes total expenditure rather than just external composition~function=adjust total spending and external balance
factor intensity reversal~~international economics~relative intensity of factor use differs at alternative factor price ratios;commodity factor ranking changes with remuneration ratios~function=qualify factor proportions trade predictions
intra industry trade~~international economics~simultaneous imports and exports of goods in same industry;product differentiation or production specialization motivates two way trade~function=explain trade within rather than across industries
grubel lloyd index~~international economics~compares net trade with total trade in an industry;one minus absolute export minus import divided by exports plus imports~function=measure intensity of intra industry trade
export processing zone~~international economics~designated area with special customs arrangements;production oriented toward exporting outside domestic market~function=promote export oriented production
terms of trade deterioration~~international economics~export price index falls relative to import price index;more exports needed to purchase given quantity of imports~function=describe declining external purchasing power
"""),())
infer=G.infer
