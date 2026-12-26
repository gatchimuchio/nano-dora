# SPDX-License-Identifier: Apache-2.0
"""Typed measure theory concept definitions and properties."""
from mmlu_r30s_common import make_graph
G=make_graph("measure_integration_convergence_r37", """
measure almost everywhere convergence^^measure theory concept^sequence converges pointwise outside null set;permits exceptional points of zero measure^characteristic=sequence converges pointwise outside null set;function=permits exceptional points of zero measure
measure convergence in measure^^measure theory concept^measure of points with error exceeding given positive tolerance tends to zero;captures probabilistic style convergence of measurable functions^characteristic=measure of points with error exceeding given positive tolerance tends to zero;function=captures probabilistic style convergence of measurable functions
measure Lp convergence^^measure theory concept^integral of absolute difference to power p tends to zero for p positive;quantifies integrated error decay^characteristic=integral of absolute difference to power p tends to zero for p positive;function=quantifies integrated error decay
measure absolute continuity of measure^^measure theory concept^null sets of reference measure also null for dependent measure;supports representation via Radon Nikodym derivative under conditions^characteristic=null sets of reference measure also null for dependent measure;function=supports representation via Radon Nikodym derivative under conditions
measure counting measure^^measure theory concept^measure of subset is number of its elements with infinity allowed;generalizes counting to measure framework^characteristic=measure of subset is number of its elements with infinity allowed;function=generalizes counting to measure framework
measure Dirac measure^^measure theory concept^unit mass concentrated at designated point;integrates functions by evaluating at that point^characteristic=unit mass concentrated at designated point;function=integrates functions by evaluating at that point
""")
infer=G.infer
