# SPDX-License-Identifier: Apache-2.0
"""Bounded English/formal logic translation and direct inference.

For requests for the *best translation*, require the direct structure, including
negation scope and the order in which conjuncts are mentioned. No arbitrary
truth-equivalent reformulation, output label, case ID or answer key is used.
Explicit symbol keys take precedence. Unkeyed templates use a transparent
initial-letter convention only where the required symbols are distinct.
"""
from __future__ import annotations

import re
from mmlu_logic import _IMMEDIATE, _PAIR, _evaluate, _one_step, _parse

_PRED = re.compile(r"(?:select|choose|give) the best translation into predicate logic[.:?] +(.+)", re.I)
_PL = re.compile(r"(?:which of the (?:given|following) formulas of (?:pl|propositional logic) "
                 r"is the best symbolization of the following sentence|"
                 r"(?:select|choose) the best translation into propositional logic)[?:.] +(.+)", re.I)
_RELATION = re.compile(r"(.+?) is (not )?a (necessary|sufficient|necessary and sufficient) condition for (.+)", re.I)
_SENTENCE = re.compile(r"(.+?) (if and only if|when and only when|just in case|only if|only when|"
                       r"if|given that|unless|provided that) (.+)", re.I)
_SPLIT = re.compile(r"\b(?:if|or|and|unless|only|except|nor|but|neither|either|since|provided|when|"
                    r"without|may|possibly|never|nobody|cannot|no|not|every|some|all)\b", re.I)
_NEG = re.compile(r" (?:not|(?:do|does|did) not|(?:do|does|did)n['’]t) ", re.I)


def _neg(flag, node):
    return ("¬", node) if flag else node


def _clause(text, bindings):
    text = text.replace("isn't ", "is not ").replace("aren't ", "are not ")
    if "n't " in text and not re.search(r"(?:do|does|did)n't ", text):
        raise ValueError("unrecognized negation")
    words, count = _NEG.subn(" ", text)
    words = re.sub(r"^the ", "", words, flags=re.I)
    if count > 1 or _SPLIT.search(words):
        raise ValueError("unsupported clause scope")
    m = re.fullmatch(r"([A-Z][\w'-]*(?: [A-Z][\w'-]*)*) ([a-z][a-z '-]*)", words)
    if m:
        noun = m[1].removesuffix("'s")
        symbol = noun[0]
    elif re.fullmatch("[A-Z]", words):
        symbol = words
    else:
        raise ValueError("missing subject")
    if bindings.setdefault(symbol, words) != words:
        raise ValueError("multiple atoms with one initial")
    return _neg(count, symbol)


def _conditional(text, bindings):
    atom = lambda x: _clause(x, bindings)
    if m := _RELATION.fullmatch(text):
        a, b = atom(m[1]), atom(m[4])
        role = m[3].lower()
        return _neg(m[2], ("→", b, a) if role == "necessary" else
                    ("→", a, b) if role == "sufficient" else ("↔", a, b))
    if m := _SENTENCE.fullmatch(text):
        a, b = atom(m[1]), atom(m[3])
        role = m[2].lower()
        if role in ("if and only if", "when and only when", "just in case"):
            return "↔", a, b
        if role in ("only if", "only when"):
            return "→", a, b
        if role == "unless":
            return "∨", a, b
        return "→", b, a
    return atom(text)


def _proposition(sentence):
    bindings = {}
    clause = lambda t: _conditional(t, bindings)
    if m := re.fullmatch(r"(?:If|if) (.+?)(?:, (?:then )?| then )(.+)", sentence):
        if m[1].startswith("either ") and m[1].count(" or ") == 1:
            left, right = m[1][7:].split(" or ")
            premise = ("∨", clause(left), clause(right))
        else:
            premise = clause(m[1])
        result = ("→", premise, clause(m[2]))
    elif m := re.fullmatch(r"(?:Either|either) (.+?),? or (.+)", sentence):
        result = ("∨", clause(m[1]), clause(m[2]))
    else:
        result = clause(sentence)
    if len(bindings) < 2:
        return None
    return result, "initial bindings=" + repr(sorted(bindings.items()))


def _plural(word):
    if word in {"child", "person", "species"}:
        return {"child": "children", "person": "people", "species": "species"}[word]
    if re.search(r"[^aeiou]y$", word):
        return word[:-1] + "ies"
    return word + ("es" if re.search("(x|z|ch|sh|s)$", word) else "s")


def _forms(verb):
    # The key gives 3rd person singular. Generate active and passive variants.
    roots = {verb}
    if verb.endswith("s"):
        roots.add(verb[:-1])
        if verb.endswith(("ches", "shes", "sses", "xes", "oes")):
            roots.add(verb[:-2])
        if verb.endswith("ies"):
            roots.add(verb[:-3] + "y")
    passive = {x + ("d" if x.endswith("e") else "ed") for x in roots}
    return roots, passive


def _quantify(quant, var, restrict, body):
    link = "⊃" if quant == "∀" else "•"
    return f"({quant}{var})({restrict}{link}{body})"


def _keyed(sentence, glossary):
    symbols, terms, roles = set(), {}, []
    for definition in glossary.split(";"):
        m = re.fullmatch(r"([a-z]|[A-Z](?:x|xy|xyz)): (.+)", definition.strip())
        if not m or m[1][0] in symbols:
            raise ValueError("ambiguous or unknown symbol")
        symbol, gloss = m[1][0], m[2].lower()
        symbols.add(symbol)
        if len(m[1]) > 2:
            roles.append((m[1], gloss))
            continue
        if symbol.isupper():
            n = re.fullmatch(r"x is (?:an? )?([a-z-]+)", gloss)
            if not n:
                return None
            names = {n[1], _plural(n[1])}
        else:
            names = {gloss}
        for name in names:
            if name in terms:
                return None
            terms[name] = symbol
    if len(roles) != 1:
        return None
    sig, frame = roles[0]
    frame_words = frame.split()
    variables = sig[1:]
    if frame_words[0] != "x" or [w for w in frame_words if w in variables] != list(variables):
        return None
    # Keyed noun phrases bind in surface order. Multiword names remain atomic.
    if "#" in sentence or any(c in symbols for c in "xyz"):
        return None
    text = sentence.lower()
    if re.search(r"\b(?:and|or|nor|everywhere|nowhere|unless|except|never|only|if|no)\b", text):
        return None
    text = re.sub(r"\beveryone\b", "all persons", text)
    text = re.sub(r"\bpersons\b", "people", text)
    text = text.replace("isn't ", "is not ").replace("doesn't ", "does not ")
    text = text.replace("aren't ", "are not ").replace("don't ", "do not ")
    phrases = "|".join(map(re.escape, sorted(terms, key=lambda key: (-len(key), key))))
    quantifiers = []

    def bind(m):
        head, word = m.groups()
        value = terms[word]
        if value.islower():
            if head:
                raise ValueError("quantified named individual")
            return "#" + value
        if not head or len(quantifiers) >= 3:
            raise ValueError("unsupported quantification")
        var = "xyz"[len(quantifiers)]
        quantifiers.append(("∀" if head == "all" else "∃", var, value + var))
        return "#" + var

    text = re.sub(r"\b(?:(all|some) )?(" + phrases + r")\b", bind, text)
    actuals = re.findall(r"#([a-z])\b", text)
    if len(actuals) != len(variables) or re.search(r"\b(?:all|some)\b", text):
        return None
    if quantifiers and " not " in text:
        return None
    if text.count(" not ") > 1:
        return None
    negative = " not " in text
    text = text.replace(" not ", " ").replace(" does ", " ").replace(" do ", " ")
    text = text.replace(" are ", " is ")
    placeholders = re.sub(r"#[a-z]\b", "#", text)
    template = re.sub(r"\b[xyz]\b", "#", frame)
    roots, passive = _forms(frame_words[1])
    if any(placeholders == template.replace(" " + frame_words[1] + " ", " " + form + " ", 1)
           for form in roots):
        order = actuals
    elif any(placeholders == "# is " + v + template.partition(frame_words[1] + " #")[2] + " by #"
             for v in passive) and frame_words[2] == "y":
        order = [actuals[-1], *actuals[:-1]]
    elif (len(variables) == 3 and len(frame_words) == 6 and
          set((frame_words[2], frame_words[4])) == {"from", "to"} and
          any(placeholders == f"# {v} {frame_words[4]} # {frame_words[2]} #" for v in roots)):
        order = [actuals[0], actuals[2], actuals[1]]
    else:
        return None
    val = ("~" if negative else "") + sig[0] + "".join(order)
    for quant, var, restrict in reversed(quantifiers):
        val = _quantify(quant, var, restrict, val)
    return "language_predicate_key", f"signature={sig}, roles={order}, quantifiers={quantifiers}", val


def _unkeyed(sentence):
    # Only direct unary textbook forms. Each symbol is derived from an
    # explicit term in the sentence, never from the offered distractors.
    if m := re.fullmatch(r"(?:Either )?([A-Z]\w*) (or|and) ([A-Z]\w*) (is|are) (?:an? )?([A-Za-z]+(?: [a-z]+)?)", sentence):
        link = "∨" if m[2] == "or" else "•"
        if (m[2] == "or") != (m[4] == "is") or m[1][0] == m[3][0] or _SPLIT.search(m[5]):
            return None
        pred = m[5][0].upper()
        return pred + m[1][0].lower() + link + pred + m[3][0].lower()
    if m := re.fullmatch(r"(All|No|Not all|Some) ([a-z-]+) (?:are |is )?([a-z]+)(?: [a-z]+)?", sentence):
        if _SPLIT.search(sentence.split(" ", 2 if m[1] == "Not all" else 1)[-1]):
            return None
        subject, predicate = m[2][0].upper(), m[3][0].upper()
        if subject == predicate or _SPLIT.search(m[3]) or m[3] in {"are", "is"}:
            return None
        return ("~" if m[1] == "Not all" else "") + _quantify(
            "∃" if m[1] == "Some" else "∀", "x", subject+"x",
            ("~" if m[1] == "No" else "") + predicate+"x")
    if m := re.fullmatch(r"([A-Z]\w*) is (?:an? )?([a-z]+(?: [a-z]+)?)", sentence):
        if not _SPLIT.search(m[2]):
            return m[2][0].upper() + m[1][0].lower()
    if m := re.fullmatch(r"([A-Z]\w*) (?:is )?([a-z]+)(?: [a-z]+){0,2} if and only if ([A-Z]\w*) is either an? ([a-z]+) or an? ([a-z]+)", sentence):
        if (_SPLIT.search(sentence.partition(" if and only if")[0]) is None
                and len({w[0] for w in (m[2], m[4], m[5])}) == 3 and m[1][0] != m[3][0]):
            v = m[3][0].lower()
            return m[2][0].upper()+m[1][0].lower()+"≡("+m[4][0].upper()+v+"∨"+m[5][0].upper()+v+")"
    return None


def _compact(s):
    s = "".join(s.split()).translate(str.maketrans({"¬": "~", "∧": "•", "·": "•", "→": "⊃", "↔": "≡"}))
    stack = []
    for c in s:
        if c in "([{":
            stack.append(c)
        elif c in ")]}":
            if not stack or stack.pop() != "([{"[")]}".index(c)]:
                return None
    if not stack:
        return s.translate(str.maketrans("[]{}", "()()"))
    return None


def infer(question: str, choices: tuple[str, ...]) -> tuple[int, str, str, str] | None:
    if not isinstance(question, str) or len(question) > 2048 or not 2 <= len(choices) <= 26:
        return None
    if not all(isinstance(c, str) and 0 < len(c) <= 320 for c in choices):
        return None
    q = " ".join(question.replace("’", "'").split())
    pred = _PRED.fullmatch(q)
    pl = _PL.fullmatch(q)
    if not (pred or pl):
        if not q.lower().startswith(("identify ", "give ", "state ", "in a ", "which ", "construct ", "build ",
                                     "determine ", "choose ", "decide ", "check ", "make ", "use ")):
            return None
        try:
            lines = [" ".join(row.split()) for row in question.splitlines() if row.strip()]
            if len(lines) > 1:
                return _entailment(lines, choices) or _english(lines, choices)
            return _conditional_roles(q, choices)
        except (IndexError, ValueError):
            return None
    text = (pred or pl)[1].removesuffix(".").replace("if, and only if,", "if and only if")
    try:
        if pred:
            keyed = re.fullmatch(r"(.+?)\. \((.+)\)", text)
            if keyed:
                result = _keyed(*keyed.groups())
                if not result:
                    return None
                rule, trace, formula = result
            else:
                formula = _unkeyed(text)
                if not formula:
                    return None
                rule, trace = "language_unary", "direct subject and predicate initials"
            hits = [i for i, c in enumerate(choices) if _compact(c) == formula]
        else:
            result = _proposition(text)
            if not result:
                return None
            tree, trace = result
            formula = repr(tree)
            rule = "language_proposition"
            hits = []
            for i, c in enumerate(choices):
                try:
                    if _parse(c) == tree:
                        hits.append(i)
                except (ValueError, IndexError):
                    continue
        if len(hits) == 1:
            return hits[0], rule, trace, formula
    except (ValueError, IndexError):
        return None
    return None


def _entailment(lines, choices):
    """An *immediate* inference requires a single syntactic rule.

    Multiple deductive consequences can follow from the complete set by
    chaining. Compute direct applications first, then verify them semantically.
    """
    if len(lines) < 2:
        return None
    direct = _IMMEDIATE.fullmatch(lines[0])
    if direct:
        formulas = lines[1:]
    elif _PAIR.fullmatch(lines[0]):
        formulas = re.split(r" +and +", " ".join(lines[1:]), flags=re.I)
        if len(formulas) != 2:
            return None
    else:
        return None
    if not 2 <= len(formulas) <= 12:
        return None
    names = sorted(set(re.findall("[A-Z]", "".join(formulas))))
    if not 1 <= len(names) <= 8:
        return None
    trees = [_parse(x) for x in formulas]
    size = 1 << len(names)
    mask = (1 << size) - 1
    bits = {x: sum(((i >> j) & 1) << i for i in range(size)) for j, x in enumerate(names)}
    values = [_evaluate(p, bits, mask) for p in trees]
    trace = f"vars(lsb)={''.join(names)} rows={size} masks=" + ",".join(f"{v:x}" for v in values)
    if not direct:
        # The instructions explicitly order the tests. Consistency is asked
        # only if neither equivalence nor contradiction has been established.
        a, b = values
        if a == b:
            claim = "logically equivalent"
        elif (a ^ b) == mask:
            claim = "contradictory"
        else:
            claim = "neither logically equivalent nor contradictory, but " + (
                "consistent" if a & b else "inconsistent")
        matched = _phrase_match(choices, "priority", trace, claim)
        if not matched:
            return None
        # Shared value format lets the proof combiner compare independent
        # derivations, including cases where both solvers find one answer.
        consistency = "consistent" if a & b else "inconsistent"
        facts = consistency if claim.startswith("neither") else claim + "," + consistency
        return matched[0], matched[1], trace + " requested=" + claim, facts
    models = mask
    for v in values:
        models &= v
    if not models:
        return None
    hits = []
    for i, text in enumerate(choices):
        target = _parse(text)
        if target in trees or set(re.findall("[A-Z]", text)) - set(names):
            continue
        law = _one_step(trees, target)
        if law and models & _evaluate(target, bits, mask) == models:
            hits.append((i, "language_direct_inference", trace + " conclusion=" + repr(target), law))
    return hits[0] if len(hits) == 1 else None


def _plain(text):
    return " ".join(text.lower().replace("’", "'").split()).rstrip(".?!")


def _phrase_match(choices, task, trace, claim):
    found = [i for i, c in enumerate(choices) if _plain(c) == claim]
    if len(found) == 1:
        return found[0], "language_" + task, trace, claim
    return None


def _conditional_roles(text, choices):
    q = _plain(text)
    m = re.fullmatch(r"(?:identify|give|state) the (antecedent|consequent) of "
                     r"(?:the|this) (?:following )?conditional (?:proposition|statement): (.+)", q)
    if m:
        phrase = m[2]
        left = re.fullmatch(r"(?:if|when|provided that) ([^,]+),? then (.+)", phrase)
        right = re.fullmatch(r"(.+?) (only if|only when|if|when|provided that) (.+)", phrase)
        if left:
            a, b = left.groups()
        elif right:
            a, b = right[1], right[3]
            if right[2] not in ("only if", "only when"):
                a, b = b, a
        else:
            return None
        if re.search(r"\b(?:if|when|provided|unless|only|then)\b", a + " " + b):
            return None
        claim = a if m[1] == "antecedent" else b
        return _phrase_match(choices, "conditional_role", f"{a} -> {b}, requested={m[1]}", claim)

    m = re.fullmatch(r"in a (?:conditional|hypothetical) syllogism,? (?:if|when) the minor premise "
                     r"(affirms|denies) the (antecedent|consequent)", q)
    if m:
        # Retain precisely the models of A -> B satisfying the minor premise.
        fixed = 0 if m[2] == "antecedent" else 1
        models = [(a, b) for a in (0, 1) for b in (0, 1)
                  if (not a or b) and (a, b)[fixed] == (m[1] == "affirms")]
        other = {row[1 - fixed] for row in models}
        if len(other) == 2:
            claim = "no valid conclusion can be drawn"
        else:
            verb = "affirm" if other == {1} else "deny"
            dest = "consequent" if not fixed else "antecedent"
            claim = f"the conclusion must {verb} the {dest}"
        return _phrase_match(choices, "syllogism", f"A -> B, fixed={m.groups()}, models={models}", claim)
    return None


def _english_forms(clause):
    """Generate positive and negative surface forms from one keyed SVO clause."""
    m = re.fullmatch(r"([\w'-]+) ([a-z]+)( .+)?", _plain(clause))
    if not m or _SPLIT.search(clause) or m[2] in ("is", "has", "does"):
        return
    subj, verb, rest = m[1], m[2], m[3] or ""
    if not verb.endswith("s"):
        return
    if verb.endswith("ies"):
        stem = verb[:-3] + "y"
    elif verb.endswith(("ches", "shes", "sses", "xes", "oes")):
        stem = verb[:-2]
    else:
        stem = verb[:-1]
    gerund = stem
    if stem.endswith("e") and not stem.endswith("ee"):
        gerund = stem[:-1]
    elif re.fullmatch(r"[^aeiou]+[aeiou][^aeiouwxy]", stem):
        gerund += stem[-1]
    gerund += "ing"
    for phrase in (verb, "will " + stem, "does " + stem, "is " + gerund, gerund):
        yield subj + " " + phrase + rest, False
    for phrase in ("will not " + stem, "won't " + stem, "does not " + stem,
                   "doesn't " + stem, "is not " + gerund, "not " + gerund):
        yield subj + " " + phrase + rest, True
    for neg in (False, True):
        yield subj + "'s " + ("not " if neg else "") + gerund + rest, neg


def _english_ast(s, forms, depth=0):
    if depth > 6:
        return None
    if s in forms:
        return forms[s]
    parse = lambda phrase: _english_ast(phrase, forms, depth + 1)
    if ", but " in s:
        left, right = s.split(", but ", 1)
        return "∧", parse(left), parse(right)
    for prefix in ("it's not true that ", "it's not the case that ", "not the case that "):
        if s.startswith(prefix):
            return "¬", parse(s[len(prefix):])
    conditional = re.fullmatch(r"if (.+?)(?:, then | then |, )(.+)", s)
    if conditional:
        return "→", parse(conditional[1]), parse(conditional[2])
    if m := _RELATION.fullmatch(s):
        a, b = parse(m[1]), parse(m[4])
        return _neg(m[2], ("→", b, a) if m[3] == "necessary" else
                    ("→", a, b) if m[3] == "sufficient" else ("↔", a, b))
    for phrase, op in (
            ("if and only if", "↔"), ("just in case", "↔"), ("only when", "→"),
            ("only if", "→"), ("does entail that", "→"), ("entails that", "→"),
            ("whenever", "←"), ("provided that", "←"), ("if", "←"),
            ("unless", "∨"), ("or", "∨"), ("and", "∧")):
        if op == "∨" and phrase == "or":
            s = s.removeprefix("either ")
        if op == "∧":
            s = s.removeprefix("both ")
        a, sep, b = s.partition(" " + phrase + " ")
        if sep:
            return ("→", parse(b), parse(a)) if op == "←" else (op, parse(a.rstrip(",")), parse(b))
    return None


def _english(lines, choices):
    if not 3 <= len(lines) <= 16 or not re.fullmatch(
            r"use the (?:following|given) key to translate the (?:given )?formula of "
            r"(?:pl|propositional logic) (?:to|into) (?:natural,? )?english sentences?[.:]?",
            lines[0], re.I):
        return None
    forms = {}
    letters = set()
    for row in lines[1:-1]:
        key = re.fullmatch(r"([A-Z]): (.+)", row)
        if not key or key[1] in letters:
            return None
        letters.add(key[1])
        variants = list(_english_forms(key[2]))
        if not variants:
            return None
        for phrase, negative in variants:
            atom = _neg(negative, key[1])
            if forms.setdefault(phrase, atom) != atom:
                return None
    if set(re.findall("[A-Z]", lines[-1])) - letters:
        return None
    tree = _parse(lines[-1])
    hits = [i for i, c in enumerate(choices)
            if _english_ast(_plain(c).replace("if, and only if,", "if and only if"), forms) == tree]
    if len(hits) == 1:
        return hits[0], "language_keyed_english", f"key={sorted(letters)}, direct parse", repr(tree)
    return None
