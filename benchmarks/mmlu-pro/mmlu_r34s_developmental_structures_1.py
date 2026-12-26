# SPDX-License-Identifier: Apache-2.0
"""Typed developmental structures 1 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("developmental_structures_1_r34","""
primitive node^^human developmental structure^gastrulation organizer;contributes to notochord and body axis patterning^characteristic=gastrulation organizer;function=contributes to notochord and body axis patterning
primitive streak^^human developmental structure^elongated epiblast ingress region;supports mesoderm and endoderm formation^characteristic=elongated epiblast ingress region;function=supports mesoderm and endoderm formation
prechordal plate^^human developmental structure^anterior axial mesendoderm;influences forebrain development^characteristic=anterior axial mesendoderm;function=influences forebrain development
neuropore^^human developmental structure^transient neural tube opening;communicates temporarily with amniotic cavity^characteristic=transient neural tube opening;function=communicates temporarily with amniotic cavity
dermomyotome^^human developmental structure^dorsolateral somite compartment;gives rise to muscle and dermis precursors^characteristic=dorsolateral somite compartment;function=gives rise to muscle and dermis precursors
intermediate mesoderm^^human developmental structure^strip between paraxial and lateral plate mesoderm;contributes to urogenital system^characteristic=strip between paraxial and lateral plate mesoderm;function=contributes to urogenital system
somatopleure^^human developmental structure^somatic mesoderm associated with ectoderm;contributes to body wall^characteristic=somatic mesoderm associated with ectoderm;function=contributes to body wall
splanchnopleure^^human developmental structure^splanchnic mesoderm associated with endoderm;contributes to gut wall^characteristic=splanchnic mesoderm associated with endoderm;function=contributes to gut wall
septum transversum^^human developmental structure^cranial mesodermal partition;contributes to central tendon of diaphragm^characteristic=cranial mesodermal partition;function=contributes to central tendon of diaphragm
pleuropericardial membrane^^human developmental structure^lateral body cavity fold;separates pericardial and pleural cavities^characteristic=lateral body cavity fold;function=separates pericardial and pleural cavities
pleuroperitoneal membrane^^human developmental structure^posterior body cavity fold;contributes to thoracoabdominal partition^characteristic=posterior body cavity fold;function=contributes to thoracoabdominal partition
vitelline duct^^human developmental structure^temporary connection to yolk sac;connects developing midgut to yolk sac^characteristic=temporary connection to yolk sac;function=connects developing midgut to yolk sac
urachus^^human developmental structure^fetal bladder to umbilical tract;becomes median umbilical ligament^characteristic=fetal bladder to umbilical tract;function=becomes median umbilical ligament
ductus venosus^^human developmental structure^fetal hepatic bypass channel;directs umbilical venous blood to caval circulation^characteristic=fetal hepatic bypass channel;function=directs umbilical venous blood to caval circulation
ductus arteriosus^^human developmental structure^fetal arterial shunt;directs pulmonary arterial blood to aorta^characteristic=fetal arterial shunt;function=directs pulmonary arterial blood to aorta
umbilical vein^^human developmental structure^placental fetal return vessel;carries oxygenated blood toward fetus^characteristic=placental fetal return vessel;function=carries oxygenated blood toward fetus
umbilical arteries^^human developmental structure^paired fetal placental outflow vessels;carry deoxygenated blood toward placenta^characteristic=paired fetal placental outflow vessels;function=carry deoxygenated blood toward placenta
bulbus cordis^^human developmental structure^primitive heart tube segment;contributes to ventricular outflow regions^characteristic=primitive heart tube segment;function=contributes to ventricular outflow regions
sinus venosus^^human developmental structure^primitive heart tube venous inflow;contributes to smooth right atrial wall^characteristic=primitive heart tube venous inflow;function=contributes to smooth right atrial wall
aorticopulmonary septum^^human developmental structure^spiral cardiac outflow partition;separates aortic and pulmonary channels^characteristic=spiral cardiac outflow partition;function=separates aortic and pulmonary channels
endocardial cushion^^human developmental structure^cardiac extracellular matrix swelling;contributes to atrioventricular septal and valvular development^characteristic=cardiac extracellular matrix swelling;function=contributes to atrioventricular septal and valvular development
septum primum^^human developmental structure^first embryonic atrial partition;forms flap valve of foramen ovale^characteristic=first embryonic atrial partition;function=forms flap valve of foramen ovale
septum secundum^^human developmental structure^second atrial muscular partition;forms rim of foramen ovale^characteristic=second atrial muscular partition;function=forms rim of foramen ovale
splanchnic mesoderm^^human developmental structure^visceral lateral plate layer;contributes to cardiac and gut smooth muscle tissues^characteristic=visceral lateral plate layer;function=contributes to cardiac and gut smooth muscle tissues
somatic mesoderm^^human developmental structure^parietal lateral plate layer;contributes to body wall connective tissues^characteristic=parietal lateral plate layer;function=contributes to body wall connective tissues
ureteric bud^^human developmental structure^mesonephric duct outgrowth;gives rise to ureter and collecting system^characteristic=mesonephric duct outgrowth;function=gives rise to ureter and collecting system
metanephric mesenchyme^^human developmental structure^nephrogenic tissue adjacent to ureteric bud;forms nephron epithelia^characteristic=nephrogenic tissue adjacent to ureteric bud;function=forms nephron epithelia
mesonephric duct^^human developmental structure^embryonic excretory duct;contributes to male internal reproductive ducts^characteristic=embryonic excretory duct;function=contributes to male internal reproductive ducts
""")
infer=G.infer
