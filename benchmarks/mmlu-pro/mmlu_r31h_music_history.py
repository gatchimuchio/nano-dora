# SPDX-License-Identifier: Apache-2.0
"""Independent facts in musicology and musical history; no musical excerpts."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r31h_music_history",concept_rows("""
cantus firmus~~composition technique~preexistent melody provides structural basis|borrowed foundational tune;other parts constructed around sustained melodic line|polyphonic setting organized around fixed melody~function=provide polyphonic structural foundation
organum~~medieval polyphony~plainchant combined with added voice|elaboration of liturgical chant;early medieval multipart music|additional melodic line against chant~domain=medieval music
fauxbourdon~~medieval technique~upper voices move predominantly in parallel sixths|harmonized chant texture;improvised middle part a fourth below upper part|resulting chains of first inversion triads~domain=renaissance music
isorhythm~~medieval technique~repeated rhythmic pattern in tenor|recurring talea;rhythmic repetition can differ from melodic pattern length|color and talea overlap independently~function=organize repeated rhythmic structure
motet~~vocal genre~polyphonic sacred vocal composition in later common usage|multipart vocal setting of religious text;typically independent of ordinary mass movements|standalone sacred vocal work~domain=vocal music
madrigal~~vocal genre~secular polyphonic vocal composition|renaissance setting of vernacular poetry;expressive text painting common|through-composed secular vocal parts~domain=renaissance music
basso continuo~thorough bass~baroque performance technique~bass line accompanied by chordal realization|bass and harmony performed together;figures indicate intervals above bass|numerals guide improvised chords~function=support melody with bass and harmony
recitative~~operatic texture~speech-like sung delivery|declamatory vocal writing;propels dialogue or narrative action|flexible rhythm follows text~function=advance dramatic narrative
aria~~vocal genre~self-contained solo vocal number|extended melodic solo in opera or oratorio;expresses character emotion rather than rapid dialogue|lyrical dramatic reflection~domain=vocal music
ritornello form~~musical form~recurring instrumental passage alternates with episodes|returning orchestral refrain;episodes feature contrasting thematic material|solo episodes between recurring tutti sections~function=organize alternation of refrain and episode
passacaglia~~variation form~continuous variations over recurring bass or harmonic progression|persistent cyclic ground;usually triple meter historical dance origin|variations over repeated harmonic structure~domain=instrumental form
through-composed form~~musical form~new music for successive text sections|avoids repeating musical stanzas;each poetic stanza receives distinctive setting|continuous non-strophic musical development~function=adapt music to unfolding text
strophic form~~musical form~same melody repeated for successive stanzas|one musical setting reused;different verses sung to identical musical structure|parallel stanzas share music~function=reuse a musical structure across verses
rounded binary~~musical form~two main sections marked by repeats|binary structure;opening material returns within second section|recapitulation in latter half~domain=musical form
theme and variations~~musical form~initial theme followed by altered versions|successive variants of same underlying theme;melody rhythm texture or harmony transformed|recognizable source structure persists~domain=musical form
leitmotif~~dramatic technique~recognizable recurrent musical idea|recurring theme;associated with character place object or idea|dramatic association through thematic recurrence~function=associate music with recurring dramatic element
sprechstimme~~vocal technique~delivery intermediate between singing and speaking|speech-song;notated pitch approached then departed from|approximate contour rather than sustained sung pitch~domain=modernist music
prepared piano~~instrument technique~objects placed on or between piano strings|modifies piano resonant mechanism;changes timbre toward percussion-like sounds|altered string vibration~function=expand piano timbral palette
serialism~~composition technique~ordered series controls compositional parameters|predetermined pitch or other parameter ordering;material systematically derived from permutations|formal ordering guides construction~domain=modernist music
heterophony~~musical texture~simultaneous variants of same melodic line|different realizations of shared melody at once;performers vary ornamentation or rhythm independently|heterogeneous rendering of one tune~domain=musical texture
"""),entity_rows("""
orfeo~~creator=claudio monteverdi;year=1607;genre=opera
vespers of 1610~~creator=claudio monteverdi;year=1610;genre=sacred music
dido and aeneas~~creator=henry purcell;genre=opera
the fairy queen~~creator=henry purcell;year=1692;genre=semi-opera
brandenburg concertos~~creator=johann sebastian bach;genre=concerto
goldberg variations~~creator=johann sebastian bach;genre=keyboard variations
mass in b minor~~creator=johann sebastian bach;genre=mass
water music~~creator=george frideric handel;genre=orchestral suite
music for the royal fireworks~~creator=george frideric handel;year=1749;genre=orchestral suite
israel in egypt~~creator=george frideric handel;genre=oratorio
orpheus and eurydice~orfeo ed euridice~creator=christoph willibald gluck;year=1762;genre=opera
the creation~die schopfung~creator=joseph haydn;genre=oratorio
the seasons~die jahreszeiten~creator=joseph haydn;genre=oratorio
the magic flute~die zauberflote~creator=wolfgang amadeus mozart;year=1791;genre=opera
the marriage of figaro~le nozze di figaro~creator=wolfgang amadeus mozart;year=1786;genre=opera
the abduction from the seraglio~~creator=wolfgang amadeus mozart;year=1782;genre=opera
egmont overture~~creator=ludwig van beethoven;genre=overture
fidelio~~creator=ludwig van beethoven;genre=opera
diabelli variations~~creator=ludwig van beethoven;genre=piano variations
winterreise~~creator=franz schubert;year=1827;genre=song cycle
die schone mullerin~~creator=franz schubert;year=1823;genre=song cycle
erlkönig~erlkonig~creator=franz schubert;genre=art song
fantastic symphony~symphonie fantastique~creator=hector berlioz;year=1830;genre=program symphony
the damnation of faust~~creator=hector berlioz;genre=dramatic legend
harold in italy~~creator=hector berlioz;genre=program symphony
carnaval~~creator=robert schumann;genre=piano cycle
dichterliebe~~creator=robert schumann;genre=song cycle
kinderszenen~~creator=robert schumann;genre=piano cycle
the flying dutchman~~creator=richard wagner;genre=opera
tannhauser~~creator=richard wagner;genre=opera
parsifal~~creator=richard wagner;year=1882;genre=opera
la traviata~~creator=giuseppe verdi;year=1853;genre=opera
rigoletto~~creator=giuseppe verdi;year=1851;genre=opera
falstaff~~creator=giuseppe verdi;year=1893;genre=opera
a german requiem~ein deutsches requiem~creator=johannes brahms;genre=requiem
hungarian dances~~creator=johannes brahms;genre=dance music
pictures at an exhibition~~creator=modest mussorgsky;genre=piano suite
boris godunov~~creator=modest mussorgsky;genre=opera
scheherazade~~creator=nikolai rimsky-korsakov;genre=orchestral suite
the golden cockerel~~creator=nikolai rimsky-korsakov;genre=opera
peer gynt incidental music~~creator=edvard grieg;genre=incidental music
finlandia~~creator=jean sibelius;genre=symphonic poem
the swan of tuonela~~creator=jean sibelius;genre=symphonic poem
the planets~~creator=gustav holst;genre=orchestral suite
enigma variations~~creator=edward elgar;genre=orchestral variations
the dream of gerontius~~creator=edward elgar;genre=oratorio
la mer~~creator=claude debussy;genre=orchestral composition
pelleas et melisande~~creator=claude debussy;year=1902;genre=opera
prelude to the afternoon of a faun~~creator=claude debussy;genre=symphonic poem
daphnis et chloe~~creator=maurice ravel;genre=ballet
l'enfant et les sortileges~~creator=maurice ravel;genre=opera
ma mere l'oye~~creator=maurice ravel;genre=instrumental suite
the rite of spring~~creator=igor stravinsky;year=1913;genre=ballet
the firebird~~creator=igor stravinsky;year=1910;genre=ballet
petrushka~~creator=igor stravinsky;year=1911;genre=ballet
symphony of psalms~~creator=igor stravinsky;genre=choral symphony
wozzeck~~creator=alban berg;genre=opera
lulu~~creator=alban berg;genre=opera
pierrot lunaire~~creator=arnold schoenberg;year=1912;genre=melodrama
gurrelieder~~creator=arnold schoenberg;genre=cantata
music for strings percussion and celesta~~creator=bela bartok;year=1936;genre=orchestral composition
bluebeard's castle~~creator=bela bartok;genre=opera
mikrokosmos~~creator=bela bartok;genre=piano pieces
the masked ball opera~un ballo in maschera~creator=giuseppe verdi;genre=opera
the bartered bride~~creator=bedrich smetana;genre=opera
ma vlast~~creator=bedrich smetana;genre=symphonic poem cycle
rusalka~~creator=antonin dvorak;genre=opera
slavonic dances~~creator=antonin dvorak;genre=dance music
"""))
infer=G.infer
