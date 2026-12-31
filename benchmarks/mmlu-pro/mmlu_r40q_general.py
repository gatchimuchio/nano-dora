# SPDX-License-Identifier: Apache-2.0
"""Natural-scope exact relations for chemistry, life, math, computing, and social domains."""
from fractions import Fraction as F
from mmlu_r40q_natural import Role as R,Family,law as L,relation as E
P=lambda n,u="1":R(n,u,"positive")
N=lambda n,u="1":R(n,u,"nonnegative")
A=lambda n,u="1":R(n,u)
Q=lambda n:R(n,"rate","prob")
C=lambda n:R(n,"1","positive_count")
C0=lambda n:R(n,"1","count")
CASH=lambda n:R(n,"cash","any")
PC=lambda n:R(n,"cash","positive")
NC=lambda n:R(n,"cash","nonnegative")
RATE=lambda n:R(n,"rate")
PI=F("3.141592653589793238462643383279")
FAMILIES=[]
def add(n,s,roles,laws,pronouns="",approx=False,validator=None):
    FAMILIES.append(Family(n,s,roles,laws,pronouns,approx,validator))
# Chemistry / quantitative molecular observations, not preparation protocols.
add("solution_molarity",r"(?:homogeneous |aqueous |dilute )?solution|homogeneous liquid solution",
 {"n":N("solute amount|amount of solute","mol"),"v":P("solution volume|total solution volume|volume","L"),"c":N("molar concentration|molarity|solute concentration","mol/L"),
  "m":N("solute mass|mass of solute","g"),"M":P("solute molar mass|molar mass","g/mol")},
 [E("molar concentration","n","c v"),E("molar mass","m","n M")],r"solution")
add("solute_conservation",r"(?:ideal dilution|dilution with no solute loss|dilution conserving solute)",
 {"c1":N("initial concentration|initial molarity","mol/L"),"c2":N("final concentration|final molarity","mol/L"),
  "v1":P("initial solution volume|initial volume","L"),"v2":P("final solution volume|final volume","L")},
 [L("conserved solute amount",(1,"c1 v1"),(-1,"c2 v2"))])
add("ideal_binary_raoult",r"(?:ideal binary solution following Raoult'?s law|ideal binary liquid vapor equilibrium)",
 {"x":Q("liquid mole fraction of component one|component one liquid mole fraction"),"y":Q("vapor mole fraction of component one|component one vapor mole fraction"),
  "p1":P("pure component one vapor pressure","Pa"),"p2":P("pure component two vapor pressure","Pa"),
  "p":P("total vapor pressure","Pa"),"pa":N("component one partial pressure","Pa"),"pb":N("component two partial pressure","Pa")},
 [E("component-one Raoult","pa","x p1"),L("component-two Raoult",(1,"pb"),(-1,"p2"),(1,"x p2")),
  L("Dalton sum",(1,"p"),(-1,"pa"),(-1,"pb")),E("vapor component ratio","pa","p y")])
add("mass_fraction_mixture",r"(?:binary |homogeneous )?mixture of two components by mass|binary mass mixture",
 {"m1":N("first component mass","kg"),"m2":N("second component mass","kg"),"m":P("total mass|mixture mass","kg"),
  "x":Q("first component mass fraction|mass fraction of first component"),"y":Q("second component mass fraction|mass fraction of second component")},
 [L("total mixture mass",(1,"m"),(-1,"m1"),(-1,"m2")),E("first mass share","m1","x m"),E("second mass share","m2","y m"),
  L("normalized mass fraction",(1,"x"),(1,"y"),(-1,""))])
add("first_order_half_life",r"(?:first order|first-order) (?:unimolecular decay|decay process|reaction)",
 {"k":P("rate constant|first order rate constant|decay constant","1/s"),"t":P("half life|half-life","s")},
 [L("first-order half life",(1,"k t"),(-F("0.693147180559945309417232121458"),""),approximate=True)],approx=True)
add("single_beer_lambert",r"(?:ideal )?(?:Beer Lambert law|Beer-Lambert law|linear Beer Lambert absorption)",
 {"a":N("absorbance|optical absorbance"),"e":P("molar attenuation coefficient|molar absorptivity|extinction coefficient","L/(mol*m)"),
  "l":P("optical path length|path length","m"),"c":N("molar concentration|concentration","mol/L")},
 [E("Beer Lambert linear absorbance","a","e l c")])
# Biology, epidemiology and measurement: abstract models with explicit assumptions.
add("hardy_weinberg_diploid",r"(?:diploid )?biallelic population in Hardy Weinberg equilibrium|population in Hardy-Weinberg equilibrium|Hardy Weinberg equilibrium population",
 {"p":Q("first allele frequency|dominant allele frequency"),"q":Q("second allele frequency|recessive allele frequency"),
  "aa":Q("first homozygote frequency|dominant homozygote frequency"),"ab":Q("heterozygote frequency"),"bb":Q("second homozygote frequency|recessive homozygote frequency")},
 [L("two alleles",(1,"p"),(1,"q"),(-1,"")),E("first homozygote","aa","p p"),E("second homozygote","bb","q q"),
  E("heterozygote","ab","p q",2),L("normalized genotype proportions",(1,"aa"),(1,"ab"),(1,"bb"),(-1,""))])
add("allele_count_diploid",r"(?:diploid sample with two alleles|diploid biallelic sample)",
 {"aa":C0("first homozygote count"),"ab":C0("heterozygote count"),"bb":C0("second homozygote count"),"n":C("individual count|sample size"),
  "p":Q("first allele frequency"),"q":Q("second allele frequency")},
 [L("diploid individuals",(1,"n"),(-1,"aa"),(-1,"ab"),(-1,"bb")),L("first allele copies",(2,"p n"),(-2,"aa"),(-1,"ab")),
  L("second allele copies",(2,"q n"),(-2,"bb"),(-1,"ab")),L("allele frequency sum",(1,"p"),(1,"q"),(-1,""))])
add("ecosystem_productivity",r"(?:ecosystem|plant community) with (?:measured |known )?productivity",
 {"g":N("gross primary productivity|gross primary production"),"r":N("autotrophic respiration|respiration"),"n":N("net primary productivity|net primary production")},
 [L("producer energy balance",(1,"g"),(-1,"r"),(-1,"n"))])
add("single_generation_population",r"(?:closed population over one census interval|population with no immigration or emigration over one interval)",
 {"n":C0("initial population size|initial population"),"b":C0("birth count|births"),"d":C0("death count|deaths"),"f":C0("final population size|final population"),
  "r":RATE("relative population change|population growth fraction")},
 [L("census balance",(1,"f"),(-1,"n"),(-1,"b"),(1,"d")),L("relative population change",(1,"f"),(-1,"n"),(-1,"r n"))])
add("complete_cohort",r"(?:hypothetical |abstract )?(?:closed cohort with complete follow up|cohort with complete follow-up)",
 {"N":C("participant count|cohort size|population count"),"c":C0("incident case count|incident cases|new cases"),"n":C0("noncase count|participants without incident event"),
  "p":Q("cumulative incidence|risk|incident proportion")},
 [L("cohort exhaustive counts",(1,"N"),(-1,"c"),(-1,"n")),E("cumulative incidence","c","p N")])
add("binary_diagnostic_confusion",r"(?:hypothetical |abstract )?(?:binary classification confusion matrix|binary diagnostic classification with known reference status)",
 {"tp":C0("true positives|true positive count"),"tn":C0("true negatives|true negative count"),"fp":C0("false positives|false positive count"),
  "fn":C0("false negatives|false negative count"),"pos":C0("actual positive count"),"neg":C0("actual negative count"),
  "pp":C0("predicted positive count"),"pn":C0("predicted negative count"),"n":C("total count|sample size"),
  "se":Q("sensitivity|true positive rate|recall"),"sp":Q("specificity|true negative rate"),"prec":Q("precision|positive predictive value"),
  "npv":Q("negative predictive value"),"acc":Q("accuracy")},
 [L("actual positives",(1,"pos"),(-1,"tp"),(-1,"fn")),L("actual negatives",(1,"neg"),(-1,"tn"),(-1,"fp")),
  L("predicted positives",(1,"pp"),(-1,"tp"),(-1,"fp")),L("predicted negatives",(1,"pn"),(-1,"tn"),(-1,"fn")),
  L("total",(1,"n"),(-1,"pos"),(-1,"neg")),E("sensitivity","tp","se pos"),E("specificity","tn","sp neg"),
  E("precision","tp","prec pp"),E("negative predictive value","tn","npv pn"),L("accuracy",(1,"acc n"),(-1,"tp"),(-1,"tn"))])
add("risk_ratio_cohorts",r"(?:abstract |hypothetical )?two cohorts with complete incidence observations",
 {"n1":C("exposed cohort size|first cohort size"),"n0":C("unexposed cohort size|second cohort size"),
  "c1":C0("exposed incident cases|first cohort cases"),"c0":C0("unexposed incident cases|second cohort cases"),
  "p1":Q("exposed risk|first cohort risk"),"p0":Q("unexposed risk|second cohort risk"),
  "rr":N("risk ratio|relative risk"),"rd":RATE("risk difference")},
 [E("first group cumulative risk","c1","p1 n1"),E("second group cumulative risk","c0","p0 n0"),E("risk ratio","p1","rr p0"),
  L("risk difference",(1,"rd"),(-1,"p1"),(1,"p0"))])

# Mathematics: general relations, not problem-index pattern lookup.
add("right_triangle",r"(?:right triangle|right-angled triangle|right angled triangle)",
 {"a":P("first leg|first perpendicular side|one leg","m"),"b":P("second leg|second perpendicular side|other leg","m"),
  "c":P("hypotenuse","m"),"A":P("area","m^2"),"p":P("perimeter","m")},
 [L("Pythagorean theorem",(1,"c c"),(-1,"a a"),(-1,"b b")),L("triangle area",(2,"A"),(-1,"a b")),
  L("triangle perimeter",(1,"p"),(-1,"a"),(-1,"b"),(-1,"c"))],r"triangle")
add("rectangle",r"rectangle",
 {"l":P("length"),"w":P("width"),"a":P("area"),"p":P("perimeter"),"d":P("diagonal|diagonal length")},
 [E("rectangle area","a","l w"),L("perimeter",(1,"p"),(-2,"l"),(-2,"w")),L("diagonal",(1,"d d"),(-1,"l l"),(-1,"w w"))],r"rectangle")
add("circle",r"circle",
 {"r":P("radius"),"d":P("diameter"),"c":P("circumference"),"a":P("area")},
 [E("diameter","d","r",2),E("circumference","c","r",2*PI),E("circle area","a","r r",PI)],r"circle",True)
add("arithmetic_progression",r"(?:arithmetic sequence|arithmetic progression)",
 {"a":A("first term|initial term"),"d":A("common difference"),"n":C("term count|number of terms|term index"),
  "z":A("last term|nth term|final term"),"s":A("sum|sum of terms|total sum")},
 [L("last term of progression",(1,"z"),(-1,"a"),(-1,"n d"),(1,"d")),L("arithmetic series sum",(2,"s"),(-1,"n a"),(-1,"n z"))])
add("positive_quadratic_root",r"quadratic equation with exactly one positive real root",
 {"a":R("quadratic coefficient","1","nonzero"),"b":A("linear coefficient"),"c":A("constant coefficient"),"x":P("positive root|root")},
 [L("quadratic polynomial",(1,"a x x"),(1,"b x"),(1,"c"))])
add("independent_event_pair",r"(?:two independent events|two statistically independent events)",
 {"a":Q("first event probability|probability of first event"),"b":Q("second event probability|probability of second event"),
  "i":Q("joint probability|probability both events occur|probability of both events"),"u":Q("union probability|probability at least one event occurs"),
  "n":Q("probability neither event occurs")},
 [E("independent intersection","i","a b"),L("inclusion exclusion",(1,"u"),(-1,"a"),(-1,"b"),(1,"i")),L("complement",(1,"n"),(1,"u"),(-1,""))])
add("bayesian_binary_partition",r"(?:binary hypothesis and evidence model|binary Bayes model|two exhaustive hypotheses with observed evidence)",
 {"p":Q("prior probability of hypothesis|prior hypothesis probability"),"t":Q("evidence probability given hypothesis|true hypothesis likelihood"),
  "f":Q("evidence probability given alternative|alternative likelihood"),"e":Q("marginal evidence probability|evidence probability"),
  "post":Q("posterior hypothesis probability|posterior probability of hypothesis")},
 [L("law of total probability",(1,"e"),(-1,"p t"),(-1,"f"),(1,"p f")),L("Bayes rule",(1,"post e"),(-1,"p t"))])
add("standardized_score",r"(?:standardized test score|normally standardized score|score standardized by population mean and deviation)",
 {"x":A("raw score|observed score|score"),"m":A("population mean|mean score|mean"),"s":P("population standard deviation|standard deviation"),
  "z":A("z score|z-score|standardized score")},
 [L("standard score",(1,"x"),(-1,"m"),(-1,"z s"))])
add("weighted_two_value_mean",r"(?:two group weighted mean|combined sample mean of two groups)",
 {"a":A("first group mean"),"b":A("second group mean"),"n":C("first group count|first group sample size"),"m":C("second group count|second group sample size"),
  "z":A("combined mean|weighted mean")},
 [L("weighted mean",(1,"z n"),(1,"z m"),(-1,"a n"),(-1,"b m"))])

# Economics and business; all money values hypothetical, one currency.
add("single_product_business",r"(?:single product|single-product) (?:firm|business|company) with constant unit variable cost",
 {"q":N("quantity sold|units sold|sales volume"),"p":NC("unit selling price|selling price per unit|unit price"),"c":NC("variable cost per unit|unit variable cost"),
  "f":NC("total fixed cost|fixed cost"),"r":NC("total revenue|revenue"),"v":NC("total variable cost"),"t":NC("total cost"),
  "o":CASH("operating profit|profit|operating income"),"d":CASH("unit contribution|contribution per unit"),"m":RATE("operating profit margin|profit margin")},
 [E("sales revenue","r","p q"),E("variable cost","v","c q"),L("total cost",(1,"t"),(-1,"f"),(-1,"v")),
  L("operating profit",(1,"o"),(-1,"r"),(1,"t")),L("contribution margin",(1,"d"),(-1,"p"),(1,"c")),E("profit margin","o","m r")],r"firm|business|company")
add("single_product_breakeven",r"(?:single product|single-product) (?:firm|business|company) at break even",
 {"p":PC("selling price per unit|unit selling price|unit price"),"c":NC("unit variable cost|variable cost per unit"),"f":NC("fixed cost|total fixed cost"),
  "d":PC("unit contribution margin|unit contribution"),"q":N("break even quantity|break-even quantity|break even units")},
 [L("unit contribution",(1,"d"),(-1,"p"),(1,"c")),E("break-even","f","q d")])
add("linear_supply_demand_equilibrium",r"(?:competitive market|linear market) in equilibrium with linear supply and demand",
 {"a":A("demand intercept|quantity demand intercept"),"b":P("demand slope magnitude"),"c":A("supply intercept|quantity supply intercept"),"d":P("supply slope"),
  "p":NC("equilibrium price|market price"),"q":N("equilibrium quantity|market quantity")},
 [L("linear demand Q=a-bP",(1,"q"),(-1,"a"),(1,"b p")),L("linear supply Q=c+dP",(1,"q"),(-1,"c"),(-1,"d p")),
  L("market clearing price",(1,"b p"),(1,"d p"),(-1,"a"),(1,"c"))])
add("expenditure_identity",r"(?:economy|national economy) using expenditure GDP accounting",
 {"c":NC("consumption expenditure|consumption"),"i":CASH("gross investment|investment"),"g":NC("government purchases"),
  "x":NC("exports"),"m":NC("imports"),"y":CASH("gross domestic product|GDP"),"nx":CASH("net exports")},
 [L("net exports",(1,"nx"),(-1,"x"),(1,"m")),L("expenditure GDP",(1,"y"),(-1,"c"),(-1,"i"),(-1,"g"),(-1,"nx"))])
add("gdp_price_deflator",r"(?:economy|national economy) with nominal and real output measured for the same period",
 {"n":PC("nominal GDP|nominal output"),"r":PC("real GDP|real output"),"d":P("GDP deflator|price deflator")},
 [L("price deflator base 100",(1,"d r"),(-100,"n"))])
add("simple_interest",r"(?:hypothetical )?(?:loan|investment|deposit) with simple interest",
 {"p":PC("principal|initial principal|initial amount"),"r":RATE("interest rate per period|periodic interest rate"),
  "n":N("period count|number of periods"),"i":CASH("interest|simple interest|total interest"),"a":CASH("final amount|maturity value")},
 [E("simple interest","i","p r n"),L("amount plus interest",(1,"a"),(-1,"p"),(-1,"i"))])
add("balance_sheet",r"(?:company|business|firm) with a balanced statement of financial position|balanced balance sheet",
 {"a":NC("total assets|assets"),"l":NC("total liabilities|liabilities"),"e":CASH("total equity|equity|owners equity")},
 [L("accounting equation",(1,"a"),(-1,"l"),(-1,"e"))])
add("inventory_balance",r"(?:inventory|stockroom) with no shrinkage or other unrecorded stock movements",
 {"a":C0("opening inventory|beginning inventory"),"p":C0("units purchased|purchases"),"s":C0("units sold|sales units"),
  "e":C0("ending inventory|closing inventory")},
 [L("inventory units balance",(1,"e"),(-1,"a"),(-1,"p"),(1,"s"))])
add("straight_line_depreciation",r"(?:asset|machine|equipment) using straight line depreciation|asset using straight-line depreciation",
 {"c":NC("acquisition cost|original cost"),"s":NC("salvage value|residual value"),"n":P("useful life in periods|useful life"),
  "d":NC("period depreciation|depreciation per period|annual depreciation"),"t":N("elapsed periods|period count"),"b":NC("book value|carrying amount")},
 [L("straight line depreciation",(1,"d n"),(-1,"c"),(1,"s")),L("book value before full depreciation",(1,"b"),(-1,"c"),(1,"d t"))],validator=lambda v: ("t" not in v or "n" not in v or v["t"]<=v["n"]) and ("c" not in v or "s" not in v or v["c"]>=v["s"]))
# Computer science.
add("cpu_execution",r"(?:computer processor|CPU|processor) executing one workload",
 {"n":C("instruction count|number of instructions|executed instructions"),"c":P("cycles per instruction|average CPI|CPI"),
  "f":P("clock frequency|clock rate","Hz"),"k":N("total clock cycles|cycle count"),"t":P("CPU execution time|execution time|CPU time","s")},
 [E("processor cycles","k","n c"),E("processor time","k","f t")],r"processor|CPU")
add("cache_latency",r"(?:single level cache|single-level cache) with additive miss penalty",
 {"h":N("cache hit time|hit latency|hit time","s"),"m":N("extra miss penalty|miss penalty","s"),"p":Q("miss rate|miss probability"),
  "q":Q("hit rate|hit probability"),"t":N("average memory access time|average access time|AMAT","s")},
 [L("average access latency",(1,"t"),(-1,"h"),(-1,"m p")),L("hit or miss",(1,"p"),(1,"q"),(-1,""))])
add("amdahl_processor",r"(?:parallel workload|parallel program) following Amdahl'?s law",
 {"p":Q("parallelizable fraction|parallel fraction"),"q":Q("serial fraction"),"n":C("processor count|number of processors"),
  "s":P("speedup|overall speedup"),"t":P("parallel execution time","s"),"b":P("serial baseline execution time|one processor time","s")},
 [L("serial fraction complement",(1,"p"),(1,"q"),(-1,"")),L("Amdahl speedup",(1,"s n q"),(1,"s p"),(-1,"n")),E("speedup definition","b","s t")])
add("constant_data_link",r"(?:data link|network connection|communication link) with constant effective transfer rate",
 {"d":N("transferred data size|data size|data transferred","bit"),"r":P("effective transfer rate|bit rate|throughput","bit/s"),"t":N("transfer time|elapsed time|time","s")},
 [E("data transfer","d","r t")])
add("little_queue",r"(?:stable queue|steady state queue|steady-state queue) with stationary long run averages",
 {"l":N("mean system occupancy|mean number in system"),"r":N("arrival rate|throughput","1/s"),"t":N("mean time in system|average system time","s")},
 [E("Little law","l","r t")])
# Law (only explicit hypothetical rules), psychology, history, philosophy, other.
add("stipulated_proportional_award",r"(?:hypothetical|stipulated) award allocated in direct proportion to fixed shares",
 {"a":NC("total award|total amount"),"p":Q("claimant allocation fraction|claimant share"),"b":NC("claimant award|claimant payout")},
 [E("stipulated proportional award","b","a p")])
add("stipulated_day_interest",r"(?:hypothetical|stipulated) judgment with simple interest on an explicitly supplied day count basis",
 {"p":NC("judgment principal|principal"),"r":RATE("annual simple interest rate"),"d":N("elapsed day count|elapsed days"),"b":P("day count denominator"),
  "i":CASH("accrued interest|interest"),"t":CASH("total judgment amount|total judgment")},
 [L("stipulated daily interest",(1,"i b"),(-1,"p r d")),L("judgment total",(1,"t"),(-1,"p"),(-1,"i"))])
add("parallel_test_reliability",r"(?:parallel test reliability model|psychometric test length change under Spearman Brown assumptions)",
 {"r":Q("original reliability"),"n":P("test length multiplier|length multiplication factor"),"R":Q("predicted reliability|new reliability")},
 [L("Spearman Brown correction",(1,"R"),(1,"R n r"),(-1,"R r"),(-1,"n r"))])
add("experimental_effect_size",r"(?:two experimental groups with common standard deviation|two groups with a shared standard deviation)",
 {"a":A("first group mean"),"b":A("second group mean"),"s":P("common standard deviation|pooled standard deviation"),
  "d":A("Cohen'?s d|signed standardized mean difference")},
 [L("standardized effect",(1,"d s"),(-1,"a"),(1,"b"))])
add("historical_year_interval",r"(?:historical chronology|historical interval) within a single numbered era",
 {"a":C("starting year|first year"),"b":C("ending year|last year"),"t":N("elapsed year count|year difference"),
  "n":C("inclusive year count")},
 [L("same era absolute elapsed calendar years",(1,"t t"),(-1,"b b"),(2,"a b"),(-1,"a a")),L("inclusive count",(1,"n"),(-1,"t"),(-1,""))])
add("hypothetical_two_outcome_utility",r"(?:stipulated|hypothetical) expected utility model with two exhaustive outcomes",
 {"a":A("first outcome utility"),"b":A("second outcome utility"),"p":Q("first outcome probability"),"q":Q("second outcome probability"),
  "u":A("expected utility")},
 [L("exhaustive outcomes",(1,"p"),(1,"q"),(-1,"")),L("expected utility",(1,"u"),(-1,"a p"),(-1,"b q"))])
add("representative_fraction_map",r"(?:map|scale drawing) with representative fraction scale",
 {"s":P("scale denominator"),"m":N("map distance|drawing distance","m"),"d":N("actual ground distance|actual distance|ground distance","m")},
 [E("representative fraction","d","s m")],r"map|drawing")
add("image_aspect_ratio",r"(?:rectangular image|rectangular display) with square pixels",
 {"w":C("pixel width|width in pixels"),"h":C("pixel height|height in pixels"),"n":C("pixel count|total pixels"),"r":P("width to height aspect ratio|aspect ratio")},
 [E("pixel count","n","w h"),E("aspect ratio","w","r h")])
add("equal_share_score",r"(?:hypothetical|stipulated) scoring rule giving equal points per correct response and no other gains or deductions",
 {"q":C0("correct response count|correct answer count"),"p":N("points per correct response|points per correct answer"),"t":N("total score|score")},
 [E("stipulated points total","t","q p")])

# Physical-unit geometry and abstract/unitless geometry share one equation set.
from dataclasses import replace
for family in tuple(FAMILIES):
    if family.name=="right_triangle":
        FAMILIES.append(replace(family,name="right_triangle_unitless",roles={k:replace(v,unit="1") for k,v in family.roles.items()}))
    elif family.name in ("rectangle","circle"):
        FAMILIES.append(replace(family,name=family.name+"_physical",roles={k:replace(v,unit=("m^2" if k=="a" else "m")) for k,v in family.roles.items()}))
