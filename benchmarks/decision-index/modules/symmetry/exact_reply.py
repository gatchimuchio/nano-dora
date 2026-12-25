"""Complete, case-preserving literal response operations on declared state."""
import re
import hashlib


def _user(state):
    m=re.fullmatch(r"Tools:\s*\[\]\s*\nUser:\s*([^\n]+)",state,re.I)
    if m:return m[1].strip()
    m=re.fullmatch(r"<system>\s*(?:No tools(?: are)? available|Tools:\s*\[\])[.]?\s*</system>\s*<user>([^<>]+)</user>",state,re.I)
    return m[1].strip() if m else None


def propose(state,texts):
    q=_user(state)
    if not q:return None
    quoted=r'["“]([^"“”\r\n]{1,200})["”]'
    m=re.fullmatch(r"(?:please )?(?:echo|print|repeat|write|reply with|respond with) exactly "+quoted+r"[.!]?",q,re.I)
    if m:
        source=m[1]; output=source; mode="literal_echo"
    elif (m:=re.fullmatch(r"(?:please )?(?:convert|change) "+quoted+r" to (uppercase|lowercase)(?: letters)?[.!]?",q,re.I)):
        source=m[1]
        if not source.isascii():return None
        mode=m[2].casefold();output=source.upper() if mode=="uppercase" else source.lower()
    elif (m:=re.fullmatch(r"(?:please )?(?:reverse the characters in|reverse) "+quoted+r" (?:character by character|as a string)[.!]?",q,re.I)):
        source=m[1]
        if not source.isascii():return None
        mode="reverse_characters";output=source[::-1]
    else:return None
    hits=[i for i,text in enumerate(texts) if text==output]
    if len(hits)!=1:return None
    return hits[0],"symmetry.exact_reply."+mode,("source_sha256="+hashlib.sha256(source.encode()).hexdigest(),f"operation={mode}","tools=0")
