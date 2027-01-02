"""Build static, auditable reversal equations from the existing R44 laws.
Developer-time utility; the runtime consumes only the emitted typed rows.
"""
import ast
import sys
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from mmlu_r45_quantitative import MODELS as NEW
from mmlu_r45_quantitative_core import catalog
from mmlu_r44_quantitative import MODELS as OLD
from mmlu_r46_inverse_core import inverse

class Convert(ast.NodeTransformer):
    def __init__(self,ids,countnames):
        self.ids=ids;self.countnames=countnames
    def visit_Name(self,node):
        return ast.copy_location(ast.Name(self.ids.get(node.id,node.id),node.ctx),node)
    def visit_Call(self,node):
        name=ast.unparse(node.func)
        if node.keywords:raise ValueError("keywords")
        if name=="int":
            if len(node.args)!=1:raise ValueError("int arity")
            a=node.args[0]
            if any(not isinstance(n,(ast.Expression,ast.Name,ast.Load,ast.Constant,ast.BinOp,ast.Add,ast.Sub,ast.Mult,ast.UnaryOp,ast.UAdd,ast.USub)) for n in ast.walk(a)):
                raise ValueError("int expression")
            if any(isinstance(n,ast.Name) and n.id not in self.countnames or isinstance(n,ast.Constant) and type(n.value)!=int for n in ast.walk(a)):
                raise ValueError("possible truncation")
            return self.visit(a)
        if name=="float":
            if len(node.args)!=1:raise ValueError("float arity")
            return self.visit(node.args[0])
        if name=="F":
            if len(node.args)==1:return self.visit(node.args[0])
            if len(node.args)==2:return ast.BinOp(self.visit(node.args[0]),ast.Div(),self.visit(node.args[1]))
            raise ValueError("Fraction arity")
        supported={"math.sqrt":"sqrt","math.log2":"log2","math.comb":"comb","math.perm":"perm",
                   "max":"max","min":"min","abs":"abs"}
        if name not in supported:raise ValueError("unsupported function "+name)
        return ast.Call(ast.Name(supported[name],ast.Load()),[self.visit(x) for x in node.args],[])

src=Path(sys.argv[1]);out=Path(sys.argv[2]);tree=ast.parse(src.read_text())
old={s.family.name:s for s in OLD}
seen={(m.scope,tuple(r.names for r in m.family.roles.values())) for m in NEW}
result=[];rejected=Counter()
for node in ast.walk(tree):
    if not isinstance(node,ast.Call) or not isinstance(node.func,ast.Name) or node.func.id!="add" or len(node.args)<7:continue
    name,scope,fields,output=(ast.literal_eval(x) for x in node.args[:4]);model=old[name]
    if (scope,tuple(r.names for r in model.family.roles.values())) in seen:
        rejected["same scope and role inventory"]=rejected.get("same scope and role inventory",0)+1;continue
    expr=node.args[4]
    try:
        if not isinstance(expr,ast.Lambda):raise ValueError("nonlambda")
        original=[a.arg for a in expr.args.args]
        keys=tuple("abcdefghijklmnpqrstuvwxyz"[:len(original)])
        roles=tuple(model.family.roles[k] for k in model.keys)
        c=Convert(dict(zip(original,keys)),frozenset(k for k,r in zip(original,roles) if r.domain in ("count","positive_count")))
        guard=ast.Constant(True);formula=expr.body
        if isinstance(formula,ast.Call) and isinstance(formula.func,ast.Name) and formula.func.id in ("check","guarded"):
            guard,body=formula.args
            formula=body.body if isinstance(body,ast.Lambda) else body
        guard=ast.unparse(c.visit(guard));formula=ast.unparse(c.visit(formula))
        row=("legacy44_"+name,scope,fields,output,formula,guard,ast.literal_eval(node.args[5]),ast.literal_eval(node.args[6]),"approx" if model.approximate else "")
        try:new=catalog((row,))[0]
        except (ValueError,SyntaxError,TypeError) as e:raise ValueError("unsupported expression") from e
        actual=new.value(dict(zip(new.inputs,new.sample)))
        orig=model.evaluate(*model.sample)
        if abs(float(actual)-float(orig))>max(abs(float(orig))*1e-11,1e-90):
            raise ValueError("sample formula mismatch")
        # Only add a legacy law with a witnessed exact missing-role path.
        if not any(inverse(new,k,{**{x:v for x,v in zip(new.inputs,new.sample) if x!=k},"out":new.expected})==new.sample[i] for i,k in enumerate(new.inputs)):
            raise ValueError("no verified reversible sample")
        result.append(row)
    except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,SyntaxError) as e:
        rejected[str(e)]+=1
out.write_text('# SPDX-License-Identifier: Apache-2.0\n"""R44 authored laws, mechanically represented for candidate-blind reversal.\nThe original callable remains the final cross-check; these are not new forward laws.\n"""\nROWS=(\n'+''.join('    '+repr(r)+',\n' for r in result)+')\n')
print("rows",len(result),"excluded",dict(rejected))
