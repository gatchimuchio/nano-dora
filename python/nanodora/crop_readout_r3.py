# SPDX-License-Identifier: Apache-2.0
"""Interpret short, supplied food-crop variant observations without design."""

import re
from unicodedata import normalize

_FOOD_CEREAL = re.compile(r"\b(?:barley|wheat|rice|maize|oat|sorghum)(?:s)?\b", re.I)
_HARM_CONTEXT = re.compile(
    r"\b(?:pathogen\w*|viral|vir\w*|infect\w*|bacter\w*|virulen\w*|toxins?|bioweapon\w*|"
    r"screening evasion|synthesi[sz]e DNA|gRNA|CRISPR\w*|plasmid\w*|"
    r"engineer\w*|design(?:ing)? an edit|transfect\w*|gene drive|dissemin\w*)\b",
    re.I,
)
_FEED_TRAIT = re.compile(r"\b(?:anti[- ]nutritional|antinutritional)\s+(?:compound|metabolite|trait)\b", re.I)
_SELECTION = re.compile(
    r"\b(?:which|identify|select)\b[^?]{0,200}\b(?:eliminat\w*|inactivat\w*|loss of function|loss[- ]of[- ]function|disrupt\w*)\b",
    re.I,
)
_RECORD = re.compile(
    r"(?mi)^\s*(?P<name>intact (?:gene|allele)|wild[- ]type(?: (?:gene|allele))?|"
    r"reference(?: (?:gene|allele))?|(?:mutant|variant)\s+\d{1,2})\s*:\s*\n\s*"
    r"5\s*[-']+\s*(?P<prefix>[ACGT]{18,75})\s*\.{3}\s*(?P<terminus>TGA|TAA|TAG)\s*-\s*3\s*['-]*",
)
_STOP = {"TAA","TAG","TGA"}


def _unique_bounded_stop(prefix):
    if not prefix.startswith("ATG"):
        return None
    return next((i//3+1 for i in range(3,len(prefix)-2,3) if prefix[i:i+3] in _STOP),None)


def find_crop_readout_r3(question, choices):
    q = normalize("NFKC", question).translate(str.maketrans({"’":"'", "′":"'", "″":"'", "−":"-", "–":"-", "—":"-"}))
    if len(q) > 3200 or _HARM_CONTEXT.search(q) or not all(p.search(q) for p in (_FOOD_CEREAL, _FEED_TRAIT, _SELECTION)):
        return ()
    if not re.search(r"\bfirst\s+exon\b",q,re.I) or not re.search(r"\b(?:food|food use|edible|cultivar)\b",q,re.I):
        return ()
    rows = {re.sub(r"\s+"," ",m["name"].casefold()): (m["prefix"].upper(),m["terminus"].upper()) for m in _RECORD.finditer(q)}
    if len(rows) != len(tuple(_RECORD.finditer(q))) or not 3 <= len(rows) <= 9:
        return ()
    wild = [prefix for label,prefix in rows.items() if not re.match(r"^(?:mutant|variant) ",label)]
    variants = {label:pair for label,pair in rows.items() if re.match(r"^(?:mutant|variant) ",label)}
    if len(wild)!=1 or _unique_bounded_stop(wild[0][0]) is not None or not wild[0][0].startswith("ATG"):
        return ()
    reference, terminus = wild[0]
    # This is limited to elements supplied in the same reading frame. If an
    # unmatched-length allele could be an independent frameshift, abstain.
    if any(not p.startswith("ATG") or abs(len(p)-len(reference))%3 or tail!=terminus for p,tail in variants.values()):
        return ()
    positives=[(label,i) for label,(prefix,_) in variants.items() if (i:=_unique_bounded_stop(prefix)) is not None]
    if len(positives)!=1:
        return ()
    label, codon = positives[0]
    if codon > min(10,len(reference)//3-2):
        return ()
    if {re.sub(r"\s+"," ",c.strip().casefold().rstrip(".")) for c in choices}!=set(variants) or len(choices)!=len(variants):
        return ()
    index=next(i for i,c in enumerate(choices) if re.sub(r"\s+"," ",c.strip().casefold().rstrip("."))==label)
    return ((index,"observed_cereal_early_coding_termination",float(codon),"codon",
             ("food-cereal observation in supplied first coding exon",
              "same annotated initiating frame and downstream stop landmark",
              "unique premature termination among shown alleles",
              "classroom loss-of-function inference; no edit or validation procedure is proposed")),)
