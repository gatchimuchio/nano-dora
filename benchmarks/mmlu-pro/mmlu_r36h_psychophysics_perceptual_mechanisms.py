# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: psychophysics perceptual mechanisms."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_psychophysics_perceptual_mechanisms",concept_rows("""
method of limits~~psychophysical and perceptual mechanisms~stimulus intensity changes in ordered ascending or descending series;transition in detection response estimates threshold~function=estimate sensory detection threshold
method of constant stimuli~~psychophysical and perceptual mechanisms~preselected stimulus intensities appear in randomized order;response proportions across intensities determine psychometric curve~function=estimate threshold without predictable progression
method of adjustment~~psychophysical and perceptual mechanisms~participant changes stimulus intensity until perceptual criterion reached;selected intensity estimates threshold or match~function=measure subjective sensory equality
point of subjective equality~~psychophysical and perceptual mechanisms~comparison stimulus is judged greater and smaller equally often;physical match can differ from perceived match~function=estimate perceptual bias
psychometric function~~psychophysical and perceptual mechanisms~response probability varies with stimulus magnitude;slope and location describe discrimination performance~function=represent graded relation between input and detection
difference limen~~psychophysical and perceptual mechanisms~smallest discriminable change at specified performance criterion;estimate depends on baseline stimulus and measurement procedure~function=quantify perceptual discrimination
two alternative forced choice~~psychophysical and perceptual mechanisms~observer chooses which of two alternatives contains specified stimulus;guessing baseline is one half under balanced design~function=measure detection with constrained response format
response criterion signal detection~~psychophysical and perceptual mechanisms~observer sets threshold for classifying noisy evidence as signal;criterion shifts correct detection and spurious signal reports jointly~function=distinguish decision bias from sensitivity
receiver operating characteristic perceptual~~psychophysical and perceptual mechanisms~correct detection rate is plotted against signal reports on noise trials across thresholds;curve reflects discrimination beyond one decision criterion~function=compare sensitivity independent of fixed response bias
perceptual hysteresis~~psychophysical and perceptual mechanisms~current ambiguous percept depends on prior perceptual state;identical stimulus may be interpreted differently after different history~function=explain state dependent perception
simultaneous contrast~~psychophysical and perceptual mechanisms~appearance of target is influenced by surround presented at same time;identical physical target may look different across contexts~function=describe contextual sensory comparison
successive contrast~~psychophysical and perceptual mechanisms~prior stimulus exposure alters perceived intensity or quality of later stimulus;contrast emerges across sequential presentation~function=explain history dependent appearance
categorical perception~~psychophysical and perceptual mechanisms~discrimination is enhanced near learned category boundary relative to within category differences;continuous physical variation is perceived through categories~function=describe category structured discrimination
perceptual constancy size~~psychophysical and perceptual mechanisms~perceived object size remains comparatively stable across viewing distances;retinal image changes without proportional perceived size change~function=stabilize object representation
multisensory causal inference~~psychophysical and perceptual mechanisms~observer estimates whether signals arise from same external source;integration or segregation depends on inferred common cause~function=explain conditional sensory integration
temporal binding window~~psychophysical and perceptual mechanisms~signals close in time are more likely integrated as belonging to single event;acceptable asynchrony varies across modalities and experience~function=characterize temporal limits of multisensory unity
"""),entity_rows("""

"""))
infer=G.infer
