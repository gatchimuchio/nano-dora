"""Document-backed procurement calendar evidence, with strict field/date binding."""
import html,re
from .records import _DATE,_day


def _date_field(body, field):
    hits=[]
    for i,line in enumerate(body.splitlines(),1):
        s=' '.join(line.strip().casefold().split())
        m=re.fullmatch(field+r': ('+_DATE+r')(?:,? (?:[0-9]{1,2}:[0-9]{2} (?:am|pm)(?: [a-z]{2,5})?))?',s)
        if m:
            try:hits.append((i,_day(m[1])))
            except (ValueError,TypeError):return None
    if len(hits)==1:return hits[0]


def resolve(q,body):
    q=html.unescape(q)
    if not re.search(r'\b(?:request for proposal|procurement|rfp)\b',body,re.I):return None
    if re.fullmatch(r'(?:does|is) the procurement timeline (?:include|specify|state) an anticipated contract award date rather than only a general award window\?',q):
        x=_date_field(body,r'(?:anticipated contract award|contract award \(anticipated\))')
        if x:
            return True,'milestone_award',(f'line={x[0]}; explicit calendar date={x[1]}',)
    if re.fullmatch(r'does the document specify a formal q&a process that includes both \(a\) a question submission cutoff and \(b\) a date when answers will be issued to all vendors\?',q):
        cutoff=_date_field(body,r'(?:vendor questions deadline|question submission deadline|questions cutoff)')
        release=_date_field(body,r'(?:answers posted|answers release date|responses posted)')
        if cutoff and release and cutoff[1]<=release[1] and re.search(r'\banswers will be visible to all (?:registered )?vendors\b|\banswers (?:will be )?issued to all vendors\b',body,re.I):
            return True,'milestone_qa',(f'line={cutoff[0]}; cutoff={cutoff[1]}',f'line={release[0]}; release={release[1]}; stated vendor-wide publication')
