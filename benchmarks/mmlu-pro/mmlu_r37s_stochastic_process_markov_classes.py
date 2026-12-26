# SPDX-License-Identifier: Apache-2.0
"""Typed stochastic process concept definitions and properties."""
from mmlu_r30s_common import make_graph
G=make_graph("stochastic_process_markov_classes_r37", """
Markov communicating states^^stochastic process concept^each state can reach other with positive probability in some number of steps;defines equivalence class of states^characteristic=each state can reach other with positive probability in some number of steps;function=defines equivalence class of states
Markov closed communicating class^^stochastic process concept^states within class cannot transition outside with positive probability;retains process that enters class^characteristic=states within class cannot transition outside with positive probability;function=retains process that enters class
Markov irreducible chain^^stochastic process concept^all states belong to single communicating class;allows positive probability reachability between every state pair^characteristic=all states belong to single communicating class;function=allows positive probability reachability between every state pair
Markov transient state^^stochastic process concept^probability of ever returning after departure is below one;expected number of visits is finite^characteristic=probability of ever returning after departure is below one;function=expected number of visits is finite
Markov recurrent state^^stochastic process concept^eventual return probability equals one;ensures return occurs almost surely from same state^characteristic=eventual return probability equals one;function=ensures return occurs almost surely from same state
Markov positive recurrent state^^stochastic process concept^recurrent state has finite expected return time;supports normalized stationary mass in irreducible setting^characteristic=recurrent state has finite expected return time;function=supports normalized stationary mass in irreducible setting
Markov null recurrent state^^stochastic process concept^recurrent state has infinite expected return time;permits almost sure return despite absence of finite mean return^characteristic=recurrent state has infinite expected return time;function=permits almost sure return despite absence of finite mean return
Markov state period^^stochastic process concept^greatest common divisor of positive return step counts;characterizes cyclic return constraint^characteristic=greatest common divisor of positive return step counts;function=characterizes cyclic return constraint
Markov aperiodic state^^stochastic process concept^state period equals one;allows return times without common cycle divisor^characteristic=state period equals one;function=allows return times without common cycle divisor
Markov stationary distribution^^stochastic process concept^probability vector invariant under transition matrix;remains unchanged by Markov update^characteristic=probability vector invariant under transition matrix;function=remains unchanged by Markov update
""")
infer=G.infer
