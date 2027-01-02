# SPDX-License-Identifier: Apache-2.0
"""Independent original synthetic model fixtures; never benchmark inputs."""
from pathlib import Path
import sys,unittest
from fractions import Fraction as F
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_r46_quantitative_catalog import MODELS
from mmlu_r45_quantitative_core import catalog,compile_expr
from mmlu_r46_inverse_core import inverse,solve_expr
from mmlu_r46_quantitative_inverse import infer
from mmlu_r46_quantitative_network import infer as network,derive

def role_name(m,k):return m.family.roles[k].names.split("|")[0]
def observation(m,k,v):return role_name(m,k)+" "+str(v)
def stage(name,m,vals):
    body=", ".join(observation(m,k,v) for k,v in vals.items())
    return "Stage "+name+" uses "+m.scope+(" with "+body if body else "")
def value_options(v):return (str(v),str(v+abs(v)+101))
def mkmodel(expression,guard="True",domain="a"):
    return catalog((("synthetic","independent synthetic constraint",
        "unknown value@"+domain,"observed value@a",expression,guard,"2","4"),))[0]
def qinv(m,k,vals):
    return "A "+m.scope+" has "+", ".join(observation(m,x,v) for x,v in vals.items())+". What is the "+role_name(m,k)+"?"

class InverseNetwork(unittest.TestCase):
    def test_full_catalog_independent_sampling(self):
        count=0;models=set()
        for m in MODELS:
            for k in m.inputs:
                vals=dict(zip(m.inputs,m.sample));expected=vals.pop(k);vals["out"]=m.expected
                got=inverse(m,k,vals)
                if got is None:continue
                with self.subTest(name=m.name,field=k):
                    self.assertEqual(got,expected)
                    count+=1;models.add(m.name)
        self.assertGreaterEqual(count,1400)
        self.assertGreaterEqual(len(models),580)
    def test_nonunique_and_invalid(self):
        cases=(
            ("a*a","True","a",4,None),("a*a","True","p",4,F(2)),
            ("a*a","True","a",2,None),("a/a","a!=0","a",1,None),
            ("1/a","True","a",0,None),("a**4","True","p",16,F(2)),
            ("(a-1)/(a-1)","True","p",1,None),
            ("abs(a)","True","a",2,None),("abs(a)","True","n",2,F(2)),
            ("sqrt(a)","True","n",2,F(4)),
            ("min(a,10)","True","a",10,None),("min(a,10)","True","a",5,F(5)),
            ("max(a,10)","True","a",12,F(12)),("a**3","True","a",-8,F(-2)),
            ("1/(a-2)","True","a",2,F(5,2)),
            ("2**a","True","z",1024,F(10)),
            ("2**a","True","z",1000,None),
            ("a**50","True","p",2**50,F(2)),
            ("a if a>=0 else -a","True","a",3,None),
            ("a if a>=0 else 2*a","True","a",-4,F(-2)),
            ("a if a>=0 else 0","True","a",0,None),
            ("a*a","a<2","p",4,None),("a*a","True","z",F(9,4),None),
            ("log2(a)","True","p",3,F(8)),("log10(a)","True","p",2,F(100)),
            ("a+(a-1)/(a-1)","True","a",2,None),
        )
        for formula,guard,domain,target,want in cases:
            with self.subTest(formula=formula,target=target):
                self.assertEqual(inverse(mkmodel(formula,guard,domain),"a",{"out":F(target)}),want)
    def test_cross_domain_network(self):
        q=("Stage firm uses gross profit margin using net sales with gross profit 240. "
           "Stage accounts uses net income margin using net sales with net income 80, net profit margin 0.1. "
           "The net sales of stage firm equals the net sales of stage accounts. "
           "What is the gross profit margin of stage firm?")
        c=("0.3","0.4");p=network(q,c)
        self.assertIsNotNone(p);self.assertEqual(p[0],0)
        self.assertEqual(network(q,c[::-1]),(1,*p[1:]))
        self.assertIsNone(network(q,(c[0],c[0])))
        self.assertIsNone(network(q.replace("gross profit 240","gross profit 240, net sales 700"),c))
        self.assertIsNone(network(q.replace("net income 80, ",""),c))
        self.assertIsNone(network(q.replace("net sales of stage accounts","net profit margin of stage accounts"),c))
    def test_multi_stage_forward_backward(self):
        q=("Stage a uses gross profit margin using net sales with gross profit 240. "
           "Stage b uses net income margin using net sales with net income 80. "
           "Stage c uses operating income margin using net sales with operating income 90, operating margin 0.15. "
           "The net sales of stage a equals the net sales of stage b. "
           "The net sales of stage b equals the net sales of stage c. "
           "What is the gross profit margin of stage a?")
        c=("0.4","0.5");p=network(q,c)
        self.assertIsNotNone(p);self.assertEqual(p[0],0)
        self.assertEqual(network(q,c[::-1]),(1,*p[1:]))
    def test_simultaneous_affine_network(self):
        q=("Stage margin uses gross profit margin using net sales with gross profit margin 0.3. "
           "Stage ledger uses merchandising gross profit identity with cost of goods sold 140. "
           "The gross profit of stage margin equals the gross profit of stage ledger. "
           "The net sales of stage margin equals the net sales of stage ledger. "
           "What is the net sales of stage margin?")
        p=network(q,("200","300"))
        self.assertIsNotNone(p);self.assertEqual(p[0],0)
        self.assertIn("simultaneous affine relation",p[2])
        self.assertEqual(network(q,("300","200")),(1,*p[1:]))
        self.assertIsNone(network(q.replace("0.3","1"),("200","300")))
        self.assertIsNone(network(q.replace("cost of goods sold 140","cost of goods sold 0"),("0","300")))
        self.assertIsNone(network(q.replace("The net sales of stage margin equals the net sales of stage ledger. ",""),("200","300")))
        for cost,margin,expected in ((80,F(1,5),100),(300,F(2,5),500),(120,F(1,4),160),(25,F(3,4),100)):
            x=q.replace("0.3",str(margin)).replace("140",str(cost))
            p=network(x,(str(expected),str(expected+100)))
            self.assertIsNotNone(p,(x,expected));self.assertEqual(p[0],0)
    def test_affine_partial_and_inconsistent(self):
        from mmlu_r46_affine_network import eliminate
        a,b,c=("m","a"),("m","b"),("m","c")
        self.assertEqual(eliminate([({a:F(1),b:F(1)},F(5)),({a:F(1),b:F(-1)},F(1))],{a,b,c}),{a:F(3),b:F(2)})
        with self.assertRaises(ValueError):
            eliminate([({a:F(1)},F(2)),({a:F(1)},F(3))],{a,b})

    def test_linked_catalog_witnesses(self):
        sources=defaultdict(list);inputs=defaultdict(list)
        for m in MODELS:
            if m.value(dict(zip(m.inputs,m.sample)))!=m.expected:continue
            r=m.family.roles["out"];sources[(r.names,r.unit,m.expected)].append(m)
            for k,v in zip(m.inputs,m.sample):
                r=m.family.roles[k];inputs[(r.names,r.unit,v)].append((m,k))
        tested=0
        for key,src in sources.items():
            for a in src:
                for b,k in inputs[key]:
                    if a==b or a.scope==b.scope:continue
                    am=dict(zip(a.inputs,a.sample));bm=dict(zip(b.inputs,b.sample));bm.pop(k)
                    m={"left":a,"right":b}
                    obs={**{("left",x):v for x,v in am.items()},**{("right",x):v for x,v in bm.items()}}
                    result,trace=derive(m,obs,[(("left","out"),("right",k))],("right","out"))
                    self.assertEqual(result,b.expected);tested+=1
        self.assertGreaterEqual(tested,20)
    def test_multi_stage_chained_model_family(self):
        ids={m.name:m for m in MODELS}
        a,b,c=ids["probability_to_odds"],ids["odds_to_probability"],ids["joint_from_conditional"]
        # Explicit two-way odds conversion, then an independent event law.
        r=F(1,4)
        # Use actual declared role names; a and b are inverse laws, not a
        # copied answer table. The final stage quantity is independently 1/8.
        q=". ".join((
            stage("first",a,{a.inputs[0]:r}),
            stage("second",b,{}),
            stage("third",c,{c.inputs[1]:F(1,2)}),
            "The "+role_name(a,"out")+" of stage first equals the "+role_name(b,b.inputs[0])+" of stage second",
            "The "+role_name(b,"out")+" of stage second equals the "+role_name(c,c.inputs[0])+" of stage third",
            "What is the "+role_name(c,"out")+" of stage third?",
        ))
        p=network(q,("1/8","1/2"))
        self.assertIsNotNone(p);self.assertEqual(p[0],0)
        self.assertEqual(network(q,("1/2","1/8")),(1,*p[1:]))

# Frozen capability inventory. Expected values remain the independently
# authored R45 fixtures; failure on any one route cannot delete its test.
WITNESS_ROUTES = """
gross_profit_margin:ab
operating_margin:ab
net_profit_margin:ab
quick_ratio:abcd
working_capital:ab
cash_ratio:ab
equity_ratio:ab
debt_equity:ab
net_debt:ab
interest_coverage_ebit:ab
asset_return:ab
equity_return:ab
dupont_three_factor:abc
basic_eps:abc
book_equity_per_share:ab
price_sales_per_share:ab
price_earnings:ab
dividend_yield_share:ab
payout_ratio:ab
retention_ratio:ab
period_holding_return:abc
annual_effective_nominal:a
discount_factor_period:ab
compound_future_value:abc
simple_interest_amount:abc
simple_discount_value:abc
ordinary_annuity_future:abc
ordinary_annuity_present:abc
annuity_due_future:abc
annuity_due_present:abc
level_perpetuity:ab
growth_perpetuity:abc
discounted_two_cashflows:abc
profitability_index:ab
payback_uniform:ab
accounting_return:ab
asset_sale_gain:abc
double_declining_single:ab
sum_year_digits_first:ab
amortized_loan_interest:ab
amortized_loan_principal:ab
amortized_loan_remaining:ab
weighted_average_inventory:abcd
fifo_two_layers_cost:bd
lifo_two_layers_cost:d
cost_goods_manufactured:abcde
cost_goods_sold_flow:abc
gross_profit_identity:ab
contribution_margin_ratio:ab
break_even_sales_revenue:ab
margin_safety_cash:ab
margin_safety_fraction:ab
operating_profit_volume:abcd
sales_volume_profit_diff:ab
variable_overhead_spending:abc
variable_overhead_efficiency:abc
fixed_overhead_budget_variance:ab
overhead_application:ab
over_under_overhead:ab
activity_cost_rate:ab
joint_cost_allocation:abc
net_realizable_joint:ab
collection_budget:abcd
production_budget:abc
materials_purchase_budget:abc
direct_labor_budget:abc
cash_sales_tax:ab
sequential_discount:abc
markup_cost:ab
target_margin_price:ab
volume_weighted_average_price:abcd
portfolio_expected_return:abc
portfolio_variance_two:abcd
cov_from_correlation:abc
sharpe_ratio:abc
treynor_ratio:abc
information_ratio:abc
bond_zero_coupon:abc
one_period_forward:ab
breakeven_inflation:ab
capital_weight_debt:ab
wacc_after_tax:abcd
levered_beta:abc
unlevered_beta:abc
equity_value_from_ev:ab
ev_ebitda:ab
economic_profit:abc
accounting_profit:ab
average_total_cost:ab
average_variable_cost:ab
average_fixed_cost:ab
discrete_marginal_cost:abcd
discrete_marginal_revenue:abcd
market_equilibrium_linear:abcd
market_equilibrium_quantity:abcd
consumer_surplus_triangle:abc
producer_surplus_triangle:abc
consumer_surplus_rectangle:abc
cross_price_elasticity:ab
income_elasticity:ab
budget_constraint_bundle:abcd
opportunity_cost_trade:ab
marginal_propensity_consume:ab
keynesian_spending_multiplier:a
tax_multiplier_simple:a
open_economy_multiplier:abc
gdp_expenditure_identity:abcde
national_income_disposable:ab
private_saving:ab
public_saving:ab
real_output_deflation:ab
inflation_rate_index:ab
real_wage_index:ab
unemployment_count:ab
labor_productivity:ab
growth_accounting_solow:abcd
debt_gdp_ratio:ab
primary_balance:ab
debt_interest_simple:ab
effective_average_tax:ab
two_bracket_tax:cd
progressive_marginal_two:d
subsidy_budget:ab
tariff_revenue:ab
balance_trade:ab
current_account_simple:abcd
market_concentration_cr4:abcd
hhi_four_firms:abcd
lerner_index:ab
price_elastic_markup:a
poverty_gap_simple:abc
population_growth_simple:abcde
net_migration_rate:abc
crude_birth_rate:ab
crude_death_rate:ab
sex_ratio_population:ab
population_variance_sufficient:c
sample_variance_sufficient:c
sample_sd_sufficient:c
sample_cov_sufficient:bcd
population_cov_sufficient:bcd
pearson_cov_sd:abc
pearson_sums:def
least_squares_slope_cov:ab
least_squares_intercept:abc
linear_fitted_outcome:abc
linear_residual:ab
r_squared_sums:ab
adjusted_r_squared:abc
simple_regression_f:ab
regression_f_general:abcd
regression_t_slope:ab
anova_oneway_f:abcd
anova_eta_squared:ab
anova_omega_squared:abcd
cohen_d_independent:abc
hedges_g_approx:ab
paired_t_summary:abc
independent_t_pooled:abcde
welch_t_means:abcdef
one_sample_t:abcd
one_sample_z:abcd
one_proportion_z:ac
two_mean_se:abcd
confidence_mean_lower:abc
confidence_mean_upper:abc
poisson_mean_count:ab
poisson_zero:a
exponential_variance:a
gamma_mean:ab
gamma_variance:ab
beta_distribution_mean:ab
uniform_continuous_mean:ab
uniform_continuous_variance:ab
uniform_interval_mass:abcd
discrete_uniform_mean:ab
discrete_uniform_variance:ab
geometric_variance:a
negative_binomial_trial_mean:ab
negative_binomial_trial_variance:ab
binomial_distribution_variance:ab
hypergeom_mean:abc
normal_linear_mean:abc
normal_linear_variance:a
sum_correlated_variance:abc
difference_correlated_variance:abc
mean_independent_identical_variance:ab
product_independent_mean:ab
covariance_correlation_slope:ab
chebyshev_lower_bound:a
markov_upper_bound:ab
cantelli_upper_bound:ab
bayes_factor_ratio:ab
posterior_odds_update:ab
probability_to_odds:a
odds_to_probability:a
independent_two_joint:ab
independent_two_union:ab
joint_from_conditional:ab
exclusive_three_union:abc
total_probability_three:abcdef
fréchet_joint_lower:ab
frechet_joint_upper:b
two_events_symmetric_difference:abc
independent_failures_series:ab
independent_failures_parallel:ab
two_offer_expectation:abc
two_offer_variance:a
expected_information_gain:ab
mutual_information_entropies:abc
conditional_entropy:ab
inverse_logit:a
likelihood_two_independent_obs:ab
aic_likelihood:ab
bic_likelihood:b
aicc_small_sample:abc
predictive_risk_square:abc
root_mean_square_error:ab
mean_absolute_error:ab
mean_percentage_error:ab
mae_normalized_range:abc
specificity_complement:a
sensitivity_complement:a
precision_positive_count:ab
negative_predictive_count:ab
classification_accuracy_counts:abcd
classification_error_counts:abcd
specificity_counts:ab
recall_positive_counts:ab
positive_likelihood_ratio:ab
negative_likelihood_ratio:ab
prevalence_counts:ab
false_discovery_rate:ab
false_omission_rate:ab
cohen_kappa_summary:ab
agreement_chance_two:a
item_total_corrected:ab
test_true_variance:ab
test_error_variance:ab
spearman_brown_length:ab
test_length_required:ab
standardized_gap:abc
percentile_midrank:abc
signal_detection_likelihood:ab
probit_dprime_supplied:ab
response_criterion_supplied:ab
weber_fraction:ab
fechner_intensity_diff:ab
stevens_power_ratio:abc
learning_curve_power:ac
reaction_time_log:c
learning_gain_absolute:ab
grade_weight_two:abc
grade_needed_weight:abc
participation_attendance:ab
student_teacher_ratio:ab
cohort_completion_rate:ab
retention_cohort_rate:ab
dropout_cohort_rate:ab
reaction_time_difference:ab
attrition_bias_rate:ab
intention_to_treat_event:ab
per_protocol_event:ab
standardized_mortality_ratio:ab
direct_standardization_two:abc
case_control_exposure_odds:ab
case_control_control_odds:ab
prevented_fraction_exposure:a
aggregate_relative_risk_reduction:ab
aggregate_absolute_rate_reduction:ab
person_time_total:abcd
incidence_risk_closed:ab
attack_rate_educational:ab
survival_interval:ab
kaplan_meier_two:abcd
hazard_constant_survival:a
hazard_constant_cumulative:ab
incidence_rate_difference:ab
microprocessor_cpi_weighted:abc
cpu_execution_seconds:abc
cpu_clock_period:a
instructions_per_second:ab
execution_speedup:ab
speedup_amdahl:ab
amdahl_infinite:a
parallel_efficiency:ab
gustafson_scaled:ab
mips_throughput:ab
pipeline_time_fixed:abc
pipeline_sequential_compare:ab
pipeline_stalls:abc
branch_penalty:abc
cache_hit_time_amat:abc
two_level_amat:abcde
cache_set_count:abc
cache_tag_bits_sets:abc
addressable_memory_bytes:a
word_address_conversion:ab
page_offset_bits:a
internal_fragment_paged:ab
page_table_byte_size:ab
tlb_effective_access:abc
disk_rotation_latency:a
disk_transfer_seconds:ab
disk_access_time:abc
raid5_usable:ab
raid0_usable:ab
raid1_min:a
storage_overhead_fraction:ab
compression_ratio:ab
compression_savings:ab
packet_propagation:ab
network_total_delay:abcd
network_protocol_bytes:abc
network_goodput:ab
network_loss_fraction:ab
ethernet_utilization_simple:ab
shannon_awgn_capacity:b
nyquist_noiseless:b
symbol_rate_data:ab
snr_db:ab
gain_power_db:ab
gain_voltage_db:ab
signal_quantization_levels:a
quantization_step:ab
adc_ideal_snr:a
jpeg_pixel_ratio:abcd
video_raw_bitrate:abcd
video_duration_storage:ab
audio_storage_seconds:abcd
bit_rate_net_coding:ab
replication_storage:ab
distributed_shard_capacity:ab
throughput_parallel_workers:ab
bottleneck_two_serial:b
latency_serial_stages:ab
parallel_completion_latency:b
parallel_response_first:a
mm1_utilization:ab
mm1_wait_system:ab
mm1_wait_queue:ab
mm1_length_system:ab
mm1_length_queue:ab
mm1_empty:ab
mm1_exact_n:c
mmc_offered_load:abc
batch_process_capacity:abc
batch_setup_per_unit:ab
batch_total_time:abc
line_balance_efficiency:abc
line_balance_delay:abc
labor_utilization_cost:ab
schedule_variance_value:ab
cost_variance_value:ab
earned_value_completion_cpi:ab
earned_value_variance_completion:ab
tcpi_budget_target:abc
pert_expectation:abc
pert_variance:ab
critical_path_slack:ab
activity_finish_time:ab
average_inventory_cycle:a
annual_order_cost:abc
annual_holding_cost:ab
economic_order_quantity:abc
economic_production_quantity:bcd
newsvendor_critical_fraction:ab
periodic_stock_order:ab
inventory_position:abc
service_level_fill_rate:ab
utilization_availability:ab
series_component_availability:ab
parallel_component_availability:ab
failure_rate_empirical:ab
repair_rate_empirical:ab
mean_cycle_failure:ab
mean_repair_time_observed:ab
process_rolled_yield_three:abc
process_defect_fraction:ab
process_yield_from_defects:ab
acceptance_sample_fraction:ab
weighted_duration:abcd
throughput_cost_per_unit:ab
rework_cost_expected:abc
weighted_resource_score:abc
payoff_expected_value:abcdef
decision_expected_opportunity_loss:abcdef
perfect_info_value:ab
minimax_regret_two:b
hurwicz_criterion:abc
laplace_criterion_two:ab
laplace_criterion_three:abc
power_set_count:a
proper_subset_count:a
nonempty_subset_count:a
cartesian_product_count:ab
function_count_finite:ab
surjection_two_codomain:a
ordered_repetition:ab
linear_search_average:a
naive_pair_compare_count:a
merge_sorted_max_comparisons:ab
binary_full_tree_edges:a
kary_complete_level:ab
kary_perfect_tree_nodes:b
hash_load_factor:ab
linear_hash_probe_bound:a
linear_hash_unsuccessful:a
hash_uniform_collision_count:ab
database_cartesian_rows:ab
database_selectivity:ab
database_join_fk_count:a
bplus_tree_level_bound:ab
sequential_io_time:ab
relational_projection_reduction:ab
rounding_half_unit_bound:a
two_step_euler:abc
forward_difference:abc
centered_difference:abc
second_difference:abcd
rectangular_midpoint:ab
bisection_midpoint:ab
bisection_interval_length:ab
quadratic_discriminant:ac
quadratic_vieta_sum:ab
quadratic_vieta_product:ac
quadratic_vertex_x:ab
quadratic_vertex_y:ac
triangle_area_base:ab
triangle_semiperimeter:abc
triangle_inradius:ab
triangle_circumradius:abcd
regular_polygon_angle:a
regular_polygon_exterior:a
polygon_diagonal_count:a
polygon_angle_sum:a
regular_polygon_area_apothem:ab
trapezoid_area:abc
rhombus_diagonals_area:ab
parallelogram_area:ab
ellipse_eccentricity:ab
pyramid_volume:ab
prism_volume:ab
cuboid_surface:abc
similar_area_ratio:a
similar_volume_ratio:a
arithmetic_nth_term:abc
geometric_nth_term:ac
geometric_infinite_sum:ab
arithmetic_sum_endpoints:abc
arithmetic_mean_endpoints:ab
complex_multiply_real:abcd
complex_multiply_imag:abcd
complex_divide_real:ab
complex_divide_imag:ab
vector_projection_parameter:ab
angle_cosine_vectors:abc
unit_conversion_linear:ab
temperature_c_to_f:a
temperature_f_to_c:a
temperature_c_to_k:a
legacy44_business_operating_leverage:abc
legacy44_cash_conversion_cycle:abc
legacy44_operating_cycle:ab
legacy44_receivables_turnover:ab
legacy44_payables_turnover:ab
legacy44_inventory_turnover:ab
legacy44_fixed_asset_turnover:ab
legacy44_cash_interest_coverage:ab
legacy44_gross_margin_return_inventory:ab
legacy44_price_book_equity:ab
legacy44_enterprise_value_sales:ab
legacy44_retention_growth:ab
legacy44_dividend_coverage:ab
legacy44_discounted_payoff:abc
legacy44_annualized_growth:ab
legacy44_effective_discount:ab
legacy44_nominal_to_real_rate:ab
legacy44_bond_current_yield:ab
legacy44_portfolio_beta_two:abc
legacy44_bond_duration_dollar:abc
legacy44_investment_alpha:abcd
legacy44_straight_line_book:abcd
legacy44_units_production_depreciation:abc
legacy44_inventory_gross_profit:abc
legacy44_cash_budget_deficit:abcd
legacy44_relevant_cost_make_buy:abc
legacy44_sales_mix_margin:abc
legacy44_material_price_variance:abc
legacy44_material_quantity_variance:abc
legacy44_labor_rate_variance:abc
legacy44_labor_efficiency_variance:abc
legacy44_economic_value_added:abc
legacy44_tax_shield_interest:ab
legacy44_capital_recovery:ac
legacy44_tax_incidence_elasticities:ab
legacy44_laspeyres_two:abcdef
legacy44_paasche_two:abcdef
legacy44_marginal_revenue_linear:abc
legacy44_monopoly_optimum_linear:abc
legacy44_cournot_symmetric:abc
legacy44_deadweight_linear_tax:ab
legacy44_gdp_deflator:ab
legacy44_unemployment_rate:ab
legacy44_participation_rate:ab
legacy44_dependency_ratio:ab
legacy44_terms_trade:ab
legacy44_real_exchange_rate:abc
legacy44_money_velocity:ab
legacy44_money_multiplier_cash:abc
legacy44_structural_balance:ab
legacy44_effective_protection:abc
legacy44_direct_cache_tag:abc
legacy44_page_table_bits:ab
legacy44_page_table_entries:a
legacy44_disk_capacity_raw:abcd
legacy44_raid_mirror_pairs:ab
legacy44_raid6_capacity:ab
legacy44_packet_serialization:ab
legacy44_bdp:ab
legacy44_framing_efficiency:ab
legacy44_scan_disk:ab
legacy44_binary_tree_perfect_nodes:a
legacy44_binary_tree_leaves:a
legacy44_full_binary_leaf_count:a
legacy44_complete_undirected_graph:a
legacy44_complete_directed_graph:a
legacy44_simple_bipartite_capacity:ab
legacy44_directed_graph_degree:ab
legacy44_hamming_bound:ab
legacy44_two_complement_count:a
legacy44_two_complement_max:a
legacy44_bitmap_storage:abc
legacy44_pcm_bitrate:abc
legacy44_uniform_symbol_entropy:a
legacy44_array_row_major:abcde
legacy44_array_column_major:abcde
legacy44_sample_cv:ab
legacy44_pooled_mean:abcd
legacy44_weighted_mean_two:abcd
legacy44_pooled_sample_variance:abcd
legacy44_paired_change:abc
legacy44_z_to_scale:abc
legacy44_point_biserial:abc
legacy44_standard_error_prop:b
legacy44_standard_error_mean:ab
legacy44_design_effect_cluster:ab
legacy44_effective_cluster_n:ab
legacy44_risk_ratio_aggregate:abcd
legacy44_risk_difference_aggregate:abcd
legacy44_incidence_density_aggregate:ab
legacy44_case_fatality_aggregate:ab
legacy44_attributable_fraction:a
legacy44_population_attrib_fraction:ab
legacy44_test_parallel_sensitivity:ab
legacy44_test_serial_specificity:ab
legacy44_posterior_ppv:abc
legacy44_posterior_npv:abc
legacy44_brier_two:abcd
legacy44_balanced_accuracy:ab
legacy44_harmonic_f1:ab
legacy44_jaccard_binary:abc
legacy44_dice_binary:abc
legacy44_item_difficulty_binary:ab
legacy44_item_discrimination:abc
legacy44_split_half_reliability:a
legacy44_measurement_sem:ab
legacy44_cronbach_alpha_average:ab
legacy44_gain_normalized:abc
legacy44_odds_ratio_aggregate:abcd
legacy44_takt_time:ab
legacy44_oee:abc
legacy44_cycle_yield:ab
legacy44_reorder_point:abc
legacy44_resource_utilization:ab
legacy44_unit_equivalent_output:abc
legacy44_schedule_performance:ab
legacy44_cost_performance:ab
legacy44_estimate_completion:abc
legacy44_process_cp:abc
legacy44_process_cpk:bd
legacy44_defects_per_million:abc
legacy44_weighted_defect_loss:abcd
legacy44_expected_regret_binary:abc
legacy44_geometric_series_finite:ac
legacy44_arithmetic_series:abc
legacy44_harmonic_mean_two:ab
legacy44_negative_binomial_wait:a
legacy44_inclusion_exclusion_three:abcdefg
legacy44_bayes_two_hypotheses:abc
legacy44_two_state_transition:abc
legacy44_stationary_two_state:ab
legacy44_triangle_law_cosines:c
legacy44_section_point_x:abc
legacy44_trapezoidal_integral_two:abcd
legacy44_simpson_integral_three:abcde
legacy44_newton_single:abc
legacy44_linear_interpolate:abcde
legacy44_determinant_2x2:abcd
legacy44_trace_2x2:ab
legacy44_cross_product_z:abcd
legacy44_dot_product_two:abcd
legacy44_slope_two_points:abcd
""".strip().splitlines()

def attach():
    count=0
    models={m.name:m for m in MODELS}
    for row in WITNESS_ROUTES:
        name,ks=row.split(":")
        m=models[name]
        for k in ks:
            vals=dict(zip(m.inputs,m.sample));wanted=vals.pop(k);vals["out"]=m.expected
            q,c=qinv(m,k,vals),value_options(wanted)
            def case(self,m=m,k=k,q=q,c=c,wanted=wanted,vals=vals):
                self.assertEqual(inverse(m,k,vals),wanted)
                p=infer(q,c)
                self.assertIsNotNone(p);self.assertEqual(p[0],0)
                self.assertEqual(p[3],str(wanted))
                self.assertEqual(infer(q,c[::-1]),(1,*p[1:]))
                self.assertIsNone(infer(q,(c[0],c[0])))
                self.assertIsNone(infer(q,(c[1],str(wanted+abs(wanted)+102))))
            setattr(InverseNetwork,"test_route_"+m.name+"_"+k,case);count+=1
    if count!=1435:raise AssertionError(("frozen natural route coverage",count))
    return count
ROUTES=attach()

if __name__=="__main__":unittest.main()
