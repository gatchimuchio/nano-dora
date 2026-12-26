# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: monetary policy institutions."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_monetary_policy_institutions",concept_rows("""
interest rate corridor~~monetary and financial institutions~standing facility rates establish upper and lower bounds;overnight market rate trades within a policy band~function=guide short term market rates
floor system monetary policy~~monetary and financial institutions~abundant reserves remunerated at policy-related rate;deposit rate anchors overnight trading~function=implement policy with ample central bank reserves
reserve averaging~~monetary and financial institutions~bank compliance is assessed over maintenance period;daily balances may fluctuate around required mean~function=smooth reserve demand across days
forward rate guidance~~monetary and financial institutions~central bank announces prospective policy path;expectations adjust before policy changes occur~function=influence future rate expectations
state contingent forward guidance~~monetary and financial institutions~promised policy depends on economic thresholds;commitment changes when specified conditions evolve~function=communicate conditional policy stance
yield curve control~~monetary and financial institutions~central bank targets selected government bond yields;asset operations support announced yield level~function=influence chosen maturity borrowing costs
sterilized intervention~~monetary and financial institutions~foreign exchange transaction affects domestic liquidity;offsetting domestic asset operation neutralizes effect~function=alter currency exposure while controlling monetary base
unsterilized intervention~~monetary and financial institutions~foreign exchange transaction changes monetary base;no offsetting domestic liquidity operation occurs~function=change currency exposure and reserve conditions together
standing lending facility~~monetary and financial institutions~eligible institutions borrow central bank reserves;posted rate provides immediate secured liquidity~function=backstop payment liquidity needs
standing deposit facility~~monetary and financial institutions~institutions place eligible reserves overnight;posted remuneration influences interbank rates~function=absorb excess bank liquidity
haircut collateral~~monetary and financial institutions~recognized collateral value is reduced below market price;advance amount reflects risk buffer~function=limit collateralized lending exposure
margin call~~monetary and financial institutions~collateral value falls relative to required coverage;additional collateral or payment is requested~function=restore contractual collateral protection
discount window stigma~~monetary and financial institutions~eligible borrowing is associated with perceived weakness;institutions avoid facility despite available liquidity~function=explain hesitancy in emergency lending use
liquidity coverage ratio~~monetary and financial institutions~high quality liquid assets cover short horizon stressed outflows;regulatory ratio compares liquid buffer with net outflow~function=strengthen near term funding resilience
net stable funding ratio~~monetary and financial institutions~longer term stable funds are compared with required funding;asset and liability maturity structures determine ratio~function=promote durable balance sheet funding
countercyclical capital buffer~~monetary and financial institutions~capital add-on varies with system credit cycle;buffer accumulates in expansion and can release under stress~function=mitigate procyclical banking constraints
systemic risk buffer~~monetary and financial institutions~additional capital addresses structural systemwide vulnerabilities;required equity increases for specified exposures~function=strengthen resilience to broad financial shocks
deposit insurance moral hazard~~monetary and financial institutions~insured depositors monitor bank risk less intensively;protection may weaken market discipline~function=identify incentives accompanying deposit guarantees
bail in mechanism~~monetary and financial institutions~eligible creditors absorb losses or convert claims;resolution recapitalizes institution using internal liabilities~function=describe restructuring without external taxpayer recapitalization
living will banking~~monetary and financial institutions~financial institution prepares resolution strategy;plans identify critical operations and orderly wind-down~function=support credible failure management
central bank independence~~monetary and financial institutions~monetary decisions are insulated from routine political direction;statutory mandate defines delegated authority~function=support credible monetary policymaking
fiscal dominance~~monetary and financial institutions~public debt financing pressures constrain monetary policy;price stability objective becomes subordinate to fiscal requirements~function=describe policy interaction limiting monetary autonomy
seigniorage revenue~~monetary and financial institutions~issuer obtains resources from monetary liabilities;interest or production costs affect net revenue~function=measure gains from issuing money
currency board arrangement~~monetary and financial institutions~domestic currency issuance is tied to foreign reserves;fixed convertibility limits discretionary monetary expansion~function=describe rule-based exchange rate commitment
"""),entity_rows("""

"""))
infer=G.infer
