# SPDX-License-Identifier: Apache-2.0
"""Independent typed concept knowledge: psychology learning."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("r34h_psychology_learning",concept_rows("""
stimulus generalization gradient~~learning and behavior science~conditioned responding varies with similarity to trained stimulus;strongest response often near original target~function=characterize spread of conditioned responding
overshadowing in classical conditioning~~learning and behavior science~salient component of compound stimulus acquires stronger association;less salient simultaneously trained component gains weaker control~function=explain competition among predictive cues
blocking in classical conditioning~~learning and behavior science~previously established predictor reduces learning about added redundant cue;outcome already expected when new cue introduced~function=explain limited redundant cue learning
latent inhibition~~learning and behavior science~prior unreinforced exposure to stimulus retards later conditioning to that stimulus;familiar stimulus previously lacked predictive significance~function=describe preexposure effects on conditioning
conditioned inhibition~~learning and behavior science~cue predicts absence of otherwise expected outcome;passes tests such as summation or retardation under suitable conditions~function=describe learned predictor of omitted outcome
renewal effect~~learning and behavior science~extinguished response returns when context changes outside extinction context;extinction learning is context dependent~function=explain reappearance after contextual shift
reinstatement effect~~learning and behavior science~extinguished conditioned response reappears following unsignaled outcome exposure;recovery associated with context outcome learning~function=explain recovery after outcome presentation
rapid reacquisition~~learning and behavior science~previously extinguished conditioning returns quickly after new cue outcome pairings;prior association history facilitates relearning~function=describe accelerated restoration of conditioned response
occasion setting~~learning and behavior science~one stimulus modulates predictive relation of another cue and outcome;modulator need not directly elicit target response~function=explain conditional control of expectancies
conditioned suppression~~learning and behavior science~ongoing behavior decreases during conditioned cue predicting aversive event;response rate used as indirect index of conditioned fear~function=measure suppression by conditioned stimulus
differential reinforcement of other behavior~~learning and behavior science~reinforcement delivered after interval without target behavior;other behavior not required to have specific form~function=reduce target behavior by reinforcing its absence
differential reinforcement of incompatible behavior~~learning and behavior science~reinforce response physically incompatible with target behavior;both cannot be emitted simultaneously~function=promote incompatible alternative response
differential reinforcement of low rates~~learning and behavior science~reinforcement contingent on reduced response frequency or longer interresponse time;some target responding remains acceptable~function=reduce rate without requiring complete elimination
behavioral contrast~~learning and behavior science~response rate changes in unchanged reinforcement component when other component altered;direction opposite to reinforcement change elsewhere~function=describe interaction between schedule components
matching law~~learning and behavior science~relative response allocation approximates relative reinforcement allocation across concurrent alternatives;behavior distributed according to obtained outcomes~function=predict allocation among concurrent choices
behavioral momentum~~learning and behavior science~persistence of behavior under disruption depends on reinforcement history in stimulus context;resistance to change distinguished from baseline response rate~function=explain differential resistance to disruption
fixed time schedule~~learning and behavior science~reinforcement delivered after fixed time interval independent of responding;delivery not contingent on response occurrence~function=classify noncontingent periodic outcomes
variable time schedule~~learning and behavior science~reinforcement delivered after varying time intervals independent of responding;delivery times average to specified value~function=classify noncontingent variable outcomes
extinction burst~~learning and behavior science~temporary increase in frequency intensity or variability may follow withdrawal of reinforcement;change occurs before later response decline~function=describe possible early extinction response
spontaneous recovery after extinction~~learning and behavior science~extinguished response partly returns following rest interval;no new direct conditioning necessarily occurs~function=describe time dependent reappearance
"""),())
infer=G.infer
