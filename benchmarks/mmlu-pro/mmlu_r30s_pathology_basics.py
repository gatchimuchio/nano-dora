# SPDX-License-Identifier: Apache-2.0
"""Abstract pathology and physiological disturbance definitions, not diagnosis."""
from mmlu_r30s_common import make_graph
G=make_graph("pathology_basics_r30","""
cellular hypertrophy^^cellular adaptation^increased individual cell size|cells enlarge;without increase in cell number|cell number unchanged^effect=increased cell size
cellular hyperplasia^^cellular adaptation^increased number of cells|cell proliferation increases cell count;organ or tissue enlargement|increased tissue size^effect=increased cell number
cellular atrophy^^cellular adaptation^decreased cell size|cells shrink;reduction of tissue mass|reduced organ size^effect=decreased cell size
metaplasia^^cellular adaptation^reversible replacement of differentiated cell type|one mature cell type replaced by another;adaptation to chronic stimulus|changed differentiation program^characteristic=replacement of mature cell type
dysplasia^^cellular abnormality^disordered cellular growth|abnormal cell maturation;altered tissue architecture|atypical cell arrangement^characteristic=disordered cell maturation
neoplasia^^growth abnormality^abnormal autonomous tissue growth|unregulated clonal proliferation;persists after initial stimulus removed|growth relatively independent of stimulus^characteristic=autonomous abnormal growth
benign neoplasm^^neoplasm class^localized growth|confined mass;lacks metastatic capacity|does not metastasize^characteristic=localized nonmetastatic growth
malignant neoplasm^^neoplasm class^invasive growth|invades neighboring tissue;potential for metastasis|can spread to distant sites^characteristic=invasive growth
metastasis^^neoplastic process^malignant cells disseminate|tumor cells spread from primary site;establish distant secondary lesions|colonize distant tissue^effect=secondary tumor deposits
carcinoma^^neoplasm class^malignant epithelial neoplasm|malignant tumor of epithelial origin;derived from lining or glandular cells|arises from epithelium^origin=epithelium
sarcoma^^neoplasm class^malignant mesenchymal neoplasm|malignant tumor of connective tissue origin;arises from bone muscle or other mesenchyme|connective tissue malignancy^origin=mesenchymal tissue
leukemia^^neoplasm class^hematopoietic malignant disorder|malignancy of blood-forming cells;involves bone marrow and blood|marrow and blood involvement^origin=hematopoietic cells
lymphoma^^neoplasm class^malignant proliferation of lymphoid cells|lymphoid neoplasm;often forms tissue masses|lymphatic tissue mass^origin=lymphoid cells
acute inflammation^^inflammatory process^rapid onset|short-duration response;neutrophils and fluid exudation|predominantly neutrophilic response^characteristic=rapid onset
chronic inflammation^^inflammatory process^prolonged inflammatory response|persistent inflammation;mononuclear cell infiltrate|macrophages and lymphocytes^characteristic=prolonged inflammation
granuloma^^inflammatory structure^organized aggregate of macrophages|epithelioid macrophage clusters;response to persistent stimulus|often surrounded by lymphocytes^component=activated macrophages
edema^^fluid disturbance^excess fluid in interstitial tissue|abnormal interstitial fluid accumulation;tissue swelling|swelling from fluid^effect=tissue swelling
exudate^^fluid class^protein-rich extravascular fluid|high protein content;increased vascular permeability|associated with inflammation^cause=increased vascular permeability
transudate^^fluid class^relatively protein-poor fluid|low protein fluid;hydrostatic or oncotic pressure imbalance|fluid movement without primary permeability increase^cause=hydrostatic or oncotic pressure imbalance
thrombus^^vascular structure^blood clot forms within cardiovascular system|intravascular clot formed in situ;adheres at site of formation|attached to vessel or heart wall^characteristic=clot formed in situ
embolus^^vascular phenomenon^traveling intravascular material|material transported through bloodstream;lodges at distant site|obstructs another vessel^characteristic=transported intravascular material
ischemia^^physiological disturbance^reduced blood supply|inadequate tissue perfusion;reduced oxygen and nutrient delivery|vascular supply insufficient^cause=reduced perfusion
infarction^^tissue injury^localized tissue necrosis|area of ischemic necrosis;due to prolonged compromised blood supply|caused by vascular obstruction^cause=prolonged ischemia
hypoxemia^^physiological disturbance^low arterial oxygen level|reduced oxygen tension in arterial blood;arterial blood abnormality|measured in arterial blood^location=arterial blood
hypoxia^^physiological disturbance^insufficient tissue oxygen availability|reduced oxygen at tissue level;cellular oxygen requirement not met|inadequate cellular oxygen^location=tissues
anemia^^hematologic disturbance^reduced hemoglobin concentration|low hemoglobin for reference population;reduced blood oxygen carrying capacity|decreased oxygen capacity of blood^effect=reduced oxygen carrying capacity
leukocytosis^^hematologic quantity abnormality^elevated white blood cell count|above reference leukocyte count;circulating leukocytes increased|increase in peripheral blood leukocytes^characteristic=increased leukocyte count
leukopenia^^hematologic quantity abnormality^reduced white blood cell count|below reference leukocyte count;circulating leukocytes decreased|decrease in peripheral blood leukocytes^characteristic=decreased leukocyte count
thrombocytopenia^^hematologic quantity abnormality^reduced platelet count|platelets below reference range;circulating platelets decreased|lower blood platelet concentration^characteristic=decreased platelet count
tachycardia^^physiological quantity abnormality^elevated heart rate|heart rate increased;relative to age-related reference rate|above expected resting rate^characteristic=increased heart rate
bradycardia^^physiological quantity abnormality^reduced heart rate|heart rate decreased;relative to age-related reference rate|below expected resting rate^characteristic=decreased heart rate
tachypnea^^physiological quantity abnormality^increased respiratory rate|rapid breathing rate;increased breaths per minute|above expected breathing frequency^characteristic=increased respiratory rate
hypercapnia^^blood gas disturbance^elevated arterial carbon dioxide partial pressure|high carbon dioxide tension;carbon dioxide accumulates in blood|increased paco2^characteristic=elevated arterial carbon dioxide
hypocapnia^^blood gas disturbance^reduced arterial carbon dioxide partial pressure|low carbon dioxide tension;carbon dioxide below reference level|decreased paco2^characteristic=reduced arterial carbon dioxide
respiratory acidosis^^acid base disturbance^primary rise in carbon dioxide|primary increased paco2;pH tendency decreases|acidifying disturbance from carbon dioxide^cause=primary carbon dioxide increase
respiratory alkalosis^^acid base disturbance^primary fall in carbon dioxide|primary decreased paco2;pH tendency increases|alkalinizing disturbance from carbon dioxide^cause=primary carbon dioxide decrease
metabolic acidosis^^acid base disturbance^primary bicarbonate decrease|primary reduced bicarbonate;pH tendency decreases|acidifying metabolic disturbance^cause=primary bicarbonate decrease
metabolic alkalosis^^acid base disturbance^primary bicarbonate increase|primary elevated bicarbonate;pH tendency increases|alkalinizing metabolic disturbance^cause=primary bicarbonate increase
fibrosis^^tissue response^excess deposition of extracellular matrix|increased collagen deposition;scar-like connective tissue accumulation|fibrous tissue replaces normal architecture^effect=excess fibrous tissue
hemorrhage^^vascular disturbance^escape of blood from vascular system|blood leaves vessels;accumulates in tissue or outside body|extravascular bleeding^characteristic=escape of blood
""")
infer=G.infer
