# SPDX-License-Identifier: Apache-2.0
# Educational anatomy and physiology; no clinical recommendations.
ROWS="""
aortic valve|cardiac valve|location=left ventricular outflow to aorta|function=limits diastolic aortic backflow
pulmonary valve|cardiac valve|location=right ventricular outflow to pulmonary trunk|function=limits diastolic pulmonary backflow
mitral valve|cardiac valve|location=between left atrium and ventricle|function=limits systolic ventricular backflow into atrium
tricuspid valve|cardiac valve|location=between right atrium and ventricle|function=limits systolic backflow into right atrium
chordae tendineae|cardiac structure|component=fibrous cords linking atrioventricular leaflets|function=restrain leaflet eversion during systole
papillary muscle|cardiac muscle structure|function=tensions attached chordae during contraction|location=ventricular interior walls
atrioventricular bundle|cardiac conduction structure|function=conducts impulses from node toward ventricles|location=upper interventricular septal region
Purkinje fibers|cardiac conduction structure|function=distributes depolarization through ventricular myocardium|location=subendocardial ventricular conduction network
cardiac output|cardiovascular physiological measure|characteristic=heart rate multiplied by stroke volume|target=volume pumped per unit time
stroke volume|cardiovascular physiological measure|characteristic=ventricular volume ejected per beat|target=systolic pumping volume
ejection fraction|cardiovascular physiological measure|characteristic=stroke volume divided by end diastolic volume|target=proportion of ventricular filling ejected
end diastolic volume|cardiovascular physiological measure|characteristic=ventricular volume at completion of filling|target=precontraction chamber volume
end systolic volume|cardiovascular physiological measure|characteristic=ventricular volume remaining after contraction|target=postejection chamber volume
Frank Starling mechanism|cardiovascular physiological mechanism|characteristic=increased filling augments ejection within physiological range|target=intrinsic cardiac length tension relation
preload|cardiac mechanics concept|characteristic=initial myocardial fiber stretch before contraction|target=ventricular filling related load
afterload|cardiac mechanics concept|characteristic=load opposing ventricular ejection|target=pressure and resistance during pumping
arteriole|blood vessel category|function=regulates downstream vascular resistance|location=between small arteries and capillary beds
venule|blood vessel category|function=collects flow from capillary beds|location=small venous drainage branches
capillary|blood vessel category|function=exchange between blood and local tissues|component=thin endothelial vessel wall
lymphatic capillary|lymphatic vessel type|function=collects excess interstitial fluid|location=blind ended tissue drainage network
lymph node|lymphatic organ|function=filters lymph and supports immune interactions|location=along lymphatic vessel pathways
spleen|lymphoid organ|function=filters blood and supports immune surveillance|location=left upper abdominal region
thymus|lymphoid organ|function=supports T cell maturation and selection|location=anterior superior mediastinal region
tonsil|lymphoid organ|function=immune surveillance at mucosal entry sites|location=pharyngeal lymphoid tissue
hematopoiesis|blood cell formation process|function=generates differentiated blood cell lineages|location=bone marrow in healthy adults predominantly
erythropoietin|endocrine signaling protein|function=promotes erythroid progenitor survival and differentiation|location=produced chiefly by renal interstitial cells
thrombopoietin|endocrine signaling protein|function=regulates megakaryocyte and platelet production|location=produced predominantly in liver
megakaryocyte|bone marrow cell type|product=platelet fragments for circulation|location=hematopoietic bone marrow
plasma cell|immune cell type|function=secretes antigen specific antibodies|characteristic=differentiated B cell lineage
natural killer cell|immune cell type|function=recognizes and eliminates certain altered cells|characteristic=innate lymphoid effector cell
dendritic antigen presenting cell|immune cell type|function=presents processed antigens to T cells|target=initiation of adaptive immune responses
helper T cell|adaptive immune cell type|function=coordinates immune responses through signaling and support|characteristic=commonly expresses CD4 coreceptor
cytotoxic T cell|adaptive immune cell type|function=eliminates antigen bearing target cells|characteristic=commonly expresses CD8 coreceptor
regulatory T cell|adaptive immune cell type|function=helps maintain immune tolerance|target=excessive immune activation
immunological memory|immune physiological process|effect=altered response upon renewed antigen exposure|component=long lived antigen experienced cells
complement system|innate immune mechanism|component=interacting circulating and membrane associated proteins|function=promotes opsonization inflammation and lysis
opsonization|immune physiological process|function=facilitates phagocyte recognition of coated target|component=bound antibodies or complement proteins
chemotaxis|cell movement mechanism|characteristic=directed movement along chemical gradient|target=spatial distribution of signaling molecules
vasodilation|vascular physiological process|effect=increases vessel lumen caliber|cause=smooth muscle relaxation in muscular vessels
vasoconstriction|vascular physiological process|effect=decreases muscular vessel lumen caliber|cause=vascular smooth muscle contraction
hemostasis|vascular physiological process|function=limits blood loss at disrupted vessel|component=vascular platelet and coagulation responses
fibrin|coagulation structural protein|function=forms stabilizing clot network|cause=thrombin mediated fibrinogen conversion
fibrinogen|plasma protein|product=fibrin following enzymatic cleavage|function=circulating precursor for clot formation
thrombin|coagulation enzyme|function=converts fibrinogen into fibrin|target=plasma clotting substrate
fibrinolysis|vascular physiological process|function=degrades formed fibrin clot|component=plasmin mediated proteolysis
tidal volume|respiratory physiological measure|characteristic=air volume of ordinary breath|target=normal inspiration or expiration volume
residual volume|respiratory physiological measure|characteristic=gas remaining after maximal expiration|target=unexpellable lung gas volume
vital capacity|respiratory physiological measure|characteristic=maximum exhaled volume following maximal inspiration|target=movable lung volume range
functional residual capacity|respiratory physiological measure|characteristic=gas remaining after ordinary expiration|target=resting end expiratory lung volume
minute ventilation|respiratory physiological measure|characteristic=tidal volume multiplied by respiratory rate|target=total ventilated volume per minute
alveolar ventilation|respiratory physiological measure|characteristic=ventilation excluding nonexchange dead space|target=fresh gas reaching exchanging alveoli
anatomical dead space|respiratory physiological concept|location=conducting airway portion without gas exchange|characteristic=inspired gas outside exchanging surfaces
oxygen dissociation curve|respiratory physiological relationship|characteristic=hemoglobin saturation related to oxygen partial pressure|target=oxygen binding equilibrium
internal respiration|gas exchange process|location=systemic capillary tissue interface|function=exchanges oxygen and carbon dioxide with tissues
external respiration|gas exchange process|location=pulmonary alveolar capillary interface|function=exchanges gases between alveolus and blood
ventral respiratory group|respiratory neural structure|location=ventrolateral medullary region|function=participates in respiratory rhythm and pattern
central chemoreceptor|physiological sensory receptor|target=brain fluid acidity influenced by carbon dioxide|function=participates in ventilation regulation
peripheral chemoreceptor|physiological sensory receptor|location=carotid and aortic bodies|target=arterial oxygen carbon dioxide and acidity
renal corpuscle|renal structure|component=glomerular capillaries and surrounding capsule|function=initial filtration of plasma
afferent arteriole|renal vascular structure|location=entering glomerular capillary tuft|function=supplies blood to glomerulus
efferent arteriole|renal vascular structure|location=leaving glomerular capillary tuft|function=drains glomerular blood flow
peritubular capillary|renal vascular structure|location=network surrounding cortical renal tubules|function=exchanges solutes and water with tubules
vasa recta|renal vascular structure|location=elongated medullary capillary loops|function=helps preserve medullary osmotic gradient
glomerular filtration rate|renal physiological measure|characteristic=filtrate volume formed per unit time|target=aggregate glomerular filtration
renal clearance|renal physiological measure|characteristic=virtual plasma volume cleared per unit time|target=renal elimination of particular solute
tubular reabsorption|renal transport process|function=returns filtered material to circulation|location=from renal tubular lumen toward blood
tubular secretion|renal transport process|function=transfers substances from blood toward urine|location=across renal tubular epithelium
countercurrent multiplication|renal concentration mechanism|function=establishes medullary osmotic gradient|component=oppositely directed loop fluid flows and transport
countercurrent exchange|renal concentration mechanism|function=reduces gradient washout during blood flow|location=medullary vasa recta network
renin|renal signaling enzyme|function=cleaves angiotensinogen to angiotensin one|location=secreted by juxtaglomerular cells
aldosterone|steroid hormone|function=promotes sodium retention in distal nephron|location=adrenal cortical zona glomerulosa
antidiuretic hormone|peptide hormone|function=increases collecting duct water permeability|target=renal collecting duct principal cells
atrial natriuretic peptide|peptide hormone|effect=promotes sodium excretion and volume regulation|cause=atrial myocardial stretch
parathyroid hormone|peptide hormone|function=participates in calcium homeostasis|location=parathyroid gland chief cells
calcitonin|peptide hormone|function=can inhibit osteoclast mediated bone resorption|location=thyroid parafollicular cells
insulin|peptide hormone|function=promotes fed state glucose utilization and storage|location=pancreatic islet beta cells
glucagon|peptide hormone|function=promotes hepatic glucose availability during fasting|location=pancreatic islet alpha cells
somatostatin|peptide hormone|function=inhibits several endocrine and digestive secretions|location=hypothalamic and pancreatic cell populations
cortisol|steroid hormone|function=regulates metabolic and stress response pathways|location=adrenal cortex zona fasciculata
thyroxine|thyroid hormone|characteristic=tetraiodinated precursor of active thyroid hormone|target=systemic metabolic regulation
triiodothyronine|thyroid hormone|function=regulates gene expression controlling metabolism|component=three iodine atoms per molecule
adrenocorticotropic hormone|pituitary hormone|function=stimulates adrenal glucocorticoid secretion|location=anterior pituitary corticotrophs
thyroid stimulating hormone|pituitary hormone|target=thyroid follicular cell function|function=stimulates thyroid hormone production and release
follicle stimulating hormone|pituitary hormone|function=supports ovarian follicle and sperm production functions|location=anterior pituitary gonadotrophs
luteinizing hormone|pituitary hormone|function=regulates ovulation and gonadal steroid production|location=anterior pituitary gonadotrophs
prolactin|pituitary hormone|function=supports mammary milk synthesis|location=anterior pituitary lactotrophs
oxytocin|peptide hormone|function=supports uterine contraction and milk ejection|location=synthesized in hypothalamic neurosecretory cells
"""
