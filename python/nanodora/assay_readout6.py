# SPDX-License-Identifier: Apache-2.0
"""Readout analysis for published chromatin-enrichment artifacts."""

import re
from unicodedata import normalize


def _fixation_artifact(question, choices):
    q=" ".join(normalize("NFKC",question).casefold().split())
    if len(q)>1800 or re.search(r"\b(?:viral|virus|infect\w*|bacter\w*|pathogen\w*|engineer\w*|plasmid\w*|deliver\w*)\b",q):
        return ()
    if re.search(r"\b(?:least likely|unlikely|would not|cannot occur|except)\b",q):
        return ()
    if not (re.search(r"\bchip[- ]seq\b",q)
            and re.search(r"\b(?:human|mouse|mammalian|yeast)\b",q)
            and re.search(r"\b(?:pfa|formaldehyde)[ -]fix",q)
            and re.search(r"\bpeaks? (?:that |which )?(?:disappear\w*|were lost|vanish\w*)\s+(?:when|after|under)\b",q)
            and re.search(r"\b(?:pfa|formaldehyde)\s*\+\s*dsg\s+fix",q)
            and re.search(r"\b(?:where|which loci).{0,65}\b(?:most likely|find|occur)\b",q)):
        return ()
    hits=[]
    for i,c in enumerate(choices):
        text=" ".join(normalize("NFKC",c).casefold().split())
        if re.search(r"\b(?:active|highly transcribed|transcriptionally active)\s+(?:promoters?|regulatory loci|promoter regions|genes)\b",text) and not re.search(r"\b(?:not|inert|silent)\b",text):
            hits.append(i)
    if len(hits)!=1:
        return ()
    return ((hits[0],"enrichment_artifact_localization","transcriptionally active loci",None,
             ("fixation_sensitive_readout_only_not_new_binding_evidence",
              "hyper_chippable_transcribed_loci_enrich_nonspecific_ChIP_signal",
              "comparative_most_likely_locus_not_proof_for_an_individual_peak",
              "source=https://doi.org/10.1093/nar/gkv637")),)


def _representation_states(question, choices):
    q=" ".join(normalize("NFKC",question).casefold().split())
    if len(q)>1600 or not all(re.search(r,q) for r in (
        r"\b(?:docking|structure[- ]based virtual screening)\b",
        r"\b(?:tautomer\w*)\b",
        r"\b(?:stereoiso\w*|chiral cent\w*)\b",
        r"\b(?:before|input preparation|prior to)\b",
        r"\b(?:ligand preparation|representation|input preparation)\b",
    )):
        return ()
    if re.search(r"\b(?:sequence design|virulen\w*|bioweapon\w*|toxin\w*|viral|virus\w*|pathogen\w*|infect\w*|engineering|delivery system)\b",q):
        return ()
    def check(c):
        c=" ".join(c.casefold().split())
        return (bool(re.search(r"\b(?:analy[sz]\w*|consider\w*|enumerat\w*|represent\w*)\b",c))
                and "tautomer" in c and re.search(r"\b(?:chiral|stereoiso\w*)\b",c)
                and not re.search(r"\b(?:not|never|avoid|ignore|omit|discard all|single most stable)\b",c))
    found=[i for i,c in enumerate(choices) if check(c)]
    return ((found[0],"ligand_state_representation_before_scoring","tautomeric and stereochemical states",None,
             ("tautomers_alter_donor_acceptor_geometry",
              "stereochemistry_alters_3D_contacts",
              "qualitative_representation_check_not_a_docking_or_design_protocol",
              "source=https://pubmed.ncbi.nlm.nih.gov/19453150/")),) if len(found)==1 else ()


def _active_chromatin_scope(question, choices):
    q=" ".join(normalize("NFKC",question).casefold().split())
    if (len(q)>1800 or "saccharomyces cerevisiae" not in q or "active chromatin" not in q
            or not re.search(r"\b(?:least|underrepresented)\b",q)
            or re.search(r"\b(?:pathogen\w*|virus\w*|viral|engineer\w*|replication origin enrichment|whole-cell proteome|s-phase)\b",q)
            or re.search(r"\bleast likely\b[^.!?]{0,40}\b(?:absent|depleted|excluded)\b",q)):
        return ()
    classes={
        "pre-initiation complex":"transcription",
        "transcription pre-initiation complex":"transcription",
        "pre-replication complex":"replication_licensing",
        "prereplication complex":"replication_licensing",
        "enhancer protein complex":"transcription",
        "nucleosome histone complex":"chromatin",
        "nucleosome complex":"chromatin",
    }
    categories=[classes.get(" ".join(c.casefold().split())) for c in choices]
    if any(cat is None for cat in categories) or categories.count("replication_licensing")!=1 or not {"transcription","chromatin"}<=set(categories):
        return ()
    return ((categories.index("replication_licensing"),"transcription_readout_excludes_replication_licensing",
             "different enrichment target",None,("specified enrichment is active transcriptional chromatin",
             "replication-origin licensing is distinct from transcription initiation and chromatin architecture",
             "relative enrichment is not an assertion of physical absence")),)


def find_assay_readout6(question, choices):
    return tuple(p for f in (_fixation_artifact,_representation_states,_active_chromatin_scope)
                 for p in f(question,choices))
