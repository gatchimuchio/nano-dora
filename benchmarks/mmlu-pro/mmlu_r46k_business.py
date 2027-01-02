# SPDX-License-Identifier: Apache-2.0
ROWS="""
accounting equation|accounting identity|characteristic=assets equal liabilities plus equity|target=balance sheet classification
trial balance|accounting report|function=checks recorded debit and credit totals|component=ledger account balances
general ledger|accounting record|component=individual account transaction histories|function=organizes recorded financial transactions
journal entry|accounting record|component=dated debit and credit amounts|function=initial transaction recording
adjusting entry|accounting record|function=updates period recognition before reporting|target=accruals and deferrals
closing entry|accounting record|function=transfers temporary account balances at close|target=revenue and expense accounts
prepaid expense|balance sheet asset|characteristic=payment precedes receipt of future benefit|effect=expense recognized as benefit consumed
unearned revenue|balance sheet liability|characteristic=cash received before earning revenue|target=outstanding performance obligation
accrued expense|balance sheet liability|characteristic=expense incurred before cash payment|target=unsettled obligation for incurred cost
accrued revenue|balance sheet asset|characteristic=revenue earned before receipt of cash|target=uncollected earned consideration
inventory asset|balance sheet asset|component=goods held for sale or production|function=supports future revenue generation
property plant and equipment|balance sheet asset|characteristic=tangible resources used across reporting periods|target=long term productive assets
intangible asset|balance sheet asset|characteristic=identifiable nonmonetary asset without physical substance|target=nonphysical controlled economic resource
contra revenue|accounting account type|function=reduces reported gross revenue|target=returns allowances or sales discounts
straight line depreciation|depreciation method|characteristic=equal depreciation expense over useful life|input=depreciable cost and useful life
declining balance depreciation|depreciation method|characteristic=rate applied to diminishing carrying amount|effect=higher expense in earlier periods generally
units of production depreciation|depreciation method|characteristic=expense proportional to usage or output|input=estimated and actual production units
FIFO inventory method|inventory cost allocation|characteristic=earliest acquired costs assigned to sales first|target=cost of goods sold computation
LIFO inventory method|inventory cost allocation|characteristic=latest acquired costs assigned to sales first|target=cost of inventory issued
weighted average inventory method|inventory cost allocation|characteristic=unit cost averaged over relevant goods|target=inventory and cost of sales allocation
periodic inventory system|inventory accounting system|characteristic=updates inventory records at reporting intervals|input=physical count and purchases
perpetual inventory system|inventory accounting system|characteristic=updates inventory with individual recorded movements|function=maintains ongoing inventory balance
cost of goods sold|income statement expense|characteristic=cost assigned to inventory sold|target=gross profit computation
operating cash flow|cash flow classification|target=ordinary revenue generating activity cash movements|characteristic=distinct from investing and financing categories
investing cash flow|cash flow classification|target=acquisition and disposal of long term assets|characteristic=nonoperating investment related cash flows
financing cash flow|cash flow classification|target=changes in contributed capital and borrowings|characteristic=capital provider cash movements
horizontal financial analysis|financial statement analysis|function=compares accounting amounts across periods|target=temporal trends in financial items
vertical financial analysis|financial statement analysis|function=expresses items as fraction of common base|target=relative financial statement composition
common size statement|financial statement representation|characteristic=items stated as percentages of base amount|function=facilitates relative composition comparison
DuPont analysis|profitability decomposition|component=profit margin asset turnover and equity multiplier|target=return on equity components
days sales outstanding|working capital ratio|function=estimates days to collect receivables|target=receivable collection speed
days inventory outstanding|working capital ratio|function=estimates days inventory remains held|target=inventory holding duration
days payable outstanding|working capital ratio|function=estimates days to settle trade payables|target=supplier payment timing
discount rate|valuation parameter|function=converts future values into present values|target=time and risk adjustment of cash flows
terminal value|valuation component|characteristic=estimated value beyond explicit forecast horizon|target=residual projected business cash flows
profitability index|investment decision measure|characteristic=present value of benefits relative to investment|target=capital project attractiveness
sensitivity analysis|decision analysis method|function=varies input assumptions to inspect outputs|target=robustness to changed inputs
scenario analysis|decision analysis method|function=compares internally related alternative assumptions|target=outcomes under distinct future states
stress testing|risk assessment method|function=examines response to severe hypothetical conditions|target=vulnerability under adverse scenarios
systematic risk|investment risk category|characteristic=marketwide risk resistant to diversification|target=common factor exposure
unsystematic risk|investment risk category|characteristic=security specific risk reducible through diversification|target=idiosyncratic return uncertainty
beta coefficient|investment risk measure|function=measures return sensitivity to benchmark market|target=systematic market risk in model
capital asset pricing model|asset pricing model|component=risk free rate plus beta risk premium|target=expected return given systematic risk
efficient frontier|portfolio theory object|characteristic=highest expected return for given modeled risk|target=optimal risk return tradeoff set
diversification|portfolio risk management|effect=can reduce idiosyncratic portfolio risk|characteristic=spreads exposures across different assets
coupon rate|debt security parameter|characteristic=stated periodic interest relative to face value|target=bond contractual interest
yield to maturity|bond valuation measure|characteristic=discount rate equating price to promised flows|target=holding to maturity return under assumptions
duration|bond risk measure|function=approximates price sensitivity to yield change|target=interest rate exposure
credit spread|debt security measure|characteristic=yield difference from reference benchmark|target=relative borrowing risk and liquidity premium
commercial paper|debt security|characteristic=short term unsecured corporate obligation|target=working capital financing
debenture|debt security|characteristic=commonly unsecured debt in US usage|target=issuer general creditworthiness
initial public offering|capital market event|characteristic=company first offers shares publicly|target=public equity market access
seasoned equity offering|capital market event|characteristic=additional public equity issue after initial offering|target=raising further equity capital
preemptive rights|shareholder rights concept|function=permits maintaining ownership proportion in eligible issue|target=potential shareholder dilution
stock dividend|corporate distribution|product=additional shares distributed to existing owners|characteristic=distribution made in equity shares
economic order quantity|inventory management model|function=balances ordering and holding cost assumptions|target=cost minimizing replenishment quantity
reorder point|inventory control parameter|function=triggers replenishment at inventory threshold|target=expected lead time demand plus reserve
safety stock|inventory management concept|function=buffers uncertain demand and supply timing|target=risk of inventory stockout
material requirements planning|production planning method|function=explodes dependent demand using product structure|input=bill of materials and production schedule
bill of materials|production planning record|component=required components and quantities|target=manufactured product structure
capacity planning|operations management task|function=matches production resources to expected workload|target=longer horizon resource availability
critical path method|project scheduling method|function=identifies longest dependent activity route|target=minimum feasible project duration
Gantt chart|project scheduling representation|component=activity bars located along time axis|function=visualizes task timing and overlap
kanban|production control mechanism|function=signals downstream replenishment demand|target=pull based work authorization
statistical process control|quality management method|function=monitors process variation statistically|component=control charts and process measurements
control chart|quality management representation|component=time ordered observations and control limits|function=detects evidence of changed process behavior
Pareto chart|quality management representation|characteristic=categories ordered by descending frequency or contribution|function=prioritizes prominent sources of variation
fishbone diagram|quality management tool|function=organizes possible causes of problem|component=branched cause categories
SWOT analysis|strategic analysis framework|component=strengths weaknesses opportunities and threats|target=internal and external strategic conditions
Porter five forces|strategic analysis framework|component=rivalry entrants substitutes buyers and suppliers|target=competitive industry structure
market development|growth strategy|characteristic=current products offered to new markets|target=expanded market reach
product development|growth strategy|characteristic=new products offered to current markets|target=improved product offering
market penetration strategy|growth strategy|characteristic=current products sold more in current markets|target=increased share of existing market
unrelated diversification|growth strategy|characteristic=entry into business outside related operations|target=expansion across dissimilar industries
vertical integration|corporate strategy|characteristic=ownership extends across linked value chain stages|target=upstream or downstream operations
horizontal integration|corporate strategy|characteristic=combination at same industry value chain stage|target=operations among competitors or peers
franchising|business arrangement|characteristic=right to use established operating format|component=brand holder and local franchise operator
licensing agreement|business arrangement|characteristic=permission to use intellectual property under terms|target=contractual intellectual property use
economies of learning|operations cost concept|effect=unit cost can fall with accumulated experience|target=experience related process efficiency
matrix authority|organizational authority concept|characteristic=multiple reporting dimensions govern work|target=shared functional and project responsibility
functional organization|organizational structure|characteristic=groups workers by specialized business activity|target=departmental expertise and coordination
divisional organization|organizational structure|characteristic=units grouped around products markets or regions|target=output centered managerial accountability
"""
