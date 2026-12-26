# SPDX-License-Identifier: Apache-2.0
"""Independent instructional planning, curriculum and literacy methods."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r31h_educational_methods",concept_rows("""
backward design~~curriculum design~begin with desired learning results|identify intended outcomes first;determine acceptable evidence before learning activities|plan assessment before instruction~function=align instruction with desired results
constructive alignment~~curriculum design~align intended outcomes teaching activities and assessment|all course elements target same learning objectives;assessment requires intended cognitive performance|consistency across instructional design~function=align outcomes activities and assessment
horizontal curriculum alignment~~curriculum design~coordinate curriculum across classrooms or subjects at same grade|same-level consistency;ensure comparable expectations in parallel courses|alignment within level~function=align parallel curriculum expectations
vertical curriculum alignment~~curriculum design~coordinate curriculum across consecutive grades|progressive sequence of learning objectives;build later learning on earlier prerequisites|alignment across levels~function=sequence curriculum coherently across grades
null curriculum~~curriculum type~knowledge and perspectives omitted from instruction|what school does not teach;importance of systematic absence from curriculum|excluded content shapes understanding~function=identify consequential curriculum omissions
integrated curriculum~~curriculum design~connect topics across disciplines|subjects coordinated in common theme;knowledge relationships emphasized beyond separate courses|cross-disciplinary learning~function=connect learning across disciplines
competency-based education~~instructional framework~progress based on demonstrated competencies|advancement by verified mastery rather than seat time;flexible pace until outcomes demonstrated|explicit competency requirements~function=advance learners by demonstrated capability
outcomes-based education~~instructional framework~education organized around explicit end outcomes|learning results guide planning and assessment;instructional methods selected for target competencies|focus on what learner can demonstrate~function=organize instruction by demonstrated outcomes
worked example~~instructional strategy~complete solved procedure shown to learner|step-by-step solution provided;reduces search demands during initial learning|demonstration of problem solution path~function=teach solution procedures through examples
completion problem~~instructional strategy~part of solution provided|learner completes remaining steps;bridges worked example and independent solving|partially solved task~function=transition from examples to autonomous solution
interleaved practice~~learning method~mix different types of problem within practice session|alternation among related skills;requires discriminating which procedure applies|contrasted with blocked practice~function=develop discrimination among procedures
blocked practice~~learning method~practice one task type repeatedly before switching|same skill practiced in consecutive block;repetition concentrated by category|opposite of mixed task practice~function=practice repeated instances of same skill
distributed practice~~learning method~learning trials spread across separated sessions|rest intervals between study opportunities;contrasts with massing practice|temporal distribution of practice~function=improve retention through spacing
massed practice~~learning method~practice trials clustered in short time|little rest between repeated attempts;concentrated study session|contrasts with distributed practice~function=concentrate learning trials
near transfer~~learning concept~application to closely similar new situation|same principles and similar surface context;limited change from original task|transfer across closely related tasks~function=apply learning to similar contexts
far transfer~~learning concept~apply learning to substantially different situation|surface context or domain differs;underlying principle carried across distant contexts|generalization beyond similar examples~function=apply learning across dissimilar contexts
elaboration theory~~instructional design~begin with simple meaningful version of whole task|progressively elaborate complexity;sequence from simple to complex while retaining overview|epitome precedes detailed expansion~function=sequence instruction from simple whole to complex whole
worked-example fading~~instructional strategy~gradual removal of worked solution steps|learner completes increasing portion;transition toward independent problem solving|progressive reduction of explicit solution support~function=fade examples to independent practice
generation effect~~learning phenomenon~better retention for self-generated material|learner produces target response rather than merely reads;active generation improves memory under comparable conditions|self-production advantage~function=improve memory through generation
self-explanation~~learning strategy~learner explains reasoning to oneself|generates links between solution steps and principles;identifies gaps or inconsistencies|explanation of own understanding~function=deepen understanding by explaining reasoning
dual coding theory~~learning theory~verbal and imagery representational systems|information encoded through both words and mental images;multiple retrieval routes|two distinguishable representational codes~function=combine verbal and nonverbal representation
multimedia learning principle~~instructional principle~meaningful words and relevant pictures combined|learner integrates verbal and pictorial information;design manages limited processing capacity|multimedia representation~function=support integration of verbal and visual material
split-attention effect~~learning phenomenon~learner must mentally integrate separated related sources|attention divided between spatially separate information;extraneous cognitive demand rises|integration required for comprehension~function=identify load from separated related information
modality effect~~learning phenomenon~visual information combined with spoken explanation|distributes processing across modalities;reduces visual channel overload under appropriate conditions|contrasts with fully visual presentation~function=manage demand across representational channels
segmenting principle~~instructional principle~divide complex lesson into learner-paced sections|presentation delivered in manageable units;allows processing before next segment|reduces overload of continuous presentation~function=pace complex instructional material
signaling principle~~instructional principle~cues highlight organization and important features|directs attention to relevant information;extraneous content minimized|visual or verbal emphasis~function=guide attention to essential structure
coherence principle in multimedia~~instructional principle~exclude interesting irrelevant material|remove decorative details unrelated to objective;limit extraneous processing|streamline lesson to relevant content~function=reduce irrelevant cognitive processing
phonemic awareness~~literacy skill~identify and manipulate individual speech sounds|awareness of constituent phonemes;oral sound manipulation independent of print|subskill of phonological awareness~function=analyze speech at phoneme level
graphophonemic correspondence~~literacy skill~systematic relationship between letters and speech sounds|graphemes map to phonemes;decoding through letter-sound associations|alphabetic mapping~function=connect print with speech sounds
decoding in reading~~literacy skill~derive pronunciation from written words|convert graphemes into phonological forms;recognize unfamiliar written word by sound mapping|print-to-speech process~function=access word pronunciation from print
encoding in spelling~~literacy skill~convert spoken sounds into written forms|segment word into phonemes and select graphemes;spelling production|speech-to-print process~function=represent speech through writing
orthographic mapping~~literacy skill~bond spelling pronunciation and meaning in memory|word-specific letter sequence becomes stored;enables rapid recognition of familiar printed word|long-term word-form learning~function=establish durable written word representations
reading fluency~~literacy skill~accurate rapid expressive reading|appropriate pace and prosody;automatic word recognition supports comprehension|smooth connected-text reading~function=support efficient connected-text reading
morphological awareness~~literacy skill~recognition of meaningful word parts|understanding stems prefixes and suffixes;manipulates morphemes for reading and vocabulary|word structure awareness~function=analyze meaning-bearing word structure
phonological awareness~~literacy skill~recognizes spoken sound structures|awareness of syllables rhyme and phonemes;oral language rather than necessarily print|broad sound-structure awareness~function=analyze oral language sound units
repeated reading~~literacy strategy~reread same passage several times|guided repeated oral reading;aims at improved accuracy rate and expression|practice with same connected text~function=build reading fluency
close reading~~literacy strategy~careful examination of textual language and evidence|analyzes details and structure;interpretation grounded in passage|attentive analytical rereading~function=derive interpretation from textual evidence
think-aloud strategy~~instructional strategy~verbalize thinking during task|make comprehension monitoring and reasoning observable;teacher or learner states mental process explicitly|externalized cognitive process~function=make thinking visible
concept attainment~~instructional strategy~compare examples and nonexamples|infer defining attributes of category;test proposed classification rules|inductive category learning~function=derive concept criteria through comparison
jigsaw classroom~~cooperative strategy~each member learns assigned portion|expert groups prepare different material;members teach original group complementary parts|distributed expertise within group~function=combine complementary learning contributions
think pair share~~instructional strategy~individual thinking followed by partner discussion|pair exchange precedes whole-group sharing;structured participation sequence|three-part classroom discussion~function=broaden participation through staged discussion
"""),entity_rows("""
democracy and education~~creator=john dewey;year=1916;domain=education
experience and education~~creator=john dewey;year=1938;domain=education
the process of education~~creator=jerome bruner;year=1960;domain=education
pedagogy of the oppressed~~creator=paulo freire;year=1968;domain=critical pedagogy
deschooling society~~creator=ivan illich;year=1971;domain=education
mind in society~~creator=lev vygotsky;year=1978;domain=developmental psychology
the discovery of the child~~creator=maria montessori;domain=education
emile or on education~~creator=jean-jacques rousseau;year=1762;domain=education
understanding by design~~creator=grant wiggins|jay mctighe;year=1998;domain=curriculum design
the conditions of learning~~creator=robert gagne;year=1965;domain=instructional design
"""))
infer=G.infer
