# SPDX-License-Identifier: Apache-2.0
"""Typed laser physics concept definitions and properties."""
from mmlu_r30s_common import make_graph
G=make_graph("laser_optical_resonator_modes_r37", """
laser population inversion^^laser physics concept^upper laser transition state population exceeds relevant lower state population with degeneracy considerations;enables net stimulated emission gain^characteristic=upper laser transition state population exceeds relevant lower state population with degeneracy considerations;function=enables net stimulated emission gain
laser gain saturation^^laser physics concept^incremental amplification decreases as intracavity optical intensity rises;limits growth of oscillating field^characteristic=incremental amplification decreases as intracavity optical intensity rises;function=limits growth of oscillating field
laser oscillation threshold^^laser physics concept^round trip optical gain balances total losses;marks onset of sustained laser oscillation^characteristic=round trip optical gain balances total losses;function=marks onset of sustained laser oscillation
laser longitudinal mode^^laser physics concept^allowed resonance satisfying cavity round trip phase condition;determines discrete optical frequencies^characteristic=allowed resonance satisfying cavity round trip phase condition;function=determines discrete optical frequencies
laser transverse mode^^laser physics concept^spatial field distribution satisfying lateral resonator boundary conditions;determines beam profile and diffraction behavior^characteristic=spatial field distribution satisfying lateral resonator boundary conditions;function=determines beam profile and diffraction behavior
laser free spectral range^^laser physics concept^frequency separation of adjacent longitudinal resonances;reflects cavity optical round trip time^characteristic=frequency separation of adjacent longitudinal resonances;function=reflects cavity optical round trip time
laser resonator finesse^^laser physics concept^ratio of resonance spacing to resonance linewidth;quantifies spectral selectivity^characteristic=ratio of resonance spacing to resonance linewidth;function=quantifies spectral selectivity
laser cavity quality factor^^laser physics concept^ratio of stored energy to energy loss per optical radian;measures resonator energy retention^characteristic=ratio of stored energy to energy loss per optical radian;function=measures resonator energy retention
laser output coupler^^laser physics concept^partially transmitting resonator mirror;extracts optical power from intracavity field^characteristic=partially transmitting resonator mirror;function=extracts optical power from intracavity field
laser intracavity etalon^^laser physics concept^parallel interface resonant element inside cavity;provides frequency dependent mode selection^characteristic=parallel interface resonant element inside cavity;function=provides frequency dependent mode selection
""")
infer=G.infer
