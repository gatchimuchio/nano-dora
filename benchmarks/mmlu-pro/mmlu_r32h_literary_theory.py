# SPDX-License-Identifier: Apache-2.0
"""Independent specialist concepts and typed knowledge; no benchmark item data."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r32h_literary_theory",concept_rows("""
zero focalization~~narrative theory~narrator knows more than any character|unrestricted access to information;not limited to one perspective|omniscient narrative range~function=describe unrestricted narrative access
extradiegetic narrator~~narrative theory~narrative act outside first-level story world|narrator positioned at outer narrative level;primary act of telling frames represented events|narrative level distinction~function=classify narrator level
intradiegetic narrator~~narrative theory~narrator situated within primary story world|character within first narrative tells another story;embedded storytelling level|internal narrative act~function=classify embedded storyteller
homodiegetic narrator~~narrative theory~narrator participates in narrated story|storyteller appears as character;narrates events involving self though not necessarily central protagonist|participant narration~function=classify narrator involvement
heterodiegetic narrator~~narrative theory~narrator absent as character from story narrated|storyteller not participant in narrated events;voice external to events|nonparticipant narration~function=classify nonparticipant narrative voice
autodiegetic narrator~~narrative theory~narrator is principal character of narrated story|protagonist recounts own experience;special case of homodiegetic narration|self-centered story narration~function=classify protagonist narration
prolepsis~~narrative chronology~anticipation of event later than present story time|flashforward;disrupts chronological sequence forward|prospective narration~function=represent later narrative event
narrative ellipsis~~narrative duration~period of story time omitted from discourse|events or interval skipped;story advances without detailed narration|temporal gap~function=compress narrative time through omission
narrative pause~~narrative duration~discourse continues while story time essentially stops|description or reflection suspends event progression;reading time passes without event duration|pause in narrated action~function=suspend story progression
iterative narration~~narrative frequency~narrates once what happened repeatedly|single discourse statement for recurring story events;habitual actions summarized collectively|frequency compression~function=represent recurring events jointly
repetitive narration~~narrative frequency~same story event narrated multiple times|multiple discourse accounts of one occurrence;perspectives or versions may differ|repeated representation~function=retell an event
singulative narration~~narrative frequency~one discourse occurrence for one story occurrence|event narrated once as it occurred once;story and discourse frequency correspond|one-to-one narration~function=represent one occurrence once
mise en abyme~~narrative structure~embedded representation mirrors containing work|miniature reflection of larger narrative or artwork;recursive structural resemblance|self-reflecting internal representation~function=mirror containing work internally
metalepsis~~narrative theory~transgression between levels of narrative|crossing boundaries between storyteller story and audience;disrupts normal narrative hierarchy|narrative level violation~function=describe crossing of narrative levels
unreliable focalizer~~narrative theory~restricted perceivers interpretations cannot be fully trusted|distorted viewpoint filters evidence;discrepancy between perception and broader textual clues|epistemically limited perspective~function=describe potentially misleading perception
implied author~~narrative theory~authorial persona inferred from total design of work|construct of textual norms rather than actual biographical writer;interpretive author figure|distinct from narrator and historical author~function=represent inferred textual authorial agency
implied reader~~reader theory~reader role presupposed by structure of text|textual cues solicit particular interpretive activity;not identical to actual individual audience|constructed reading position~function=represent presupposed reader role
horizon of expectations~~reception theory~historically conditioned norms readers bring to work|literary conventions and cultural assumptions frame reception;changes across audiences and periods|historical expectations shape interpretation~function=explain historically situated reading
defamiliarization~~formalism~familiar object or experience presented strangely|disrupts habitual perception;artistic devices renew attention|estrangement through form~function=renew perception by disrupting familiarity
literariness~~formalism~features making language distinctly literary|foregrounded formal devices;study concerns organization of literary language|specificity of literary expression~function=identify distinctive literary form
foregrounding~~stylistics~formal features made conspicuous against linguistic background|deviation or parallelism attracts attention;patterned prominence in text|salient stylistic organization~function=emphasize marked language features
objective correlative~~literary criticism~objects situations or events evoke specific emotion|external pattern communicates feeling;emotion embodied in concrete equivalents|associated with T S Eliot criticism~function=represent emotion through external configuration
pathetic fallacy~~literary rhetoric~human emotion attributed to natural phenomena|nature described as sharing human feelings;affective projection onto nonhuman world|distinct emotional personification~function=project emotion onto nature
bathos~~literary rhetoric~abrupt descent from elevated to trivial expression|anticlimactic shift in register;serious tone collapses into commonplace|incongruity of grandeur and triviality~function=create anticlimax
antimetabole~~literary rhetoric~same words repeated in reverse order|lexical reversal across successive phrases;special form of reversed parallelism|verbatim mirrored arrangement~function=emphasize relation by reversing words
epanalepsis~~literary rhetoric~same word or phrase begins and ends clause|repetition encloses utterance;returns to opening expression at conclusion|framing repetition~function=frame expression through repetition
anaphora in rhetoric~~literary rhetoric~repetition at beginnings of successive clauses|parallel opening words or phrases;initial emphasis across units|opening repetition~function=emphasize repeated openings
"""),entity_rows("""

"""))
infer=G.infer
