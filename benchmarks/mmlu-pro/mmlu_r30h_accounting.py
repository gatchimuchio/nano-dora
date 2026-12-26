# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_accounting",concept_rows("""
double-entry bookkeeping~~accounting system~every transaction has debit and credit|equal debits and credits;records at least two accounts|debit-credit equality~function=preserve accounting balance
accounting equation~~accounting identity~assets equal liabilities plus equity|assets liabilities equity;financial position relationship|balance maintained~function=relate assets liabilities and equity
journal entry~~accounting record~chronological transaction record|records transaction initially;debit and credit accounts|posting information~function=record accounting transaction
general ledger~~accounting record~accounts organized individually|account-by-account records;contains posted transactions|transactions posted from journal~function=accumulate balances by account
trial balance~~accounting report~list of ledger account balances|ledger balances listed;debit totals compared with credit totals|checks debit-credit equality~function=check arithmetic ledger equality
adjusting entry~~accounting entry~record period-end adjustments|end-of-period entry;revenue or expense recognition timing|accruals or deferrals~function=align period accounting recognition
closing entry~~accounting entry~temporary accounts reset|closes revenue and expense accounts;transfer to retained earnings|income summary transfer~function=reset temporary accounts
reversing entry~~accounting entry~beginning of next period|first day of subsequent period;reverse prior accrued adjustment|offset prior adjusting entry~function=simplify subsequent transaction recording
prepaid expense~~asset~payment in advance|cash paid before use;future expense recognized as consumed|unexpired service benefit~function=record unused paid benefit
unearned revenue~deferred revenue~liability~cash received in advance|customer pays before service;performance not yet delivered|obligation to provide future service~function=record unfulfilled performance obligation
accrued expense~~liability~expense already incurred|service already received;payment not yet made|cash payment later~function=recognize incurred unpaid expense
accrued revenue~~asset~revenue already earned|service delivered;payment not yet received|not yet billed~function=recognize earned unpaid revenue
accounts receivable~~asset~customer credit sale|sales on account;right to receive money|amount due from customers~function=record customer amounts owed
accounts payable~~liability~purchase on credit|credit purchase;amount owed to suppliers|trade creditor obligation~function=record supplier amounts owed
allowance for doubtful accounts~~contra asset~estimated uncollectible receivables|estimated credit losses;reduces accounts receivable carrying amount|contra receivables balance~function=estimate receivable losses
contra account~~accounting classification~offsets related account|reduces paired account;opposite normal balance|separate offset account~function=present net accounting amount
accumulated depreciation~~contra asset~cumulative depreciation expense|total depreciation to date;offset against depreciable asset cost|reduces carrying value~function=accumulate allocated depreciation
straight-line depreciation~~depreciation method~equal periodic depreciation|constant annual allocation;cost less residual value|depreciable cost over useful life~function=allocate depreciable cost evenly
declining balance depreciation~~depreciation method~fixed rate applied to carrying value|percentage of beginning book value;larger early expense|accelerated allocation~function=accelerate asset cost allocation
units of production depreciation~~depreciation method~based on output or usage|actual units produced;depreciable cost per unit|allocation varies by production~function=allocate depreciable cost by activity
first-in first-out inventory~fifo inventory~inventory cost method~earliest purchased costs assigned first|oldest costs expensed first;latest costs remain in inventory|recent purchases retained~function=assign oldest inventory costs to sales
last-in first-out inventory~lifo inventory~inventory cost method~latest purchased costs assigned first|newest costs expensed first;oldest costs remain in inventory|early costs retained~function=assign newest inventory costs to sales
weighted average inventory~~inventory cost method~total cost divided by units available|average unit cost;cost of sales and ending inventory|same blended cost basis~function=assign blended inventory unit cost
perpetual inventory system~~inventory system~continuously updates inventory|records each purchase and sale;inventory balance updated after transaction|real-time inventory records~function=maintain continuous inventory balances
periodic inventory system~~inventory system~inventory determined at period end|physical count at end;cost of goods sold determined periodically|purchases accumulate separately~function=determine inventory at intervals
purchase discount~~accounting item~early payment incentive|prompt-payment reduction;buyer owes supplier|reduced payment amount~function=encourage prompt supplier payment
gross profit~~financial performance metric~sales revenue less cost of goods sold|net sales minus cost of sales;before operating expenses|excludes operating costs~function=measure trading margin in currency
operating income~~financial performance metric~gross profit less operating expenses|income from core operations;before financing and income taxes|excludes interest expense~function=measure operating profitability
contribution margin~~managerial accounting metric~revenue minus variable costs|sales less variable expenses;available to cover fixed costs|contribution toward fixed expenses~function=measure contribution to fixed costs and profit
direct materials~~manufacturing cost~materials physically incorporated|raw materials part of product;traceable to specific units|directly identifiable materials~function=trace material cost to product
direct labor~~manufacturing cost~labor directly involved in production|workers transform product;effort traceable to specific units|directly attributable wages~function=trace labor cost to production
manufacturing overhead~~manufacturing cost~indirect factory costs|production indirect costs;not directly traceable to a unit|factory rent and indirect labor~function=accumulate indirect production costs
prime cost~~manufacturing cost aggregate~direct materials plus direct labor|sum of direct materials and direct wages;excludes manufacturing overhead|direct production cost aggregate~function=combine direct manufacturing costs
conversion cost~~manufacturing cost aggregate~direct labor plus manufacturing overhead|sum of labor and factory overhead;excludes direct materials|cost to convert materials~function=combine transformation costs
product cost~~cost classification~manufacturing costs capitalized in inventory|inventoriable cost;expensed when products sold|becomes cost of goods sold~function=attach cost to product inventory
period cost~~cost classification~expensed in period incurred|expense when incurred;selling or administrative activity|not inventoried~function=recognize nonproduct period cost
job order costing~~costing method~distinct customized jobs|unique production orders;costs accumulated by job|trace cost per order~function=measure distinct job cost
process costing~~costing method~homogeneous continuous production|identical mass-produced units;costs accumulated by department or process|average per equivalent unit~function=measure homogeneous process output cost
activity-based costing~abc costing~costing method~activity cost pools|costs grouped by activity;cost drivers allocate overhead|activity consumption drives allocation~function=allocate overhead by activity consumption
absorption costing~~costing method~includes fixed manufacturing overhead in product cost|fixed factory overhead inventoried;all manufacturing costs|variable and fixed manufacturing expense allocated~function=absorb all manufacturing costs into inventory
variable costing~~costing method~fixed manufacturing overhead treated as period expense|fixed production overhead expensed immediately;only variable manufacturing costs in inventory|variable production cost capitalized~function=inventory variable manufacturing costs
standard cost~~cost planning~predetermined unit cost|expected cost per unit;benchmark for actual costs|variance comparison~function=establish cost performance benchmark
flexible budget~~budget model~adjusts to actual activity level|recalculates for actual volume;cost behavior applied|variable costs vary with output~function=compare costs at actual activity
static budget~~budget model~fixed planned activity level|original volume assumption;unchanged when actual activity differs|does not adjust for output~function=hold original planned budget
master budget~~budget model~integrated operating and financial budgets|comprehensive budget plan;combines departmental budgets|overall organizational plan~function=coordinate financial plans
cash budget~~budget model~forecast cash receipts and payments|estimates cash inflows and outflows;planned cash balances|financing needs identified~function=plan cash liquidity
capital expenditure~~accounting transaction~creates long-term asset|acquisition or improvement of long-lived asset;capitalized rather than immediately expensed|benefits multiple periods~function=acquire long-term productive capacity
revenue expenditure~~accounting transaction~ordinary operating maintenance|routine expenses;benefits current period|recognized as current expense~function=maintain current operations
impairment loss~~accounting adjustment~asset carrying amount exceeds recoverable amount|asset value has declined;write down carrying amount|recoverability test~function=reduce overstated asset carrying amount
goodwill accounting~~intangible asset~business acquisition|purchase of business;consideration exceeds identifiable net asset value|residual acquired premium~function=record acquisition residual
retained earnings~~equity component~cumulative net income|accumulated profits;less distributions to owners|dividends deducted~function=accumulate undistributed profits
dividends declared~~equity transaction~distribution to shareholders|board declares distribution;reduces retained earnings|not operating expense~function=distribute profits to owners
bank reconciliation~~accounting control~compare bank statement and cash ledger|reconcile book cash to bank;outstanding checks and deposits in transit|identify timing differences~function=explain bank-book cash differences
segregation of duties~~internal control~separate authorization custody and recordkeeping|divide incompatible responsibilities;reduces opportunity for fraud|independent individuals perform functions~function=reduce incompatible control responsibilities
audit trail~~internal control~traceable transaction records|documented chain of records;from source document to final reports|reconstruct accounting transaction~function=make transactions traceable
materiality accounting~~accounting principle~misstatement could influence decisions|affects users decisions;significance in financial context|judgment about information importance~function=identify decision-relevant reporting issues
going concern assumption~~accounting assumption~entity expected to continue operating|business continues foreseeable future;not planned liquidation|normal accounting basis~function=assume continuing operations
matching principle~~accounting principle~recognize related expenses with revenues|costs associated with earned revenues;same reporting period|relate expenses to revenue recognition~function=associate expenses with related revenue
historical cost principle~~accounting principle~original acquisition price|purchase transaction amount;assets initially measured at cost|recognition basis~function=record acquisition cost
"""),entity_rows("""

"""))
infer=G.infer
