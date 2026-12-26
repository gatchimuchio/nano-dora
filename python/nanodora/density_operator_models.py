# SPDX-License-Identifier: Apache-2.0
"""Finite-dimensional density matrices, quantum measurements and channels.

Complex arithmetic has bounded scalar syntax. Explicit density operators
must be Hermitian, PSD and trace one. General finite-dimensional spectra
are calculated by real symmetric Jacobi rotation on the complex embedding;
spectral duplication and invariant residuals are checked. Measurements,
channels and partial traces obey their independently verified constraints.
"""
import math
import re
from .quantum_inference import _scalar,_split
from .quantity_laws import _ASK,_QTY,_number

_EPS=2e-9
_HEAD=re.compile(
    r"(?:(?:for|given|consider)\s+)?(?:(?:an?|the)\s+)?("
    r"finite-dimensional density operator|finite-dimensional quantum state|"
    r"quantum density matrix|finite-dimensional quantum channel|"
    r"two-qubit density operator in computational basis order 00,\s*01,\s*10,\s*11|"
    r"two-qubit pure state in computational basis order 00,\s*01,\s*10,\s*11"
    r")(?:\s+(?:has|with|having)\s+|\s*[:,]\s*)",re.I)


def _entry(raw):
    # The shared bounded expression evaluator also supports hbar for
    # symbolic spin operators; this dimensionless model must not use it.
    if not raw or len(raw)>120 or re.search(r"(?:hbar|ħ|ℏ)",raw,re.I):
        raise ValueError("entry is not explicitly dimensionless")
    out=_scalar(raw)
    if out is None or abs(out)>1e30:
        raise ValueError("invalid finite coefficient")
    return out


def _unpack(raw):
    raw=raw.strip()
    pairs={"(":")","[":"]","{":"}"}
    if len(raw)<2 or raw[0] not in pairs or raw[-1]!=pairs[raw[0]]:
        raise ValueError("invalid vector/matrix delimiters")
    stack=[]
    for i,c in enumerate(raw):
        if c in pairs:
            stack.append(pairs[c])
        elif c in pairs.values():
            if not stack or c!=stack.pop():
                raise ValueError("unbalanced matrix delimiter")
            if not stack and i!=len(raw)-1:
                raise ValueError("unexpected matrix tail")
    if stack:
        raise ValueError("unclosed matrix")
    return raw[1:-1]


def _matrix(raw):
    inner=_unpack(raw)
    if ";" in inner:
        rows=_split(inner,";")
        if rows[0][:1] in ("[","("):
            rows=tuple(_unpack(row) for row in rows)
    else:
        rows=tuple(_unpack(row) for row in _split(inner))
    n=len(rows)
    if not 2<=n<=8:
        raise ValueError("bounded matrix size")
    data=tuple(tuple(_entry(c) for c in _split(row)) for row in rows)
    if any(len(row)!=n for row in data):
        raise ValueError("not a square matrix")
    return data


def _vector(raw,n=4):
    vals=tuple(_entry(c) for c in _split(_unpack(raw)))
    if len(vals)!=n:
        raise ValueError("invalid vector dimensions")
    return vals


def _adj(a):
    return tuple(tuple(a[i][j].conjugate() for i in range(len(a))) for j in range(len(a)))


def _mul(a,b):
    n=len(a)
    if len(b)!=n:
        raise ValueError("operator dimension mismatch")
    return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(n)) for j in range(n)) for i in range(n))


def _add(a,b):
    if len(a)!=len(b):
        raise ValueError("matrix dimension mismatch")
    return tuple(tuple(x+y for x,y in zip(row,other)) for row,other in zip(a,b))


def _id(n):
    return tuple(tuple(complex(i==j) for j in range(n)) for i in range(n))


def _error(a,b):
    if len(a)!=len(b):
        return math.inf
    return max(abs(x-y) for row,other in zip(a,b) for x,y in zip(row,other))


def _tr(a):
    return sum(row[i] for i,row in enumerate(a))


def _real(z):
    if abs(z.imag)>_EPS*max(1,abs(z.real)) or not math.isfinite(z.real):
        raise ValueError("nonreal physical observable")
    return z.real


def _hermitian(a):
    return _error(a,_adj(a))<=_EPS*max(1,max(abs(x) for row in a for x in row))


def _spectrum(a):
    if not _hermitian(a):
        raise ValueError("non-Hermitian density/operator")
    n=len(a);m=2*n
    # Hermitian A maps to real symmetric [[Re A,-Im A],[Im A,Re A]],
    # so every eigenvalue occurs twice.
    b=[[0.]*m for _ in range(m)]
    for i,row in enumerate(a):
        for j,z in enumerate(row):
            b[i][j]=b[i+n][j+n]=z.real
            b[i][j+n]=-z.imag
            b[i+n][j]=z.imag
    scale=max(1.,max(abs(v) for row in b for v in row))
    for _ in range(100*m*m):
        p,q=max(((i,j) for i in range(m) for j in range(i+1,m)),key=lambda pair:abs(b[pair[0]][pair[1]]))
        v=b[p][q]
        if abs(v)<=1e-13*scale:
            break
        tau=(b[q][q]-b[p][p])/(2*v)
        t=math.copysign(1.,tau)/(abs(tau)+math.hypot(1.,tau))
        c=1/math.hypot(1.,t);s=t*c
        app,aqq=b[p][p],b[q][q]
        b[p][p]=app-t*v;b[q][q]=aqq+t*v
        b[p][q]=b[q][p]=0.
        for k in range(m):
            if k!=p and k!=q:
                kp,kq=b[k][p],b[k][q]
                b[k][p]=b[p][k]=c*kp-s*kq
                b[k][q]=b[q][k]=s*kp+c*kq
    else:
        raise ValueError("spectrum failed to converge")
    if max(abs(b[i][j]) for i in range(m) for j in range(m) if i!=j)>1e-9*scale:
        raise ValueError("unverified spectral residual")
    doubles=sorted(b[i][i] for i in range(m))
    if any(abs(doubles[i]-doubles[i+1])>_EPS*scale for i in range(0,m,2)):
        raise ValueError("complex spectral pairing mismatch")
    spectrum=tuple((doubles[i]+doubles[i+1])/2 for i in range(0,m,2))
    trace=_real(_tr(a));trace2=_real(_tr(_mul(a,a)))
    if not math.isclose(sum(spectrum),trace,abs_tol=_EPS*scale,rel_tol=_EPS):
        raise ValueError("eigenvalues do not preserve trace")
    if not math.isclose(sum(l*l for l in spectrum),trace2,abs_tol=_EPS*scale**2,rel_tol=_EPS):
        raise ValueError("eigenvalues do not preserve trace of square")
    return spectrum


def _validate_density(a):
    if abs(_tr(a)-1)>_EPS:
        raise ValueError("density operator is not unit trace")
    eig=_spectrum(a)
    if min(eig)<-_EPS or max(eig)>1+_EPS:
        raise ValueError("nonpositive density operator")
    return tuple(max(0.,min(1.,v)) for v in eig)


def _partial(a,keep):
    if len(a)!=4:
        raise ValueError("not two qubits")
    if keep=="a":
        return tuple(tuple(sum(a[2*i+b][2*j+b] for b in (0,1)) for j in (0,1)) for i in (0,1))
    return tuple(tuple(sum(a[2*b+i][2*b+j] for b in (0,1)) for j in (0,1)) for i in (0,1))


def _unitary(a,u):
    if _error(_mul(_adj(u),u),_id(len(a)))>_EPS:
        raise ValueError("nonunitary operation")
    return _mul(_mul(u,a),_adj(u))


def _channel(a,ops):
    n=len(a)
    zero=tuple(tuple(0j for j in range(n)) for i in range(n))
    completeness=output=zero
    for k in ops:
        completeness=_add(completeness,_mul(_adj(k),k))
        output=_add(output,_mul(_mul(k,a),_adj(k)))
    if _error(completeness,_id(n))>_EPS:
        raise ValueError("Kraus operators not trace preserving")
    return output


def _match(choices,value,output_unit):
    if not 2<=len(choices)<=26 or not math.isfinite(value):
        return None
    hits=[]
    for i,raw in enumerate(choices):
        if not isinstance(raw,str) or not raw or len(raw)>256:
            return None
        text=raw.strip()
        unitmatch=re.search(r"\s+(bits?|nats?)$",text,re.I)
        if unitmatch:
            suffix=unitmatch[1].lower().rstrip("s")
            if output_unit!=suffix+"s":
                continue
            text=text[:unitmatch.start()].strip()
        percent=text.endswith("%")
        if percent:
            if output_unit is not None:
                continue
            text=text[:-1].strip()
        val=_entry(text)
        if abs(val.imag)>1e-12:
            return None
        value2=val.real/(100 if percent else 1)
        tol=max(abs(value)*1e-9,1e-12)
        if m:=_QTY.fullmatch(text):
            if not m["unit"]:
                try:
                    prec=float(_number(m["number"])[1])/(100 if percent else 1)
                    tol=max(tol,min(abs(value)*.015,prec))
                except (ValueError,ArithmeticError):
                    return None
        if abs(value2-value)<=tol:
            hits.append(i)
    return hits[0] if len(hits)==1 else None


def find_density_operator_models(question,choices):
    if not isinstance(question,str) or len(question)>12000:
        return ()
    asks=tuple(_ASK.finditer(question))
    if len(asks)!=1:
        return ()
    ask=asks[0]
    given=question[:ask.start()].strip().rstrip(" .?!;")
    request=re.sub(r"^(?:the|its)\s+","",question[ask.end():].strip().rstrip(" .?!"),flags=re.I).casefold()
    head=_HEAD.match(given)
    if not head:
        return ()
    try:
        fields={};ops={}
        for part in _split(given[head.end():],";"):
            part=re.sub(r"^and\s+","",part,flags=re.I)
            m=re.fullmatch(r"(density matrix|input density matrix|rho|ρ|state vector|observable(?: A)?|projector(?: P)?|unitary(?: U)?|Kraus operator\s+\d{1,2})\s*(?:=|:)\s*(.+)",part,re.I|re.S)
            if m is None:
                return ()
            key=m[1].lower()
            if key.startswith("kraus"):
                number=int(key.split()[-1])
                if number in ops or len(ops)>=8:
                    return ()
                ops[number]=_matrix(m[2])
                continue
            key="rho" if key in {"density matrix","input density matrix","rho","ρ"} else key.split()[0]
            if key in fields:
                return ()
            fields[key]=_vector(m[2]) if key=="state" else _matrix(m[2])
        twoqubit=head[1].casefold().startswith("two-qubit")
        is_pure="pure state" in head[1].casefold()
        if is_pure:
            if "state" not in fields or "rho" in fields:
                return ()
            v=fields.pop("state")
            norm=sum(abs(x)**2 for x in v)
            if abs(norm-1)>_EPS:
                return ()
            rho=tuple(tuple(x*y.conjugate() for y in v) for x in v)
        else:
            if "rho" not in fields or "state" in fields:
                return ()
            rho=fields.pop("rho")
        if twoqubit and len(rho)!=4:
            return ()
        eig=_validate_density(rho)
        trace=[f"input dimension={len(rho)}; trace=1; spectrum={eig}"]
        if ops:
            if "channel" not in head[1].casefold() or set(ops)!=set(range(len(ops))) or "unitary" in fields:
                return ()
            rho=_channel(rho,tuple(ops[i] for i in range(len(ops))))
            eig=_validate_density(rho)
            trace.append("Σ K†K=I; ρ_out=Σ Kρ_in K†")
        elif "channel" in head[1].casefold():
            return ()
        elif "unitary" in fields:
            rho=_unitary(rho,fields.pop("unitary"))
            eig=_validate_density(rho)
            trace.append("U†U=I; ρ_out=Uρ_in U†")
        if request.startswith("output "):
            if len(trace)==1:
                return ()
            request=request[7:]
        is_entangled_entropy=request.startswith("entanglement entropy")
        if is_entangled_entropy:
            if not twoqubit or abs(sum(x*x for x in eig)-1)>_EPS:
                return ()
            request=request.replace("entanglement entropy","von neumann entropy",1)+" of qubit a"
            if request.endswith(" in bits of qubit a"):
                request=request.replace(" in bits of qubit a"," of qubit a in bits")
            if request.endswith(" in nats of qubit a"):
                request=request.replace(" in nats of qubit a"," of qubit a in nats")
        subset=re.search(r"\s+of (?:the reduced state of )?qubit ([ab])(?=\s+in\s+|$)",request)
        if subset:
            if not twoqubit:
                return ()
            keep=subset[1]
            request=request[:subset.start()]+request[subset.end():]
            rho=_partial(rho,keep)
            eig=_validate_density(rho)
            trace.append(f"partial trace over qubit {'b' if keep=='a' else 'a'}; reduced spectrum={eig}")
        purity=sum(x*x for x in eig)
        unit=None
        if request in {"purity","trace of rho squared","trace of density operator squared"}:
            value=purity;formula="Tr(ρ²)=Σ λ²"
        elif request=="linear entropy":
            value=1-purity;formula="S_L=1−Tr(ρ²)"
        elif request in {"von neumann entropy in bits","von neumann entropy in nats"}:
            unit="bits" if request.endswith("bits") else "nats"
            log=math.log2 if unit=="bits" else math.log
            value=-sum(x*log(x) for x in eig if x>0)
            formula="S=−Σ λ log(λ)"
        elif request in {"largest eigenvalue","maximum eigenvalue","smallest eigenvalue","minimum eigenvalue"}:
            value=max(eig) if request.startswith(("largest","maximum")) else min(eig)
            formula="validated Hermitian spectrum"
        elif request in {"expectation value of observable","expectation value of observable a","variance of observable",
                         "variance of observable a","standard deviation of observable","standard deviation of observable a"}:
            o=fields.pop("observable",None)
            if o is None or len(o)!=len(rho) or not _hermitian(o):
                return ()
            mean=_real(_tr(_mul(rho,o)))
            variance=_real(_tr(_mul(rho,_mul(o,o))))-mean*mean
            if variance<-_EPS:
                return ()
            variance=max(0.,variance)
            value=mean if request.startswith("expectation") else variance if request.startswith("variance") else math.sqrt(variance)
            formula="⟨A⟩=Tr(ρA); variance=Tr(ρA²)−Tr(ρA)²"
        elif request in {"probability of projector outcome","projector outcome probability","measurement probability of projector p"}:
            p=fields.pop("projector",None)
            if p is None or len(p)!=len(rho) or not _hermitian(p) or _error(_mul(p,p),p)>_EPS:
                return ()
            value=_real(_tr(_mul(rho,p)))
            if not -_EPS<=value<=1+_EPS:
                return ()
            value=max(0.,min(1.,value));formula="P=P†=P²; p=Tr(ρP)"
        elif request in {"bloch x component","bloch y component","bloch z component","bloch vector magnitude"} and len(rho)==2:
            x=2*rho[0][1].real;y=-2*rho[0][1].imag;z=(rho[0][0]-rho[1][1]).real
            value=math.sqrt(x*x+y*y+z*z) if request.endswith("magnitude") else {"x":x,"y":y,"z":z}[request.split()[1]]
            formula="r_x=2Reρ01; r_y=−2Imρ01; r_z=ρ00−ρ11"
        else:
            return ()
        if fields:
            return ()
        idx=_match(choices,value,unit)
        if idx is None:
            return ()
        trace+= [formula,f"final spectrum={eig}",f"result={value:.16g}"]
        return ((idx,"finite_density_operator_"+request.replace(" ","_"),value,unit,tuple(trace)),)
    except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,re.error):
        return ()
