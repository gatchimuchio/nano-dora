# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: phonology advanced."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_phonology_advanced",concept_rows("""
phonemic merger~~phonological mechanism analysis~formerly distinct sound categories collapse into one;minimal contrast disappears for affected speakers~function=describe historical loss of sound contrast
phonemic split~~phonological mechanism analysis~one historical sound category divides into contrastive categories;conditioning no longer fully predicts distinct realizations~function=describe emergence of contrast
complementary distribution~~phonological mechanism analysis~two realizations occur in mutually exclusive environments;phonetic contexts predict each realization~function=identify contextual alternation
free variation~~phonological mechanism analysis~alternative pronunciations occur in comparable context;contrast does not systematically change meaning~function=describe noncontrastive pronunciation choice
neutralization phonology~~phonological mechanism analysis~contrast disappears in restricted environment;distinct underlying categories share surface realization~function=describe context-dependent contrast suppression
vowel harmony~~phonological mechanism analysis~vowels within morphological domain share feature value;affixes alternate according to stem properties~function=describe systematic vowel agreement
consonant harmony~~phonological mechanism analysis~nonadjacent consonants assimilate shared feature;word-level pattern extends beyond immediate neighbors~function=describe consonant feature agreement
lenition~~phonological mechanism analysis~articulation weakens or becomes less constricted;sound change favors reduced obstruction~function=describe weakening of consonantal realization
fortition~~phonological mechanism analysis~articulation strengthens or becomes more constricted;sound pattern increases obstruction~function=describe strengthening of segment
debuccalization~~phonological mechanism analysis~oral place features are lost;remaining articulation becomes glottal or laryngeal~function=describe loss of oral consonant place
palatalization~~phonological mechanism analysis~segment acquires tongue-body raising toward hard palate;adjacent front vowel or glide often conditions change~function=describe palatal feature spread
labialization~~phonological mechanism analysis~segment acquires lip rounding;secondary labial articulation accompanies primary articulation~function=describe lip-based secondary articulation
velarization~~phonological mechanism analysis~segment acquires tongue-back raising toward velum;secondary articulation accompanies primary constriction~function=describe velar secondary articulation
pharyngealization~~phonological mechanism analysis~segment includes pharyngeal constriction;secondary articulation alters resonance~function=describe pharyngeal feature addition
epenthesis~~phonological mechanism analysis~new segment is inserted within speech sequence;insertion may resolve illicit phonotactic pattern~function=describe phonological segment addition
apocope~~phonological mechanism analysis~final sound is lost from word;deletion occurs specifically at end~function=describe word-final segment loss
aphaeresis~~phonological mechanism analysis~initial sound is lost from word;deletion occurs specifically at beginning~function=describe word-initial segment loss
syncope phonology~~phonological mechanism analysis~internal sound is deleted;word-medial weak segment disappears~function=describe word-internal segment loss
metathesis phonology~~phonological mechanism analysis~segments exchange relative ordering;sound sequence rearranges without necessary addition~function=describe transposition of sounds
dissimilation~~phonological mechanism analysis~similar sounds become less alike;feature differences increase within relevant environment~function=describe avoidance of repeated features
"""),entity_rows("""

"""))
infer=G.infer
