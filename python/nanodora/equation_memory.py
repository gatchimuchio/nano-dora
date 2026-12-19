# SPDX-License-Identifier: Apache-2.0
"""Exact, bounded equation networks over source-bound quantities.

Symbols are local to each source equation. Cross-source binding uses the
explicit semantic name and coherent SI dimensions, never the symbol alone.
No candidate values enter the equation network. Revalidate original equations
after derivation; ambiguous systems, unused inputs and conflicts stay open.
"""
import ast
from fractions import Fraction
from .formula_support import (_parse, _check, _eval, _isolate, _occurrences,
                              FormulaObservation)
from .quantity_laws import Role, _DIMLESS


def _dimension(node, variables):
    if isinstance(node, ast.Name):
        return variables[node.id].unit.dimensions
    if isinstance(node, ast.Constant) and hasattr(node, "exact_value"):
        return _DIMLESS
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        return _dimension(node.operand, variables)
    if isinstance(node, ast.BinOp):
        a,b=_dimension(node.left,variables),_dimension(node.right,variables)
        if isinstance(node.op,(ast.Add,ast.Sub)) and a==b:
            return a
        if isinstance(node.op,(ast.Mult,ast.Div)):
            sign=1 if isinstance(node.op,ast.Mult) else -1
            return tuple(x+sign*y for x,y in zip(a,b))
        if isinstance(node.op,ast.Pow) and b==_DIMLESS:
            exponent,_=_eval(node.right,{},variables)
            if exponent.denominator==1 and abs(exponent)<=8:
                return tuple(x*int(exponent) for x in a)
    raise ValueError("dimension mismatch or unsupported syntax")


def _linear(node,variables,known):
    """Return constant and coefficients in SI numerical coordinates."""
    if isinstance(node,ast.Name):
        key=variables[node.id].name
        return (known[key],{}) if key in known else (Fraction(0),{key:Fraction(1)})
    if isinstance(node,ast.Constant) and hasattr(node,"exact_value"):
        return node.exact_value,{}
    if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
        a,x=_linear(node.operand,variables,known)
        sign=-1 if isinstance(node.op,ast.USub) else 1
        return a*sign,{k:v*sign for k,v in x.items()}
    if isinstance(node,ast.BinOp):
        a,x=_linear(node.left,variables,known)
        b,y=_linear(node.right,variables,known)
        if isinstance(node.op,(ast.Add,ast.Sub)):
            sign=1 if isinstance(node.op,ast.Add) else -1
            return _check(a+sign*b),{k:_check(x.get(k,0)+sign*y.get(k,0)) for k in x.keys()|y.keys()}
        if isinstance(node.op,ast.Mult) and not (x and y):
            return _check(a*b),{k:_check(a*v) for k,v in y.items()} if y else {k:_check(b*v) for k,v in x.items()}
        if isinstance(node.op,ast.Div) and not y:
            return _check(a/b),{k:_check(v/b) for k,v in x.items()}
        if isinstance(node.op,ast.Pow) and not x and not y and b.denominator==1 and abs(b)<=8:
            return _check(a**int(b)),{}
    raise ValueError("nonlinear system")


def _solve_linear(rows,columns):
    """Exact reduced row echelon; require full rank and consistency."""
    n=len(columns)
    matrix=[[Fraction(row.get(k,0)) for k in columns]+[Fraction(rhs)] for row,rhs in rows]
    pivot=0
    for col in range(n):
        found=next((i for i in range(pivot,len(matrix)) if matrix[i][col]),None)
        if found is None:
            return None
        matrix[pivot],matrix[found]=matrix[found],matrix[pivot]
        value=matrix[pivot][col]
        matrix[pivot]=[_check(x/value) for x in matrix[pivot]]
        for i,row in enumerate(matrix):
            if i!=pivot and row[col]:
                value=row[col]
                matrix[i]=[_check(a-value*b) for a,b in zip(row,matrix[pivot])]
        pivot+=1
    if any(not any(row[:-1]) and row[-1] for row in matrix):
        return None
    return {name:matrix[i][-1] for i,name in enumerate(columns)}


def compute_network(equations, request):
    """Derive and verify a connected, fully determined system, or abstain."""
    desired,display,observed=request
    if not equations or len(equations)>32:
        return None
    try:
        parsed=[]
        for eq in equations:
            lhs,rhs=_parse(eq.lhs),_parse(eq.rhs)
            used={n.id for node in (lhs,rhs) for n in ast.walk(node) if isinstance(n,ast.Name)}
            variables={v.symbol:v for v in eq.variables if v.symbol in used}
            if set(variables)!=used:
                # An equation without a complete legend cannot be linked.
                continue
            names={v.name for v in variables.values()}
            if not names:
                continue
            parsed.append((eq,lhs,rhs,variables,names))
        # Include the entire connected component of the requested variable.
        # Do not select a convenient subset which conceals a contradiction.
        component={desired}
        selected=[]
        while True:
            more=[entry for entry in parsed if entry not in selected and entry[4]&component]
            if not more:
                break
            selected.extend(more)
            component.update(name for entry in more for name in entry[4])
            if len(component)>16:
                return None
        if not selected or not set(observed)<=component:
            return None
        units={}
        for eq,lhs,rhs,variables,names in selected:
            for v in variables.values():
                if v.unit.scale!=1 or v.unit.offset or v.name in units and units[v.name]!=v.unit:
                    return None
                units[v.name]=v.unit
            if _dimension(lhs,variables)!=_dimension(rhs,variables):
                return None
        if desired not in units or display and display.dimensions!=units[desired].dimensions:
            return None
        known={}
        for name,(value,dimension,span) in observed.items():
            if dimension!=units[name].dimensions:
                return None
            known[name]=value
        trace=[v[2] for v in observed.values()]
        # Iterative single-unknown inverse with exact original substitution.
        while True:
            before=len(known)
            for eq,lhs,rhs,variables,names in selected:
                unknown=names-known.keys()
                local={symbol:known[v.name] for symbol,v in variables.items() if v.name in known}
                if not unknown:
                    if _eval(lhs,local,variables)!=_eval(rhs,local,variables):
                        return None
                    continue
                if len(unknown)!=1:
                    continue
                name=next(iter(unknown))
                symbol=next(s for s,v in variables.items() if v.name==name)
                a,b=_occurrences(lhs,symbol),_occurrences(rhs,symbol)
                if a+b!=1:
                    continue
                unknown_side,constant=(lhs,rhs) if a else (rhs,lhs)
                try:
                    expected,_=_eval(constant,local,variables)
                    value=_isolate(unknown_side,symbol,expected,local,variables)
                    local[symbol]=value
                    if _eval(lhs,local,variables)!=_eval(rhs,local,variables):
                        return None
                except (ArithmeticError,ValueError,KeyError):
                    continue
                known[name]=value
                trace.append(f"{eq.source}: {eq.line} -> {name} = {value} (SI)")
            if len(known)==before:
                break
        missing=sorted(component-known.keys())
        if missing:
            rows=[]
            for eq,lhs,rhs,variables,names in selected:
                a,x=_linear(lhs,variables,known)
                b,y=_linear(rhs,variables,known)
                rows.append(({k:x.get(k,0)-y.get(k,0) for k in x.keys()|y.keys()},b-a))
            solved=_solve_linear(rows,missing)
            if solved is None:
                return None
            known.update(solved)
            trace.append("exact simultaneous elimination: "+", ".join(f"{k} = {v} (SI)" for k,v in sorted(solved.items())))
        for eq,lhs,rhs,variables,names in selected:
            local={s:known[v.name] for s,v in variables.items()}
            if _eval(lhs,local,variables)!=_eval(rhs,local,variables):
                return None
            trace.extend((eq.source+": "+eq.line,*(v.line for v in variables.values())))
        target=units[desired]
        return FormulaObservation(known[desired],Role(target.dimensions,(desired,),desired),
                                  display or target,tuple(sorted({e[0].source for e in selected})),
                                  tuple(dict.fromkeys((*trace,"exact original system substitution"))))
    except (ArithmeticError,ValueError,KeyError,SyntaxError,OverflowError,StopIteration):
        return None


def missing_equation_queries(equations, request):
    """Identify unresolved semantic variable names in the target component.

    Requests contain names only, never numeric observations, candidate values,
    or question text. Actual equations remain source observations.
    """
    desired,_,observed=request
    graph=[]
    for eq in equations:
        try:
            used={n.id for e in (eq.lhs,eq.rhs) for n in ast.walk(_parse(e)) if isinstance(n,ast.Name)}
            variables={v.symbol:v.name for v in eq.variables}
            if not used<=variables.keys():
                continue
            graph.append({variables[s] for s in used})
        except (ValueError,SyntaxError,ArithmeticError,OverflowError):
            continue
    connected={desired}
    while True:
        expanded=connected.union(*(names for names in graph if names&connected))
        if expanded==connected:
            break
        connected=expanded
        if len(connected)>16:
            return ()
    if connected=={desired} or compute_network(equations,request) is not None:
        return ()
    known=" ".join(observed)
    missing=sorted(connected-set(observed)-{desired})
    # A source's other unknowns can be useful boundary quantities; order is
    # deterministic and a bounded search never assumes an equation exists.
    return tuple(query for n in missing
                 if len(query:=f"{n} {known} equation units")<=240)
