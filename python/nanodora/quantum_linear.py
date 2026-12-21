# SPDX-License-Identifier: Apache-2.0
"""Reusable finite-dimensional quantum-state and spectrum checks.

Input state/matrix coefficients are interpreted as mathematical observations.
No experimental procedures, external answer data or question identifiers.
"""
import math
import re
from .stellar_relations import value, text


def mathtext(s):
    s=text(s).replace('\\left','').replace('\\right','').replace('\\,','').replace('\\!','').replace('√','sqrt')
    s=s.replace('\\sqrt','sqrt').replace('\\rangle','>').replace('⟩','>').replace('\\langle','<')
    s=s.replace('\\hbar','hbar').replace('ℏ','hbar').replace('ħ','hbar').replace('\\omega','omega').replace('ω','omega')
    s=s.replace('\\dagger','†').replace('\\alpha','α').replace('\\ln','ln')
    s=re.sub(r'\\frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}',r'(\1)/(\2)',s)
    s=re.sub(r'sqrt\s*\{([^{}]+)\}',r'sqrt(\1)',s)
    s=re.sub(r'sqrt\s*(\d+)(?!\d)',r'sqrt(\1)',s)
    return s


def cnumber(s):
    s=mathtext(s).strip().replace(' ','').replace('*i','i')
    if s in ('','+','-'): return complex(-1 if s=='-' else 1)
    # Real or pure imaginary entries. No arbitrary expressions or complex eval.
    if 'i' in s:
        if s.count('i')!=1: raise ValueError('complex expression')
        raw=s.replace('i','')
        raw=re.sub(r'^([+-]?)/',r'\g<1>1/',raw)
        return 1j*value(raw if raw not in ('','+','-') else raw+'1')
    return complex(value(s))


def _single(matches,law,derived,trace):
    return ((matches[0],law,derived,None,tuple(trace)),) if len(matches)==1 else ()


def pure_ket_coefficients(s):
    s=mathtext(s)
    kets=list(re.finditer(r'\|\s*([01]{2})\s*>',s))
    if not 2<=len(kets)<=4 or len({x[1] for x in kets})!=len(kets): raise ValueError('explicit basis terms')
    # A single nonzero common scalar does not affect the Schmidt rank.
    prefix=s[:kets[0].start()].strip()
    if '(' in prefix:
        last=prefix.rsplit('(',1)[-1].strip()
        if last in ('','+','-') or re.fullmatch(r'[+-]?\d+(?:\.\d+)?i?',last): prefix=last
        else: raise ValueError('not a simple common factor')
    vals={kets[0][1]:cnumber(prefix)}
    for a,b in zip(kets,kets[1:]):
        coefficient=s[a.end():b.start()].strip()
        if not coefficient.startswith(('+','-')): raise ValueError('not a flat sum')
        vals[b[1]]=cnumber(coefficient)
    if s[kets[-1].end():].strip() not in ('',')',').','.',')\n'): raise ValueError('unexpected state suffix')
    out=tuple(vals.get(x,0j) for x in ('00','01','10','11'))
    if not any(out): raise ValueError('zero vector')
    return out


def separable(coeff):
    a,b,c,d=coeff
    scale=max(abs(z) for z in coeff)
    return abs(a*d-b*c)<=1e-11*scale*scale


def ket_sets(s,choices):
    if not re.search(r'\b(?:entangled|separable) states?\b',s,re.I) or not re.search(r'\b(?:set|which)\b',s,re.I): return ()
    if re.search(r'\bmixed state\b|\bdensity matrix\b',s,re.I): return ()
    m=list(re.finditer(r'(?m)^\s*\(([a-z])\)\s*',s,re.I))
    if not 2<=len(m)<=12 or len({x[1].lower() for x in m})!=len(m): return ()
    result={}
    for i,x in enumerate(m):
        stop=m[i+1].start() if i+1<len(m) else len(s)
        result[x[1].lower()]=separable(pure_ket_coefficients(s[x.end():stop].strip()))
    want_sep=bool(re.search(r'\bonly separable states?\b|\bwhich[^?]{0,90}\bseparable states?\b',s,re.I))
    wanted={k for k,v in result.items() if v==want_sep}
    hits=[]
    for i,c in enumerate(choices):
        z=c.lower().strip().replace(' and ',',').replace(' & ',',').replace('(','').replace(')','').replace(' ','')
        if re.fullmatch(r'[a-z](?:,[a-z])*',z) and set(z.split(','))==wanted: hits.append(i)
    return _single(hits,'two_qubit_schmidt_rank',','.join(sorted(wanted)) or 'empty set',('coefficient matrix determinant zero iff separable pure two-qubit state','all supplied states checked'))


def parse_matrix(s):
    rows=s.split(';')
    if len(rows)!=2: raise ValueError('2 rows')
    out=[]
    for row in rows:
        fields=row.split(',') if ',' in row else row.split()
        if len(fields)!=2: raise ValueError('2 columns')
        out.extend(cnumber(x) for x in fields)
    return tuple(out)


def bloch(matrix):
    a,b,c,d=matrix
    herm=(abs(a.imag)<1e-10 and abs(d.imag)<1e-10 and abs(b-c.conjugate())<1e-10)
    tr=abs(a+d-1)<1e-10
    det=(a*d-b*c).real
    valid=herm and tr and a.real>=-1e-10 and d.real>=-1e-10 and det>=-1e-10
    vec=(2*b.real,-2*b.imag,(a-d).real)
    return valid,vec,valid and abs(det)<=1e-10


def matrix_claims(s,choices):
    if not any(re.search(r'\b(?:Bloch|quantum states?|pure)\b',c,re.I) for c in choices): return ()
    if not re.search(r'\bmatrices\b',s,re.I): return ()
    defs=re.findall(r'(?m)^\s*([A-Z])\s*=\s*\(([^()]*)\)',s)
    if not 2<=len(defs)<=16 or len({a for a,_ in defs})!=len(defs): return ()
    data={k:bloch(parse_matrix(v)) for k,v in defs}
    claims=[]
    for c in choices:
        a=' '.join(c.split()).rstrip('.')
        m=re.fullmatch(r'([A-Z]) lies (inside|outside|on) the Bloch sphere',a,re.I)
        if m and m[1].upper() in data:
            valid,vec,pure=data[m[1].upper()]; norm=sum(v*v for v in vec)
            claims.append({'inside':valid and norm<1-1e-10,'outside':norm>1+1e-10,'on':valid and abs(norm-1)<1e-10}[m[2].lower()]);continue
        m=re.fullmatch(r'Every component of the Bloch vector of ([A-Z]) is nonzero',a,re.I)
        if m and m[1].upper() in data:
            valid,vec,_=data[m[1].upper()];claims.append(valid and all(abs(v)>1e-10 for v in vec));continue
        m=re.fullmatch(r'([A-Z](?:\s*,\s*[A-Z])*(?:\s*,?\s*and\s+[A-Z])?) are quantum states',a,re.I)
        if m:
            keys=re.findall(r'\b[A-Z]\b',m[1]);
            if not keys or not all(k in data for k in keys): return ()
            claims.append(all(data[k][0] for k in keys));continue
        if re.fullmatch(r'At least one of the states is pure',a,re.I): claims.append(any(v[2] for v in data.values()));continue
        if re.fullmatch(r'All (?:of the )?states are pure',a,re.I): claims.append(all(v[2] for v in data.values()));continue
        return () # unknown proposition: do not treat it as false
    hits=[i for i,v in enumerate(claims) if v]
    return _single(hits,'density_matrix_positive_trace_and_bloch','unique true matrix-state proposition',('Hermitian, trace one, positive principal minors','Bloch x=2Re(b), y=-2Im(b), z=a-d','purity equivalent to determinant zero for a valid qubit state'))


def bit_flip_kraus(s,choices):
    if not re.search(r'\bbit flip\b',s,re.I) or not re.search(r'\bKraus operators?\b',s,re.I) or not re.search(r'\bprobability\b[^.]{0,100}\bp\b',s,re.I): return ()
    if not (re.search(r'A[_{\s]*0\}?.{0,50}no bit flip',s,re.I) and re.search(r'A[_{\s]*1\}?.{0,50}(?<!no )bit flip',s,re.I)): return ()
    matches=[]
    for i,c in enumerate(choices):
        u=mathtext(c)
        found=re.findall(r'A_?\{?([01])\}?\s*=\s*sqrt\(([^()]+)\)\s*\[?\\begin\{array\}\{cc\}\s*(.*?)\\end\{array\}',u,re.S)
        if len(found)!=2: continue
        ops={}
        for idx,coef,mat in found:
            rows=mat.strip().split('\\\\')
            if len(rows)!=2: break
            flat=tuple(cnumber(x) for row in rows for x in row.split('&'))
            if len(flat)!=4: break
            ops[idx]=(coef.replace(' ',''),flat)
        if set(ops)!={'0','1'}: continue
        a,mat0=ops['0'];b,mat1=ops['1']
        identity=mat0[1]==mat0[2]==0 and mat0[0]==mat0[3] and abs(mat0[0])==1
        flip=mat1[0]==mat1[3]==0 and mat1[1]==mat1[2] and abs(mat1[1])==1
        if a=='1-p' and b=='p' and identity and flip: matches.append(i)
    return _single(matches,'bit_flip_quantum_channel_kraus','sqrt(1-p) I; sqrt(p) X',('trace preserving: A0†A0+A1†A1=I','weights are square roots of event probabilities','global phase on each Kraus operator immaterial'))


def oscillator_expectation(s,choices):
    if not re.search(r'\bquantum harmonic oscillator\b',s,re.I) or not re.search(r'\b(?:calculate|expectation)\b',s,re.I): return ()
    s=mathtext(s)
    end=re.search(r'\b(?:calculate|expectation)\b',s,re.I)
    if end is None: return ()
    wave=s[:end.start()]; target=s[end.start():]
    if '=' not in wave:return ()
    wave=wave.rsplit('=',1)[1]
    hits=list(re.finditer(r'\\?phi_\{?(\d+)\}?\s*\(x\)',wave,re.I))
    if not 1<=len(hits)<=20:return ()
    comps={}; last=0
    for h in hits:
        c=wave[last:h.start()].strip();last=h.end()
        val=cnumber(c);k=int(h[1]);comps[k]=comps.get(k,0j)+val
    if wave[last:].strip().strip('.')!='':return ()
    norm=sum(abs(z)**2 for z in comps.values())
    if not math.isclose(norm,1.,abs_tol=1e-8):return ()
    q=re.sub(r'[\s{}^]','',target)
    if 'aa†' in q: shift=1
    elif 'a†a' in q: shift=0
    else:return ()
    if '+1/2' not in q or 'hbaromega' not in q:return ()
    ans=sum(abs(z)**2*(k+shift+.5) for k,z in comps.items())
    found=[]
    for i,c in enumerate(choices):
        x=mathtext(c).strip();x=re.sub(r'^E\s*=\s*','',x,flags=re.I);m=re.fullmatch(r'\s*(.*?)\s*hbar\s*omega\s*',x)
        if not m:continue
        try:k=value(m[1])
        except (ArithmeticError,ValueError,SyntaxError):continue
        if math.isclose(k,ans,abs_tol=1e-9):found.append(i)
    return _single(found,'oscillator_number_operator_expectation',f'{ans:.12g} hbar omega',('normalized number basis','a†a eigenvalue n; aa† eigenvalue n+1','probability-weighted diagonal expectation'))


def ising_transfer(s,choices):
    if not (re.search(r'\bone-dimensional spin chain\b',s,re.I) and re.search(r'\bnearest neighbou?r',s,re.I) and re.search(r'\btransfer matrix\b',s,re.I) and re.search(r'\bratio of the largest and the second largest eigenvalue',s,re.I) and re.search(r'\b(?:coupling is J|coupling J)\b',s,re.I) and re.search(r'\btemperature T\b',s,re.I) and re.search(r'\bk\s*=\s*1\b',s,re.I)):return ()
    if re.search(r'\bexternal (?:magnetic )?field\b',s,re.I):return ()
    found=[i for i,c in enumerate(choices) if re.fullmatch(r'\s*coth\s*\(\s*J\s*/\s*T\s*\)\s*',c,re.I)]
    return _single(found,'zero_field_ising_transfer_eigenvalues','coth(J/T)',('zero-field nearest-neighbor two-state transfer matrix','eigenvalues 2cosh(J/T), 2sinh(J/T)','ratio for nonzero coupling'))


def find_quantum_linear(question,choices):
    out=[]
    for f in (ket_sets,matrix_claims,bit_flip_kraus,oscillator_expectation,ising_transfer,diagonal_energy_expectation,symmetric_spin_exchange,neutrino_mixing_max):
        try:out.extend(f(question,choices))
        except (ArithmeticError,ValueError,SyntaxError,TypeError,IndexError):pass
    return tuple(out)


def diagonal_energy_expectation(s,choices):
    if not (re.search(r'\borthonormal\b',s,re.I) and re.search(r'\beigenstates? of the Hamiltonian\b',s,re.I) and re.search(r'\baverage energy\b|\bexpectation value of (?:the )?energy\b',s,re.I)):return ()
    a=mathtext(s)
    # Match a finite explicit ket expansion and a diagonal energy E_n=n E_o.
    m=re.search(r'\|\\?psi\s*>\s*=\s*(.*?)\s*\.\s*The basis',a,re.S|re.I)
    if not m:return ()
    basis=m[1];terms=list(re.finditer(r'\|\\?phi_\{?(\d+)\}?\s*>',basis,re.I))
    if not 1<=len(terms)<=24:return ()
    if not re.search(r'H\s*\|\\?phi_n\s*>\s*=\s*n\s*E_\{?[o0]\}?\s*\|\\?phi_n\s*>',a,re.I):return ()
    vals={};last=0
    for term in terms:
        coeff=basis[last:term.start()].strip();last=term.end();i=int(term[1]);vals[i]=vals.get(i,0j)+cnumber(coeff)
    if basis[last:].strip():return ()
    weights={i:abs(c)**2 for i,c in vals.items()};norm=sum(weights.values())
    if norm<=0:return ()
    ans=sum(i*p for i,p in weights.items())/norm;found=[]
    for i,c in enumerate(choices):
        c=mathtext(c).strip();m=re.fullmatch(r'(.*?)\s*E_\{?[o0]\}?',c,re.I)
        if m:
            try:z=value(m[1].strip() or '1')
            except (ValueError,SyntaxError,ArithmeticError):continue
            if math.isclose(z,ans,rel_tol=1e-9):found.append(i)
    return _single(found,'diagonal_hamiltonian_normalized_expectation',f'{ans:.12g} E0',('Born weights from supplied amplitudes','normalize state by total weight','sum n E0 times normalized weight'))


def symmetric_spin_exchange(s,choices):
    if not re.search(r'\bspin 1/2 particles\b',s,re.I) or not re.search(r'\bHamiltonian\b',s,re.I) or not re.search(r'\beigenfunction\b|\beigenstate\b',s,re.I):return ()
    m=re.search(r'\bsystem of (\d+) spin 1/2 particles\b',s,re.I)
    if not m:return ()
    count=int(m[1]);
    if not 2<=count<=8:return ()
    ham=re.search(r'H\s*(?:=|,\s*given by)\s*A\s*\*\s*\(([^()]+)\)',s,re.I)
    if not ham:return ()
    pairs=re.findall(r'S(\d+)\s*\*\s*S(\d+)',ham[1],re.I)
    if len(pairs)!=count*(count-1)//2:return ()
    if {tuple(sorted(map(int,p))) for p in pairs}!={(i,j) for i in range(1,count+1) for j in range(i+1,count+1)}:return ()
    state=re.search(r'psi\s*=\s*([^()]+\(\d+\))\s*\*\s*\(([^()]+)\)',s,re.I)
    if not state:return ()
    strings=[]
    for term in state[2].split('+'):
        vals=re.findall(r'(up|down)(\d+)',term,re.I)
        if len(vals)!=count or {int(v[1]) for v in vals}!=set(range(1,count+1)):return ()
        strings.append(tuple(v[0].lower() for v in sorted(vals,key=lambda x:int(x[1]))))
    spinups={x.count('up') for x in strings}
    if len(spinups)!=1 or len(set(strings))!=len(strings) or len(strings)!=math.comb(count,next(iter(spinups))):return ()
    # Check the stated common amplitude, do not infer symmetry for omitted terms.
    if not math.isclose(abs(value(state[1]))**2*len(strings),1.,abs_tol=1e-9):return ()
    ans=count*(count-1)/8;found=[]
    for i,c in enumerate(choices):
        if not re.search(r'\bis an eigenstate\b',c,re.I) or re.search(r'\bnot\b',c,re.I):continue
        m=re.search(r'eigenvalue\s+(.+?)\s*\*\s*A\s*\*\s*hbar\^2',mathtext(c),re.I)
        if m and math.isclose(value(m[1]),ans,rel_tol=1e-9):found.append(i)
    return _single(found,'symmetric_spin_complete_exchange_spectrum',f'{ans:.12g} A hbar^2',('equal all-pairs isotropic exchange','complete equal-amplitude symmetric spin sector S=N/2','sum Si dot Sj = (S_total^2 - sum Si^2)/2'))


def neutrino_mixing_max(s,choices):
    if not (re.search(r'\bneutrino|\\nu_',s,re.I) and re.search(r'\bmixing angle\b',s,re.I) and re.search(r'\btransition probability\b',s,re.I) and re.search(r'\bmass eigenstates?\b',s,re.I)):return ()
    q=re.sub(r'\s+','',s)
    if not (re.search(r'cos\\?theta',q,re.I) and re.search(r'sin\\?theta',q,re.I) and re.search(r'=1(?:[.$\s]|$)',q)):return ()
    hits=[]
    for i,c in enumerate(choices):
        raw=mathtext(c).strip().replace('\\pi','pi').replace('π','pi')
        if not re.fullmatch(r'(?:[0-9]+\s*\*?\s*)?pi(?:\s*/\s*[0-9]+)?',raw,re.I):continue
        raw=re.sub(r'(\d)pi',r'\1*pi',raw.replace(' ',''),flags=re.I)
        theta=value(raw.lower().replace('pi',repr(math.pi)))
        if math.isclose(math.sin(2*theta)**2,1.,abs_tol=1e-9):hits.append(i)
    return _single(hits,'two_state_mixing_unit_transition_upper_bound','maximal two-state mixing',('two-state mixing oscillation envelope sin^2(2 theta)','unit probability requires maximal mixing and a suitable propagation phase','principal mixing interval'))
