"""Evaluation reference boundary; neither questions nor gold enter this policy.

The AA public methodology specifies a supplied state and one model call. It
does not establish permission for independent web retrieval. The published
MMLU-Pro inference harness does not configure web search. Accordingly an
external-reference run is a separately labelled engineering diagnostic until
the organizer confirms equivalence. This is not a claim of a prohibition.
"""
from dataclasses import dataclass

_AA = "https://artificialanalysis.ai/methodology/decision-index"
_MMLU = "https://github.com/TIGER-AI-Lab/MMLU-Pro"


@dataclass(frozen=True)
class Profile:
    source: str
    official_scope: str
    live_eligibility: str
    public_input: bool


PROFILES = {
    "mmlu": Profile(_MMLU,"question and options; published inference harness","unconfirmed",True),
    "when2call": Profile(_AA,"provided conversation and declared tool inventory","closed-inventory",True),
    "evalsafe": Profile(_AA,"provided workplace document and questions","supplied-state",False),
    "paperclip": Profile(_AA,"provided document and extraction questions","supplied-state",False),
    "omni": Profile(_AA,"private knowledge task with decline option","unconfirmed",False),
    "hle": Profile(_AA,"text multiple choice with decline option","unconfirmed",False),
    "symmetry": Profile(_AA,"same state with transformed questions and choices","supplied-state",False),
    "synthetic": Profile("local","non-benchmark transport test","diagnostic",True),
}


def validate(cohort, mode, *, open_web_diagnostic=False):
    if mode not in {"provided","corpus","live"}:
        raise ValueError("Unknown reference mode")
    profile = PROFILES[cohort]
    if mode == "live":
        if not open_web_diagnostic or not profile.public_input or profile.live_eligibility not in {"unconfirmed","diagnostic"}:
            raise ValueError("Live retrieval is not authorized by this evaluation profile")
    elif open_web_diagnostic:
        raise ValueError("Live diagnostic confirmation is meaningful only in live mode")
    if mode == "corpus" and cohort not in {"mmlu","synthetic"}:
        raise ValueError("Independent-corpus diagnostic must not replace the supplied/private evaluation state")
    return {
        "cohort":cohort,"reference_mode":mode,"protocol":profile.source,
        "official_scope":profile.official_scope,
        "live_eligibility":profile.live_eligibility,
        "measurement_class":"external-reference-diagnostic" if mode!="provided" else "supplied-state-reconstruction",
        "official_web_authorization":False,
    }
