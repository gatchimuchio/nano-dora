# SPDX-License-Identifier: Apache-2.0
"""Independent typed concept knowledge: philosophy science models."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("r34h_philosophy_science_models",concept_rows("""
underdetermination of theory by evidence~~philosophy of science~multiple distinct theories compatible with same evidence;available observations insufficient to uniquely establish one theory~function=identify evidential nonuniqueness
structural realism~~philosophy of science~scientific knowledge primarily concerns relational structure rather than intrinsic nature of unobservables;continuity of mathematical relations across theory change emphasized~function=characterize realist commitment to structure
entity realism~~philosophy of science~confidence in particular unobservable entities distinct from acceptance of entire theory;successful causal manipulation can ground commitment~function=distinguish entity commitment from theoretical realism
model idealization~~philosophy of science~deliberately simplifying or distorting selected features of real system;model isolates mechanism through controlled departure from reality~function=represent target through purposeful simplification
model abstraction~~philosophy of science~omit particular features while leaving their properties unspecified;representation focuses on selected aspects~function=reduce detail while retaining relevant structure
robustness analysis in modeling~~philosophy of science~result persists across alternative modeling assumptions or methods;convergence reduces dependence on specific idealization~function=evaluate stability across models
asymptotic explanation~~philosophy of science~limiting behavior of model reveals stable pattern;explanation may rely on idealized limiting regime~function=explain emergent regularity through limits
interventionist causal theory~~philosophy of science~causal relation characterized through systematic changes under appropriately controlled interventions;manipulating cause changes outcome in specified conditions~function=analyze causal dependence by intervention
mechanistic explanation~~philosophy of science~phenomenon explained by organized entities and activities;component operations produce system behavior through structure~function=account for phenomenon through productive organization
unificationist explanation~~philosophy of science~explanatory patterns derive many phenomena using few shared argument schemas;reduction in independent explanatory patterns provides understanding~function=explain through common inferential structure
historical contingency thesis~~philosophy of science~outcome depends on particular earlier sequence of events;alternative past trajectories could yield different present results~function=explain path dependent historical outcomes
consilience of inductions~~philosophy of science~independent lines of evidence converge on common explanation;theory accommodates distinct classes of observed facts~function=assess convergence of independent evidence
pessimistic meta induction~~philosophy of science~past successful theories later rejected;historical failure challenges inference from current success to truth~function=evaluate historical argument against realism
no miracles argument~~philosophy of science~success of mature theories taken as reason to believe approximate truth;otherwise predictive success regarded as surprising~function=articulate realist explanation of success
empirical equivalence of theories~~philosophy of science~distinct theories agree on all specified observable predictions;empirical outcomes cannot distinguish them within stated domain~function=identify observational equivalence
internal consistency of theory~~philosophy of science~theory commitments do not imply contradiction;logical coherence differs from empirical truth~function=assess compatibility of theoretical statements
research programme protective belt~~philosophy of science~auxiliary hypotheses modified around relatively stable hard core;adjustments assessed by progressive or degenerating problem shifts~function=describe adaptation of theoretical research programmes
"""),())
infer=G.infer
