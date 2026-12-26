# SPDX-License-Identifier: Apache-2.0
"""Surface hydrology and geomorphological structures."""
from mmlu_r30s_common import make_graph
G=make_graph("hydrology_landforms_r31","""
watershed divide^^landscape structure^topographic boundary between basins;runoff flows in different directions on opposite sides^function=separate drainage basins
infiltration capacity^^hydrologic quantity^maximum rate soil absorbs incoming water;depends on saturation and surface conditions^unit=length per time
overland flow^^hydrologic process^water moves across land surface;occurs when infiltration or storage insufficient^characteristic=surface water movement
baseflow^^hydrologic flow component^groundwater contributes persistent stream discharge;continues between direct runoff events^source=groundwater
hydrograph^^hydrologic record^plots stream discharge versus time;shows response to precipitation or flow events^characteristic=discharge time series
aquifer recharge^^groundwater process^water enters saturated aquifer storage;increases groundwater reserves^effect=groundwater storage replenishment
confined aquifer^^groundwater system^water bearing layer bounded by low permeability layers;water under pressure above aquifer top potentially^characteristic=confining layer
unconfined aquifer^^groundwater system^upper boundary is water table;direct recharge from overlying unsaturated zone possible^characteristic=water table upper boundary
artesian well^^groundwater structure^well taps confined pressurized aquifer;water rises above top of confined aquifer^cause=confined aquifer pressure
cone of depression^^groundwater phenomenon^pumping lowers hydraulic head near well;drawdown decreases with radial distance^cause=groundwater extraction
river meander^^fluvial landform^sinuous channel bends;erosion at outer bank and deposition at inner bank^characteristic=alternating channel bends
point bar^^fluvial landform^sediment deposits on inner meander bend;lower flow velocity near inner bank^location=inner meander bend
cut bank^^fluvial landform^erosional steep outer bank of meander;higher flow velocity near outer arc^location=outer meander bend
natural levee^^fluvial landform^ridge of coarser flood sediment beside channel;overbank flows lose velocity near bank^cause=overbank deposition
karst terrain^^geomorphic landform^soluble bedrock dissolution;sinkholes and caves commonly develop^cause=bedrock dissolution
glacial arete^^glacial landform^sharp narrow ridge;erosion from glaciers on opposite sides^cause=opposing glacial erosion
""")
infer=G.infer
