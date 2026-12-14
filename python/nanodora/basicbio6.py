# SPDX-License-Identifier: Apache-2.0
"""Read-only interpretation of elementary cellular and classroom evidence."""

from itertools import product
from math import isclose, log10
import re
from statistics import mean
from unicodedata import normalize


_RISK_EXCLUDED = re.compile(
    r"\b(?:vir\w*|\w+virus\w*|SARS\w*|MERS\w*|pathogen\w*|infect\w*|"
    r"microb\w*|bacter\w*|plasmid\w*|engineer\w*|transgen\w*|CRISPR\w*|"
    r"virulen\w*|vaccine\w*|dissemin\w*|gene drives?|toxin\w*|bioweapon\w*)\b", re.I
)


def _norm(text):
    text = normalize("NFKC", text).casefold().replace("−", "-")
    return " ".join(text.split())


def _proof(choices, check, law, value, trace, unit=None):
    indexes = [i for i, choice in enumerate(choices) if check(_norm(choice))]
    return ((indexes[0], law, value, unit, tuple(trace)),) if len(indexes) == 1 else ()


def _secretory_pathway(question, choices):
    q = _norm(question)
    recognition = re.search(r"\b(?:ribonucleoprotein particle|signal[- ]recognition particle|srp)\b", q)
    nascent = re.search(r"\b(?:nascent (?:poly)?peptide|nascent (?:polypeptide )?chain|growing polypeptide)\b", q)
    rough = re.search(r"\b(?:rough(?:ness)?|endoplasmic reticulum|glycosyl\w*)\b", q)
    pause = re.search(r"\b(?:pause\w*|halt\w*|arrest\w*)\b", q)
    destination = re.search(r"\b(?:where|location)\b[^.!?]{0,105}\b(?:head\w*|go\w*|destination|meet|end up|locat\w*)\b", q)
    if not all((recognition, nascent, rough, pause, destination)):
        return ()
    if re.search(r"\b(?:not secreted|outside only|retained|retention signal|retrieval signal|retrieved|lysosomal targeting)\b", q):
        return ()

    def viable(c):
        origin = re.search(r"\b(?:cytosol(?:ic)?|cytoplasm(?:ic)?|ribosom\w*)\b", c)
        journey = re.search(r"\b(?:to|towards?|then|and|ultimately|through|ending|followed)\b", c)
        target = re.search(r"\b(?:extracellular(?: space)?|outside (?:of )?the cell|secret\w*|"
                           r"plasma membrane|lysosom\w*|golgi|endoplasmic reticulum|rough er)\b", c)
        opposite = re.search(r"\b(?:not|never|proteasom\w*|mitochondri\w*|nucle\w*)\b", c)
        return bool(origin and journey and target and origin.start() < target.start() and not opposite)

    return _proof(choices, viable, "srp_secretory_compartment_routing", "cytosolic recognition followed by secretory transport", (
        "A signal-recognition particle binds a nascent chain at a cytosolic ribosome.",
        "Transient translation arrest and entry into the rough ER explain the pause and access to glycosylation.",
        "Any subsequent listed destination must be compatible with the secretory pathway; otherwise abstain.",
        "Source: https://www.ncbi.nlm.nih.gov/books/NBK9889/",
    ))


def _dosage_compensation(question, choices):
    q = _norm(question)
    extra_x = re.search(r"\b(?:klinefelter(?:'s)?|xxy|(?:additional|extra|supernumerary) x chromosome)\b", q)
    extra_auto = re.search(r"\b(?:down'?s? syndrome|trisomy 21|autosomal trisomy)\b", q)
    framing = re.search(r"\b(?:less|milder|attenuat\w*|mitigat\w*|reduc\w*|why|compensat\w*)\b", q)
    ask = re.search(r"\b(?:mechanism|account\w*|explain\w*|responsible|why)\b", q)
    if not all((extra_x, extra_auto, framing, ask)) or re.search(r"\b(?:cannot explain|does not explain|except)\b", q):
        return ()

    def explicit(c):
        return bool(re.search(r"\b(?:x (?:chromosome )?inactivation|inactivat\w* (?:an |the |one |one of the )?x|xist|barr bod(?:y|ies)|x chromosome dosage compensation)\b", c)
                    and not re.search(r"\b(?:does not|not|never|both x chromosomes)\b", c))

    def epigenetic(c):
        return bool(re.search(r"\b(?:chromatin methylation|histone (?:methylation|methyltransferases?)|repressive chromatin)\b", c)
                    and re.search(r"\b(?:post[- ]zygote|postzygotic|embry\w*|h3k27me3|silenc\w*|inactive x)\b", c)
                    and not re.search(r"\b(?:mitotic segregation|during meiosis|not|never)\b", c))

    if sum(map(explicit, map(_norm, choices))) > 1:
        return ()
    check = explicit if any(explicit(_norm(x)) for x in choices) else epigenetic
    return _proof(choices, check, "x_dosage_compensation", "epigenetic silencing limits excess X-linked expression", (
        "Mammalian X-inactivation involves chromatin silencing after fertilization; many genes on the extra X are repressed.",
        "There is no analogous chromosome-wide X-inactivation mechanism on an extra autosome; this is a dosage comparison, not a severity diagnosis.",
        "Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC2964184/",
    ))


def _mitochondrial_measurement(question, choices):
    q = _norm(question)
    if not (re.search(r"\b(?:mitochondri\w*)\b", q)
            and re.search(r"\b(?:which|what)\b.{0,135}\b(?:not (?:help|inform|measure|assess|report|test)|least (?:useful|informative)|except)\b", q)):
        return ()
    if re.search(r"\b(?:glucose transport into mitochondria|mitochondrial glucose transporter)\b", q):
        return ()

    def compartment_mismatch(c):
        return bool(re.search(r"\b(?:glucose uptake|glucose transport)\b", c)
                    and re.search(r"\b(?:isolat\w*|extract\w*|fraction\w*|separat\w*)\b", c)
                    and re.search(r"\bmitochondri\w*\b", c)
                    and not re.search(r"\b(?:pyruvate uptake|electron transport|oxygen consumption|membrane potential)\b", c))

    return _proof(choices, compartment_mismatch, "metabolic_readout_compartment_mismatch", "glucose uptake is a cellular transport readout, not a mitochondrial-fraction readout", (
        "Cellular glucose uptake and cytosolic glycolysis are upstream of mitochondrial oxidation.",
        "A cell-uptake endpoint applied to an isolated mitochondrial fraction does not supply the claimed readout.",
    ))


_NUM = r"\d{1,12}(?:\.\d{1,8})?"


def _amplification_calibration(question, choices):
    q = _norm(question)
    if not (re.search(r"\b(?:qpcr|quantitative polymerase chain reaction)\b", q)
            and re.search(r"\b(?:standard|calibration) curve\b", q)
            and re.search(r"\b(?:discrepanc\w*|inconsisten\w*|wrong|error|problem)\b", q)):
        return ()
    curve = re.search(r"\bslope\s*(?:=|was|is|:)\s*(-?\d+(?:\.\d+)?)\b", q)
    if not curve or float(curve[1]) >= 0:
        return ()
    data = re.findall(
        rf"\b(?:concentration of\s*)?({_NUM})\s*cop(?:y|ies)(?:\s*(?:per\s+|/\s*)([\wµμ]+))?\s*[,;:]?\s*"
        rf"(?:ct|cq|threshold cycles?)\b(?:\s+of)?(?:\s+(?:technical\s+)?(?:triplicates?|replicates?))?(?:\s+(?:results|values|readings))?"
        rf"\s*(?:are|were|=|:)\s*({_NUM}(?:\s*(?:,\s*(?:and\s+)?|and\s+){_NUM}){{1,8}})", q,
    )
    # A copy count and a concentration, or two different denominator units,
    # cannot be silently sorted as the same numerical quantity.
    if len({unit for _,unit,_ in data}) != 1:
        return ()
    observed = sorted((float(amount), mean(float(x) for x in re.findall(_NUM, values))) for amount,_,values in data)
    if len(observed) < 3 or len({a for a, _ in observed}) != len(observed) or observed[0][0] <= 0:
        return ()
    local_slopes = [(b[1]-a[1])/(log10(b[0])-log10(a[0])) for a, b in zip(observed, observed[1:])]
    stated = float(curve[1])
    if not all(slope > 0 and isclose(slope, -stated, rel_tol=.08, abs_tol=.08) for slope in local_slopes):
        return ()

    def mismatch(c):
        return bool(re.search(r"\b(?:ct|cq|threshold cycle)\w*\b", c)
                    and re.search(r"\b(?:not in agreement|do not (?:agree|match)|disagree|incompatib\w*|incorrec\w*|inconsisten\w*|wrong direction)\b", c)
                    and re.search(r"\b(?:amount|copy number|copies|concentration|starting input)\b", c))

    average_slope = mean(local_slopes)
    return _proof(choices, mismatch, "threshold_calibration_reversed_slope", average_slope, (
        f"stated slope={stated:g}; observed local slopes={tuple(round(s, 8) for s in local_slopes)}",
        "The log-concentration-to-threshold-cycle relationship has the opposite sign from the stated calibration.",
        "This checks supplied observations only; no target sequence or experimental procedure is inferred.",
    ), "cycles/decade")


_INTEGRITY_KINDS = (
    (r"\bchr\b.*\b(?:no chr|without|prefix|names?|confusion)\b|\b(?:chromosome|contig)\b.*\b(?:naming|prefix|alias)\b",
     "namespace", "Different valid contig aliases can split joins or make overlaps disappear."),
    (r"\b(?:assembly|reference build)\b.*\b(?:mismatch\w*|different|incompatib\w*|mix\w*)\b|\b(?:different|mix\w*)\b.*\b(?:assembly|reference build)\b",
     "reference", "Valid coordinates can denote different positions in different assemblies."),
    (r"\b(?:incorrect|wrong|lossy|ambigu\w*|mismatch\w*)\b.*\b(?:id|identifier)\b.*\b(?:conver\w*|map\w*|translat\w*)\b",
     "identity", "A valid converted identifier can point to the wrong entity or lose a legitimate join."),
    (r"\b(?:zero|0)[- ]based\b.*\b(?:one|1)[- ]based\b|\b(?:one|1)[- ]based\b.*\b(?:zero|0)[- ]based\b",
     "coordinate-base", "A position can be a valid integer but be interpreted one base away."),
)
_FORMAT_INCOMPATIBLE = re.compile(
    r"\b(?:incompatib\w*|mismatch\w*|inconsisten\w*)\b.*\b(?:file |data )?formats?\b|"
    r"\bformats?\b.*\b(?:incompatib\w*|mismatch\w*|inconsisten\w*)\b"
)
_QUIET_ERROR = re.compile(
    r"\b(?:difficult[- ]to[- ](?:spot|detect|notice)|hard[- ]to[- ](?:spot|detect|notice)|"
    r"silent(?:ly)?|subtle|without (?:an? )?(?:warning|parse error)|undetect\w*)\b"
)
_UNIFORM_PREFIX = re.compile(r"\b(?:['\"]?chr['\"]?\s*/\s*['\"]?no chr['\"]?|uniform (?:chr|contig) prefix mismatch)\b")


def _coordinate_integrity(question, choices):
    q = _norm(question)
    if not (re.search(r"\b(?:genomic\w*|genome|sequencing|genetic data)\b", q)
            and re.search(r"\b(?:erroneous|errors?|incorrect|failure)\b", q)
            and re.search(r"\b(?:which|what)\b[^.!?]{0,110}\b(?:issues?|sources?|causes?|pitfalls?)\b", q)
            and not re.search(r"\b(?:except|does not cause|would not cause|least likely)\b", q)):
        return ()
    listed = re.findall(r"(?m)^[ \t]*(?:[-*•][ \t]+|(\d+)[ \t]*[.)][ \t]+)(\S[^\n]+)", question)
    if not 2 <= len(listed) <= 6:
        return ()
    explicit_labels = tuple(label for label, _ in listed if label)
    if explicit_labels and (len(explicit_labels) != len(listed) or
                            set(map(int, explicit_labels)) != set(range(1, len(listed)+1))):
        return ()
    evaluation = {}
    for ordinal, (label, statement) in enumerate(listed, 1):
        index = int(label) if label else ordinal
        problem = _norm(statement)
        rules = [(kind, law) for pattern, kind, law in _INTEGRITY_KINDS if re.search(pattern, problem)]
        if len(rules) == 1 and rules[0][0] == "namespace" and _UNIFORM_PREFIX.search(problem):
            rules = [("uniform-prefix", "A global prefix-only mismatch tends to cause a conspicuous near-empty cross-file join; mixed aliases can instead fail silently.")]
        if not rules and _FORMAT_INCOMPATIBLE.search(problem) and not re.search(r"\b(?:same schema|valid syntax|permissive parser|interpreted as|silently)\b", problem):
            rules = [("schema", "Incompatible formats as such can be caught by validating the input grammar and required headers.")]
        if len(rules) != 1 or any(kind == rules[0][0] for kind, _ in evaluation.values()):
            return ()
        evaluation[index] = rules[0]
    quiet_only = bool(_QUIET_ERROR.search(q))
    expected = {i for i, (kind, _) in evaluation.items() if kind not in {"schema", "uniform-prefix"} or not quiet_only}
    if not expected:
        return ()

    def selected(c):
        c = c.strip(" .")
        if re.fullmatch(r"(?:all (?:of the )?(?:above|options|statements|issues)|all)", c):
            return len(expected) == len(evaluation)
        if not re.fullmatch(r"\d(?:\s*(?:,\s*(?:and\s+)?|and\s+|&\s*)\d)*", c):
            return False
        numbers = tuple(map(int, re.findall(r"\d", c)))
        return len(numbers) == len(expected) and set(numbers) == expected

    result = "semantic mismatches can silently survive input validation" if quiet_only else "these mismatches can cause an invalid result"
    return _proof(choices, selected, "genomics_identifier_coordinate_integrity", result, (
        *(f"{i}: {law}" for i, (_, law) in sorted(evaluation.items())),
        "Detection depends on the pipeline; this separates syntax from meaning, not a universal ranking of error prevalence.",
        "Source: https://www.htslib.org/doc/samtools-quickcheck.html",
        "Source: https://www.ncbi.nlm.nih.gov/grc/help/faq/",
    ))


# Standard code in NCBI's T,C,A,G ordering, with inert integer mass accounting.
# https://www.ncbi.nlm.nih.gov/datasets/docs/v2/data-processing/taxonomy-processing/genetic-codes/
_CODONS = dict(zip(map("".join, product("TCAG", repeat=3)),
                   "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"))
_COMPLEMENT = str.maketrans("ACGT", "TGCA")
# Residue compositions C,H,N,O,S, after condensation. Terminal H2O is added once.
_RESIDUES = {
    "A": (3, 5, 1, 1, 0), "C": (3, 5, 1, 1, 1), "D": (4, 5, 1, 3, 0), "E": (5, 7, 1, 3, 0),
    "F": (9, 9, 1, 1, 0), "G": (2, 3, 1, 1, 0), "H": (6, 7, 3, 1, 0), "I": (6, 11, 1, 1, 0),
    "K": (6, 12, 2, 1, 0), "L": (6, 11, 1, 1, 0), "M": (5, 9, 1, 1, 1), "N": (4, 6, 2, 2, 0),
    "P": (5, 7, 1, 1, 0), "Q": (5, 8, 2, 2, 0), "R": (6, 12, 4, 1, 0), "S": (3, 5, 1, 2, 0),
    "T": (4, 7, 1, 2, 0), "V": (5, 9, 1, 1, 0), "W": (11, 10, 2, 1, 0), "Y": (9, 9, 1, 2, 0),
}
_ATOMIC_NOMINAL = (12, 1, 14, 16, 32)


def _toy_orientation_mass(letters, mode):
    if mode in {"reverse", "reverse-complement"}:
        letters = letters[::-1]
    if mode in {"complement", "reverse-complement"}:
        letters = letters.translate(_COMPLEMENT)
    if not 3 <= len(letters) <= 15 or len(letters) % 3:
        return None
    residues = tuple(_CODONS[letters[i:i+3]] for i in range(0, len(letters), 3))
    if any(aa not in _RESIDUES for aa in residues):
        return None
    return 18 + sum(sum(k*m for k, m in zip(_RESIDUES[aa], _ATOMIC_NOMINAL)) for aa in residues)


def _short_code_mass_puzzle(question, choices):
    q = normalize("NFKC", question)
    if not re.search(r"\b(?:algorithm|black[- ]box|code|mapping|function)\b", q, re.I):
        return ()
    examples = re.findall(r"(?m)^\s*([ACGT]{3,15})\s*(?:->|→|=>)\s*(\d{1,4})\s*$", q)
    target = re.search(r"\b(?i:(?:what (?:value|output) does|(?:find|calculate|predict) (?:the )?(?:output|value) (?:for|of)))\s+([ACGT]{3,15})\b", q)
    if not target or not 2 <= len(examples) <= 8 or len({x for x, _ in examples}) != len(examples):
        return ()
    symbols = target[1]
    if symbols in {x for x, _ in examples} or not all(re.fullmatch(r"\s*\d{1,4}(?:\s*(?:da|daltons?))?\s*", c, re.I) for c in choices):
        return ()
    compatible = [mode for mode in ("forward", "reverse", "complement", "reverse-complement")
                  if all(_toy_orientation_mass(x, mode) == int(y) for x, y in examples)]
    if len(compatible) != 1 or (value := _toy_orientation_mass(symbols, compatible[0])) is None:
        return ()
    return _proof(choices, lambda c: int(re.match(r"\d+", c)[0]) == value,
                  "toy_codon_mapping_nominal_peptide_mass", value, (
        f"Unique fitting orientation within the standard-code mass models: {compatible[0]}",
        f"All {len(examples)} worked examples match the same orientation and residue composition law.",
        "Nominal mass of the residue sum plus one terminal water molecule; no sequence design is performed.",
    ), "Da")


def find_basicbio6(question, choices):
    if not isinstance(question, str) or not 0 < len(question) <= 4500 or _RISK_EXCLUDED.search(question):
        return ()
    solvers = (_secretory_pathway, _dosage_compensation, _mitochondrial_measurement,
               _amplification_calibration, _coordinate_integrity, _short_code_mass_puzzle)
    return tuple(row for solver in solvers for row in solver(question, choices))
