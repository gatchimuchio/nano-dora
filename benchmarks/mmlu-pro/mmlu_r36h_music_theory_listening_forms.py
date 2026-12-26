# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: music theory listening forms."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_music_theory_listening_forms",concept_rows("""
period structure music~~music theory and analytical concepts~antecedent phrase reaches relatively weak cadence;consequent phrase closes more strongly in related material~function=analyze paired thematic phrase organization
sentence structure music~~music theory and analytical concepts~initial basic idea is presented and repeated;continuation fragments or accelerates toward cadence~function=analyze thematic presentation and continuation
hybrid theme form~~music theory and analytical concepts~theme combines features of formal period and sentence types;phrase functions do not fit either pure prototype~function=classify mixed thematic organization
cadential six four~~music theory and analytical concepts~second inversion tonic sonority occurs in dominant cadential context;upper intervals resolve over bass functioning as dominant support~function=interpret cadential contrapuntal harmony
passing six four~~music theory and analytical concepts~second inversion triad links two positions through stepwise bass;sonority has connective rather than independent harmonic function~function=analyze passing chord function
pedal six four~~music theory and analytical concepts~bass remains stationary while upper voices move to second inversion sonority;ornamental harmony returns to initial support~function=identify neighboring harmonic embellishment
secondary leading tone chord~~music theory and analytical concepts~leading tone diminished sonority temporarily targets nontonic scale degree;resolution tonicizes local chord~function=analyze applied chromatic dominant function
common tone diminished seventh~~music theory and analytical concepts~diminished sonority shares retained tone with surrounding harmony;other voices move chromatically without conventional dominant relation~function=analyze chromatic embellishing chord
neapolitan sixth harmony~~music theory and analytical concepts~major triad on lowered second scale degree commonly occurs in first inversion;predominant function approaches dominant~function=identify chromatic predominant sonority
italian augmented sixth chord~~music theory and analytical concepts~outer interval of augmented sixth typically expands toward dominant octave;sonority contains tonic plus lowered sixth and raised fourth pitches~function=analyze augmented sixth voice leading
french augmented sixth chord~~music theory and analytical concepts~augmented sixth predominant sonority includes added second scale degree;outer voices converge on dominant pitch class through contrary semitone motion~function=distinguish four pitch augmented sixth type
german augmented sixth chord~~music theory and analytical concepts~augmented sixth sonority includes lowered third scale degree relative to tonic;resolution often proceeds through cadential six four to avoid parallels~function=distinguish fuller augmented sixth type
extended predominant~~music theory and analytical concepts~predominant harmonic region is expanded through related sonorities;arrival of structural dominant is delayed~function=analyze phrase harmonic pacing
deceptive resolution harmony~~music theory and analytical concepts~dominant resolves to chord other than expected tonic;cadential closure is postponed or avoided~function=describe deflection of harmonic expectation
phrase expansion music~~music theory and analytical concepts~additional material extends expected phrase length;formal function is prolonged beyond ordinary span~function=identify enlarged thematic structure
elision phrase boundary~~music theory and analytical concepts~ending of one musical phrase overlaps beginning of next phrase;shared event simultaneously closes and initiates units~function=analyze overlapping formal articulation
"""),entity_rows("""

"""))
infer=G.infer
