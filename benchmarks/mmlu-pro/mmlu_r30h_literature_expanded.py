# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_literature_expanded",concept_rows("""
social novel~~novel form~social conditions central|depicts social problems;narrative explores institutions or inequality|critique through fictional society~function=examine social conditions through fiction
historical novel~~novel form~fiction in identifiable past setting|historical period recreated;invented characters or imagined situations|combines fiction and historical context~function=represent historic settings through fiction
gothic novel~~novel form~atmosphere of fear and mystery|haunted or ominous setting;supernatural or threatening events|dark suspenseful atmosphere~function=evoke fear and mystery
detective fiction~~fiction genre~investigates crime or mystery|detective protagonist;clues assembled toward solution|puzzle resolved through inquiry~function=organize narrative around investigation
dystopian fiction~~fiction genre~imagined oppressive society|undesirable future social order;critique of social conditions|systemic loss of freedom~function=critique social dangers through imagined society
utopian fiction~~fiction genre~imagined ideal society|idealized social order;exploration of alternative institutions|speculative community design~function=explore imagined ideal arrangements
magical realism~~literary mode~ordinary realist setting|everyday social world;fantastic events treated as normal|matter-of-fact magical elements~function=integrate magical events into ordinary reality
absurdist theatre~~dramatic genre~apparently meaningless existence|existential uncertainty;nontraditional plot and dialogue|breakdown of communication~function=dramatize absurdity of existence
comedy of manners~~dramatic genre~satirizes social conventions|ridicule social manners;upper-class interactions|witty dialogue~function=satirize conventional social behavior
tragicomedy~~dramatic genre~combines serious and comic elements|mixes tragedy with comedy;shifts between suffering and humor|hybrid dramatic mode~function=combine comic and tragic registers
farce~~dramatic genre~exaggerated improbable situations|implausible comic events;physical humor and rapid misunderstandings|extreme comedic action~function=produce laughter through extreme comic situations
mock epic~~poetic genre~trivial subject|minor everyday event;elevated epic style|comic contrast with epic conventions~function=satirize through elevated treatment of trivia
heroic couplet~~poetic form~rhymed pair of lines|two rhyming lines;iambic pentameter|ten syllables per line typically~function=organize verse in rhymed pentameter pairs
ballad~~poetic genre~narrative in verse|tells a story in stanzas;traditional songlike form|repeated refrain or rhythmic pattern~function=tell a narrative in rhythmic verse
villanelle~~poetic form~nineteen lines|19-line fixed form;repeated refrains|five tercets and one quatrain~function=structure verse through alternating refrains
sestina~~poetic form~six six-line stanzas|six sestets;repeating end words in prescribed order|final three-line envoi~function=structure verse through permuted end words
haiku~~poetic form~short Japanese poem|Japanese syllabic form;typically five seven five sound units|seasonal observation traditionally~function=condense observation into brief verse form
dramatic monologue~~poetic form~single fictional speaker|one speaker addresses silent listener;reveals character through speech|implied dramatic situation~function=reveal character through sustained speech
soliloquy~~dramatic device~character speaks inner thoughts aloud|reveals private thoughts;alone on stage|extended self-address~function=externalize private deliberation
aside in theatre~~dramatic device~brief audience-directed speech|spoken to audience;other stage characters conventionally do not hear|comment within ongoing action~function=reveal private comment to audience
deus ex machina~~plot device~unexpected external intervention|sudden outside solution;resolves otherwise insoluble conflict|resolution unprepared by plot~function=resolve conflict through external intervention
peripeteia~~dramatic concept~reversal of fortune|sudden reversal of action;changes protagonist circumstances|critical plot transition~function=describe dramatic reversal
anagnorisis~~dramatic concept~moment of recognition|discovery of truth;character moves from ignorance to knowledge|critical dramatic realization~function=describe discovery in plot
hamartia~~dramatic concept~tragic error|error of judgment;contributes to protagonists reversal|ancient tragic analysis~function=identify consequential tragic error
catharsis~~dramatic concept~pity and fear|tragic audience emotions;purification or release of emotion|Aristotelian tragedy~function=describe emotional effect of tragedy
motif~~literary concept~recurring image or element|repeated pattern;contributes to thematic development|reappears within work~function=reinforce recurring thematic patterns
focalization~~narrative concept~perspective through which events perceived|filter of narrative information;distinct from narrator voice|determines access to perception~function=structure access to narrative perspectives
external focalization~~narrative perspective~reports observable actions|external behavior visible;restricted to outward perception|no direct access to thoughts~function=limit narration to observable conduct
internal focalization~~narrative perspective~events through character perception|restricted to character knowledge;internal viewpoint|observations filtered by character~function=limit narration by character perspective
omniscient narration~~narrative perspective~narrator knows multiple minds|unrestricted knowledge about characters;access across locations and times|narrator knows more than characters~function=provide broad narrative information
first-person narration~~narrative perspective~narrator uses first-person pronoun|speaks as I;narrating character participates in story|personal viewpoint~function=present story through participating speaker
second-person narration~~narrative perspective~addresses protagonist as you|uses second person;reader or character treated as addressee|narrative events directed toward you~function=present narrative through second-person address
third-person limited narration~~narrative perspective~third-person pronouns|uses he she or they;access largely limited to one character mind|restricted perspective~function=present third-person restricted viewpoint
zeugma~~rhetorical device~one word governs multiple terms|single governing verb;different senses applied to linked objects|semantic contrast~function=link different senses through one governing word
polyptoton~~rhetorical device~repeats words from same root|same lexical stem;different inflected or derived forms|rhetorical repetition~function=emphasize through morphological variation
asyndeton~~rhetorical device~omits conjunctions|absence of connecting conjunctions;series of coordinated elements|rapid presentation~function=accelerate or compress coordination
polysyndeton~~rhetorical device~repeated conjunctions|more conjunctions than customary;coordinates successive elements|rhythmic emphasis~function=emphasize linked elements through repeated conjunctions
anadiplosis~~rhetorical device~last word repeated|ending term of one clause;begins next clause|linked repetition~function=connect clauses by repetition
"""),entity_rows("""
beowulf~~genre=epic poem;language=old english
sir gawain and the green knight~~genre=chivalric romance;language=middle english
song of roland~chanson de roland~genre=epic poem;language=old french
nibelungenlied~song of the nibelungs~genre=epic poem;language=middle high german
shahnameh~book of kings~creator=ferdowsi;genre=epic poem;language=persian
the conference of the birds~conference of the birds~creator=attar of nishapur;genre=allegorical poem;language=persian
shakuntala~abhijnanasakuntalam~creator=kalidasa;genre=play;language=sanskrit
ramcharitmanas~~creator=tulsidas;language=awadhi;genre=epic poem
journey to the west~~creator=wu cheng'en;genre=novel;language=chinese
dream of the red chamber~story of the stone~creator=cao xueqin;genre=novel;language=chinese
water margin~outlaws of the marsh~genre=novel;language=chinese
romance of the three kingdoms~~creator=luo guanzhong;genre=historical novel;language=chinese
heike monogatari~tale of the heike~genre=war tale;language=japanese
oku no hosomichi~narrow road to the deep north~creator=matsuo basho;genre=haibun;language=japanese
kokoro~~creator=natsume soseki;genre=novel;language=japanese
i am a cat~~creator=natsume soseki;genre=novel;language=japanese
rashomon short story~rashomon~creator=ryunosuke akutagawa;genre=short story;language=japanese
snow country~~creator=yasunari kawabata;genre=novel;language=japanese
the sound of the mountain~sound of the mountain~creator=yasunari kawabata;genre=novel;language=japanese
journey to the center of the earth~~creator=jules verne;genre=novel;language=french
twenty thousand leagues under the seas~twenty thousand leagues under the sea~creator=jules verne;genre=novel;language=french
the count of monte cristo~count of monte cristo~creator=alexandre dumas;genre=novel;language=french
the three musketeers~three musketeers~creator=alexandre dumas;genre=novel;language=french
candide~~creator=voltaire;genre=satirical novella;language=french
tartuffe~~creator=moliere;genre=comedy;language=french
the misanthrope~misanthrope~creator=moliere;genre=comedy;language=french
phaedra play~phedre~creator=jean racine;genre=tragedy;language=french
the red and the black~red and the black~creator=stendhal;genre=novel;language=french
the charterhouse of parma~charterhouse of parma~creator=stendhal;genre=novel;language=french
pere goriot~father goriot~creator=honore de balzac;genre=novel;language=french
germinal~~creator=emile zola;genre=novel;language=french
the stranger~l'etranger~creator=albert camus;genre=novel;language=french
the plague novel~la peste~creator=albert camus;genre=novel;language=french
nausea novel~la nausee~creator=jean-paul sartre;genre=novel;language=french
no exit play~huis clos~creator=jean-paul sartre;genre=play;language=french
the sorrows of young werther~sorrows of young werther~creator=johann wolfgang von goethe;genre=epistolary novel;language=german
wilhelm meister's apprenticeship~~creator=johann wolfgang von goethe;genre=bildungsroman;language=german
the metamorphosis~kafka metamorphosis~creator=franz kafka;genre=novella;language=german
the castle novel~kafka castle~creator=franz kafka;genre=novel;language=german
death in venice~~creator=thomas mann;genre=novella;language=german
the magic mountain~magic mountain~creator=thomas mann;genre=novel;language=german
siddhartha novel~hesse siddhartha~creator=hermann hesse;genre=novel;language=german
steppenwolf~~creator=hermann hesse;genre=novel;language=german
all quiet on the western front~~creator=erich maria remarque;genre=novel;language=german
anna karenina~~creator=leo tolstoy;genre=novel;language=russian
the death of ivan ilyich~death of ivan ilyich~creator=leo tolstoy;genre=novella;language=russian
notes from underground~~creator=fyodor dostoevsky;genre=novella;language=russian
the idiot novel~dostoevsky the idiot~creator=fyodor dostoevsky;genre=novel;language=russian
eugene onegin~~creator=alexander pushkin;genre=verse novel;language=russian
the captain's daughter~captains daughter~creator=alexander pushkin;genre=novel;language=russian
dead souls~~creator=nikolai gogol;genre=novel;language=russian
the overcoat~gogol overcoat~creator=nikolai gogol;genre=short story;language=russian
fathers and sons~~creator=ivan turgenev;genre=novel;language=russian
the cherry orchard~cherry orchard~creator=anton chekhov;genre=play;language=russian
three sisters play~chekhov three sisters~creator=anton chekhov;genre=play;language=russian
master and margarita~the master and margarita~creator=mikhail bulgakov;genre=novel;language=russian
doctor zhivago~~creator=boris pasternak;genre=novel;language=russian
peer gynt~~creator=henrik ibsen;genre=play;language=norwegian
hedda gabler~~creator=henrik ibsen;genre=play
miss julie~~creator=august strindberg;genre=play;language=swedish
the house of bernarda alba~~creator=federico garcia lorca;genre=play;language=spanish
blood wedding~~creator=federico garcia lorca;genre=play;language=spanish
lazarillo de tormes~~genre=picaresque novel;language=spanish
one hundred years of solitude~~creator=gabriel garcia marquez;genre=novel;language=spanish
love in the time of cholera~~creator=gabriel garcia marquez;genre=novel;language=spanish
ficciones~~creator=jorge luis borges;genre=short story collection;language=spanish
the house of the spirits~~creator=isabel allende;genre=novel;language=spanish
hopscotch novel~rayuela~creator=julio cortazar;genre=novel;language=spanish
pedro paramo~~creator=juan rulfo;genre=novel;language=spanish
dom casmurro~~creator=machado de assis;genre=novel;language=portuguese
a grain of wheat~~creator=ngugi wa thiong'o;genre=novel;language=english
no longer at ease~~creator=chinua achebe;genre=novel;language=english
arrow of god~~creator=chinua achebe;genre=novel;language=english
season of migration to the north~~creator=tayeb salih;genre=novel;language=arabic
palace walk~~creator=naguib mahfouz;genre=novel;language=arabic
palace of desire~~creator=naguib mahfouz;genre=novel;language=arabic
sugar street~~creator=naguib mahfouz;genre=novel;language=arabic
the god of small things~~creator=arundhati roy;genre=novel;language=english
midnight's children~~creator=salman rushdie;genre=novel;language=english
train to pakistan~~creator=khushwant singh;genre=novel;language=english
gitanjali~~creator=rabindranath tagore;genre=poetry
the home and the world~~creator=rabindranath tagore;genre=novel;language=bengali
oedipus rex~oedipus the king~creator=sophocles;genre=tragedy;language=ancient greek
antigone play~~creator=sophocles;genre=tragedy;language=ancient greek
medea play~~creator=euripides;genre=tragedy;language=ancient greek
the bacchae~bacchae~creator=euripides;genre=tragedy;language=ancient greek
the oresteia~oresteia~creator=aeschylus;genre=tragic trilogy;language=ancient greek
lysistrata~~creator=aristophanes;genre=comedy;language=ancient greek
"""))
infer=G.infer
