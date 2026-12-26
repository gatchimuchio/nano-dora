# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: historical textual criticism."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_historical_textual_criticism",concept_rows("""
stemmatic textual criticism~~historical and textual analysis~manuscript variants used to reconstruct relationships among witnesses;genealogy helps infer earlier textual readings~function=analyze manuscript transmission
lectio difficilior principle~~historical and textual analysis~more difficult reading may be preferred when scribes tend to simplify;principle applied with contextual evidence~function=assess direction of textual change
lectio brevior principle~~historical and textual analysis~shorter reading may precede expansion in some contexts;omissions and copying habits must also be considered~function=evaluate textual variation direction
haplography~~historical and textual analysis~copyist omits repeated or similar sequence inadvertently;single occurrence replaces expected multiple occurrence~function=identify a copying omission mechanism
dittography~~historical and textual analysis~copyist inadvertently repeats character word or phrase;extra duplication occurs in textual transmission~function=identify copying repetition mechanism
homoeoteleuton~~historical and textual analysis~copyist jumps between similar endings and omits intervening text;eye skip creates lacuna in manuscript~function=explain omission by matching endings
codicology~~historical and textual analysis~material book structure and physical manuscript features studied;quire binding parchment and production evidence inform history~function=analyze manuscript as artifact
palaeographic dating~~historical and textual analysis~script forms abbreviations and writing habits compared with dated material;relative chronology inferred from handwriting evidence~function=estimate manuscript date range
provenance research~~historical and textual analysis~history of ownership custody or origin of object or document reconstructed;records help establish chain of possession~function=trace historical context of artifact
prosopographical method~~historical and textual analysis~biographical data of defined historical group collected systematically;shared attributes reveal networks and social patterns~function=analyze collective biography
microhistorical method~~historical and textual analysis~small event person or community examined in fine detail;local evidence illuminates broader historical structures~function=study historical relations through close scale
"""),entity_rows("""

"""))
infer=G.infer
