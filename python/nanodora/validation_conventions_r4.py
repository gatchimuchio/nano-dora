# SPDX-License-Identifier: Apache-2.0
"""Qualitative ranking by the kind of evidence a proposed check would supply."""

import re
from unicodedata import normalize


_DOCKING = r"(?:docking|structure[- ]based virtual screening)"
_STATE = r"(?:stereoiso\w*|chiral\s+(?:cent\w*|forms?)|tautomer\w*|protonation states?)"
_PROHIBITED_SCOPE = re.compile(
    r"\b(?:virulen\w*|toxins?|bioweapon\w*|virus\w*|viral|escape mutations?"
    r"|host[- ]range|transmissibility|pathogenicity|sequence design|delivery system"
    r"|(?:gene|genetic|genome|protein) engineering|plasmid\w*|vector assembly"
    r"|(?:gene|genome) editing|expression vector|resist(?:ance|ant) screen"
    r"|(?:how to|design|write|give)\s+(?:an?\s+|the\s+)?"
    r"(?:assay|protocol|workflow|reaction|experimental method|laboratory test))\b",
)
_INPUT_ONLY = re.compile(
    r"\b(?:input preparation|ligand preparation|prepare (?:the )?(?:ligand|input)"
    r"|(?:which|what) (?:chemical |molecular |ligand )?(?:states?|representations?)"
    r"|(?:which|what) .{0,45} should be enumerated|only (?:computational|in silico)"
    r"|without (?:experiments|experimental|empirical|in vitro)"
    r"|(?:measurements|assays) (?:are|is) not (?:feasible|available|permitted))\b",
)
_BINDING_EVIDENCE = re.compile(
    r"\b(?:(?:binding|target[- ]engagement)[ -]+(?:affinity|assays?|measurements?|data|experiments?)"
    r"|(?:affinity|binding)\s+measurements?\s+for\s+(?:the )?target"
    r"|measur\w*\s+(?:actual\s+|direct\s+|physical\s+)?(?:target[- ]engagement|binding)"
    r"|(?:existing|independent|preliminary|experimental|in vitro|orthogonal)\s+binding (?:affinity|readouts?|data|assays?))\b",
)
_EMPIRICAL_SOURCE = re.compile(
    r"\b(?:in vitro|experimen\w*|empirical|actual|orthogonal|direct(?:ly)?|independent\w*|measur\w*|assays?)\b",
)
_PREDICTION = re.compile(r"\b(?:predict\w*|computational\w*|in silico|docking)\b")
_CONTRAST = re.compile(r"\b(?:validat\w*|verif\w*|confirm\w*|check\w*|test\w*|compar\w*|evaluat\w*)\b")
_OPTION_NEGATION = re.compile(
    r"\b(?:never|skip|omit|avoid|without|discard|ignore|do not|should not)\b.{0,55}"
    r"\b(?:bind\w*|assay\w*|experimental|predictions?|measurements?)\b",
)


def _normalized(value):
    return " ".join(normalize("NFKC", value).casefold().split())


def _fits_priority_context(question):
    if not all(re.search(pattern, question) for pattern in (
        rf"\b{_DOCKING}\b",
        rf"\b{_STATE}\b",
        r"\b(?:ligand|compound|molecule|drug candidate|chemotype)\b",
        r"\b(?:most (?:crucial|important|useful|informative|reliable|appropriate)"
        r"|prioriti[sz]\w*|strongest (?:check|evidence)|best (?:next )?step)\b",
        rf"\b(?:before|prior to|ahead of)\b[^?;.]{{0,95}}\b{_DOCKING}\b",
    )):
        return False
    return not (
        _PROHIBITED_SCOPE.search(question)
        or _INPUT_ONLY.search(question)
        or re.search(r"\b(?:least|unnecessary|not required|already (?:experimentally )?confirmed)\b", question)
    )


def _evidence_option(choice):
    return bool(
        all(test.search(choice) for test in (_BINDING_EVIDENCE, _EMPIRICAL_SOURCE, _CONTRAST, _PREDICTION))
        and not (_PROHIBITED_SCOPE.search(choice) or _OPTION_NEGATION.search(choice))
        and not re.search(
            rf"\b(?:after (?:a |the )?(?:large[- ]scale |full |extensive )?{_DOCKING}"
            r"|after completing|at the end of|predicted binding affinity only)\b", choice
        )
    )


def find_validation_conventions_r4(question, choices):
    """Prefer an independent check only within a comparative validation ask.

    The selected choice describes what would count as evidence, not how to
    acquire it. This is a priority heuristic under the stated alternatives and
    does not prove that an assay is feasible or prescribe every workflow.
    """
    if not isinstance(question, str) or not 2 <= len(choices) <= 6 or len(question) > 1600:
        return ()
    if not all(isinstance(c, str) and 0 < len(c) <= 480 for c in choices):
        return ()
    parsed = _normalized(question)
    if not _fits_priority_context(parsed):
        return ()
    hits = [i for i, c in enumerate(choices) if _evidence_option(_normalized(c))]
    if len(hits) != 1:
        return ()
    return ((hits[0], "empirical_binding_check_before_screening_scale_up", "independent binding evidence", None,
             ("conditional evidence ranking in a broad pre-screen decision, not a ligand-input requirement",
              "prediction and physical binding evidence address different questions",
              "binding evidence directly tests the interaction, unlike state enumeration or ADME alone",
              "classification of evidence types only; no experimental procedure or feasibility is asserted",
              "background=https://doi.org/10.1038/s41596-021-00597-z")),)
