# SPDX-License-Identifier: Apache-2.0
"""Identify explicit measurement/selection or judgment mechanisms, not topic words.

Each rule requires the relevant process and its selection, measurement, or
decision consequence. Multiple compatible mechanisms cause abstention.
"""
import re
from mmlu_model_support import clean
def _all(s,*terms):
    return all(re.search(p,s) for p in terms)
def _study(s):
    out=set()
    if _all(s,r"\b(?:cases|participants with (?:the )?(?:disease|outcome))\b",r"\b(?:controls|participants without (?:the )?(?:disease|outcome))\b",r"\b(?:recall|remember|report past)\b",r"\b(?:more accurately|more readily|more often|differently|less accurately|less often|more likely)\b",r"\b(?:past|previous|prior) exposure"):out.add("recall bias")
    if _all(s,r"\b(?:drop(?:ped)? out|withdraw(?:n|al)?|lost to follow-up|attrition)\b",r"\b(?:more|higher|disproportionately|different|unequal)\b",r"\b(?:treatment|intervention|experimental) group\b",r"\b(?:control|comparison|placebo) group\b") and not re.search(r"\b(?:equal|same) (?:dropout|attrition|proportion|rate)\b",s):out.add("differential attrition")
    if re.search(r"\b(?:sampling frame|sampling list)\b.{0,30}\b(?:omits|excludes|leaves out) (?:some|many|a subset) (?:of the )?members of (?:the )?(?:target population|intended population|population of interest)\b",s):out.add("undercoverage bias")
    else:
        omitted=re.search(r"\b(?:target population|intended population) includes ([a-z -]+?)[.;].{0,60}\b(?:sampling frame|sampling list) (?:omits|excludes|leaves out) \1(?:[.;]|$)",s)
        if omitted:out.add("undercoverage bias")
    if _all(s,r"\b(?:respondents|people who respond|participants who answer)\b",r"\b(?:nonrespondents|non-respondents|people who do not respond|participants who do not answer)\b",
            r"\b(?:differ|different|more likely|less likely|more often|less often)\b",r"\b(?:outcome|variable of interest|characteristic being measured|attitudes|opinions)\b"):out.add("nonresponse bias")
    if _all(s,r"\b(?:only|exclusively)\b.{0,50}\b(?:surviving|successful|remaining|still operating)\b",
            r"\b(?:failed|closed|non-surviving|unsuccessful|did not survive|dropped out)\b.{0,50}\b(?:excluded|omitted|ignored|not included|not observed)\b"):out.add("survivorship bias")
    if _all(s,r"\b(?:raters|observers|assessors|evaluators)\b",r"\b(?:know|knew|aware of|told)\b.{0,55}\b(?:treatment assignment|group assignment|which group|who received)\b",
            r"\b(?:rate|score|judge|rated|scored|judged)\b.{0,65}\b(?:more favorably|less favorably|higher|lower|differently)\b"):out.add("observer expectancy bias")
    if _all(s,r"\b(?:participants|subjects|volunteers)\b",r"\b(?:know|guess|infer|are aware of|correctly identify)\b.{0,60}\b(?:hypothesis|expected result|researcher expects|study's purpose)\b",
            r"\b(?:change|alter|adjust|modify)\b.{0,35}\b(?:behavior|responses|answers)\b",r"\b(?:match|confirm|support|fit|satisfy)\b.{0,50}\b(?:hypothesis|expectation|expected result|researcher)\b"):out.add("demand characteristics")
    if _all(s,r"\b(?:participants|workers|students|subjects)\b",r"\b(?:change|alter|modify|improve)\b.{0,40}\b(?:behavior|performance|productivity)\b",
            r"\b(?:because|solely because|simply because)\b.{0,40}\b(?:being observed|being watched|being studied|being monitored)\b") and not re.search(r"\b(?:hypothesis|expected result)\b",s):out.add("hawthorne effect")
    if _all(s,r"\b(?:respondents|participants|people)\b",r"\b(?:report|claim|say|answer|give)\b.{0,65}\b(?:socially acceptable|socially desirable|approved|favorable image)\b",
            r"\b(?:rather than|instead of|despite)\b.{0,55}\b(?:actual|true|truthful|honest|real)\b"):out.add("social desirability bias")
    if _all(s,r"\b(?:inert treatment|inactive pill|placebo|sham treatment)\b",r"\b(?:improve|improved|improvement|symptoms decrease|benefit)\b",r"\b(?:because|due to)\b.{0,50}\b(?:expect|expectation|believe|belief)\b.{0,35}\b(?:help|work|improve|benefit)\b"):out.add("placebo effect")
    if _all(s,r"\b(?:pretest|initial test|first test|first assessment)\b",r"\b(?:posttest|retest|second test|later test|second assessment)\b",r"\b(?:practice|familiarity|remembering)\b",
            r"\b(?:improves?|increases?|raises?|higher|changes?)\b",r"\b(?:scores?|performance)\b"):out.add("testing effect")
    if _all(s,r"\b(?:instrument|measurement device|scoring rubric|measurement method|scoring procedure)\b",
            r"\b(?:changed|replaced|different|recalibrated)\b",r"\b(?:between|midway|after)\b",r"\b(?:pretest|baseline|initial measurement)\b",
            r"\b(?:posttest|follow-up|later measurement|study)\b",r"\b(?:changes?|difference|higher|lower)\b.{0,45}\b(?:scores|measurements|recorded outcomes)\b"):out.add("instrumentation threat")
    if _all(s,r"\b(?:external|unrelated|outside) event\b",r"\b(?:during|between|coincides with)\b.{0,55}\b(?:study|intervention|pretest|posttest|measurements)\b",
            r"\b(?:affects?|changes?|influences?)\b.{0,60}\b(?:outcome|performance|scores)\b",r"\b(?:independent of|unrelated to|rather than)\b.{0,45}\b(?:treatment|intervention|program)\b"):out.add("history threat")
    if _all(s,r"\b(?:participants|children|students|subjects)\b",r"\b(?:naturally|normal development|natural development)\b",
            r"\b(?:age|grow|mature|develop|aging|maturation)\b",r"\b(?:over time|during the study|over the study period)\b",
            r"\b(?:changes?|improves?|affects?)\b.{0,45}\b(?:outcomes?|scores|performance)\b",r"\b(?:independent of|without|unrelated to)\b.{0,45}\b(?:treatment|intervention|program)\b"):out.add("maturation threat")
    if _all(s,r"\b(?:selects?|recruits?|includes?|chosen)\b.{0,65}\b(?:extreme|highest|lowest|unusually high|unusually low)\b.{0,35}\b(?:scores|measurements|values)\b",
            r"\b(?:noisy|random error|imperfect reliability|measurement error)\b",r"\b(?:retest|remeasure|measured again|tested again|second measurement)\b",
            r"\b(?:toward|closer to|nearer)\b.{0,30}\b(?:mean|average)\b",r"\b(?:without|no)\b.{0,30}\b(?:intervention|treatment|real change)\b"):out.add("regression to the mean")
    if _all(s,r"\b(?:studies|results|findings)\b.{0,45}\b(?:statistically significant|positive)\b",r"\b(?:more likely|preferentially|more often)\b.{0,45}\b(?:published|publication)\b",
            r"\b(?:null|nonsignificant|non-significant|negative)\b.{0,40}\b(?:studies|results|findings)\b"):out.add("publication bias")
    return out
def _judgment(s):
    out=set()
    if _all(s,r"\b(?:arbitrary|irrelevant|random|unrelated)\b.{0,45}\b(?:initial number|starting number|starting value|initial value|first price)\b",
            r"\b(?:subsequent|later|final)\b.{0,35}\b(?:estimate|judgment|valuation|price)\b",r"\b(?:closer to|toward|influenced by|depends on)\b.{0,40}\b(?:initial|starting|first|anchor)\b"):out.add("anchoring bias")
    if _all(s,r"\b(?:estimates?|judges?|assesses?)\b.{0,60}\b(?:frequency|probability|likelihood|risk)\b",
            r"\b(?:based on|because of|according to)\b.{0,70}\b(?:ease|easily|readily|vividly)\b.{0,45}\b(?:recall|remember|come to mind|recalled|remembered)\b"):out.add("availability heuristic")
    if _all(s,r"\b(?:judges?|estimates?|assigns?)\b.{0,55}\b(?:probability|likelihood|membership|classification)\b",
            r"\b(?:based on|because of)\b.{0,55}\b(?:similarity|resemblance|matches|fits)\b.{0,40}\b(?:prototype|stereotype|typical)\b",
            r"\b(?:ignores?|disregards?|despite)\b.{0,50}\b(?:base rates?|prior probabilities|population proportions)\b"):out.add("representativeness heuristic")
    if _all(s,r"\b(?:seeks?|selects?|looks for|attends to|accepts?)\b.{0,55}\b(?:evidence|information|examples)\b.{0,40}\b(?:confirms?|supports?|agrees with)\b.{0,45}\b(?:existing|prior|initial)\b.{0,20}\b(?:belief|opinion|hypothesis)\b",
            r"\b(?:ignores?|dismisses?|rejects?|disregards?)\b.{0,60}\b(?:contradictory|contrary|disconfirming|opposing)\b.{0,25}\b(?:evidence|information)\b"):out.add("confirmation bias")
    if _all(s,r"\b(?:same|equivalent|identical)\b.{0,45}\b(?:outcomes|payoffs|probabilities|options|choice)\b",r"\b(?:described|framed|presented)\b.{0,65}\b(?:gain|survival|benefit)\b",
            r"\b(?:loss|mortality|cost)\b",r"\b(?:different|reverses?|changes?)\b.{0,50}\b(?:choice|preference|decision)\b"):out.add("framing effect")
    if _all(s,r"\b(?:continues?|chooses? to continue|keeps investing)\b.{0,60}\b(?:project|investment|activity)\b",
            r"\b(?:solely because|only because|because)\b.{0,55}\b(?:already spent|already invested|past expenditure|sunk cost)\b",
            r"\b(?:unrecoverable|cannot be recovered|nonrecoverable|irrecoverable)\b",r"\b(?:better|higher|greater)\b.{0,45}\b(?:future benefit|future return|expected future value|future payoff)\b.{0,45}\b(?:alternative|elsewhere|switching|stopping)\b"):out.add("sunk cost fallacy")
    return out
ALIASES={"attrition bias":"differential attrition","experimenter expectancy effect":"observer expectancy bias","observer bias":"observer expectancy bias","undercoverage":"undercoverage bias","non-response bias":"nonresponse bias","instrumentation":"instrumentation threat","history effect":"history threat","maturation effect":"maturation threat","regression artifact":"regression to the mean","anchoring effect":"anchoring bias","framing bias":"framing effect","availability bias":"availability heuristic","representativeness bias":"representativeness heuristic","sunk-cost fallacy":"sunk cost fallacy"}
def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(r"(.+)[.;]\s*(?:which|what) (?:of the following )?(?:bias|effect|threat to (?:internal )?validity|cognitive bias|heuristic|decision bias|fallacy|phenomenon|research bias|measurement bias) (?:is (?:illustrated|described|occurring|present|demonstrated)|does this (?:illustrate|demonstrate|represent)|best describes this)",q)
    if not m:return None
    scenario=m[1]
    # No inference from hypothetical examples denied by the actual scenario.
    if re.search(r"\b(?:did not|does not|not the case|no evidence|hypothetically|might|could have|if they had|rather than being)\b",scenario):return None
    found=_study(scenario)|_judgment(scenario)
    if len(found)!=1:return None
    label=found.pop();hits=[i for i,c in enumerate(choices) if ALIASES.get(clean(c),clean(c))==label]
    return (hits[0],"bias_mechanism_classification","derive the explicit source process and selection/measurement/judgment consequence; reject competing mechanisms",label) if len(hits)==1 else None
