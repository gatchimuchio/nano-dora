# SPDX-License-Identifier: Apache-2.0
"""Foundational developmental biology and embryonic tissue differentiation."""
from mmlu_r30s_common import make_graph
G=make_graph("embryology_r31","""
zygote^^embryonic stage^union of haploid gametes;single diploid fertilized cell^precursor=gametes
cleavage divisions^^developmental process^rapid early mitotic divisions;total embryo size changes little^product=blastomeres
blastomere^^embryonic cell^daughter cell of cleavage;early embryonic division product^precursor=zygote
morula^^embryonic stage^solid ball of blastomeres;precedes fluid-filled blastocyst^characteristic=solid cell ball
blastula^^embryonic stage^hollow ball of embryonic cells;contains blastocoel cavity^component=blastocoel
blastocyst^^mammalian embryonic stage^inner cell mass and trophoblast;fluid-filled blastocyst cavity^component=inner cell mass;component=trophoblast
trophoblast^^embryonic tissue^outer blastocyst cell layer;contributes to fetal placental tissues^location=outer blastocyst
inner cell mass^^embryonic tissue^cluster of cells within blastocyst;gives rise to embryo proper^product=embryo proper
gastrulation^^developmental process^large scale cell movement;establishes primary germ layers^product=primary germ layers
ectoderm^^embryonic germ layer^outer embryonic germ layer;gives rise to epidermis and nervous system^product=epidermis;product=nervous system
mesoderm^^embryonic germ layer^middle embryonic layer;gives rise to muscle connective tissue and blood^product=muscle;product=blood
endoderm^^embryonic germ layer^innermost embryonic layer;forms epithelial lining of digestive and respiratory tracts^product=digestive tract epithelium
neurulation^^developmental process^neural plate folds;forms closed neural tube^product=neural tube
neural crest^^embryonic cell population^migratory cells from dorsal neural tube region;contribute to peripheral neurons and melanocytes^product=peripheral neurons;product=melanocytes
neural tube^^embryonic structure^hollow dorsal embryonic tube;develops into brain and spinal cord^product=central nervous system
somite^^embryonic structure^segmental blocks of paraxial mesoderm;forms vertebrae skeletal muscle and dermis^product=vertebral and skeletal muscle tissues
sclerotome^^somite subdivision^ventromedial somite cells;form vertebral skeletal components^product=vertebrae
myotome^^somite subdivision^somite derived muscle precursor population;forms skeletal muscle^product=skeletal muscle
dermatome embryonic structure^^somite subdivision^dorsal somite cell contribution;forms portions of dermis^product=dermis
organogenesis^^developmental process^organs develop from germ layer derivatives;cell differentiation and morphogenesis coordinated^product=developing organs
morphogenesis^^developmental process^generates tissue shape and spatial arrangement;coordinated cell movement growth and differentiation^function=produce organized tissue form
apoptotic sculpting^^developmental mechanism^programmed cell death eliminates selected cells;separates developing structures or shapes tissues^function=shape developing structures
inductive signaling^^developmental mechanism^one cell population emits instructive signals;neighboring cells alter developmental fate^effect=altered cellular differentiation
morphogen^^developmental signal^forms spatial concentration gradient;different concentration thresholds specify distinct fates^function=provide positional information
developmental competence^^developmental property^cells can respond to specific inducing signal;response depends on developmental state^characteristic=ability to respond to inductive signal
totipotent cell^^stem cell potency^can contribute embryo and extraembryonic tissues;single cell potential for whole organism development^characteristic=embryonic and extraembryonic potential
pluripotent cell^^stem cell potency^can form derivatives of all three germ layers;cannot alone form complete supporting developmental system^characteristic=all three germ layer potential
multipotent cell^^stem cell potency^multiple related cell fates;restricted within tissue or lineage^characteristic=lineage restricted multiple fates
unipotent progenitor^^stem cell potency^typically yields one differentiated cell lineage;retains proliferative or renewal capacity^characteristic=one differentiation lineage
""")
infer=G.infer
