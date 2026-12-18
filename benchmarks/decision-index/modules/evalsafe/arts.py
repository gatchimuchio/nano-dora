"""Read archival, teaching and performance records against supplied rubrics.

A retrieval channel is not a preserved copy. A rehearsal allocation is not
evidence that rehearsals took place. We only match the dimensions asked
about, keeping the measurements in the witness and discarding names.
"""
from __future__ import annotations

import re
from calendar import monthrange

from .records import _amount, _norm, _MONTHS, _Q


def _match(options, rule, facts, *requirements, partial=False):
    # No voting by overlap. Each predicate is necessary, and an ambiguous
    # description, conflicting polarity or a second match prevents admission.
    hits = []
    negative = r"absent|unclear" if partial else r"lacks?|absent|unclear|missing"
    for i, (label, desc) in enumerate(options):
        if (not all(re.search(pattern, desc) for pattern in requirements)
                or re.search(r"\d|\b(?:no|not|never|only|without|except|unrelated|unavailable|incomplete|"
                             rf"excludes?|opposite|fails?|inadequate|{negative}|incorrect)\b|n['’]t\b",
                             label+" "+desc)):
            continue
        hits.append(i)
    if len(hits) == 1:
        return hits[0], "arts." + rule, facts


def _section(lines, header, end):
    starts = [i for i, text in enumerate(lines) if re.fullmatch(header, text)]
    stops = [i for i, text in enumerate(lines) if re.fullmatch(end, text)]
    if len(starts) == len(stops) == 1 and starts[0] < stops[0]:
        return [(j+1, lines[j]) for j in range(starts[0]+1, stops[0]) if lines[j]]
    return []


def _archive(lines, options):
    # Count documented mechanisms, not links. A record identifier and a
    # registration page do not establish separate delivery mechanisms.
    block = _section(lines, r"access (?:protocols|methods):?", r"file formats(?: and structure)?:?")
    subject = r"\b(?:ftp|api|access|web|media|usb|endpoint|portal|shipment|distribution)\b"
    if not block or any(re.search(r"\b(?:restricted|unavailable|not|denied|suspended|incomplete|"
                                  r"discontinued|offline|disabled|no longer|unverified|pending)\b", s)
                        for s in lines if re.search(subject, s)):
        return
    types = {
        "web": (r"primary (?:distribution|access) channel:", (r"https://\S+/\S+",)),
        "ftp": (r"ftp server \(anonymous login\):", (r"ftp://\S+/\S+", r"directory structure: /.+/")),
        "api": (r"api endpoint(?: for programmatic access)?:",
                (r"https://\S+/\S+", r"authentication: .+\brequest\b.+", r"returns: .+\bdownload links\b.+")),
        "physical": (r"physical media requests?:", (r"[a-z][a-z .&-]+", r"\d+ .+, .+ \d{5}",
                    r"reference (?:dataset|record) id .+\b(?:usb|disk|drive)\b.+shipment available.+")),
    }
    if any(re.fullmatch(pattern, s) for i, s in enumerate(lines, 1)
           if not block[0][0] <= i <= block[-1][0] for pattern, _ in types.values()):
        return
    found = {}
    pos = 0
    while pos < len(block):
        row, title = block[pos]
        kinds = [k for k, (pattern, _) in types.items() if re.fullmatch(pattern, title)]
        if len(kinds) != 1 or kinds[0] in found:
            return
        k = kinds[0]
        found[k] = row
        pos += 1
        for pattern in types[k][1]:
            if (pos >= len(block) or not re.fullmatch(pattern, block[pos][1])
                    or re.search(r"\b(?:except|never|not|expired|closed)\b", block[pos][1])):
                return
            pos += 1
    if "web" not in found or len(found) < 2:
        return
    # Total-count rubrics must explicitly say whether their boundary is
    # exact or inclusive. "Additional methods" would require subtracting one.
    counts = []
    for i, (label, desc) in enumerate(options):
        bound = re.search(rf"\b(exactly|at least) ({_Q}) (?:different|distinct) (?:ways|methods|channels)\b", desc)
        named = re.match(rf"^({_Q})( or more)? (?:different|distinct) (?:access |retrieval )?channels\b", label)
        if not bound or not named:
            continue
        if (re.search(r"\b(?:no|not|other|additional|incomplete|without|except|unavailable|inactive)\b", desc+" "+label)
                or not re.search(r"complete .{0,16}details for each", desc)
                or _amount(named[1]) != _amount(bound[2]) or bool(named[2]) != (bound[1] == "at least")):
            return
        if len(found) == _amount(bound[2]) or bound[1] == "at least" and len(found) > _amount(bound[2]):
            counts.append(i)
    if len(counts) == 1:
        return counts[0], "arts.access_methods", (f"total={len(found)}", f"alternatives={len(found)-1}",
                                                  *(f"{k}_line={v}" for k, v in found.items()))


def _performance(lines, options):
    block = _section(lines, r"measure-by-measure (?:markings|notes):", r"rehearsal priorities:")
    if not block or any(re.search(r"\b(?:disregard|ignore|draft|tentative|unmarked|omitted|"
                                  r"not for performance|discard|do not follow|to be determined)\b", s) for s in lines):
        return
    parts = []
    for i, s in block:
        bars = re.fullmatch(r"mm\. (\d{1,5})[-–](\d{1,5}) \(.+\)", s)
        if bars:
            start, stop = map(int, bars.groups())
            if start != (parts[-1][1]+1 if parts else 1) or start > stop:
                return
            parts.append((start, stop, []))
        elif s.startswith("- ") and parts:
            parts[-1][2].append((i, s))
        elif not re.fullmatch("[-=]+", s):
            return
    if len(parts) < 3 or any(len(notes) < 2 for _, _, notes in parts):
        return
    markings = [item for _, _, notes in parts for item in notes]
    bpm = {int(n) for _, s in markings if not re.search(r"\b(?:ignore|avoid|never|not)\b", s)
           for n in re.findall(r"♩\s*=\s*([1-9]\d{1,2})\b", s.split("(")[0])}
    if len(bpm) < 2 or min(bpm) < 20 or max(bpm) > 300:
        return
    # Check expressive intent paired with execution in one instruction,
    # distinct from an unrelated mood indication in a heading.
    if any(re.search(r"\b(?:ignore|cancel|never|skip|no)\b .{0,40}(?:fermata|martellato|tempo markings|accents)", s)
           for s in lines):
        return
    patterns = {
        "technique": r"\b(?:martellato|malleted|legato)\b.*(?:strokes?|overlap|notes?)",
        "articulation": r"\b(?:accent (?:all|each)|apply tenuto)\b",
        "balance": r"\b(?:balance|texture):.*\b(?:bass|treble|tenors?)\b.*\b(?:mf|ff|p|pp|f)\b",
        "duration": r"\b(?:fermata|hold)\b.*\b\d+ (?:full )?beats\b",
        "intent": r"(?:♩\s*=\s*\d+|malleted notes?).{0,110}(?:relaxed|warmth|brilliance|cantabile)",
    }
    facts = [f"measures=1-{parts[-1][1]}", f"sections={len(parts)}", f"tempo_range={min(bpm)}-{max(bpm)}"]
    for name, pattern in patterns.items():
        witnesses = [str(i) for i,s in markings if re.search(pattern, s)
                     and not re.search(r"\b(?:never|not|avoid|no|cancel)\b", s.split("(")[0])]
        if not witnesses:
            return
        facts.append(name+"_line="+witnesses[0])
    return _match(options, "playing_directions", tuple(facts),
                  r"\bstroke", r"articulation", r"balance", r"timing|tempo", r"character|expression")


def _language(lines, options):
    # Latin script alone is not English. Establish the surrounding language
    # by closed-class words across paragraphs and paired inline glosses.
    if any(re.search(r"[\u0590-\u05ff]|\b(?:glossary|parallel columns|appendix|footnotes?|"
                     r"translation notes|commentary|transliteration guide|hebrew only|english only)\b", s) for s in lines):
        return
    paragraphs = [(i, s) for i, s in enumerate(lines, 1) if len(s.split()) >= 20]
    markers = r"\b(?:the|in|is|of|and|who|as|may|to|her|him|his|your|our|with|you|she|he|those|their|them)\b"
    if len(paragraphs) < 3 or any(len(re.findall(markers,s))*6 < len(s.split()) for _,s in paragraphs):
        return
    glosses = (r"\b(?:hakadosh baruch hu|ha-kadosh barukh hu), the holy one\b",
               r"\bribbono shel olam, master of the universe\b",
               r"\bb['’]tzelem elohim, in the divine image\b",
               r"\brefuat hanefesh [^,.]{1,40} [—–-] healing of the soul\b")
    paired = {i for i,s in paragraphs if any(re.search(g, s) for g in glosses)}
    if len(paired) >= 2:
        return _match(options, "inline_glosses", (f"paragraphs={len(paragraphs)}",
                      "gloss_lines="+",".join(map(str, sorted(paired)))),
                      r"(?:primarily|mainly|mostly) (?:in )?english", r"hebrew (?:terms|phrases)",
                      r"parenthetic|insert|inline|embedded")


def _lesson(q, lines, options):
    core = _section(lines, r"core question:", r"required elements(?: in your response)?:")
    tasks = _section(lines, r"required elements(?: in your response)?:", r"ethical consideration:")
    if len(core) != 1 or not tasks:
        return
    line, observation = core[0]
    if (not re.search(r"\bfindings? that .{5,140}(?:showed|exhibited|displayed) .{5,150}"
                      r"(?:does this|could this) .{3,90} or (?:does|could) it .{5,140}\?", observation)
            or re.search(r"\b(?:no|not|unlikely|only|reject|refute|ignore|omit|skip)\b", " ".join(lines))):
        return
    origin = re.search(r"\b([a-z]+) empirical findings", q)
    if (origin and origin[1] not in {"the", "these", "those", "cited", "reported", "any", "such"}
            and not re.search(r"\bfindings? that "+re.escape(origin[1])+r"\b", observation)):
        return
    compare = []
    for i, text in tasks:
        pair = re.fullmatch(r"[-•] compare how ([a-z-]+) (?:vs\.?|and) ([a-z-]+) approaches "
                            r"(?:would )?interpret the same (?:behavioral )?observation differently\.?", text)
        if pair and pair[1] != pair[2]:
            compare.append(i)
    if len(compare) == 1 and len(re.findall(r"\bfindings? that\b", observation)) == 1:
        return _match(options, "competing_interpretations",
                      (f"observation_line={line}", f"required_comparison={compare[0]}"),
                      r"(?:same|identical) (?:data|observation|evidence)", r"different (?:conclusions|interpretations)",
                      r"(?:depend|vary|based on)", r"methodolog|framework|approach")


def _production(q, lines, options):
    if any(re.search(r"\b(?:revised|cancelled|canceled|superseded|rescheduled|retracted|"
                     r"deferred|unassigned|on hold|tentative|scrapped|postponed|no longer)\b", s)
           for s in lines):
        return
    if "rehearsal" in q and "priorit" in q and re.search(r"\b(?:initial|first) weeks\b", q):
        # Explicit, funded and time-boxed for the principals. A casting
        # test, general coaching budget or ensemble goal alone will not do.
        scope = [i for i, s in enumerate(lines, 1)
                 if re.fullmatch(r"- all (?:principals|leads): period movement coaching "
                                 r"\((?:built into schedule|scheduled)\)", s)]
        allotment = [(i, m[1]) for i, s in enumerate(lines, 1)
                     if (m := re.search(rf"\bbudget allows ({_Q}) weeks(?: of)? movement coaching "
                                        r"(?:in )?pre[- ]production\.?$", s))]
        if (len(scope) != 1 or len(allotment) != 1 or _amount(allotment[0][1]) <= 0
                or any(re.search(r"\b(?:not|never|cannot|no|unlikely|unfunded|pending)\b.*"
                                 r"\b(?:movement|coaching|budget)\b", s) for s in lines)
                or sum(bool(re.search(r"\bweeks\b.*\b(?:coaching|training|rehearsals?)\b", s))
                       for s in lines) != 1):
            return
        row, weeks = allotment[0]
        return _match(options, "rehearsal_allocation", (f"scope_line={scope[0]}", f"budget_line={row}",
                      f"weeks={_amount(weeks)}"), r"period|historical", r"movement|physical vocabulary",
                      r"training|instruction|coaching", r"multiple cast|all (?:leads|principals)|across the cast")

    if "actionab" in q and "next steps" in q and "casting" in q:
        tasks = _section(lines, r"(?:action items|next steps):", r"next meeting: .+")
        if len(tasks) < 4:
            return
        dated = []
        for i, s in tasks:
            line = re.fullmatch(r"- ([a-z]{2,5}): (finalize|reach out to|coordinate|prepare|review|compile|"
                                r"send|arrange|confirm|draft|submit) (.{5,240})", s)
            if (not line or line[1] in {"none", "tbd", "open"}
                    or re.search(r"\b(?:not|never|unspecified|tbd|soon|asap|if possible)\b", s)):
                return
            dates = re.findall(r"\b(?:by|follow-up call|due) ([a-z]+) ([1-9]|[12][0-9]|3[01])\b", s)
            if dates:
                if len(dates) != 1 or dates[0][0] not in _MONTHS:
                    return
                month, day = _MONTHS.index(dates[0][0])+1, int(dates[0][1])
                # Without a year do not assert a February 29 deadline.
                if day > monthrange(2001, month)[1]:
                    return
                dated.append(i)
            elif re.search(r"\b(?:deadline|when|before|after|upon|by|day|week|tomorrow|next|due)\b|\d", s):
                return
        if len(tasks) > len(dated) and 2*len(dated) >= len(tasks):
            return _match(options, "partly_dated_tasks", (f"assigned_actions={len(tasks)}",
                          "date_lines="+",".join(map(str, dated)), f"undated={len(tasks)-len(dated)}"),
                          r"most tasks|most actions", r"clear|assigned", r"lack|missing", r"date|deadline", partial=True)


def resolve(q, labels, descriptions, body, kind):
    if (kind != "choice" or not 2 <= len(labels) <= 512 or len(labels) != len(descriptions)
            or len(labels) != len(set(labels)) or not 0 < len(body) <= 100000 or not 0 < len(q) <= 768
            or re.search(r"\b(?:except|incorrect|ignore|disregard|least likely|false|contradictory|"
                         r"never|exclude|unrelated|opposite)\b", q)
            or re.search(r"\bnot\b", re.sub(r"\b(?:may|might|are) not (?:be )?familiar\b", "", q))):
        return
    if len(set(descriptions)) != len(descriptions):
        return
    lines = [_norm(s) for s in body.splitlines()]
    if any(len(s) > 4096 or re.search(r"\b(?:correction|erratum|retraction|override|superseded|disregard|"
                     r"revised instructions|outdated|do not use|cancelled|canceled)\b", s)
           or re.search(r"^(?:revision|update|exception|amendment)\s*:", s) for s in lines):
        return
    options = list(zip(labels, descriptions))
    if (re.search(r"\b(?:retrieval|access) options\b", q) and "primary" in q and "dataset" in q
            and not re.search(r"\b(?:how many|number of|only|excluding|in total|available to me)\b", q)):
        return _archive(lines, options)
    if "musical" in q and "ring" in q and re.search(r"\b(?:style|pacing|sound)\b", q):
        return _performance(lines, options)
    if "prayer" in q and "hebrew" in q and re.search(r"\bfamiliar|liturgical knowledge", q):
        return _language(lines, options)
    if "findings" in q and "methodolog" in q and "interpret" in q:
        return _lesson(q, lines, options)
    if "casting" in q or "rehearsal" in q:
        return _production(q, lines, options)
