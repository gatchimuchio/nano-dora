"""Reconcile teaching records, rehearsal marks and performance schedules.

These are claims about what the supplied record shows. No inference about
the scientific validity of a derivation, the merits of a policy, or the
enforceability of terms. No negative conclusion from a failed search.
"""
from datetime import date, timedelta
from fractions import Fraction
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from .forms import _fact, _read
from .metrics import _between, _require
from .records import _one, _norm, _Q, _CLOCK, _MONTHS, _day, _clock, _amount, _compare


def _has(s, *patterns):
    return all(re.search(r"\b(?:" + pat + r")\b", s) for pat in patterns)


def _music(q, rows):
    if _has(q, "performance|concert", "scheduled", "evening") and not re.search(r"\d",q):
        i,_ = _read(rows, r"prepared for: .*concert.*[a-z]+ \d{1,2}, \d{4}")
        n,clock = _read(rows,rf"[a-z .'-]+, {_CLOCK}")
        minute = _clock(*clock.groups())
        if i+1 == n and 18*60 <= minute < 21*60:
            return _fact(n, "concert_time", f"minutes={minute}", "evening-assumption=18-21-local")
    if _has(q, "key|sections?|structural|formal structure|architecture"):
        block = _between(rows, "structural overview:", "measure-by-measure (?:notes|markings):")
        _require(len(block) >= 3)
        header, s = block[0]
        form = re.fullmatch(r"([a-g]'?(?:-[a-g]'?)+) form( with coda)?", s)
        _require(form)
        names = form[1].split("-") + (["coda"] if form[2] else [])
        _require(len(names) == len(block)-1)
        last = 0
        keys = []
        for label, (n, line) in zip(names, block[1:]):
            span = re.fullmatch(r"([a-g]'? section|coda) \(mm\. (\d+)[-–](\d+)\): (.+)", line)
            _require(span and label == span[1].split()[0] and int(span[2]) == last+1
                     and int(span[3]) >= int(span[2]) and not _has(line, "omit|not|skip|possible"))
            last = int(span[3])
            for key in re.findall(r"\b([a-g][♯♭#b]?) (major|minor)\b", span[4]):
                keys.append((n, key))
        if _has(q, "opening section", "begins", "major|minor", "key"):
            _require(keys and keys[0][0] == block[1][0] and sum(k == keys[0][0] for k,_ in keys)==1)
            _require(len(re.findall(r"\b(?:major|minor)\b",q))==1
                     and not re.search(r"\b[a-g][♯♭#b]? (?:major|minor)",q.replace("a major", "major").replace("a minor", "minor")))
            return _fact(keys[0][0], "opening_key", "mode="+keys[0][1][1], truth=keys[0][1][1] in q)
        if _has(q, "starting key|initial key", "later key", "sectional division"):
            _require(keys and keys[0][0] == block[1][0])
            later = next((n for n, key in keys if n != keys[0][0] and key != keys[0][1]), None)
            if later:
                return _fact(keys[0][0], "key_change", f"different_key_line={later}")
        count = re.search(rf"\b(more than|exactly|at least|fewer than) ({_Q}) distinct sections\b", q)
        if count and len(names) == len(set(names)):
            return _compare("sections", header, len(names), count[1], _amount(count[2]), "labeled spans")
        if (_has(q, "structural analysis", "architecture|form") or
                _has(q, "formal structure", "terminology", "analysis")) and _has(q, "ternary|binary|rondo"):
            _require(len({s[0] for s in form[1].split("-")}) >= 2)
            return _fact(header, "form_and_spans", f"parts={len(names)}", f"last_measure={last}")
    if _has(q, "rehearsal", "priority list|prioritization", "ranks|order|first"):
        block = _between(rows, "rehearsal priorities:", "technical notes:")
        _require(len(block) >= 2 and not any(_has(s, "unranked|unordered|random order") for _,s in rows))
        for i, (_,line) in enumerate(block, 1):
            _require(re.fullmatch(rf"{i}\. .+:.+",line))
        _require(sum(bool(re.search(r"mm\. \d+[-–]\d+",s)) for _,s in block) >= 2)
        return _fact(block[0][0], "ranked_rehearsal", f"numbered_priorities={len(block)}")
    if _has(q, "equipment-status|equipment status", "physical condition|tonal behavior", "bell"):
        block = _between(rows, "technical notes:", "interpretive concept:")
        n, m = _read(block, r"- ([a-g][♭#]?\d) bell(?: \(.+\))? has (?:slight |a )?(overtone|tone|pitch) issue .+")
        return _fact(n, "tone_note", "pitch="+m[1], "condition="+m[2])
    marks = _between(rows, "measure-by-measure (?:notes|markings):", "rehearsal priorities:")
    if _has(q, "damping", "timing", "beat", "at least one passage"):
        n,b = _read(marks, r"- (?:watch .+ for (?:consistent )?)?damp(?:ing)? on beat ([1-9])\.?")
        return _fact(n, "damp_beat", "beat="+b[1])
    if _has(q, "accelerando", "begins|starts", "concludes|ends"):
        n,m = _read(marks, r"- (?:gradual )?accelerando mm\. (\d+)[-–](\d+) \(build from ♩= *(\d+) (?:back )?to ♩= *(\d+)\)")
        pair = re.search(r"quarter note *= *(\d+) and (?:concludes|ends) at (?:quarter note *= *)?(\d+)$", q)
        _require(pair and int(m[1]) < int(m[2]) and 0 < int(m[3]) < int(m[4])
                 and sum("accelerando" in s for _,s in marks) == 1)
        return _fact(n, "tempo_pair", f"quarter_bpm={m[3]}-{m[4]}", truth=pair.groups()==(m[3],m[4]))
    if _has(q, "ritardando", "distributed|pacing", "measures|beats"):
        n,tempo = _read(marks,r"- begin ♩= *(\d+), progressive ritard(?:ando)? to ♩= *(\d+) by m\. (\d+)")
        j,pacing = _read(marks,r"- each (\d+)-measure phrase (?:slightly )?slower than (?:the )?previous")
        i,bars = _read(marks,r"mm\. (\d+)[-–](\d+) \(.+ritardando.+\)")
        _require(i < n < j and 0 < int(tempo[2]) < int(tempo[1]) and bars[2]==tempo[3])
        count = int(bars[2])-int(bars[1])+1
        step = int(pacing[1])
        _require(0 < step < count and count % step == 0)
        return _fact(n, "ritard_plan", f"span={count}", f"phrase={step}", f"pacing_line={j}")
    if _has(q, "conclude|end", "diminuendo|softer", "forte"):
        n, final = _read(marks, r"- m\. \d+[-–](\d+): final [iv]+ chord begins \w+, crescendo (?:back )?to (f{1,3})")
        k, end = _read(marks, r"- final chord m\. (\d+): .+fermata .+beats")
        _require(final[1]==end[1] and n<k and not any(_has(s,r"diminuendo|soft|piano|decresc\w*")
                                                       for i,s in marks if i>n))
        return _fact(n,"closing_dynamic","target="+final[2],f"last_bar={end[1]}",truth=False)


def _concert(q, rows):
    if _has(q, "set length|performance duration", "timing|minutes") and not re.search(r"\d",q):
        n,slot = _read(rows, rf"performance: {_CLOCK} [-–] {_CLOCK} \(([1-9]\d*)-minute set\)")
        start = _clock(*slot.groups()[:3])
        end = _clock(*slot.groups()[3:6])
        _require(end-start==int(slot[7]) and sum(s.startswith("performance:") for _,s in rows)==1)
        return _fact(n,"set_duration",f"start_min={start}",f"end_min={end}",f"minutes={end-start}")
    if _has(q, "ensemble|performing artists?", "musicians|configuration"):
        n,band = _read(rows,r"client: .+ (duo|trio|quartet|quintet|sextet) \(([^()]+)\)")
        people = [re.fullmatch(r"([a-z][a-z .'-]+) - ([a-z ]+)",x) for x in band[2].split(", ")]
        size = ("duo","trio","quartet","quintet","sextet").index(band[1])+2
        _require(sum(s.startswith("client:") for _,s in rows)==1)
        _require(all(people) and len(people)==size and len({p[1] for p in people})==size)
        target = re.search(rf"\b(exactly|at least|more than) ({_Q}) musicians\b",q)
        if target:
            return _compare("ensemble_count",n,size,target[1],_amount(target[2]),"musicians")
        if _has(q, "every performing artist", "name", "configuration"):
            return _fact(n,"roster",f"members={size}",f"configuration={band[1]}")
    if _has(q,"grand piano","instrument|technical","need|require") and not _has(q,"electric|upright|optional"):
        block = _between(rows, "technical requirements:", "hospitality:")
        n,_ = _read(block, r"- grand piano(?: \([^)]+\))? tuned day-of-show")
        _require(not any(_has(s,"piano","no|optional|substitute|unnecessary") for _,s in rows))
        return _fact(n,"instrument_requirement","grand_piano=tuned")
    if _has(q,"vegetarian","catering","hospitality"):
        n,m = _read(rows,r"- catering: .+ \(vegetarian options? for [a-z .'-]+\)(?:, .+)?")
        _require(not _has(m[0],"no|exclude|unavailable"))
        return _fact(n,"dietary_option","vegetarian=explicit")
    if _has(q,"hotel","rooms|night before"):
        i,d = _read(rows, r"date & time: ([a-z]+), ([a-z]+ \d{1,2}, \d{4})")
        event = _day(d[2])
        _require(event.strftime("%A").lower()==d[1])
        j,res = _read(rows, r"- ([1-9]\d*) rooms? at [a-z .'-]+ hotel \(confirmed for ([a-z]+) (\d{1,2})[-–](\d{1,2}), confirmation #[\w-]+\)")
        month = [k for k,m in enumerate(_MONTHS,1) if res[2] in (m,m[:3],m[:4])]
        _require(len(month)==1 and month[0]==event.month and sum(" rooms at " in s for _,s in rows)==1)
        checkin,checkout = (date(event.year,month[0],int(x)) for x in (res[3],res[4]))
        _require(checkin<=event<checkout)
        facts = (f"rooms={res[1]}",f"nights={(checkout-checkin).days}",f"event_line={i}")
        if _has(q,"night before","performance"):
            return _fact(j,"prior_night",*facts,truth=checkin<=event-timedelta(days=1))
        if _has(q,"number of rooms|number of hotel rooms","check-in/check-out|number of nights") and not re.search(r"\d",q):
            return _fact(j,"hotel_stay",*facts)


def _casting(q, rows):
    if _has(q,"principal roles","exact number") and not re.search(r"\d", q):
        n,_ = _read(rows,"total performer count:")
        i,count = _read(rows,r"- ([1-9]\d*) principal roles")
        _require(i == n+1)
        return _fact(i,"principal_count",f"roles={count[1]}")
    if _has(q,"reference points|cinematic references","tone|creative"):
        section = _between(rows,r"creative vision(?: & tone)?:",r"producer preferences/restrictions:")
        n,films = _read(section,r"reference films discussed: (.+)\.")
        items = re.sub(r" \([^)]+\)","",films[1]).split(", ")
        _require(all(re.fullmatch(r"[a-z][a-z '-]*",x) for x in items) and not _has(films[1],"no|not|none"))
        count = len(set(items))
        threshold = re.search(rf"\b(at least|more than|exactly) ({_Q}) distinct",q)
        if threshold:
            return _compare("film_references",n,count,threshold[1],_amount(threshold[2]),"titles")
        if _has(q,"specific films|directors") and count>=2:
            return _fact(n,"named_references",f"distinct_titles={count}")
    if _has(q,"vocal ability","pass/fail|mandatory","roles?"):
        n,_ = _one(rows,r"\bmust have (?:strong )?vocal ability\b")
        i,_ = _read(rows,r"- [^:]+: vocal ability (?:\(.+\) )?[-–] mandatory pre-screen recordings")
        return _fact(n,"vocal_requirement",f"mandatory_prescreen={i}")
    if _has(q,"at least one role","fluency","named language") and not _has(q,"different|separate|two"):
        n,lang = _read(rows,r"- [^:]+: native ([a-z]+) fluency")
        hits = [i for i,s in rows if _has(s,rf"(?:native {lang[1]}|{lang[1]} native) speaker required")
                and not _has(s.partition("speaker required")[0],"no|never|optional|not")]
        if hits:
            return _fact(n,"fluency_requirement", f"matching_role_line={hits[0]}")


def _classroom(q, rows):
    if _has(q, "discussion", "total minutes|total time|duration", "full|entire|allotted"):
        n,d = _read(rows,r"format \(([1-9]\d*) minutes\):")
        stages = [(j,s) for j,s in rows if j>n and re.match(r"\d+\.",s)]
        _require(len(stages)>=2)
        total = 0
        for k,(j,s) in enumerate(stages,1):
            m = re.fullmatch(rf"{k}\. .+ \(([1-9]\d*) min(?:utes)?\)", s)
            _require(m and not _has(s,"optional|break|if time|extra"))
            total += int(m[1])
        _require(total==int(d[1]))
        if not re.search(r"\d",q):
            return _fact(n,"session_length",f"phases={len(stages)}",f"minutes={total}")
    if _has(q,"connect","later unit|future unit|upcoming unit","discussion"):
        n,m = _read(rows, r"(?:be prepared to )?connect .+ to (?:our|the) upcoming unit on ([a-z ]+) \(weeks? \d+[-–]\d+\)\.")
        if any(len(term)>6 and _has(q,term) for term in m[1].split()):
            return _fact(n,"future_unit","explicit_link")
    required = _between(rows, r"required elements(?: in your response)?:", "ethical consideration:")
    if _has(q,"readings|assigned materials","sources|empirical evidence"):
        n,_ = _read(required,r"[-•] support claims with (?:specific )?empirical (?:findings|evidence) from "
                              r"assigned (?:materials|readings) or peer-reviewed sources")
        if (_has(q, "permitted|allowed","beyond","readings") or
                _has(q, "support claims","either","peer-reviewed","empirical evidence")):
            return _fact(n,"source_choice","alternatives=assigned,peer-reviewed")
    if _has(q,"same behavioral data|same observation","different conclusions|different interpretations","frameworks"):
        n,m = _read(required,r"[-•] compare how ([a-z-]+) (?:vs\.?|and) ([a-z-]+) approaches "
                             r"(?:would )?interpret the same (?:behavioral )?observation differently\.?")
        _require(m[1]!=m[2] and any(_has(s, "cultural|cross-cultural") for _,s in rows))
        return _fact(n,"contrast_required","one_observation,two_approaches")
    count = re.search(rf"\b(exactly|at least) ({_Q}) (?:distinct )?theoretical perspectives\b",q)
    if count and _has(q,"responses?","integrate|include|use"):
        n,rule = _read(required,rf"[-•] reference (at least|exactly) ({_Q}) theoretical perspectives \(e\.g\., .+\)")
        _require(sum("theoretical perspectives" in s for _,s in rows)==1)
        if count[1]=="exactly" and rule[1]=="at least":
            return _fact(n,"minimum_not_exact",f"minimum={_amount(rule[2])}",truth=False)


def _slides(q,rows):
    term = re.search(r'\bterm ["“]([a-z -]+)["”]', q)
    if term and _has(q,"defined","terminology"):
        terms = _between(rows,r"slide \d+: (?:key )?terminology",r"slide \d+: theoretical frameworks")
        n,entry = _read(terms,re.escape(term[1])+r": (.{15,})")
        _require(not _has(entry[1],"undefined|not defined|see also|omitted"))
        return _fact(n,"glossary_entry","named_term_and_definition")
    if _has(q, "performativity","gender does","gender is"):
        terms = _between(rows,r"slide \d+: (?:key )?terminology",r"slide \d+: theoretical frameworks")
        n,_ = _read(terms, r"gender performativity: .+ identity is constituted through repeated .+ acts "
                           r"rather than expressing .+")
        return _fact(n,"action_definition","repeated_acts_over_essence")
    if _has(q,"required reading","bibliographic","year","title","author"):
        entries = _between(rows,r"required readings(?: \([^)]+\))?:","recommended viewing:")
        cited = [i for i,s in entries if re.fullmatch(
            r"[a-z'-]+, [a-z .'-]+\. \"[^\"]+\.\" [a-z0-9 .]+ \([12]\d{3}\): \d+[-–]\d+\.",s)]
        if cited and _has(q,"at least one"):
            return _fact(cited[0],"citation","author,title,journal,year,pages")
    if _has(q,"marriage equality","priority|goal","assimilationist|liberationist"):
        block = _between(rows,r"slide \d+: comparative analysis",r"parallels in other movements:")
        catalogs = []
        for i,s in block:
            if s.endswith(" approach:"):
                catalogs.append((i,s.removesuffix(" approach:")))
        _require(len(catalogs)==2 and len({key for _,key in catalogs})==2)
        listed = {}
        for idx,(i,title) in enumerate(catalogs):
            section = [(n,s) for n,s in block if n>i and (idx==1 or n<catalogs[1][0])]
            n,items = _read(section,r"[-•] priority issues: ([a-z ,'-]+)")
            listed[title]=(n,set(items[1].split(", ")))
        positive = q.partition("rather than")[0]
        requested = [k for k in listed if _has(positive,re.escape(k))]
        present = [k for k,(n,items) in listed.items() if items & {"marriage","marriage equality"}]
        if len(requested)==len(present)==1:
            return _fact(listed[present[0]][0],"agenda_contrast",
                         f"contrast_line={next(n for k,(n,_) in listed.items() if k!=present[0])}",truth=requested==present)


def _stellar(q, rows):
    # Match equations quoted in the record. This never certifies intermediate algebra.
    q = q.replace("–","-")
    if _has(q,"energy transport","omitted|neglected|ignored"):
        section = _between(rows,r"(?:[ivx]+\. )?connection to full stellar models","for main sequence stars:")
        i,transport = _read(section,r"\(([1-9])\) energy transport: dt/dr = .+")
        j,generation = _read(section,r"\(([1-9])\) energy generation: dl/dr = .+")
        n,omits = _read(section,r"polytropes .+ ignoring \(([1-9])\) and \(([1-9])\)\.")
        _require(set(omits.groups())=={transport[1],generation[1]} and transport[1]!=generation[1])
        return _fact(n,"omitted_equations",f"transport_line={i}",f"generation_line={j}")
    if _has(q, "polytropic index","compressible","higher|larger"):
        i,low = _read(rows,r"- low n \((\d+)-(\d+)\): incompressible or weakly compressible")
        j,high = _read(rows,r"- high n \((\d+)-(\d+)\): highly compressible(?:, .+)?")
        _require(int(low[1])<=int(low[2])<int(high[1])<=int(high[2]))
        if _has(q,"less compressible|more compressible"):
            return _fact(i,"compressibility",f"high_index_line={j}",truth="more compressible" in q)
    if _has(q,"pressure","density","power-law","temperature dependence"):
        n,_ = _read(rows,r"p = k ρ\^\(1 \+ 1/n\)")
        j,_ = _read(rows,r"p ∝ ρ\^γ where γ = 1 \+ 1/n, so n = 1/\(γ - 1\)")
        _require(sum(s.startswith("p = k ρ^") for _,s in rows)==1)
        return _fact(n,"explicit_variables",f"equivalent_expression_line={j}","variables=rho,K,n",truth=False)
    if _has(q,"closed-form","solutions","discrete|finite set"):
        n,num = _read(rows,rf"only ({_Q}) values of n have closed-form solutions:")
        j,summary = _read(rows,rf"✓ ({_Q}) analytical solutions \(n=([\d, ]+)\) .+")
        indices = [int(x) for x in summary[2].split(",")]
        explicit = [int(m[1]) for i,s in rows if n<i<j and (m:=re.fullmatch(r"n = (\d+): θ = .+",s))]
        _require(len(indices)==len(set(indices))==_amount(num[1])==_amount(summary[1])
                 and sorted(indices)==sorted(explicit))
        return _fact(n,"finite_solution_set",f"summary_line={j}",f"count={len(indices)}")
    index = re.search(r"\bn *= *(\d{1,4}(?:[./]\d{1,4})?)(?![.\d/])",q)
    if index and _has(q,"convective|degenerate","polytrope|polytropic"):
        if _has(q,"fully convective","low-mass|low mass") and not _has(q,"partially|radiative"):
            n,m = _read(rows,r"fully convective m-dwarfs \(m < [\d.]+ m_☉\) should follow n=(\d+(?:[./]\d+)?) polytrope\.")
            i,check = _read(rows,r"- adiabatic convection → n = (\d+(?:[./]\d+)?)")
        elif _has(q,"relativistically degenerate","electron") and not _has(q,"non"):
            n,m = _read(rows,r"- relativistic degenerate electrons → n = (\d+(?:[./]\d+)?)")
            i,check = _read(rows,r"- white dwarfs \(.+, n = (\d+(?:[./]\d+)?) for extreme relativistic\)")
        else:
            return
        _require(Fraction(m[1])==Fraction(check[1]) and len(re.findall(r"\bn *=",q))==1)
        return _fact(n,"stellar_index",f"crosscheck_line={i}",f"index={m[1]}",truth=Fraction(m[1])==Fraction(index[1]))
    if not _has(q,"hydrostatic|dimensionless|derivation"):
        return
    i,name = _read(rows,r"(?:[ivx]+\. )?derivation of the ([a-z]+-[a-z]+) equation")
    j,_ = _read(rows,r"(?:[ivx]+\. )?analytical solutions for special cases")
    section = [(n,s) for n,s in rows if i<n<j]
    deriv = [(n,s.replace(" ","").replace("²","^2")) for n,s in section]
    start,_ = _read(section,r"(?:starting|begin) (?:with|from) hydrostatic equilibrium(?: in [a-z ]+)?:")
    h,_ = _read(deriv,r"dp/dr=-gm\(r\)ρ\(r\)/r\^2\(1\)")
    mass,_ = _read(deriv,r"dm/dr=4πr\^2ρ\(r\)\(2\)")
    definitions,_ = _read(section,r"define (?:a )?dimensionless radius ξ and (?:a )?dimensionless density θ:")
    density,_ = _read(deriv,r"ρ\(r\)=ρ_cθ\^n\(3\)")
    radius,_ = _read(deriv,r"r=αξ\(4\)")
    use,_ = _read(section,r"substitut(?:e|ing) polytropic eos \(5\) into \(1\):")
    end,_ = _read(deriv,r"1/ξ\^2d/dξ\(ξ\^2dθ/dξ\)=-θ\^n\(7\)")
    named,_ = _read(section,r"this is the "+re.escape(name[1])+r" equation\.")
    eos,_ = _read(deriv,r"p=kρ_c\^\(1\+1/n\)θ\^\(n\+1\)\(5\)")
    _require(start<h<mass<definitions<density<radius<eos<use<end<named)
    _require(sum(s.startswith("dp/dr=") for _,s in deriv)==1)
    _require(sum(s.startswith("dm/dr=") for _,s in deriv)==1)
    notation = q.replace(" ","").replace("\\rho","ρ").replace("\\pi","π")
    if "=" in q:
        formula = re.findall(r"[a-z]+/dr=[^\\]+",notation)
        _require(formula and all(f in ("dp/dr=-gm(r)ρ(r)/r^2","dm/dr=4πr^2ρ(r)","dm/dr=4πr^2ρ") for f in formula))
    if name[1] in q and _has(q,"dimensionless","equation"):
        if r"\theta" in q and r"\xi" not in q:
            return
        return _fact(end,"dimensionless_derivation",f"density={density}",f"radius={radius}",f"named={named}")
    if (_has(q,"hydrostatic equilibrium","equation|derivation") and
            (name[1] in q or _has(q,"starting|begin"))):
        return _fact(h,"starting_equations",f"continuity={mass}",f"substitution={use}",f"result={end}")
    if _has(q,"mass","derivation") and "dm/dr=4πr^2ρ" in notation:
        ref,_ = _read(section,r"using (?:the )?chain rule and equation \(2\):")
        return _fact(mass,"mass_equation",f"used_at={ref}")


def propose(question, choices, materials, kind):
    if (kind != "noul" or not isinstance(question,str) or not 0<len(question)<=700
            or not isinstance(choices,(tuple,list)) or len(choices)!=2
            or not isinstance(materials,(tuple,list)) or len(materials)!=1
            or not isinstance(materials[0],dict)):
        return
    body = materials[0].get("本文")
    if not isinstance(body,str) or not 0<len(body)<=100000:
        return
    labels=[]
    for c in choices:
        if not isinstance(c,str) or len(c)>4000:
            return
        name,_,desc = c.partition(":")
        if not desc.strip():
            return
        labels.append(_norm(name))
    if set(labels)!={"true","false"}:
        return
    q = _norm(question).rstrip("?.")
    q = re.sub(r"\bnot (?:merely|just)\b", "beyond", q)
    if re.search(r"\b(?:incorrect|except|not|false|never|none|unless|ignore|disregard|"
                 r"absent|missing|instead of|lack|without|(?<!pass/)fails?|contradicts?|unrelated|excludes?|cannot)\b|n't\b",q):
        return
    readers = ((r"structural overview:", _music), (r"subject: engagement confirmation", _concert),
               (r"casting notes", _casting), (r"discussion prompt", _classroom),
               (r"slide \d+: (?:learning objectives|key terminology|comparative analysis)", _slides),
               (r"topic: polytropic models", _stellar))
    selected=[fn for tag,fn in readers if re.search("(?im)^[ \t]*"+tag,body)]
    if len(selected)!=1:
        return
    rows = [(n,line) for n,raw in enumerate(body.splitlines(),1)
            if (line:=_norm(raw)) and not re.fullmatch(r"[-=─]{3,}",line)]
    if any(len(s)>2048 or re.search(r"\b(?:erratum|errata|superseded|withdrawn|amended|"
                                    r"correction|disregard|replaced by|postponed|outdated|cancelled|canceled|retracted)\b|"
                                    r"^(?:update|revision|exception|note change)\b",s) for _,s in rows):
        return
    try:
        result = selected[0](q,rows)
    except (ValueError,TypeError,KeyError,IndexError,ArithmeticError):
        return
    if not result:
        return
    value,rule,facts=result
    if type(value)!=bool:
        return
    digest=sha256(json.dumps([kind,question,sorted(choices),body],ensure_ascii=False).encode()).hexdigest()
    return Evidence(labels.index(str(value).lower()),"evalsafe.curriculum."+rule,
                    facts+("input_sha256="+digest,))
