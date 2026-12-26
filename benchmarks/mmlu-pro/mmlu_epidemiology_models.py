# SPDX-License-Identifier: Apache-2.0
"""Finite cohort and test-table identities (association is not causation)."""
from fractions import Fraction as F
from mmlu_record_model import parse,require,nonnegative,positive,output
FIELDS={k:(names,"count") for k,names in {
 "treated_events":("treatment events","events in treatment group","treatment cases"),
 "treated_total":("treatment total","total in treatment group","treated participants"),
 "control_events":("events in control group","control cases"),
 "control_total":("total in control group","control participants"),
 "exposed_events":("exposed cases","cases among exposed"),
 "exposed_total":("total exposed","exposed participants"),
 "unexposed_events":("unexposed cases","cases among unexposed"),
 "unexposed_total":("total unexposed","unexposed participants"),
 "tp":("true positives",),"tn":("true negatives",),"fp":("false positives",),"fn":("false negatives",),
 "incident_cases":("new cases",),
 "prevalent_cases":("existing cases",),
 "total":("population","population at risk","people at risk","total population"),
 "person_time":("total person-time","person-years","person years","person-time"),
 "cases_exposed":("exposed cases","cases exposed"),
 "cases_unexposed":("unexposed cases","cases unexposed"),
 "controls_exposed":("exposed controls","controls exposed"),
 "controls_unexposed":("unexposed controls","controls unexposed"),
}.items() if k not in ("cases_exposed","cases_unexposed")}
FIELDS["cases_exposed"]=(("case subjects exposed",),"count")
FIELDS["cases_unexposed"]=(("case subjects unexposed",),"count")
def infer(question,choices):
    try:
        p=parse(question,FIELDS)
        if p is None:return None
        d,t=p
        nonnegative(*d.values())
        if any(x.denominator!=1 for k,x in d.items() if k!="person_time"):return None
        def get(*keys):return require(d,*keys)
        def emit(r,tr,v,k="rate",u=()):return output("epi",r,tr,v,choices,k,u)
        if t in ("sensitivity","specificity","positive predictive value","negative predictive value","ppv","npv","accuracy","false positive rate","false negative rate","positive likelihood ratio","negative likelihood ratio","diagnostic odds ratio","balanced accuracy") or t=="prevalence" and "tp" in d:
            tp,tn,fp,fn=get("tp","tn","fp","fn");positive(tp+fn,tn+fp)
            se=tp/(tp+fn);sp=tn/(tn+fp)
            funcs={"sensitivity":lambda:se,"specificity":lambda:sp,"positive predictive value":lambda:tp/(tp+fp),"ppv":lambda:tp/(tp+fp),"negative predictive value":lambda:tn/(tn+fn),"npv":lambda:tn/(tn+fn),"accuracy":lambda:(tp+tn)/(tp+tn+fp+fn),"false positive rate":lambda:1-sp,"false negative rate":lambda:1-se,"positive likelihood ratio":lambda:se/(1-sp),"negative likelihood ratio":lambda:(1-se)/sp,"prevalence":lambda:(tp+fn)/(tp+tn+fp+fn),"diagnostic odds ratio":lambda:tp*tn/(fp*fn),"balanced accuracy":lambda:(se+sp)/2}
            return emit(t.replace(" ","_"),"evaluate named functional on complete diagnostic confusion table",funcs[t](),"number" if "ratio" in t else "rate")
        if t in ("relative risk","risk ratio","risk difference","absolute risk reduction","relative risk reduction","odds ratio","number needed to treat","number needed to harm","attributable risk","exposed attributable fraction"):
            if "treated_events" in d:
                a,n,b,m=get("treated_events","treated_total","control_events","control_total")
                if t in ("attributable risk","exposed attributable fraction"):return None
            else:
                a,n,b,m=get("exposed_events","exposed_total","unexposed_events","unexposed_total")
                if t in ("number needed to treat","number needed to harm","absolute risk reduction","relative risk reduction"):return None
            positive(n,m);nonnegative(n-a,m-b)
            r=a/n;s=b/m
            if t in ("relative risk","risk ratio"):v=r/s
            elif t in ("risk difference","attributable risk"):v=r-s
            elif t=="absolute risk reduction":positive(s-r);v=s-r
            elif t=="relative risk reduction":positive(s-r);v=(s-r)/s
            elif t=="odds ratio":v=(a*(m-b))/((n-a)*b)
            elif t=="exposed attributable fraction":positive(r-s);v=(r-s)/r
            else:
                diff=(s-r) if t.endswith("treat") else (r-s);positive(diff)
                inv=1/diff;v=(inv.numerator+inv.denominator-1)//inv.denominator
            return emit(t.replace(" ","_"),"risk=a/n vs b/m; derive requested risk, odds or reciprocal risk reduction",v,"number" if "ratio" in t or t=="relative risk" or t.startswith("number") else "rate",("people",))
        if t in ("incidence rate","incidence per person-year","incidence per 1000 person-years"):
            c,pt=get("incident_cases","person_time");positive(pt)
            return emit("incidence_density","incident cases/person-time",c/pt*(1000 if "1000" in t else 1),"number",(("per 1000 person-years",) if "1000" in t else ("per person-year",)))
        if t in ("incidence proportion","cumulative incidence","point prevalence","prevalence"):
            c,n=get("prevalent_cases" if "prevalence" in t else "incident_cases","total");positive(n);nonnegative(n-c)
            return emit("proportion","cases/population at risk",c/n)
        if t=="case-control odds ratio":
            a,b,c,e=get("cases_exposed","cases_unexposed","controls_exposed","controls_unexposed");positive(b,c)
            return emit("case_control_or","cross product case/control exposure odds",a*e/(b*c),"number")
    except (ValueError,ZeroDivisionError,OverflowError):return None
    return None
