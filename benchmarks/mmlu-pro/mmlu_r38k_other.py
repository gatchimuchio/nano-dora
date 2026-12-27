# SPDX-License-Identifier: Apache-2.0
"""Typed independent other knowledge, not benchmark material."""

from mmlu_r30s_common import make_graph

G = make_graph("r38k_other", """
split intransitivity^^humanities and social science concept^intransitive subjects receive different morphosyntactic marking according to properties;agentive and patientive patterns can diverge^characteristic=differential intransitive subject marking;function=classify alignment by semantic or grammatical split
allocutive agreement^allocutivity^humanities and social science concept^verb morphology marks features of addressee independently of argument role;social relationship can affect grammatical form^function=encode addressee grammatical features;characteristic=agreement with nonargument interlocutor
evidentiality grammatical category^^humanities and social science concept^morphological or grammatical markers encode source of information;distinguishes direct observation report or inference^function=mark information source;characteristic=grammatical encoding of evidential source
mirativity grammatical category^^humanities and social science concept^linguistic marker encodes unexpected or newly discovered information;speaker surprise or information status conditions interpretation^function=mark unexpected information status;characteristic=surprise or discovery marking
syncretism in morphology^^humanities and social science concept^identical morphological form expresses different feature combinations;paradigm cells share surface realization^characteristic=single form across multiple paradigm cells;function=describe form identity across grammatical values
suppletion in inflection^^humanities and social science concept^related grammatical forms use unrelated or irregular stems;regular phonological derivation cannot account for alternation^characteristic=stem replacement within paradigm;function=describe radically irregular inflection
heteroclisis^^humanities and social science concept^lexeme uses endings from different inflectional classes across paradigm;class membership varies by grammatical form^characteristic=mixed inflection class behavior;function=describe cross-class paradigm pattern
rebracketing in historical linguistics^^humanities and social science concept^speakers reinterpret morphological boundary in existing form;new segmentation changes perceived constituent structure^characteristic=changed morpheme boundary analysis;effect=innovated word segmentation
grammaticalization bleaching^^humanities and social science concept^lexical expression develops grammatical role with weakened concrete meaning;semantic abstraction accompanies constructional change^effect=reduced lexical specificity;characteristic=grammatical development with semantic generalization
centering theory discourse^^humanities and social science concept^discourse entities ranked by attentional salience across utterances;referential transitions model perceived coherence^function=analyze discourse coherence and reference choice;component=forward and backward looking centers
rheme theme information structure^^humanities and social science concept^utterance separates point of departure from contribution about it;linear and discourse organization affect information packaging^function=describe information structure;component=theme and rheme
metalepsis narrative^^humanities and social science concept^narrative levels intersect in violation of ordinary hierarchical boundaries;character or narrator crosses representational frame^characteristic=transgression of narrative levels;function=analyze self-reflexive narrative crossing
prolepsis narrative^narrative flashforward^humanities and social science concept^narrative presentation anticipates event later than current story position;discourse order projects forward beyond present chronology^direction=forward in story chronology;function=present future narrative events
aposiopesis^rhetorical breaking-off^humanities and social science concept^utterance deliberately breaks off before completion;interruption leaves unexpressed meaning inferable^characteristic=unfinished utterance;function=create expressive suspension or implication
parataxis^^humanities and social science concept^clauses juxtaposed without explicit subordination;coordination or adjacency organizes syntactic relation^characteristic=non-subordinate clause juxtaposition;function=organize sequential clauses without hierarchical linkage
hypotaxis^^humanities and social science concept^dependent clauses embedded in grammatical hierarchy;subordinating relations establish relative clause status^characteristic=hierarchical clause dependency;function=express complex subordinate relations
""")
infer = G.infer
