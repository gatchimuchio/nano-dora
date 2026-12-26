# SPDX-License-Identifier: Apache-2.0
"""Atmospheric science and oceanographic processes."""
from mmlu_r30s_common import make_graph
G=make_graph("meteorology_ocean_r30","""
troposphere^^atmospheric layer^lowest atmospheric layer|atmosphere closest to surface;most weather occurs|temperature generally decreases with altitude^location=lowest atmospheric layer
stratosphere^^atmospheric layer^above troposphere|layer above tropopause;temperature generally increases with altitude|ozone heating^location=above troposphere
mesosphere^^atmospheric layer^above stratosphere|above stratopause;temperature generally decreases with height|many meteors ablate^location=above stratosphere
thermosphere^^atmospheric layer^above mesosphere|above mesopause;temperature increases with altitude due to absorbed solar radiation|very low gas density^location=above mesosphere
tropopause^^atmospheric boundary^transition between troposphere and stratosphere|upper tropospheric boundary;lapse rate decreases markedly|temperature profile boundary^location=between troposphere and stratosphere
relative humidity^^atmospheric quantity^actual water vapor pressure divided by saturation vapor pressure|ratio of current vapor pressure to saturation pressure;at same temperature|temperature dependent saturation value^unit=percent
dew point^^atmospheric quantity^temperature at which air reaches saturation|air cooled to saturation;constant water vapor content|without adding vapor^characteristic=saturation temperature
wet bulb temperature^^atmospheric quantity^evaporative cooling of wetted sensor|wet wick thermometer;approaches temperature under evaporative cooling|dependent on humidity^characteristic=evaporative cooling temperature
adiabatic lapse rate^^atmospheric quantity^temperature change of moving air parcel|temperature change with altitude;no heat exchange with environment|adiabatic parcel expansion or compression^unit=kelvin per kilometer
atmospheric stability^^atmospheric property^resistance to vertical displacement|air parcel restoring tendency;comparison of parcel and environmental lapse rates|buoyancy criterion^characteristic=vertical displacement tendency
cumulus cloud^^cloud class^puffy individual cloud|cauliflower-like cloud;often flat cloud base|convective vertical development^characteristic=discrete convective cloud
stratus cloud^^cloud class^uniform sheetlike cloud|layered cloud cover;low featureless cloud deck|widespread low layer^characteristic=layered low cloud
cirrus cloud^^cloud class^thin wispy cloud|feathery cloud;high-altitude ice crystals|ice clouds at high altitude^component=ice crystals
cumulonimbus cloud^^cloud class^deep convective cloud|large vertical development;thunderstorm associated|anvil-shaped upper cloud^characteristic=deep convective cloud
nimbostratus cloud^^cloud class^thick layered cloud|widespread gray cloud layer;continuous stratiform precipitation|persistent rain or snow^characteristic=continuous precipitation layer
warm front^^atmospheric boundary^warm air advances|warm air mass overtakes cold air;gentle ascent over retreating cold air|sloping ascent over cool air^characteristic=advancing warm air
cold front^^atmospheric boundary^cold air advances|cold mass displaces warmer air;warm air forced upward sharply|steeper frontal uplift^characteristic=advancing cold air
stationary front^^atmospheric boundary^boundary between air masses|front separating differing air masses;little net movement|nearly fixed front position^characteristic=little net movement
occluded front^^atmospheric boundary^cold front catches warm front|faster cold front overtakes warm front;warm air lifted from surface|warm air removed from ground boundary^cause=frontal overtaking
pressure gradient force^^atmospheric force^spatial pressure difference|pressure changes across distance;accelerates from higher toward lower pressure|force directed down pressure gradient^direction=from high to low pressure
coriolis effect^^rotating-frame phenomenon^apparent deflection of moving objects|apparent acceleration of moving fluid;rotating reference frame|earth rotation^cause=rotating frame
geostrophic wind^^atmospheric flow^pressure gradient force balances coriolis effect|balance of pressure gradient and coriolis forces;flow parallel to isobars|wind along pressure contours^characteristic=parallel to isobars
jet stream^^atmospheric flow^narrow band of strong winds|fast atmospheric current;upper troposphere near tropopause|high-altitude flow^location=upper troposphere
hadley cell^^atmospheric circulation^equatorial air rises|ascent near equator;subtropical air descends|descent near subtropics^characteristic=tropical overturning circulation
ferrel cell^^atmospheric circulation^midlatitude overturning circulation|circulation between hadley and polar cells;indirect thermally driven circulation|midlatitude eddy-driven overturning^location=midlatitudes
polar cell^^atmospheric circulation^air descends near poles|polar descent;ascent near subpolar latitudes|overturning high-latitude airflow^location=high latitudes
trade winds^^atmospheric circulation^persistent tropical easterlies|easterly winds in tropics;flow toward equatorial low pressure|toward itcz^direction=easterly
monsoon^^atmospheric circulation^seasonal reversal of prevailing wind|winds reverse seasonally;land-ocean thermal contrast|differential continental and ocean heating^cause=seasonal land-ocean heating contrast
sea breeze^^local circulation^daytime land warmer than neighboring water|land warms faster during day;surface wind from sea to land|cool marine air moves inland^direction=sea to land
land breeze^^local circulation^nighttime land cooler than adjacent water|land cools faster at night;surface wind from land to sea|offshore near-surface wind^direction=land to sea
thermohaline circulation^^ocean circulation^density differences in seawater|temperature and salinity control density;large-scale deep water movement|deep ocean overturning^cause=temperature and salinity density differences
upwelling^^ocean circulation^deeper water rises toward surface|vertical upward water motion;often brings nutrients to upper layer|nutrient-rich cold water^direction=deep water to surface
downwelling^^ocean circulation^surface water sinks|downward water motion;surface convergence or density increase|water transported to depth^direction=surface to depth
ekman transport^^ocean circulation^net wind-driven water transport|integrated surface layer transport;perpendicular to wind in ideal rotating model|coriolis-influenced layer transport^characteristic=net cross-wind transport
pycnocline^^ocean layer^rapid density change with depth|strong vertical density gradient;separates contrasting density layers|density stratification boundary^characteristic=strong density gradient
thermocline^^ocean layer^rapid temperature change with depth|strong vertical temperature gradient;separates warm surface from colder deeper water|thermal stratification^characteristic=strong temperature gradient
halocline^^ocean layer^rapid salinity change with depth|strong salinity gradient;separates waters of differing salt concentration|salinity stratification^characteristic=strong salinity gradient
spring tide^^tidal phenomenon^sun moon earth approximately aligned|new or full moon alignment;larger tidal range|enhanced tidal range^effect=increased tidal range
neap tide^^tidal phenomenon^sun and moon at right angles relative to earth|first or third quarter moon;smaller tidal range|reduced tidal range^effect=decreased tidal range
""")
infer=G.infer
