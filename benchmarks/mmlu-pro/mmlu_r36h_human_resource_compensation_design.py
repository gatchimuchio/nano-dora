# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: human resource compensation design."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_human_resource_compensation_design",concept_rows("""
job evaluation point factor~~employment and compensation system mechanisms~job characteristics receive weighted points across criteria;total score establishes relative internal job worth~function=structure comparable positions
pay grade structure~~employment and compensation system mechanisms~jobs are grouped into compensation bands;minimum midpoint and maximum define ranges~function=organize internal wage administration
compa ratio~~employment and compensation system mechanisms~employee salary is divided by relevant pay range midpoint;ratio below one means salary below midpoint~function=compare position within compensation structure
range penetration~~employment and compensation system mechanisms~salary position is scaled between range minimum and maximum;relative progress within entire range is measured~function=assess placement in salary band
broadbanding compensation~~employment and compensation system mechanisms~many narrow grades are merged into fewer wider ranges;managerial flexibility increases within bands~function=simplify hierarchical pay structure
skill based pay~~employment and compensation system mechanisms~compensation increases with demonstrated acquired capabilities;payment depends on skills rather than position title alone~function=reward accumulation of valuable skills
competency based pay~~employment and compensation system mechanisms~demonstrated behavior capacities linked to performance influence pay;evaluation emphasizes defined competence standards~function=align compensation with capabilities
gainsharing plan~~employment and compensation system mechanisms~group employees share measured productivity or cost saving improvement;payout depends on operational gains rather than solely overall profits~function=reward collective efficiency improvements
profit sharing compensation~~employment and compensation system mechanisms~employee bonus depends on specified organizational profit outcome;payout may occur without individual direct contribution measure~function=share financial performance with workforce
merit pay increase~~employment and compensation system mechanisms~base salary adjustment is linked to assessed performance;ongoing salary rather than one time bonus is affected~function=connect performance assessment to base compensation
pay for knowledge~~employment and compensation system mechanisms~worker receives compensation premium for verified knowledge breadth;increased flexibility across tasks benefits employer~function=reward portable internal skills and versatility
adverse impact selection~~employment and compensation system mechanisms~employment selection procedure produces differing group selection rates;difference may indicate potential discriminatory effect requiring contextual analysis~function=screen selection process fairness
criterion related validation~~employment and compensation system mechanisms~selection score is evaluated against relevant job performance criterion;predictive or concurrent association provides evidence~function=assess usefulness of hiring assessment
assessment center method~~employment and compensation system mechanisms~multiple simulations and exercises are evaluated by trained observers;behavioral evidence across tasks informs candidate evaluation~function=assess managerial or occupational competencies
"""),entity_rows("""

"""))
infer=G.infer
