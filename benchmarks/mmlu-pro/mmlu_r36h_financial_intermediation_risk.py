# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: financial intermediation risk."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_financial_intermediation_risk",concept_rows("""
liquidity transformation~~financial intermediation and risk allocation concepts~intermediary issues readily redeemable obligations;assets are comparatively illiquid or long maturity~function=explain creation of liquid claims on illiquid investment
asset liability gap~~financial intermediation and risk allocation concepts~rate reset timing differs between asset and liability portfolios;net interest income responds to repricing mismatch~function=analyze interest rate sensitivity of balance sheets
duration matching~~financial intermediation and risk allocation concepts~asset and liability present value sensitivities are aligned;small parallel yield changes offset net value movement~function=reduce first order interest rate exposure
cash flow matching portfolio~~financial intermediation and risk allocation concepts~cash receipts on assets align with scheduled liabilities;obligations can be met without reinvestment assumptions~function=fund deterministic payment schedules
interest rate immunization~~financial intermediation and risk allocation concepts~investment horizon and duration are coordinated;price effects offset reinvestment effects locally~function=reduce sensitivity of horizon value
convexity adjustment bond~~financial intermediation and risk allocation concepts~yield price relationship is curved rather than linear;second derivative corrects first order duration estimate~function=improve approximation to bond price changes
key rate duration~~financial intermediation and risk allocation concepts~sensitivity is measured at selected maturity points;nonparallel yield curve movement is decomposed~function=analyze curve specific bond risk
credit migration risk~~financial intermediation and risk allocation concepts~borrower credit rating can change before default;changed credit spread alters security value~function=capture mark to market credit deterioration
wrong way risk~~financial intermediation and risk allocation concepts~counterparty exposure increases as counterparty credit quality worsens;default probability and exposure are adversely dependent~function=identify correlated counterparty loss risk
right way risk~~financial intermediation and risk allocation concepts~counterparty exposure declines when credit quality worsens;expected exposure is favorably dependent on default likelihood~function=identify favorable counterparty exposure dependence
loss given default~~financial intermediation and risk allocation concepts~fraction of exposure is unrecovered conditional on default;recoveries reduce the realized credit loss share~function=parameterize conditional severity of credit losses
exposure at default~~financial intermediation and risk allocation concepts~outstanding credit amount at time of default is estimated;undrawn commitments may increase before default event~function=parameterize magnitude at risk in credit loss calculation
economic capital~~financial intermediation and risk allocation concepts~capital buffer is sized to unexpected loss over a risk horizon;internal risk confidence target drives allocation~function=measure risk based capital need
regulatory arbitrage finance~~financial intermediation and risk allocation concepts~financial position is altered to reduce measured capital burden;underlying economic risk is not correspondingly reduced~function=describe gaming of regulatory classification
securitization waterfall~~financial intermediation and risk allocation concepts~structured asset cash flows pay tranches in specified priority;junior claims absorb losses before senior claims~function=allocate pooled cash flows and credit losses
overcollateralization~~financial intermediation and risk allocation concepts~pledged asset value exceeds issued obligation amount;excess collateral protects claim holders from losses~function=provide credit enhancement
"""),entity_rows("""

"""))
infer=G.infer
