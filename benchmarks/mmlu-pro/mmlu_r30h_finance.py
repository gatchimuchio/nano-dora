# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_finance",concept_rows("""
net present value~~capital budgeting metric~discount future cash flows|present value of expected cash inflows;subtract initial investment|net discounted project value~function=measure incremental value today
internal rate of return~~capital budgeting metric~discount rate makes net present value zero|rate equates present inflows and outflows;project rate of return|zero npv~function=measure project break-even discount rate
payback period~~capital budgeting metric~time to recover initial outlay|period needed to recoup investment;undiscounted cash inflows|initial investment recovered~function=measure recovery time
discounted payback period~~capital budgeting metric~time to recover initial outlay|period needed to recoup investment;discounted cash flows|present values accumulated~function=measure discounted recovery time
profitability index~~capital budgeting metric~present value of future cash flows|discounted future inflows;divided by initial investment|value per unit invested~function=measure discounted benefit-to-investment ratio
weighted average cost of capital~wacc~corporate finance metric~cost of debt and equity|component financing costs;weights based on capital structure|weighted funding proportions~function=estimate blended financing cost
financial leverage~~finance concept~uses debt financing|borrowed capital;amplifies returns to equity|fixed financing obligations~function=magnify equity returns and losses
operating leverage~~finance concept~high fixed operating costs|fixed cost structure;profits more sensitive to sales|sales change magnifies operating income~function=magnify operating income changes
capital structure~~corporate finance concept~mix of debt and equity|debt versus equity financing;long-term funding composition|financing proportions~function=describe financing composition
working capital~~finance metric~current assets minus current liabilities|short-term asset less short-term debt;operating liquidity measure|net current resources~function=measure net short-term resources
current ratio~~liquidity metric~current assets divided by current liabilities|current assets over current liabilities;short-term solvency|ability to cover current obligations~function=measure current asset coverage of liabilities
quick ratio~acid-test ratio~liquidity metric~cash marketable securities and receivables|liquid current assets excluding inventory;divided by current liabilities|short-term liquidity ratio~function=measure coverage excluding inventory
cash ratio~~liquidity metric~cash and cash equivalents|cash and marketable securities;divided by current liabilities|most liquid assets only~function=measure immediate cash coverage
inventory turnover~~activity metric~cost of goods sold|cost of sales;divided by average inventory|number of inventory cycles~function=measure inventory cycling
receivables turnover~~activity metric~net credit sales|credit sales revenue;divided by average receivables|collection efficiency ratio~function=measure receivable cycling
asset turnover~~activity metric~net sales|sales revenue;divided by average total assets|revenue generation per asset unit~function=measure asset utilization
return on assets~roa~profitability metric~net income|profit earned;divided by average total assets|profit per asset value~function=measure profitability of assets
return on equity~roe~profitability metric~net income|profit earned;divided by average shareholders equity|profit per equity value~function=measure shareholder capital profitability
earnings per share~eps~profitability metric~earnings attributable to common shareholders|net income available to ordinary shareholders;divided by weighted average common shares|per share profit~function=measure shareholder earnings per share
price earnings ratio~p/e ratio~valuation metric~market price per share|share price;divided by earnings per share|valuation multiple~function=measure price relative to earnings
dividend yield~~valuation metric~annual dividends per share|annual dividend payments per share;divided by market share price|cash income yield~function=measure dividend income relative to price
dividend payout ratio~~finance metric~dividends paid to shareholders|total dividends;divided by net income|share of profits distributed~function=measure distributed profit fraction
retention ratio~~finance metric~earnings retained|undistributed profit;fraction of net income retained|one minus dividend payout ratio~function=measure retained profit fraction
bond coupon rate~~fixed income metric~annual coupon payment|annual interest payment;divided by face value|nominal bond interest rate~function=measure coupon relative to principal
current yield~~fixed income metric~annual coupon payment|annual interest income;divided by market price|ignores gain or loss at maturity~function=measure annual coupon relative to price
yield to maturity~ytm~fixed income metric~discount rate equates cash flows to price|internal return on bond cash flows;held to maturity assumption|including coupons and principal~function=measure implied bond return to maturity
zero coupon bond~~fixed income instrument~no periodic coupon payments|zero stated coupon;issued below face value|face value paid at maturity~function=provide return through discount accretion
perpetuity~~cash flow model~equal cash payments indefinitely|constant payments forever;no maturity date|infinite stream~function=model perpetual uniform cash flow
ordinary annuity~~cash flow model~equal periodic payments|uniform cash flows;at end of each period|end-of-period payment timing~function=model finite end-period payments
annuity due~~cash flow model~equal periodic payments|uniform cash flows;at beginning of each period|start-of-period payment timing~function=model finite start-period payments
portfolio diversification~~portfolio strategy~hold multiple assets|combine diverse investments;imperfect correlation reduces risk|spread exposure~function=reduce asset-specific risk
efficient frontier~~portfolio model~best return for given risk|maximal expected return;set of nondominated portfolios|minimum risk for given return~function=identify risk-return efficient portfolios
capital asset pricing model~capm~asset pricing model~expected return depends on beta|market systematic risk;market risk premium plus risk-free rate|linear relationship with beta~function=estimate required return for market risk
security market line~~asset pricing model~expected return plotted against beta|required return versus systematic risk;intercept risk-free rate|slope market risk premium~function=visualize price of systematic risk
capital market line~~portfolio model~expected return against total risk|standard deviation axis;efficient portfolios combining risk-free asset and market portfolio|tangent line~function=represent efficient risk-return combinations
market beta~~risk metric~sensitivity to market return|covariance with market;divided by market return variance|systematic risk measure~function=measure systematic return sensitivity
sharpe ratio~~risk-adjusted return metric~excess return over risk-free rate|return premium;divided by total standard deviation|risk-adjusted performance~function=measure return per unit total risk
treynor ratio~~risk-adjusted return metric~excess return over risk-free rate|return premium;divided by beta|systematic risk adjusted performance~function=measure return per unit market risk
jensens alpha~~risk-adjusted return metric~actual return minus capm expected return|return above model benchmark;beta-adjusted required return|abnormal performance~function=measure performance above systematic benchmark
duration of bond~~fixed income risk metric~weighted timing of bond cash flows|present-value weighted average time;measure interest rate sensitivity|cash flow timing~function=measure effective bond maturity and sensitivity
modified duration~~fixed income risk metric~percentage price sensitivity to yield|approximate price change per yield change;macaulay duration adjusted for yield|first-order sensitivity~function=estimate bond price sensitivity
bond convexity~~fixed income risk metric~curvature of price-yield relationship|second derivative with respect to yield;adjusts duration approximation|nonlinear price sensitivity~function=measure curvature of bond price response
spot exchange rate~~foreign exchange concept~current exchange price|agreed exchange rate today;near-term delivery|spot settlement~function=price immediate currency exchange
forward exchange rate~~foreign exchange concept~rate agreed today|exchange price set now;future currency delivery|future settlement contract~function=fix future exchange price
hedging~~risk management strategy~offsetting position|counterbalancing exposure;reduce adverse price risk|risk compensation~function=reduce existing exposure risk
speculation~~trading motive~take price exposure|accept market risk;seek gain from expected price movement|profit from changing prices~function=profit from directional uncertainty
arbitrage~~trading mechanism~simultaneous offsetting transactions|buy low and sell high;equivalent asset price discrepancy|riskless profit under assumptions~function=exploit inconsistent prices
call option~~financial derivative~right to buy underlying asset|holder may purchase;specified strike price|without obligation to buy~function=provide right to purchase
put option~~financial derivative~right to sell underlying asset|holder may sell;specified strike price|without obligation to sell~function=provide right to sell
american option~~financial derivative~exercise any time up to expiration|may exercise before maturity;holder exercise right|early exercise permitted~function=allow flexible exercise timing
european option~~financial derivative~exercise only at expiration|only on specified maturity date;holder exercise right|no early exercise~function=restrict exercise to maturity
futures contract~~financial derivative~standardized agreement|exchange traded contract;future purchase or sale obligation|marked to market~function=standardize future delivery obligations
forward contract~~financial derivative~customized bilateral agreement|over-the-counter agreement;future purchase or sale obligation|future delivery at agreed price~function=fix bespoke future exchange
interest rate swap~~financial derivative~exchange interest payments|one fixed and one floating;notional principal|same currency cash flow exchange~function=exchange interest rate exposures
reinvestment risk~~financial risk~future cash receipts reinvested|coupon cash flows reinvested;lower available interest rates|realized return below expected~function=describe uncertainty of reinvestment rates
maturity mismatch~~financial risk~assets and liabilities have different maturities|long-lived assets funded by short-term debt;refinancing needs|rollover exposure~function=identify funding duration imbalance
"""),entity_rows("""

"""))
infer=G.infer
