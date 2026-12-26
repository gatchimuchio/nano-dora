# SPDX-License-Identifier: Apache-2.0
"""Independent classifications and distinguishing scientific observations."""
from mmlu_r30s_common import make_graph
G=make_graph("igneous_metamorphic_rocks_r32","""
granite^^rock^classification as felsic intrusive;coarse quartz and alkali feldspar rich rock^characteristic=classification as felsic intrusive;characteristic=coarse quartz and alkali feldspar rich rock
rhyolite^^rock^classification as felsic extrusive;fine grained volcanic equivalent of granite^characteristic=classification as felsic extrusive;characteristic=fine grained volcanic equivalent of granite
granodiorite^^rock^classification as felsic intrusive;quartz bearing rock with plagioclase exceeding alkali feldspar^characteristic=classification as felsic intrusive;characteristic=quartz bearing rock with plagioclase exceeding alkali feldspar
dacite^^rock^classification as intermediate felsic extrusive;volcanic counterpart of granodiorite^characteristic=classification as intermediate felsic extrusive;characteristic=volcanic counterpart of granodiorite
diorite^^rock^classification as intermediate intrusive;coarse plagioclase and dark mineral assemblage^characteristic=classification as intermediate intrusive;characteristic=coarse plagioclase and dark mineral assemblage
andesite^^rock^classification as intermediate extrusive;fine grained composition typical of volcanic arcs^characteristic=classification as intermediate extrusive;characteristic=fine grained composition typical of volcanic arcs
gabbro^^rock^classification as mafic intrusive;coarse calcium plagioclase and pyroxene assemblage^characteristic=classification as mafic intrusive;characteristic=coarse calcium plagioclase and pyroxene assemblage
basalt^^rock^classification as mafic extrusive;fine grained rock dominant in oceanic upper crust^characteristic=classification as mafic extrusive;characteristic=fine grained rock dominant in oceanic upper crust
dolerite^diabase^rock^classification as mafic hypabyssal;medium grained rock commonly with ophitic texture^characteristic=classification as mafic hypabyssal;characteristic=medium grained rock commonly with ophitic texture
peridotite^^rock^classification as ultramafic intrusive;coarse olivine dominant rock^characteristic=classification as ultramafic intrusive;characteristic=coarse olivine dominant rock
dunite^^rock^classification as ultramafic intrusive;rock overwhelmingly composed of olivine^characteristic=classification as ultramafic intrusive;characteristic=rock overwhelmingly composed of olivine
harzburgite^^rock^classification as ultramafic intrusive;orthopyroxene and olivine rich mantle rock^characteristic=classification as ultramafic intrusive;characteristic=orthopyroxene and olivine rich mantle rock
lherzolite^^rock^classification as ultramafic intrusive;olivine with substantial ortho and clinopyroxene^characteristic=classification as ultramafic intrusive;characteristic=olivine with substantial ortho and clinopyroxene
pyroxenite^^rock^classification as ultramafic intrusive;rock dominated by pyroxenes^characteristic=classification as ultramafic intrusive;characteristic=rock dominated by pyroxenes
komatiite^^rock^classification as ultramafic extrusive;often preserves spinifex texture^characteristic=classification as ultramafic extrusive;characteristic=often preserves spinifex texture
obsidian^^rock^classification as volcanic glass;natural glass with conchoidal fracture^characteristic=classification as volcanic glass;characteristic=natural glass with conchoidal fracture
pumice^^rock^classification as vesicular volcanic rock;highly porous glass of low bulk density^characteristic=classification as vesicular volcanic rock;characteristic=highly porous glass of low bulk density
scoria^^rock^classification as vesicular volcanic rock;dark mafic or intermediate volcanic material^characteristic=classification as vesicular volcanic rock;characteristic=dark mafic or intermediate volcanic material
tuff^^rock^classification as pyroclastic rock;consolidated volcanic ash^characteristic=classification as pyroclastic rock;characteristic=consolidated volcanic ash
volcanic breccia^^rock^classification as pyroclastic rock;angular coarse volcanic fragments^characteristic=classification as pyroclastic rock;characteristic=angular coarse volcanic fragments
pegmatite^^rock^classification as igneous rock;exceptionally coarse crystal texture^characteristic=classification as igneous rock;characteristic=exceptionally coarse crystal texture
aplite^^rock^classification as igneous rock;fine grained light colored quartz feldspar intrusion^characteristic=classification as igneous rock;characteristic=fine grained light colored quartz feldspar intrusion
syenite^^rock^classification as alkaline intrusive;coarse alkali feldspar rich rock with minor quartz^characteristic=classification as alkaline intrusive;characteristic=coarse alkali feldspar rich rock with minor quartz
trachyte^^rock^classification as alkaline extrusive;volcanic equivalent of syenite^characteristic=classification as alkaline extrusive;characteristic=volcanic equivalent of syenite
phonolite^^rock^classification as alkaline extrusive;fine grained silica undersaturated feldspathoid rock^characteristic=classification as alkaline extrusive;characteristic=fine grained silica undersaturated feldspathoid rock
slate^^rock^classification as metamorphic rock;low grade fine grained rock with slaty cleavage^characteristic=classification as metamorphic rock;characteristic=low grade fine grained rock with slaty cleavage
phyllite^^rock^classification as metamorphic rock;fine mica sheen on foliation^characteristic=classification as metamorphic rock;characteristic=fine mica sheen on foliation
schist^^rock^classification as metamorphic rock;visible aligned platy mineral fabric^characteristic=classification as metamorphic rock;characteristic=visible aligned platy mineral fabric
gneiss^^rock^classification as metamorphic rock;coarse compositional light dark banding^characteristic=classification as metamorphic rock;characteristic=coarse compositional light dark banding
migmatite^^rock^classification as metamorphic rock;mixed igneous and metamorphic appearance after partial melting^characteristic=classification as metamorphic rock;characteristic=mixed igneous and metamorphic appearance after partial melting
marble^^rock^classification as metamorphic rock;recrystallized carbonate protolith^characteristic=classification as metamorphic rock;characteristic=recrystallized carbonate protolith
quartzite^^rock^classification as metamorphic rock;interlocking quartz grains from sandstone^characteristic=classification as metamorphic rock;characteristic=interlocking quartz grains from sandstone
hornfels^^rock^classification as metamorphic rock;fine grained nonfoliated contact metamorphic rock^characteristic=classification as metamorphic rock;characteristic=fine grained nonfoliated contact metamorphic rock
amphibolite^^rock^classification as metamorphic rock;hornblende and plagioclase rich assemblage^characteristic=classification as metamorphic rock;characteristic=hornblende and plagioclase rich assemblage
eclogite^^rock^classification as metamorphic rock;garnet and omphacite high pressure assemblage^characteristic=classification as metamorphic rock;characteristic=garnet and omphacite high pressure assemblage
blueschist^^rock^classification as metamorphic rock;blue sodic amphibole high pressure low temperature assemblage^characteristic=classification as metamorphic rock;characteristic=blue sodic amphibole high pressure low temperature assemblage
greenschist^^rock^classification as metamorphic rock;chlorite actinolite epidote assemblage^characteristic=classification as metamorphic rock;characteristic=chlorite actinolite epidote assemblage
serpentinite^^rock^classification as metamorphic rock;hydrated ultramafic rock dominated by serpentine^characteristic=classification as metamorphic rock;characteristic=hydrated ultramafic rock dominated by serpentine
skarn^^rock^classification as metamorphic rock;calc silicate metasomatic assemblage^characteristic=classification as metamorphic rock;characteristic=calc silicate metasomatic assemblage
sandstone^^rock^classification as sedimentary rock;sand sized cemented detrital grains^characteristic=classification as sedimentary rock;characteristic=sand sized cemented detrital grains
arkose^^rock^classification as sedimentary rock;feldspar rich sandstone^characteristic=classification as sedimentary rock;characteristic=feldspar rich sandstone
quartz arenite^^rock^classification as sedimentary rock;quartz dominated mature sandstone^characteristic=classification as sedimentary rock;characteristic=quartz dominated mature sandstone
greywacke^^rock^classification as sedimentary rock;poorly sorted matrix rich sandstone^characteristic=classification as sedimentary rock;characteristic=poorly sorted matrix rich sandstone
siltstone^^rock^classification as sedimentary rock;silt sized detrital grains^characteristic=classification as sedimentary rock;characteristic=silt sized detrital grains
mudstone^^rock^classification as sedimentary rock;fine silt and clay particles with limited fissility^characteristic=classification as sedimentary rock;characteristic=fine silt and clay particles with limited fissility
shale^^rock^classification as sedimentary rock;fine mud derived fissile laminations^characteristic=classification as sedimentary rock;characteristic=fine mud derived fissile laminations
limestone^^rock^classification as sedimentary rock;calcite dominated carbonate^characteristic=classification as sedimentary rock;characteristic=calcite dominated carbonate
dolostone^^rock^classification as sedimentary rock;dolomite dominated carbonate^characteristic=classification as sedimentary rock;characteristic=dolomite dominated carbonate
chalk^^rock^classification as sedimentary rock;soft porous calcareous microfossil rock^characteristic=classification as sedimentary rock;characteristic=soft porous calcareous microfossil rock
coquina^^rock^classification as sedimentary rock;cemented coarse broken shell fragments^characteristic=classification as sedimentary rock;characteristic=cemented coarse broken shell fragments
chert^^rock^classification as sedimentary rock;microcrystalline silica with conchoidal fracture^characteristic=classification as sedimentary rock;characteristic=microcrystalline silica with conchoidal fracture
diatomite^^rock^classification as sedimentary rock;porous siliceous diatom frustule deposit^characteristic=classification as sedimentary rock;characteristic=porous siliceous diatom frustule deposit
""")
infer=G.infer
