# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_economic_theory",concept_rows("""
export subsidy~~trade policy~government support to exporters|payment conditional on exports;reduces effective export cost|promotes export production~function=encourage export activity
dumping economics~~trade concept~exports at price below normal value|foreign sale below home market price;trade price discrimination|international market pricing~function=identify discounted export pricing
currency union~~monetary arrangement~common currency|shared monetary authority;multiple countries or regions|single monetary policy~function=unify monetary system
purchasing power parity~~exchange rate theory~similar basket of goods|same goods priced across countries;exchange rate equalizes purchasing power|price-level comparison~function=relate exchange rates to price levels
interest rate parity~~exchange rate theory~domestic and foreign interest rates|return on comparable currency investments;exchange-rate adjustment|no arbitrage relationship~function=relate exchange rates to interest differential
fixed exchange rate~~monetary arrangement~official currency parity|central bank maintains target rate;currency tied to anchor|intervention to maintain peg~function=maintain currency parity
currency appreciation~~exchange rate movement~currency value increases|buys more foreign currency;market exchange value rises|stronger domestic currency~function=describe increased currency purchasing power
currency depreciation~~exchange rate movement~currency value decreases|buys less foreign currency;market exchange value falls|weaker domestic currency~function=describe reduced currency purchasing power
devaluation~~exchange rate policy~official parity lowered|government lowers fixed rate;reduces currency value against anchor|administrative rate adjustment~function=reduce official currency parity
revaluation~~exchange rate policy~official parity raised|government increases fixed rate;increases currency value against anchor|administrative rate adjustment~function=increase official currency parity
liquidity preference theory~~monetary theory~demand to hold money|transactions precaution and speculation;interest rate affects desired money holdings|money market equilibrium~function=explain demand for liquid money
quantity theory of money~~monetary theory~money supply times velocity|MV equals price level times output;stable velocity and output assumptions|money-price relationship~function=relate money stock to nominal spending
monetary transmission mechanism~~monetary concept~central bank changes policy rate|monetary policy affects financial conditions;changes spending and output|channels through economy~function=transmit policy to aggregate activity
crowding out~~fiscal phenomenon~government borrowing increases|expanded public borrowing;higher interest rates reduce private investment|private spending displaced~function=describe displacement of private investment
ricardian equivalence~~fiscal theory~government debt implies future taxes|households anticipate future tax liability;increase saving following debt-financed tax reduction|offset fiscal demand effect under assumptions~function=describe intertemporal fiscal offset
phillips curve~~macroeconomic relationship~inflation and unemployment|short-run inverse relationship;inflation expectations and supply shocks matter|unemployment-inflation tradeoff~function=describe short-run inflation employment relation
stagflation~~macroeconomic condition~high inflation|rising prices;stagnant growth and unemployment|weak real economic activity~function=describe simultaneous inflation and stagnation
natural rate of unemployment~~labor economics concept~frictional and structural unemployment|unemployment under stable long-run inflation;cyclical unemployment absent|long-run labor market equilibrium~function=measure equilibrium unemployment
gini coefficient~~inequality metric~Lorenz curve area|ratio of inequality area to total triangle;zero equality and one maximum inequality|distribution inequality measure~function=measure relative distribution inequality
lorenz curve~~distribution tool~cumulative population share ranked by income|population cumulative proportion;cumulative income share|compares to equality diagonal~function=visualize distribution inequality
human capital~~labor economics concept~skills knowledge education embodied in people|productive abilities;investment improves productivity|worker capabilities~function=describe productive personal capabilities
efficiency wage~~labor economics theory~wage above market-clearing level|above-equilibrium compensation;improves effort retention or applicant quality|firms voluntarily pay premium~function=improve productivity through wage incentives
"""),entity_rows("""

"""))
infer=G.infer
