# SPDX-License-Identifier: Apache-2.0
"""Specific/unit tax incidence and tariff effects from linear schedules."""
from mmlu_r30q_support import *

def eq(d,s,a,b,t,kind):
    positive(a,b);nonnegative(d,s,t)
    # demand q=d-a*p_consumer, supply=q=b*p_seller-s
    pc=(d+s+b*t)/(a+b); ps=pc-t; q=d-a*pc
    if min(pc,ps,q)<0:raise ValueError("corner equilibrium outside model")
    p0=(d+s)/(a+b); q0=d-a*p0
    if q0<q:raise ValueError("inconsistent initial equilibrium")
    return {"consumer":pc,"seller":ps,"quantity":q,"revenue":t*q,"dwl":t*(q0-q)/2}[kind]

def incidence(ed,es,kind):
    ed=abs(ed);nonnegative(es);positive(ed+es)
    return (es if kind=="consumer" else ed)/(ed+es)

MODELS=(
 Model(r"linear market with demand q=d-a\*p and supply q=b\*p-s under a per-unit seller tax",{"d":scalar("d"),"a":scalar("a"),"b":scalar("b"),"s":scalar("s"),"t":scalar("tax(?: per unit)?")},{
  r"consumer price":out("specific_tax_consumer","market clearing with p_consumer=p_seller+tax",lambda **v:eq(**v,kind="consumer")),
  r"seller price|price received by sellers":out("specific_tax_seller","consumer equilibrium price less statutory wedge",lambda **v:eq(**v,kind="seller")),
  r"equilibrium quantity":out("specific_tax_quantity","evaluate demand at tax-inclusive price",lambda **v:eq(**v,kind="quantity")),
  r"tax revenue":out("specific_tax_revenue","unit tax times equilibrium quantity",lambda **v:eq(**v,kind="revenue")),
  r"deadweight loss":out("specific_tax_dwl","triangular welfare wedge tax times change in output /2",lambda **v:eq(**v,kind="dwl"))}),
 Model(r"small-tax incidence model|competitive market for a marginal tax|competitive market",{"ed":scalar("(?:absolute )?(?:price )?elasticity of demand"),"es":scalar("(?:price )?elasticity of supply")},{
 r"(?:fraction|share) of (?:the )?tax borne by (?:buyers|consumers)":out("tax_incidence_buyers","elasticity of supply divided by total positive elasticity magnitudes",lambda **v:incidence(**v,kind="consumer"),kind="rate"),
 r"(?:fraction|share) of (?:the )?tax borne by (?:sellers|producers)":out("tax_incidence_sellers","absolute demand elasticity divided by total positive elasticity magnitudes",lambda **v:incidence(**v,kind="seller"),kind="rate")})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
