# SPDX-License-Identifier: Apache-2.0
"""Identify cognitive, memory and social-behavior mechanisms by explicit relationships."""
import re
from mmlu_model_support import clean

# The diagnostic criteria preserve temporal roles and direction (what
# interferes with what, self versus others, inferred cause versus outcome).
MEMORY=(
 ("proactive interference",r"(?:earlier|previously learned|old) (?:material|information|learning) interferes with (?:the |a person's )?(?:recall|retrieval|learning) of (?:newer|new|subsequently learned) (?:material|information)"),
 ("retroactive interference",r"(?:later|newly learned|new) (?:material|information|learning) interferes with (?:the |a person's )?(?:recall|retrieval) of (?:earlier|old|previously learned) (?:material|information)"),
 ("encoding specificity",r"(?:a|the) retrieval cue helps recall because (?:the cue|it) was also present when (?:the information|the memory|the material) was encoded"),
 ("context-dependent memory",r"recall is better when (?:the physical surroundings|the environmental context) at retrieval match(?:es)? (?:those|the context) at encoding"),
 ("state-dependent memory",r"recall is better when (?:the internal state|the physiological state|the affective state) at retrieval matches (?:the internal state|the state) at encoding"),
 ("spacing effect",r"(?:the same|an equal) total amount of study time produces better (?:long-term retention|later recall) when (?:distributed across separate sessions|spaced across study sessions) than when concentrated in one session"),
 ("testing effect",r"(?:practice retrieving|actively recalling) learned material improves later retention more than (?:restudying|rereading) the same material with equal practice time"),
 ("primacy effect",r"(?:the first items|items at the beginning) of a list are recalled better than (?:middle items|items in the middle)"),
 ("recency effect",r"(?:the last items|items at the end) of a list are recalled better than (?:middle items|items in the middle) immediately after presentation"),
 ("procedural memory",r"(?:a person|an individual) retains (?:a learned motor skill|how to perform a skill) without being able to consciously describe the learning episodes"),
 ("episodic memory",r"(?:a person|an individual) consciously recalls (?:a specific personally experienced event|a particular personally experienced event) together with its time and place"),
 ("semantic memory",r"(?:a person|an individual) retrieves general factual knowledge without recalling (?:a particular learning episode|the episode in which it was acquired)"),
 ("prospective memory",r"(?:a person|an individual) remembers to carry out a previously formed intention at a later (?:time|occasion)"),
)
SOCIAL=(
 ("fundamental attribution error",r"(?:a person|an observer|an individual) overestimates (?:dispositional|personal) causes of another person's behavior while underestimating (?:situational|contextual) causes"),
 ("self-serving bias",r"(?:a person|an individual) attributes (?:their |his or her )?(?:own )?successes to (?:internal traits|their own ability|personal ability) and (?:their |his or her )?(?:own )?failures to (?:external circumstances|situational factors)"),
 ("actor-observer asymmetry",r"(?:a person|an observer|an individual) explains (?:their|his or her) own behavior by situational causes but explains (?:the same|similar) behavior in others by dispositional causes"),
 ("diffusion of responsibility",r"(?:an individual's|a person's) perceived personal responsibility to intervene decreases as the number of other potential helpers increases"),
 ("pluralistic ignorance",r"(?:each member|members) of a group privately rejects? a norm but mistakenly believes? that most other members accept it"),
 ("normative social influence",r"(?:a person|an individual) conforms to a group publicly to gain acceptance or avoid rejection while privately disagreeing"),
 ("informational social influence",r"(?:a person|an individual) adopts a group's judgment because (?:the person|the individual|they) believes? the group has more accurate information"),
 ("social loafing",r"(?:an individual|a person) exerts less effort on a collective task when (?:their|his or her) individual contribution cannot be identified than when working alone"),
 ("group polarization",r"after group discussion,? the group's average opinion becomes more extreme in the direction of (?:its initial tendency|the members' initial tendency)"),
 ("groupthink",r"(?:a decision group|a group) suppresses dissent and critical evaluation of alternatives to preserve unanimity or cohesion"),
 ("cognitive dissonance",r"(?:a person|an individual) experiences psychological discomfort from inconsistent (?:beliefs and actions|attitudes and behavior) and changes an attitude to reduce that inconsistency"),
)
ALIASES={"actor-observer bias":"actor-observer asymmetry","proactive inhibition":"proactive interference","retroactive inhibition":"retroactive interference","distributed practice effect":"spacing effect","retrieval practice effect":"testing effect","social conformity due to acceptance":"normative social influence"}
def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(r"(.+?)[.;]\s*(?:which|what) (memory (?:process|effect|phenomenon|type)|type of memory|cognitive (?:process|effect|phenomenon)|social (?:psychological |psychology )?(?:process|phenomenon|effect)|attribution (?:bias|effect)|social influence mechanism|psychological (?:process|phenomenon)) (?:is (?:illustrated|described|involved|this)|does this illustrate)",q)
    if not m:return None
    t=m[2]
    rules=MEMORY if "memory" in t else SOCIAL if "social" in t or "attribution" in t else MEMORY+SOCIAL
    labels={label for label,pattern in rules if re.fullmatch(pattern,m[1])}
    if len(labels)!=1:return None
    label=labels.pop();hits=[i for i,c in enumerate(choices) if ALIASES.get(clean(c),clean(c))==label]
    return (hits[0],"cognitive_mechanism_diagnostic","classify memory timing, context, retrieval, causal attribution or interpersonal motivation using the declared direction and actors",label) if len(hits)==1 else None
