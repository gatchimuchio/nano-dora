# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: macro financial cycles."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_macro_financial_cycles",concept_rows("""
balance sheet recession~~macroeconomic and financial cycle mechanisms~deleveraging private borrowers prioritize debt reduction;aggregate spending remains weak despite low financing rates~function=explain demand weakness following asset losses
debt deflation theory~~macroeconomic and financial cycle mechanisms~falling price level raises real burden of nominal debt;distress sales and contraction can reinforce deflation~function=explain adverse financial feedback under falling prices
financial accelerator mechanism~~macroeconomic and financial cycle mechanisms~weaker borrower net worth increases external finance premium;investment contraction further reduces net worth~function=describe amplification of macroeconomic shocks
collateral constraint~~macroeconomic and financial cycle mechanisms~borrowing capacity is tied to pledged asset value;asset price falls can reduce access to credit~function=model leverage constrained expenditure
leverage cycle~~macroeconomic and financial cycle mechanisms~collateral valuations and allowable leverage fluctuate together;forced deleveraging can intensify asset price decline~function=explain endogenous amplification in credit markets
credit crunch~~macroeconomic and financial cycle mechanisms~available credit supply contracts independent of borrower desired demand;financing terms tighten and lending quantity falls~function=describe impaired credit allocation
liquidity spiral~~macroeconomic and financial cycle mechanisms~funding constraints trigger asset sales;lower liquidity and collateral prices further tighten funding~function=explain mutually reinforcing financing and market distress
sudden stop capital flows~~macroeconomic and financial cycle mechanisms~foreign net financing reverses abruptly;external deficit must adjust through spending or reserve changes~function=describe external funding interruption
original sin international finance~~macroeconomic and financial cycle mechanisms~borrower cannot issue foreign obligations in domestic currency;currency depreciation raises domestic burden of externally denominated debt~function=analyze currency mismatch vulnerability
exchange rate overshooting~~macroeconomic and financial cycle mechanisms~financial prices adjust faster than domestic goods prices;initial exchange rate response exceeds long run change~function=explain short run exchange rate dynamics under sticky prices
monetary dominance~~macroeconomic and financial cycle mechanisms~fiscal policy adjusts to support central bank price objective;monetary authority need not monetize fiscal financing gap~function=characterize independent stable monetary regime
debt overhang macroeconomics~~macroeconomic and financial cycle mechanisms~expected future debt service absorbs gains from investment;current investment incentives are weakened~function=explain growth costs of large obligations
non ricardian fiscal regime~~macroeconomic and financial cycle mechanisms~primary surplus path is not adjusted to satisfy debt valuation at fixed prices;price level change may reconcile nominal liabilities with backing~function=characterize fiscal theory price determination condition
cyclically adjusted primary balance~~macroeconomic and financial cycle mechanisms~interest payments and cyclical revenue effects are excluded;measure underlying fiscal policy stance~function=compare discretionary fiscal orientation
time inconsistency monetary policy~~macroeconomic and financial cycle mechanisms~incentive to surprise after expectations are fixed differs from prior commitment;agents anticipating incentives alter wage or price choices~function=analyze credibility problems in discretionary policy
inflation compensation breakeven~~macroeconomic and financial cycle mechanisms~nominal yield is compared with inflation indexed yield;difference includes expected inflation and market premia~function=estimate market implied inflation compensation
"""),entity_rows("""

"""))
infer=G.infer
