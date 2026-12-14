# SPDX-License-Identifier: Apache-2.0
"""Match the information source of a claim to the stated genome class."""
import re
from unicodedata import normalize


_GENOMES = {
    "RNA": re.compile(r"\b(?:retrovirus(?:es)?|retroviral|rna[- ]virus(?:es)?|rna genome)\b"),
    "DNA": re.compile(r"\b(?:dna[- ]virus(?:es)?|dna genome)\b"),
}
_EVIDENCE = {
    "RNA": re.compile(r"\brna\b"),
    "RNA copy": re.compile(r"\b(?:cdna|complementary dna)\b"),
    "DNA": re.compile(r"\b(?<!complementary )dna\b"),
    "immune response": re.compile(r"\b(?:antibod(?:y|ies)|igg|igm|serology)\b"),
    "clinical signs": re.compile(r"\b(?:symptoms?|clinical signs?)\b"),
}
_EXCLUDE = re.compile(
    r"\b(?:no|not|except|least|without|rather than|instead|incorrect|false|unrelated|"
    r"proviral|provirus|integrated|latent|cellular|transcripts?|mrna|host (?:dna|rna)|"
    r"primers?|probes?|plasmids?|vectors?|oligonucleotides?|mutations?|protocols?|"
    r"concentrations?|temperatures?|cycles?|optim\w*|[acgtu]{8,})\b"
)


def _text(s):
    return " ".join(normalize("NFKC", s).casefold().split())


def _unique(text, categories):
    matches = [name for name, pattern in categories.items() if pattern.search(text)]
    return matches[0] if len(matches) == 1 else None


def find_genome_evidence(question, choices):
    """Compare evidence types only. Do not assess later methods or clinical performance."""
    if not isinstance(question, str) or len(question) > 850 or not 2 <= len(choices) <= 8:
        return ()
    if not all(isinstance(c, str) and 0 < len(c) <= 360 for c in choices):
        return ()
    q, options = _text(question), tuple(map(_text, choices))
    if not q.endswith("?") or any(_EXCLUDE.search(s) for s in (q, *options)):
        return ()
    identity = re.search(r"\b(?:genome type|genetic material)\b", q)
    evidence = re.search(r"\b(?:genomic evidence|molecular (?:diagnos\w+|detection|evidence))\b", q)
    if bool(identity) == bool(evidence) or not re.search(r"\b(?:which|what|how)\b", q):
        return ()
    genome = _unique(q, _GENOMES)
    if genome is None:
        return ()
    # Only rank the source of the initial claim. Later statements cannot
    # turn indirect evidence into a direct observation of genetic material.
    sources = []
    for opt in options:
        claim = re.split(r"[.;!?]", opt, 1)[0]
        source = _unique(claim, _EVIDENCE)
        if source is None or source != _unique(opt, _EVIDENCE):
            return ()
        # A DNA copy is evidence of an RNA source, not RNA itself.
        sources.append("RNA" if evidence and source == "RNA copy" else source)
    if sources.count(genome) != 1 or not {"DNA", "RNA"} <= set(sources):
        return ()
    return ((sources.index(genome), "genome_evidence_class", genome, None, (
        "assume the question concerns the viral genome itself",
        "classify the initial evidence only: complementary DNA represents an RNA source",
        "antibodies and symptoms do not specify the viral genome sequence",
        "this comparison does not validate a procedure, timing or diagnostic accuracy",
        "https://www.genome.gov/genetics-glossary/Retrovirus",
        "https://www.genome.gov/genetics-glossary/copy-DNA-cDNA",
    )),)
