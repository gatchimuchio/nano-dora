# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: banking financial markets."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_banking_financial_markets",concept_rows("""
market maker~~financial market structures~dealer quotes purchase and sale prices;inventory absorbs short term order imbalances~function=provide liquidity through standing quotes
bid ask spread~~financial market structures~best purchase and sale quotation differ;difference reflects trading frictions and risk~function=measure immediate round trip trading cost
price impact~~financial market structures~execution changes prevailing market price;larger or less liquid trades move quotations more~function=describe transaction-induced price movement
market depth~~financial market structures~available quantity near prevailing prices is measured;standing orders determine absorption capacity~function=assess liquidity at given price levels
order imbalance~~financial market structures~buy and sell order volume differ;directional excess creates execution pressure~function=measure asymmetric trading demand
dark pool trading~~financial market structures~matching venue conceals pretrade order information;executions occur outside displayed order book~function=describe non-displayed liquidity venue
lit market trading~~financial market structures~orders are visible before execution;public quoted depth informs participants~function=describe transparent pretrade execution venue
limit order book~~financial market structures~standing buy and sell limit instructions are organized by price;execution occurs when compatible orders meet~function=organize exchange trading intentions
market order~~financial market structures~instruction seeks immediate execution at available prices;execution price is unrestricted within venue rules~function=prioritize transaction speed over price precision
limit order~~financial market structures~instruction sets acceptable price boundary;execution requires market to meet specified limit~function=control permissible trade price
stop order~~financial market structures~trigger price activates a trading instruction;order remains inactive until triggering condition~function=link instruction activation to market movement
circuit breaker market~~financial market structures~trading temporarily halts after specified price movement;pause permits assessment of abnormal conditions~function=moderate disorderly price adjustment
auction opening~~financial market structures~orders accumulate before opening transaction;single clearing price aligns executable interest~function=discover opening market price
auction closing~~financial market structures~orders accumulate near trading session end;single clearing price determines official closing execution~function=establish end-of-session pricing
market microstructure~~financial market structures~trading institutions shape transaction processes;order routing and liquidity affect price formation~function=study mechanics of market price discovery
adverse selection spread~~financial market structures~liquidity provider faces better informed counterparties;spread compensates for information disadvantage~function=explain information-related transaction costs
inventory risk spread~~financial market structures~dealer faces value fluctuation while holding positions;quotes reflect cost of managing unbalanced inventory~function=explain inventory-driven spread component
settlement risk~~financial market structures~trade counterpart fails to deliver agreed consideration;completion occurs after contractual execution~function=identify risk during transaction finalization
delivery versus payment~~financial market structures~security delivery occurs conditional on payment;linked settlement prevents one-sided completion~function=reduce principal settlement exposure
central counterparty clearing~~financial market structures~clearing institution interposes itself between contracting parties;mutualized guarantees and margin support performance~function=manage bilateral counterparty exposure
initial margin~~financial market structures~collateral is collected before potential adverse price movement;amount covers estimated future exposure~function=protect against projected closeout losses
variation margin~~financial market structures~daily market value changes settle collateral differences;current exposure adjusts with mark to market~function=cover realized valuation changes
rehypothecation~~financial market structures~recipient reuses pledged collateral in another transaction;reuse creates chain of secured claims~function=describe collateral reuse mechanism
repo transaction~~financial market structures~security sale is paired with agreement to repurchase;economics resemble collateralized short term borrowing~function=describe secured money market funding
reverse repo~~financial market structures~cash provider acquires security with resale agreement;cash earns return during secured term~function=describe collateralized short term investment
"""),entity_rows("""

"""))
infer=G.infer
