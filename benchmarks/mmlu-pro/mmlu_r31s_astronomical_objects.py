# SPDX-License-Identifier: Apache-2.0
"""Stellar evolution and observational classifications beyond basic astronomy."""
from mmlu_r30s_common import make_graph
G=make_graph("astronomical_objects_r31","""
protostar^^stellar stage^contracting object formed from molecular cloud;stable core hydrogen burning not established^precursor=molecular cloud
brown dwarf^^substellar object^mass below sustained ordinary hydrogen fusion threshold;may burn deuterium early in lifetime^characteristic=substellar mass
t tauri star^^stellar class^young low mass pre-main-sequence star;strong activity and circumstellar accretion common^characteristic=pre-main-sequence stage
red supergiant^^stellar class^evolved massive star with greatly expanded photosphere;cool surface and high luminosity^characteristic=large cool luminous star
asymptotic giant branch star^^stellar stage^evolved low or intermediate mass star;hydrogen and helium shell burning around inert core^characteristic=double shell burning
planetary nebula^^astronomical object^ionized shell expelled by evolved low mass star;hot exposed core illuminates envelope^precursor=evolved asymptotic giant branch star
cepheid variable^^variable star^radially pulsating luminous star;period correlates strongly with intrinsic luminosity^function=distance determination
rr lyrae variable^^variable star^old pulsating horizontal branch star;short periods and similar luminosities^function=distance determination
nova event^^stellar transient^surface thermonuclear runaway on accreting white dwarf;white dwarf remains after brightening typically^cause=accreted surface fuel ignition
accretion disk^^astronomical structure^orbiting matter gradually spirals inward;angular momentum transport allows accretion^characteristic=rotating inward material flow
stromgren sphere^^astronomical structure^ionized hydrogen region around hot star;photoionization balanced by recombination^cause=stellar ionizing ultraviolet radiation
reflection nebula^^nebula class^interstellar dust scatters nearby stellar light;spectrum dominated by reflected continuum^cause=starlight scattering
dark nebula^^nebula class^dense dust cloud obscures background stars;appears dark against brighter field^cause=light extinction
open star cluster^^stellar group^loose gravitationally associated stars;typically relatively young population in galaxy disk^characteristic=loose stellar cluster
globular cluster^^stellar group^dense nearly spherical star collection;predominantly old stellar populations^characteristic=compact old stellar population
elliptical galaxy^^galaxy class^smooth ellipsoidal light profile;little cold gas and generally old stars^characteristic=ellipsoidal morphology
spiral galaxy^^galaxy class^flattened rotating disk with spiral arms;central bulge and often active star formation^component=spiral arms
irregular galaxy^^galaxy class^lacks regular spiral or elliptical morphology;often uneven star forming regions^characteristic=irregular morphology
active galactic nucleus^^astronomical object^exceptionally luminous compact galaxy center;powered by accretion onto massive black hole^cause=black hole accretion
quasar^^astronomical object^extremely luminous active galactic nucleus;often observed at cosmological distances^characteristic=high nuclear luminosity
""")
infer=G.infer
