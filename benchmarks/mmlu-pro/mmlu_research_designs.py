# SPDX-License-Identifier: Apache-2.0
"""Classify designs and behavioral processes from explicit operational roles.

These are bounded definitional readings of provided procedures, not assertions
about named studies or diagnoses of people. No topic-only association.
"""
import re
from mmlu_model_support import clean
ACTOR=r"(?:researchers|the researchers|investigators|the investigators|a researcher|the researcher|a study|the study|a psychologist|an experimenter|the experimenter|an investigator|a scientist|a team)"
PART=r"(?:participants|subjects|patients|people|students|volunteers|individuals)"
OUTCOME=r"(?:(?!(?:and|but|no|not|without|however|then|instead|except|unless|before|after)\b)[a-z0-9-]+)(?: (?:(?!(?:and|but|not|without|however|then|instead|except|unless|before|after)\b)[a-z0-9-]+)){0,8}"
JOIN=r"(?:, then | and then |; then |\. then | and )"
def _design(s):
    q=s
    # Sampling depends on the actual unit selected, not merely mentioning groups.
    forms=(
      ("stratified random sampling",rf"{ACTOR} (?:divides?|separates?|partitions?) (?:the )?population into (?:nonoverlapping |non-overlapping |mutually exclusive )?(?:strata|groups){JOIN}(?:randomly selects?|takes? a random sample of) (?:individuals|members|participants) from (?:each|every) (?:stratum|group)"),
      ("cluster sampling",rf"{ACTOR} (?:divides?|separates?|partitions?) (?:the )?population into (?:clusters|groups){JOIN}(?:randomly selects?|samples?) (?:some |several )?(?:clusters|groups){JOIN}(?:includes?|surveys?|studies?) (?:all|every) (?:members|member|individuals|individual|people) (?:of|in) (?:the )?selected (?:clusters|groups)"),
      ("systematic sampling",rf"{ACTOR} (?:chooses?|selects?) (?:a )?random start(?:ing point)? (?:on|in|from) (?:an? |the )?(?:ordered )?list{JOIN}(?:selects?|samples?) every (?:\d+(?:th|rd|nd|st)|kth|k-th) (?:person|individual|member|entry|record)"),
      ("simple random sampling",rf"{ACTOR} (?:selects?|draws?) (?:a )?sample from (?:the )?population so that every possible sample of (?:the )?same size has (?:the )?equal probability (?:of selection|of being selected)"),
      ("convenience sampling",rf"{ACTOR} (?:recruits?|selects?|samples?) (?:only )?(?:participants|people|students) (?:who are|that are) (?:easily accessible|readily available|easy to reach) without random selection"),
      ("randomized controlled trial",rf"{ACTOR} randomly (?:assigns?|allocates?) {PART} to (?:an? |the )?(?:treatment|intervention|experimental) (?:group|condition) and (?:an? |the )?(?:control|placebo|comparison) (?:group|condition){JOIN}(?:measures?|compares?|observes?) {OUTCOME}"),
      ("quasi-experimental design",rf"{ACTOR} (?:assigns?|allocates?) {PART} to (?:an? |the )?(?:treatment|intervention|experimental) (?:group|condition) and (?:an? |the )?(?:control|comparison) (?:group|condition) (?:without random assignment|nonrandomly){JOIN}(?:measures?|compares?|observes?) {OUTCOME}"),
      ("case-control study",rf"{ACTOR} (?:selects?|recruits?|identifies?) (?:cases|participants|patients) with (?:the )?(?:outcome|disease|condition) and (?:controls|participants|patients) without (?:the same |the )?(?:outcome|disease|condition){JOIN}(?:compares?|examines?|assesses?) (?:their )?(?:prior|past|previous) exposure(?:s)?"),
      ("prospective cohort study",rf"{ACTOR} (?:enrolls?|recruits?|identifies?) exposed and unexposed {PART} (?:who are |initially )?(?:free of|without) (?:the )?(?:outcome|disease|condition){JOIN}(?:follows?|tracks?) them (?:over time|forward in time)(?: to (?:measure|assess|compare) (?:new cases|incidence|outcomes))?"),
      ("retrospective cohort study",rf"{ACTOR} (?:uses?|identifies?|examines?) (?:existing|historical|past) records (?:to identify|of) exposed and unexposed {PART}{JOIN}(?:compares?|examines?|assesses?) (?:their )?(?:subsequent|later) outcomes (?:recorded|documented) in (?:the )?(?:same|historical|existing) records"),
      ("cross-sectional study",rf"{ACTOR} (?:measures?|collects? data on|assesses?) (?:both )?exposure and outcome (?:in {PART} )?at (?:a single|one) point in time"),
      ("longitudinal study",rf"{ACTOR} (?:repeatedly measures?|collects? repeated observations of|follows?) (?:the )?same {PART} (?:at multiple times|over time|at several time points)"),
      ("within-subjects design",rf"{ACTOR} (?:assigns?|exposes?) every participant to (?:each|all) (?:experimental |treatment )?(?:condition|conditions|treatment|treatments){JOIN}(?:compares?|measures?) (?:responses|outcomes) within (?:each|the same) participant"),
      ("between-subjects design",rf"{ACTOR} (?:assigns?|allocates?) each participant to (?:only |exactly )?one (?:experimental |treatment )?condition{JOIN}(?:compares?|measures?) (?:responses|outcomes) across (?:different )?(?:groups|participants)"),
      ("double-blind",rf"neither (?:the )?(?:participants|subjects|patients) nor (?:the )?(?:investigators|researchers|experimenters) (?:knows?|know|is told|are told) (?:which treatment (?:each participant|they) received|the treatment assignments|who receives the treatment)"),
    )
    found={label for label,pat in forms if re.fullmatch(pat,q)}
    return next(iter(found)) if len(found)==1 else None

def _measurement(s):
    forms=(
      ("test-retest reliability",rf"{ACTOR} administers? (?:the )?same (?:test|instrument|questionnaire|scale) to (?:the )?same {PART} (?:twice|at two times|on two occasions){JOIN}(?:compares?|correlates?|assesses? (?:the )?agreement between) (?:their |the )?(?:scores|results) (?:across|between) (?:the two |both )?(?:times|occasions|administrations)"),
      ("interrater reliability",rf"(?:two|multiple|several|different) (?:raters|observers|judges) independently (?:rate|score|assess) (?:the )?same (?:participants|performances|observations|responses|cases|items){JOIN}(?:assess|compare|calculate) (?:the )?agreement (?:between|among) (?:their )?(?:ratings|scores|judgments)"),
      ("internal consistency",rf"{ACTOR} (?:examines?|assesses?|calculates?) (?:the )?(?:agreement|correlation|covariation|consistency) among (?:the )?items of (?:a single|the same|one) (?:scale|test|questionnaire) (?:intended|designed) to measure (?:the )?same construct"),
      ("parallel forms reliability",rf"{ACTOR} administers? two (?:equivalent|parallel) forms of (?:a|the) test to (?:the )?same {PART}{JOIN}(?:correlates?|compares?) (?:the )?scores (?:on|across) (?:the )?(?:two|both) forms"),
      ("content validity",rf"(?:experts|subject matter experts|a panel of experts) (?:reviews?|examines?|evaluates?) (?:whether|how well) (?:a|the) (?:test|instrument|questionnaire|assessment) covers (?:all|the full) (?:aspects|domains|range|content) of (?:the )?(?:intended construct|subject matter|content domain)"),
      ("convergent validity",rf"{ACTOR} (?:checks?|tests?|assesses?) whether (?:a|the) new (?:scale|measure|test) (?:correlates? strongly|has a strong correlation) with (?:an|another) established (?:measure|test|scale) of (?:the )?same construct"),
      ("discriminant validity",rf"{ACTOR} (?:checks?|tests?|assesses?) whether (?:a|the) new (?:scale|measure|test) (?:correlates? weakly|has a weak correlation|has little correlation) with (?:an|another) (?:established )?(?:measure|test|scale) of (?:a )?different construct"),
      ("predictive validity",rf"{ACTOR} (?:assesses?|tests?|checks?) whether (?:current|initial) (?:test|measure|assessment) scores predict (?:a |the )?(?:criterion|performance|outcome) measured (?:later|in the future|at a later time)"),
      ("concurrent validity",rf"{ACTOR} (?:compares?|correlates?) (?:the )?scores on (?:a|the) new (?:test|measure|scale) with (?:an|another) established external criterion measured (?:at the same time|concurrently)"),
    )
    found={lab for lab,pat in forms if re.fullmatch(pat,s)}
    return next(iter(found)) if len(found)==1 else None

def _learning(s):
    # Consequence sign (added/removed) and observed response direction
    # (increase/decrease) determine an operant quadrant independently.
    m=re.fullmatch(rf"after (?:a|the) behavior, (?:a|an|the) (?:stimulus|consequence|reward|aversive stimulus|pleasant stimulus|unpleasant stimulus) is (added|presented|removed|taken away){JOIN}(?:the )?(?:frequency|probability) of (?:that|the same|the) behavior (increases|decreases)",s)
    if m:
        sign="positive" if m[1] in ("added","presented") else "negative"
        kind="reinforcement" if m[2]=="increases" else "punishment"
        return sign+" "+kind
    if re.fullmatch(rf"(?:a|the) previously reinforced behavior is no longer followed by (?:its|the) reinforcer{JOIN}(?:the )?(?:frequency|probability) of (?:the|that) behavior decreases",s):return "extinction"
    if re.fullmatch(rf"(?:a|the) neutral stimulus is repeatedly paired with (?:an|the) unconditioned stimulus{JOIN}(?:the )?previously neutral stimulus alone elicits (?:a|the) conditioned response",s):return "classical conditioning"
    if re.fullmatch(rf"(?:an|the) individual (?:observes|watches) another person perform (?:a|the) behavior{JOIN}(?:later )?(?:imitates|reproduces) (?:the|that) behavior without direct reinforcement",s):return "observational learning"
    return None

def _scale(s):
    if re.fullmatch(r"(?:the )?variable (?:consists of|has) categories with no (?:intrinsic|natural|meaningful) order",s):return "nominal"
    if re.fullmatch(r"(?:the )?variable (?:has|consists of) ordered categories (?:but|with) (?:no equal intervals|unequal or unknown intervals between categories|no meaningful numerical distances between categories)",s):return "ordinal"
    if re.fullmatch(r"(?:the )?(?:scale|variable) has equal intervals and (?:an arbitrary zero|no true zero|no meaningful absolute zero)",s):return "interval"
    if re.fullmatch(r"(?:the )?(?:scale|variable) has equal intervals and (?:a true zero|an absolute zero|a meaningful absolute zero)",s):return "ratio"
    return None
ALIASES={
 "inter-rater reliability":"interrater reliability","interobserver reliability":"interrater reliability",
 "test retest reliability":"test-retest reliability","internal consistency reliability":"internal consistency",
 "parallel-forms reliability":"parallel forms reliability","alternate forms reliability":"parallel forms reliability",
 "randomised controlled trial":"randomized controlled trial","rct":"randomized controlled trial",
 "case control study":"case-control study","cross sectional study":"cross-sectional study","double blind":"double-blind",
 "within subjects design":"within-subjects design","between subjects design":"between-subjects design",
 "nominal scale":"nominal","ordinal scale":"ordinal","interval scale":"interval","ratio scale":"ratio",
}
def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(r"(.+)[.;]\s*(which (?:sampling (?:method|design|technique)|research design|study design|experimental design|type of study|type of (?:reliability|validity)|measurement scale|level of measurement|learning process|conditioning process|operant conditioning process|type of conditioning|type of learning|procedure) (?:is being used|is being assessed|is being evaluated|is illustrated|is described|is this|does this illustrate)|what (?:sampling method|study design|research design|type of reliability|type of validity|level of measurement|type of conditioning|learning process) is (?:described|this|illustrated|being used))",q)
    if m:
        s,t=m.groups()
        if "reliability" in t or "validity" in t:
            role=_measurement(s)
            if role is None or ("reliability" in t)!=(role.endswith("reliability") or role=="internal consistency"):return None
        elif any(x in t for x in ("learning","conditioning")):role=_learning(s)
        elif "measurement" in t:role=_scale(s)
        else:
            role=_design(s)
            if role and (("sampling" in t)!=(role.endswith("sampling"))):return None
        if role is None:return None
        hits=[i for i,c in enumerate(choices) if ALIASES.get(clean(c),clean(c))==role]
        return (hits[0],"research_operational_classification","identify the explicit procedure, role assignment, measurement relation or behavioral contingency before binding the class",role) if len(hits)==1 else None
    m=re.fullmatch(rf"{ACTOR} (?:manipulates?|varies?) ({OUTCOME}?) (?:and|, then) (?:measures?|observes?) ({OUTCOME}?)(?: while (?:holding|keeping) ({OUTCOME}?) constant)?[.;]\s*which is (?:the )?(independent variable|dependent variable|controlled variable)",q)
    if m:
        term=m[{"independent variable":1,"dependent variable":2,"controlled variable":3}[m[4]]]
        if term is None:return None
        norm=lambda x:clean(x).removeprefix("the ")
        term=norm(term);hits=[i for i,c in enumerate(choices) if norm(c)==term]
        return (hits[0],"research_variable_role","match explicitly manipulated, measured or held-constant quantity to the requested role",term) if len(hits)==1 else None
    return None
