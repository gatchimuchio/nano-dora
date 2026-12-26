# SPDX-License-Identifier: Apache-2.0
"""Literary, rhetorical and narrative features plus public literary metadata."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("literary_knowledge",concept_rows("""
metaphor~~figurative language~implicit comparison|direct figurative comparison;one thing described as another|identifies one thing with another;without like or as|without explicit comparison word~function=transfer qualities by identification
simile~~figurative language~explicit comparison|compares two things;using like or as|uses like or as~function=compare explicitly
personification~~figurative language~nonhuman object|inanimate object|abstract idea;human attributes|human qualities|human actions~function=attribute human qualities
metonymy~~figurative language~substitution of one name for another|substitute term;association rather than resemblance|closely associated object|associated concept~function=refer by association
synecdoche~~figurative language~part stands for whole|whole stands for part|part-whole relationship;figurative substitution|substitution of terms~function=refer by part-whole relation
hyperbole~~figurative language~deliberate exaggeration|extravagant overstatement;for emphasis|rhetorical effect|not meant literally~function=emphasize through exaggeration
understatement~~figurative language~deliberate minimization|downplays significance;makes something seem less important|less intense than reality~function=reduce expressed intensity
litotes~~figurative language~negation of contrary|affirmation by denying opposite;understatement|positive quality expressed negatively~function=affirm by denying opposite
euphemism~~figurative language~milder expression|indirect expression;avoids an unpleasant term|replaces offensive expression|taboo subject~function=soften expression
oxymoron~~figurative language~contradictory terms|opposing words;placed together|joined in a phrase~function=juxtapose contradictions
paradox~~figurative language~apparently contradictory statement|seeming contradiction;reveals underlying truth|may be true|deeper coherent meaning~function=reveal truth through apparent contradiction
verbal irony~~irony~speaker's words|literal words;opposite of intended meaning|contrast with intended meaning~function=contrast literal and intended meaning
dramatic irony~~irony~audience knows|reader knows|spectator knows;character does not know|character is unaware|characters lack information~function=create knowledge asymmetry
situational irony~~irony~outcome contradicts expectation|opposite of anticipated result;event or outcome|actual situation~function=contrast expected and actual result
alliteration~~sound device~repetition of consonant sounds|repeated consonant sounds;beginning of nearby words|initial sounds~function=repeat initial consonant sounds
assonance~~sound device~repetition of vowel sounds|repeated vowel sounds;nearby words|successive syllables|adjacent words~function=repeat vowel sounds
consonance~~sound device~repetition of consonant sounds|repeated consonant sounds;within or at ends of words|final consonants|medial consonants~function=repeat medial or final consonants
onomatopoeia~~sound device~word imitates sound|imitates natural sound;associated with an action or object|sound referred to|sound of what it describes~function=imitate sound with word
anaphora~~rhetorical device~repetition of words or phrases|repeated phrase;at beginning of successive clauses|at start of successive lines~function=repeat at beginning
epistrophe~epiphora~rhetorical device~repetition of words or phrases|repeated phrase;at end of successive clauses|at end of successive lines~function=repeat at ending
chiasmus~~rhetorical device~reversal of grammatical structures|inverted parallel structure;two clauses|successive phrases|crosswise order~function=reverse grammatical order
antithesis~~rhetorical device~contrasting ideas|opposite ideas;balanced parallel structure|parallel clauses~function=contrast parallel ideas
apostrophe~~rhetorical device~direct address|speaks directly;absent person|inanimate object|abstract idea|person not present~function=address absent or nonhuman subject
allusion~~rhetorical device~indirect reference|brief reference;another work or event|mythological figure|historical person|prior text~function=evoke external cultural reference
allegory~~narrative device~extended narrative|sustained representation;characters or events symbolize abstract ideas|symbolic representation of moral or political meaning~function=represent abstract meaning through narrative
foreshadowing~~narrative device~hints|clues;later events|future developments|subsequent plot~function=anticipate plot developments
flashback~analepsis~narrative device~earlier event|prior occurrence;interruption of chronological narrative|return to earlier time|looks back from narrative present~function=present prior event
in medias res~~narrative technique~begins in middle of action|starts amid events;prior events revealed later|earlier backstory supplied later~function=begin within ongoing action
unreliable narrator~~narrator type~narrator's account|narrator's testimony;cannot be trusted|reader doubts accuracy|distorted perception~function=make narrator reliability uncertain
stream of consciousness~~narrative technique~flow of thoughts|continuous mental associations;inner experiences|interior thought;little conventional organization|free association~function=render mental flow
free indirect discourse~free indirect style~narrative technique~third-person narration|third person narrator;character's subjective language|character's thoughts;without quotation or reporting clause|blends narrator and character voice~function=blend narrative and character voice
frame narrative~frame story~narrative structure~outer story|framing story;contains embedded narratives|encloses inner story~function=contain an embedded narrative
epistolary novel~~novel form~letters or diaries|written correspondence;novel presented through documents|story told through letters~function=tell narrative through documents
bildungsroman~coming-of-age novel~novel form~protagonist's personal development|maturation of protagonist;from youth to adulthood|growth into maturity~function=depict maturation
picaresque novel~~novel form~rogue protagonist|roguish adventurer;episodic adventures|sequence of adventures;social satire|low social class protagonist~function=depict episodic adventures of a rogue
tragedy~~dramatic genre~serious dramatic action|serious drama;downfall of protagonist|catastrophic ending|suffering and downfall~function=depict serious downfall
comedy~~dramatic genre~humorous action|comic situations;resolution of conflict|happy resolution|reconciliation~function=resolve conflict humorously
satire~~literary mode~ridicule or irony|ridicule and humor;criticize vice|expose social folly|critique institutions~function=criticize folly through ridicule
parody~~literary mode~imitates style|imitates another work;humorous effect|comic exaggeration~function=comically imitate a style
pastoral~~literary mode~idealized rural life|idealized countryside;shepherds|rural simplicity~function=idealize rural life
elegy~~poetic form~poem of mourning|poetic lament;death or loss|deceased person~function=express grief
ode~~poetic form~lyric poem|formal poem;addressed to subject|praises a subject|celebrates a person or object~function=praise subject in lyric verse
sonnet~~poetic form~fourteen lines|14 lines;structured rhyme|traditional verse pattern|volta~function=organize lyric into fourteen lines
blank verse~~metrical form~unrhymed verse|no rhyme;regular meter|iambic pentameter~function=metrical unrhymed verse
free verse~~metrical form~poetry without fixed meter|no regular meter;no fixed rhyme scheme|irregular line lengths|unrestricted form~function=verse outside regular meter
enjambment~~poetic device~sentence continues|syntactic unit continues;across line break|beyond end of verse line;without syntactic pause|no end-stop~function=carry syntax across verse line
caesura~~poetic device~pause within a line|metrical pause;middle of verse|within poetic line~function=divide line with pause
iamb~~metrical foot~two syllables|two-syllable foot;unstressed followed by stressed|weak then strong~function=weak-strong metrical foot
trochee~~metrical foot~two syllables|two-syllable foot;stressed followed by unstressed|strong then weak~function=strong-weak metrical foot
"""),entity_rows("""
iliad~the iliad~creator=homer;genre=epic;language=ancient greek
odyssey~the odyssey~creator=homer;genre=epic;language=ancient greek
aeneid~the aeneid~creator=virgil;genre=epic;language=latin
metamorphoses~ovid metamorphoses~creator=ovid;genre=epic poetry;language=latin
divine comedy~the divine comedy~creator=dante alighieri|dante;genre=epic poem;language=italian
decameron~the decameron~creator=giovanni boccaccio|boccaccio;genre=frame narrative;language=italian
canterbury tales~the canterbury tales~creator=geoffrey chaucer;genre=frame narrative;language=middle english
don quixote~~creator=miguel de cervantes|cervantes;genre=novel;language=spanish
hamlet~~creator=william shakespeare|shakespeare;genre=tragedy;language=english
macbeth~~creator=william shakespeare|shakespeare;genre=tragedy;language=english
othello~~creator=william shakespeare|shakespeare;genre=tragedy;language=english
paradise lost~~creator=john milton;genre=epic poem;language=english
gulliver's travels~~creator=jonathan swift;genre=satire;language=english
robinson crusoe~~creator=daniel defoe;genre=novel;language=english
pride and prejudice~~creator=jane austen;genre=novel;language=english;year=1813
frankenstein~~creator=mary shelley;genre=gothic novel;language=english;year=1818
jane eyre~~creator=charlotte bronte|charlotte brontë;genre=novel;language=english;year=1847
wuthering heights~~creator=emily bronte|emily brontë;genre=novel;language=english;year=1847
moby-dick~moby dick~creator=herman melville;genre=novel;language=english;year=1851
great expectations~~creator=charles dickens;genre=novel;language=english
les miserables~les misérables~creator=victor hugo;genre=novel;language=french;year=1862
madame bovary~~creator=gustave flaubert;genre=novel;language=french
crime and punishment~~creator=fyodor dostoevsky|dostoyevsky;genre=novel;language=russian;year=1866
war and peace~~creator=leo tolstoy;genre=novel;language=russian
the brothers karamazov~brothers karamazov~creator=fyodor dostoevsky|dostoyevsky;genre=novel;language=russian
the importance of being earnest~importance of being earnest~creator=oscar wilde;genre=comedy;language=english
a doll's house~~creator=henrik ibsen;genre=play
the trial~~creator=franz kafka;genre=novel;language=german
ulysses~~creator=james joyce;genre=modernist novel;language=english;year=1922
mrs dalloway~mrs. dalloway~creator=virginia woolf;genre=modernist novel;language=english;year=1925
the great gatsby~great gatsby~creator=f. scott fitzgerald|f scott fitzgerald;genre=novel;language=english;year=1925
the waste land~waste land~creator=t. s. eliot|ts eliot|t s eliot;genre=modernist poem;language=english;year=1922
things fall apart~~creator=chinua achebe;genre=novel;language=english;year=1958
waiting for godot~~creator=samuel beckett;genre=absurdist play;language=french
the tale of genji~tale of genji~creator=murasaki shikibu;genre=novel;language=japanese
the pillow book~pillow book~creator=sei shonagon|sei shōnagon;language=japanese
"""))
infer=G.infer
