# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_cognition",concept_rows("""
sensory memory~~memory system~very brief retention|momentary storage;raw sensory information|initial sensory trace~function=retain fleeting sensory input
iconic memory~~sensory memory~visual sensory trace|visual persistence;fraction of a second|brief visual information~function=retain transient visual information
echoic memory~~sensory memory~auditory sensory trace|sound persistence;few seconds|brief auditory information~function=retain transient auditory information
working memory~~memory system~temporarily maintains information|short-term active storage;manipulates information during tasks|active mental processing~function=maintain and manipulate current information
phonological loop~~working memory component~speech-based temporary storage|verbal sound information;subvocal rehearsal|inner speech~function=maintain verbal acoustic information
visuospatial sketchpad~~working memory component~visual and spatial information|mental images and locations;temporary manipulation|holds visual spatial representations~function=maintain visual-spatial information
central executive memory~~working memory component~attention control|coordinates cognitive processes;allocates cognitive resources|manages subsystems~function=direct working memory operations
episodic buffer~~working memory component~integrates information across modalities|combines verbal and visual data;temporary multimodal representation|links long-term memory~function=bind multimodal current information
episodic memory~~long-term memory~personally experienced events|autobiographical episodes;time and place context|specific remembered occurrence~function=remember personal events
semantic memory~~long-term memory~general factual knowledge|concepts and facts;independent of specific learning episode|not tied to personal experience~function=store decontextualized knowledge
procedural memory~~long-term memory~how to perform skill|motor or cognitive skill;automatic performance|without conscious recollection of rules~function=retain learned skills
explicit memory~declarative memory~long-term memory~conscious recollection|deliberate remembering;facts or events|can be verbally reported~function=retrieve consciously accessible information
implicit memory~nondeclarative memory~long-term memory~past experience affects performance|learning influences behavior;without conscious recollection|unconscious memory expression~function=express experience without deliberate recall
encoding specificity principle~~memory mechanism~retrieval conditions match encoding|context recreated;memory improves with matching cues|cues present at learning~function=explain cue-dependent retrieval
state-dependent memory~~memory mechanism~internal state during learning|physiological or psychological state;same state during retrieval|matching internal context~function=facilitate recall through matching internal state
context-dependent memory~~memory mechanism~environment at encoding|physical setting during learning;same surroundings at retrieval|reinstates external context~function=facilitate recall through matching environment
mood-congruent memory~~memory mechanism~current emotional mood|present affect;recall material with same emotional valence|emotionally matching information~function=bias recall toward mood-congruent content
serial position effect~~memory phenomenon~items in a list|ordered list;better recall first and last items|middle items recalled less well~function=describe position-dependent recall
primacy effect~~serial position effect component~first items in list|early list positions;better long-term recall|more rehearsal opportunity~function=enhance recall of earlier items
recency effect~~serial position effect component~last items in list|final list positions;recent items recalled better|still maintained in short-term memory~function=enhance immediate recall of later items
proactive interference~~forgetting mechanism~earlier learned information|old learning;disrupts recall of newer information|interferes with new learning~function=interfere forward from earlier memory
retroactive interference~~forgetting mechanism~newly learned information|later learning;disrupts recall of earlier information|interferes with old learning~function=interfere backward against earlier memory
retrieval failure~~forgetting mechanism~stored memory exists|information retained;appropriate cue absent|cannot access without retrieval support~function=explain inaccessible stored memory
misinformation effect~~memory phenomenon~misleading post-event information|later inaccurate information;memory of original event altered|distorted recollection~function=explain memory contamination by later information
source monitoring error~~memory phenomenon~remembered information|content remembered;misattributes origin of information|wrong source recalled~function=explain source misattribution
prospective memory~~memory type~remember to perform intended action|future intention;appropriate time or event|remembering to do something later~function=remember future intentions
maintenance rehearsal~~memory strategy~repetition without meaning|rote repetition;keeps information active|temporary retention~function=maintain short-term information
elaborative rehearsal~~memory strategy~connect new information to prior knowledge|meaningful associations;deeper semantic encoding|integrates with existing knowledge~function=enhance long-term encoding
levels of processing~~memory model~depth of processing|semantic versus surface processing;deeper processing improves retention|meaning-based encoding~function=relate encoding depth to retention
spacing effect~~learning phenomenon~distributed study sessions|study separated in time;better long-term retention|compared with massed practice~function=improve retention through distributed practice
testing effect~retrieval practice effect~learning phenomenon~actively recalling learned material|practice retrieving information;better later memory than rereading|retention improved by testing~function=improve retention through retrieval
chunking~~memory strategy~group separate items|combine elements;larger meaningful units|reduces number of memory units~function=reduce memory load by grouping
method of loci~~memory strategy~associate items with spatial locations|imagined familiar places;walk through ordered locations|spatial mnemonic sequence~function=retrieve memoranda by spatial route
selective attention~~attention mechanism~focus on relevant stimulus|attend target information;ignore competing stimuli|filter distractions~function=prioritize relevant stimuli
divided attention~~attention mechanism~two tasks simultaneously|multiple concurrent activities;attentional resources distributed|split attention~function=allocate attention among concurrent tasks
sustained attention~vigilance~attention mechanism~maintains focus over prolonged period|continuous attention over time;detect infrequent targets|monitoring task~function=maintain prolonged attention
inattentional blindness~~attention phenomenon~unexpected stimulus visible|clearly present stimulus;attention focused elsewhere|fails to notice unexpected stimulus~function=explain missed unattended visible objects
change blindness~~attention phenomenon~visual scene changes|alteration between views;observer fails to detect change|disruption between displays~function=explain missed changes in scenes
attentional blink~~attention phenomenon~rapid sequence of stimuli|rapid serial presentation;miss second target shortly after first|temporal gap in report~function=explain brief limitation after target
stroop interference~~attention phenomenon~word meaning conflicts with ink color|incongruent color word;color naming slowed|automatic reading interferes~function=demonstrate interference from automatic processing
attentional capture~~attention phenomenon~salient stimulus|sudden onset;attention shifts involuntarily|bottom-up attraction~function=redirect attention by salience
figure-ground organization~~gestalt principle~perceptual foreground|object perceived as figure;distinguished from background|separate surrounding field~function=segregate perceptual object and background
gestalt proximity~~gestalt principle~elements close together|near spatial locations;perceived as group|organize nearby elements~function=group by spatial closeness
gestalt similarity~~gestalt principle~elements share appearance|same shape or color;perceived as group|group similar elements~function=group by shared feature
gestalt closure~~gestalt principle~incomplete figure|missing parts;perceived complete shape|fills gaps~function=complete incomplete perceptual forms
gestalt continuity~~gestalt principle~smooth continuation of lines|aligned contours;perceived as continuous pattern|favor uninterrupted trajectory~function=group smooth continuities
gestalt common fate~~gestalt principle~elements move together|shared motion direction;perceived as group|coordinated movement~function=group by common motion
perceptual constancy~~perception phenomenon~physical stimulus representation changes|retinal input varies;perceived object remains stable|stable perceived properties~function=stabilize perception despite sensory changes
size constancy~~perceptual constancy~retinal image size changes|viewing distance varies;perceived object size stable|same judged size~function=stabilize perceived size
shape constancy~~perceptual constancy~viewing angle changes|retinal shape changes;perceived object shape stable|same judged shape~function=stabilize perceived shape
color constancy~~perceptual constancy~illumination changes|different lighting;perceived surface color stable|same judged color~function=stabilize perceived surface color
signal detection theory~~perception model~distinguish signal from noise|signal present or absent;decision criterion and sensitivity|hits and erroneous positive detections~function=separate sensitivity from response criterion
absolute threshold~~psychophysical concept~minimum stimulus intensity|weakest detectable stimulus;detected half the time|fifty percent detection~function=measure minimum detectable stimulus
difference threshold~just noticeable difference~psychophysical concept~minimum difference in stimulus intensity|smallest detectable change;discriminated half the time|perceived difference~function=measure detectable stimulus difference
webers law~~psychophysical principle~just noticeable difference|increment threshold;constant proportion of baseline intensity|ratio remains constant~function=relate discrimination threshold to baseline intensity
sensory adaptation~~perception mechanism~constant stimulus exposure|prolonged unchanging stimulation;reduced sensory response|sensitivity decreases~function=reduce response to constant stimulation
"""),entity_rows("""

"""))
infer=G.infer
