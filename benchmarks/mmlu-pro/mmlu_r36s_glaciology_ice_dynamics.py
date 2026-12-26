# SPDX-License-Identifier: Apache-2.0
"""Typed glaciology ice dynamics identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("glaciology_ice_dynamics_r36", """
glacier accumulation area^^glacial process^region with net annual snow and ice gain;feeds downstream ice flow^characteristic=region with net annual snow and ice gain;characteristic=feeds downstream ice flow
glacier ablation area^^glacial process^region with net annual ice mass loss;commonly lies below equilibrium line^characteristic=region with net annual ice mass loss;characteristic=commonly lies below equilibrium line
glacier equilibrium line^^glacial process^boundary where annual surface balance changes sign;separates accumulation and ablation^characteristic=boundary where annual surface balance changes sign;characteristic=separates accumulation and ablation
glacier basal sliding^^glacial process^motion relative to bed;depends on roughness and basal water^characteristic=motion relative to bed;characteristic=depends on roughness and basal water
glacier internal deformation^^glacial process^flow by creep within ice body;responds to shear stress and temperature^characteristic=flow by creep within ice body;characteristic=responds to shear stress and temperature
glacier regelation^^glacial process^pressure dependent melting and refreezing around obstacles;can contribute to basal motion^characteristic=pressure dependent melting and refreezing around obstacles;characteristic=can contribute to basal motion
glacier stick slip^^glacial process^intermittent basal motion with stress buildup and release;creates episodic displacement^characteristic=intermittent basal motion with stress buildup and release;characteristic=creates episodic displacement
glacier surge^^glacial process^temporary major increase in flow speed;redistributes ice from reservoir to receiving area^characteristic=temporary major increase in flow speed;characteristic=redistributes ice from reservoir to receiving area
glacier bergschrund^^glacial process^crevasse separating moving glacier from stagnant upper ice;forms near glacier head^characteristic=crevasse separating moving glacier from stagnant upper ice;characteristic=forms near glacier head
glacier moulins^^glacial process^vertical conduits delivering surface meltwater downward;connect surface drainage with englacial system^characteristic=vertical conduits delivering surface meltwater downward;characteristic=connect surface drainage with englacial system
glacier subglacial channel^^glacial process^conduit carrying water beneath ice;transports meltwater toward terminus^characteristic=conduit carrying water beneath ice;characteristic=transports meltwater toward terminus
glacier distributed drainage^^glacial process^water pathways through linked cavities or distributed bed;affects basal effective pressure^characteristic=water pathways through linked cavities or distributed bed;characteristic=affects basal effective pressure
glacier calving front^^glacial process^ice margin losing material as detached blocks;contributes ice discharge into water^characteristic=ice margin losing material as detached blocks;characteristic=contributes ice discharge into water
glacier grounding line^^glacial process^transition from grounded to floating ice;controls marine based ice sheet dynamics^characteristic=transition from grounded to floating ice;characteristic=controls marine based ice sheet dynamics
marine ice sheet instability^^glacial process^retreat feedback on inward deepening bed;can occur through changing grounding line discharge^characteristic=retreat feedback on inward deepening bed;characteristic=can occur through changing grounding line discharge
ice shelf buttressing^^glacial process^resistive stress from confined floating ice;reduces discharge of upstream grounded ice^characteristic=resistive stress from confined floating ice;characteristic=reduces discharge of upstream grounded ice
ice core annual layering^^glacial process^periodic snow accumulation and chemistry changes;records past seasonal climate signals^characteristic=periodic snow accumulation and chemistry changes;characteristic=records past seasonal climate signals
firn densification^^glacial process^compaction and recrystallization of snow;transforms porous snow toward glacial ice^characteristic=compaction and recrystallization of snow;characteristic=transforms porous snow toward glacial ice
ice isostatic rebound^^glacial process^solid earth adjustment after removed ice load;causes long term crustal uplift^characteristic=solid earth adjustment after removed ice load;characteristic=causes long term crustal uplift
""")
infer=G.infer
