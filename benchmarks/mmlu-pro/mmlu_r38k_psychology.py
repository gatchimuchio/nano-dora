# SPDX-License-Identifier: Apache-2.0
"""Typed independent psychology knowledge, not benchmark material."""

from mmlu_r30s_common import make_graph

G = make_graph("r38k_psychology", """
fan effect^^psychological concept^retrieval latency increases with associations linked to cue concept;greater association load creates interference in memory activation^cause=increased cue association count;effect=longer retrieval latency
proactive interference release^release from proactive interference^psychological concept^serial learning performance declines with similar material;switching semantic category can restore recall^cause=change in semantic category;effect=reduced proactive interference
encoding variability hypothesis^^psychological concept^multiple encounters create different encoding contexts;varied retrieval routes may facilitate later recall^function=explain benefits of varied study contexts;characteristic=multiple contextual encoding routes
generation effect in memory^^psychological concept^self-producing target information yields better recall than passive reading under conditions;active generation supplies additional encoding operations^effect=enhanced later retention for generated material;cause=self-generation during encoding
directed forgetting item method^^psychological concept^after individual items participant receives remember or forget cue;subsequent memory differs according to cue^function=study selective control of encoding;characteristic=item-specific forgetting cues
directed forgetting list method^^psychological concept^participant receives cue to forget entire previously presented list;subsequent accessibility of first list differs from remember condition^function=study list-level retrieval control;characteristic=list-wide forget instruction
lag one sparing^^psychological concept^immediately successive second target may escape attentional blink;performance differs from second target at slightly later lag^characteristic=preserved immediate target detection;effect=reduced blink impairment at immediate succession
object based attention advantage^^psychological concept^attention to one location facilitates another location within same perceptual object;benefit exceeds equally distant location in different object^characteristic=selection organized by object structure;effect=within-object processing advantage
negative priming effect^^psychological concept^response slower when earlier ignored distractor becomes target;prior selection history influences target processing^cause=previous distractor status;effect=slower subsequent target response
Simon spatial compatibility effect^Simon effect^psychological concept^irrelevant stimulus location corresponds or conflicts with response location;compatible responses usually faster than incompatible responses^cause=stimulus-response spatial correspondence;effect=compatibility-related response latency difference
flanker compatibility effect^Eriksen flanker effect^psychological concept^surrounding stimuli favor congruent or incongruent response;response competition changes reaction time or accuracy^cause=adjacent response-relevant distractors;effect=congruency-related performance difference
visual crowding^^psychological concept^recognition of peripheral target deteriorates when adjacent objects present;feature integration affected by surrounding spatial context^cause=nearby visual distractors in peripheral vision;effect=impaired target identification
boundary extension effect^^psychological concept^memory for pictured scene includes unseen surroundings beyond displayed edges;remembered view appears broader than original view^effect=overestimation of remembered scene extent;characteristic=constructive scene memory
blocking effect conditioning^^psychological concept^established cue already predicts outcome before compound training;learning about new accompanying cue is reduced^cause=outcome prediction by previously trained cue;effect=reduced acquisition for added cue
overshadowing conditioning^stimulus overshadowing^psychological concept^compound cues differ in salience during joint training;more salient cue acquires stronger conditioned control^cause=cue competition with unequal salience;effect=weaker learning about less salient cue
latent inhibition conditioning^latent inhibition effect^psychological concept^prior exposure to cue without consequence delays later conditioning;stimulus familiarity alters associability^cause=nonreinforced cue preexposure;effect=slower later associative learning
sensory preconditioning^^psychological concept^association between two neutral stimuli learned before one receives outcome;other stimulus later elicits conditioned response without direct outcome training^function=demonstrate indirect associative learning;characteristic=neutral cue association followed by outcome pairing
renewal effect extinction^context renewal^psychological concept^extinguished conditioned response returns outside extinction context;extinction learning is context dependent^cause=change from extinction context;effect=reappearance of conditioned response
spontaneous recovery conditioning^^psychological concept^conditioned response reappears following delay after extinction;extinction does not erase all prior learning^cause=elapsed time after extinction;effect=partial return of extinguished response
""")
infer = G.infer
