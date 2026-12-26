# SPDX-License-Identifier: Apache-2.0
"""Independent biochemical molecular identities and typed metabolic relationships."""
from mmlu_r30s_common import make_graph
G=make_graph("lipid_molecular_identities_r32","""
palmitic acid^^saturated fatty acid^sixteen carbon fatty acid;zero carbon carbon double bonds^characteristic=16 0 fatty acid
stearic acid^^saturated fatty acid^eighteen carbon fatty acid;zero carbon carbon double bonds^characteristic=18 0 fatty acid
myristic acid^^saturated fatty acid^fourteen carbon fatty acid;zero carbon carbon double bonds^characteristic=14 0 fatty acid
lauric acid^^saturated fatty acid^twelve carbon fatty acid;zero carbon carbon double bonds^characteristic=12 0 fatty acid
oleic acid^^monounsaturated fatty acid^eighteen carbon fatty acid;cis double bond at carbon nine^characteristic=18 1 omega 9
elaidic acid^^monounsaturated fatty acid^eighteen carbon fatty acid;trans double bond at carbon nine^characteristic=trans 18 1
linoleic acid^^polyunsaturated fatty acid^eighteen carbon fatty acid;two cis double bonds omega six family^characteristic=18 2 omega 6
alpha linolenic acid^^polyunsaturated fatty acid^eighteen carbon fatty acid;three cis double bonds omega three family^characteristic=18 3 omega 3
arachidonic acid^^polyunsaturated fatty acid^twenty carbon fatty acid;four cis double bonds omega six family^precursor=linoleic acid
eicosapentaenoic acid^epa fatty acid^polyunsaturated fatty acid^twenty carbon fatty acid;five cis double bonds omega three family^characteristic=20 5 omega 3
docosahexaenoic acid^dha fatty acid^polyunsaturated fatty acid^twenty two carbon fatty acid;six cis double bonds omega three family^characteristic=22 6 omega 3
sphingosine^^amino alcohol^long chain amino alcohol;backbone of sphingolipids^function=sphingolipid backbone
ceramide^^sphingolipid^sphingosine with amide linked fatty acid;core of complex sphingolipids^component=sphingosine
sphingomyelin^^sphingolipid^ceramide with phosphocholine head group;abundant in myelin membranes^component=ceramide
cerebroside^^glycosphingolipid^ceramide with one neutral sugar;simple glycosphingolipid^component=ceramide
ganglioside^^glycosphingolipid^ceramide linked to oligosaccharide;contains sialic acid^component=sialic acid
phosphatidylcholine^^glycerophospholipid^glycerol phosphate backbone;choline head group^component=choline
phosphatidylethanolamine^^glycerophospholipid^glycerol phosphate backbone;ethanolamine head group^component=ethanolamine
phosphatidylserine^^glycerophospholipid^glycerol phosphate backbone;serine head group^component=serine
phosphatidylinositol^^glycerophospholipid^glycerol phosphate backbone;inositol head group^component=inositol
phosphatidylglycerol^^glycerophospholipid^glycerol phosphate backbone;additional glycerol head group^component=glycerol
cardiolipin^^glycerophospholipid^two phosphatidyl residues linked by glycerol;enriched in inner mitochondrial membrane^location=inner mitochondrial membrane
cholesteryl ester^^neutral lipid^fatty acid esterified to sterol hydroxyl;core constituent of lipoprotein particles^component=cholesterol
lanosterol^^sterol precursor^tetracyclic triterpene alcohol;precursor of cholesterol biosynthesis^product=cholesterol
squalene^^triterpene^linear thirty carbon isoprenoid;precursor of sterol biosynthesis^product=lanosterol
cholic acid^^bile acid^three hydroxyl groups on sterol derived skeleton;primary human bile acid^precursor=cholesterol
chenodeoxycholic acid^^bile acid^two hydroxyl groups at three and seven;primary human bile acid^precursor=cholesterol
deoxycholic acid^^bile acid^two hydroxyl groups at three and twelve;secondary intestinal bile acid^precursor=cholic acid
prostaglandin e2^^eicosanoid^cyclopentane ring with e series oxygenation;derived from arachidonic acid pathway^precursor=arachidonic acid
thromboxane a2^^eicosanoid^unstable cyclic oxygen containing structure;promotes platelet aggregation^effect=platelet aggregation
prostacyclin^prostaglandin i2^eicosanoid^endothelial prostanoid;inhibits platelet aggregation^effect=inhibit platelet aggregation
leukotriene b4^^eicosanoid^linear oxygenated lipid with conjugated double bonds;chemotactic inflammatory mediator^effect=leukocyte chemotaxis
""")
infer=G.infer
