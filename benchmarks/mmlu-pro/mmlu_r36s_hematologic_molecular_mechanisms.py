# SPDX-License-Identifier: Apache-2.0
"""Typed hematologic molecular mechanisms identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("hematologic_molecular_mechanisms_r36", """
megakaryocyte endomitosis^^hematologic molecular component^DNA replication with incomplete division;produces polyploid platelet precursor^characteristic=DNA replication with incomplete division;function=produces polyploid platelet precursor
proplatelet extension^^hematologic molecular component^branched megakaryocyte cytoplasmic process;contributes platelet release^characteristic=branched megakaryocyte cytoplasmic process;function=contributes platelet release
platelet glycoprotein Ib alpha^^hematologic molecular component^surface von Willebrand factor binding subunit;supports platelet tethering^characteristic=surface von Willebrand factor binding subunit;function=supports platelet tethering
platelet glycoprotein VI^^hematologic molecular component^collagen responsive platelet receptor;activates signaling after collagen contact^characteristic=collagen responsive platelet receptor;function=activates signaling after collagen contact
platelet integrin alphaIIb beta3^^hematologic molecular component^regulated fibrinogen binding platelet receptor;mediates activated platelet aggregation^characteristic=regulated fibrinogen binding platelet receptor;function=mediates activated platelet aggregation
platelet P2Y12 receptor^^hematologic molecular component^ADP responsive platelet Gi coupled receptor;sustains aggregation associated signaling^characteristic=ADP responsive platelet Gi coupled receptor;function=sustains aggregation associated signaling
platelet P2Y1 receptor^^hematologic molecular component^ADP responsive platelet Gq coupled receptor;contributes shape change and initial aggregation^characteristic=ADP responsive platelet Gq coupled receptor;function=contributes shape change and initial aggregation
platelet dense granule^^hematologic molecular component^secretory organelle containing nucleotides and calcium;releases activation mediators^characteristic=secretory organelle containing nucleotides and calcium;function=releases activation mediators
platelet alpha granule^^hematologic molecular component^secretory organelle enriched in storage proteins;releases adhesive and regulatory proteins^characteristic=secretory organelle enriched in storage proteins;function=releases adhesive and regulatory proteins
thrombopoietin receptor MPL^^hematologic molecular component^cytokine receptor on megakaryocyte lineage;transmits thrombopoietin growth signal^characteristic=cytokine receptor on megakaryocyte lineage;function=transmits thrombopoietin growth signal
erythropoietin receptor^^hematologic molecular component^cytokine receptor on erythroid precursors;supports survival and differentiation^characteristic=cytokine receptor on erythroid precursors;function=supports survival and differentiation
GATA1 transcription factor^^hematologic molecular component^erythroid megakaryocytic gene regulator;supports lineage differentiation programs^characteristic=erythroid megakaryocytic gene regulator;function=supports lineage differentiation programs
KLF1 transcription factor^^hematologic molecular component^erythroid enriched zinc finger regulator;regulates globin and red cell differentiation^characteristic=erythroid enriched zinc finger regulator;function=regulates globin and red cell differentiation
PU 1 transcription factor^^hematologic molecular component^ETS family hematopoietic regulator;participates myeloid and lymphoid programs^characteristic=ETS family hematopoietic regulator;function=participates myeloid and lymphoid programs
CEBPA transcription factor^^hematologic molecular component^basic leucine zipper myeloid regulator;supports granulocytic differentiation^characteristic=basic leucine zipper myeloid regulator;function=supports granulocytic differentiation
spectrin alpha erythrocyte^^hematologic molecular component^red cell skeletal structural protein;forms network with beta spectrin^characteristic=red cell skeletal structural protein;function=forms network with beta spectrin
ankyrin R^^hematologic molecular component^red cell membrane skeleton attachment protein;links band 3 with spectrin^characteristic=red cell membrane skeleton attachment protein;function=links band 3 with spectrin
erythrocyte band 3^^hematologic molecular component^chloride bicarbonate exchange protein;supports gas transport and skeleton attachment^characteristic=chloride bicarbonate exchange protein;function=supports gas transport and skeleton attachment
erythrocyte protein 4 1R^^hematologic molecular component^junction associated skeleton protein;stabilizes spectrin actin interactions^characteristic=junction associated skeleton protein;function=stabilizes spectrin actin interactions
erythrocyte 2 3 BPG^^hematologic molecular component^glycolysis derived hemoglobin ligand;stabilizes deoxygenated hemoglobin^characteristic=glycolysis derived hemoglobin ligand;function=stabilizes deoxygenated hemoglobin
hepcidin ferroportin axis^^hematologic molecular component^iron hormone interaction with export transporter;controls systemic iron release^characteristic=iron hormone interaction with export transporter;function=controls systemic iron release
""")
infer=G.infer
