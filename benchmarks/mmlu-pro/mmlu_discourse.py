# SPDX-License-Identifier: Apache-2.0
"""Bounded translations and argument forms for introductory logic.

Derive the slots of a relation, the scope of a connective or the direction
of an inference before consulting the alternatives. Require a single
compatible reading. The caller handles admission and input binding.
"""
from __future__ import annotations

from itertools import product
import re

from mmlu_language import _compact, _forms, _plural, _quantify
from mmlu_logic import _parse


def _unique(choices, rule, trace, check):
    matches = []
    for i, text in enumerate(choices):
        result = check(text)
        if result:
            matches.append((i, result))
    if len(matches) == 1:
        i, result = matches[0]
        return i, "discourse_" + rule, trace, result


def _formula(text):
    return _compact(text.replace("∼", "~").replace(" . ", " • "))


def _key(text):
    """One binary or ternary verb frame and a finite vocabulary of modifiers."""
    terms, roles, seen = {}, [], set()
    for definition in re.split(r"\s*;\s*|\s+(?=[A-Z]x(?:y|yz)?:)", text.strip()):
        m = re.fullmatch(r"([A-Z])(x|xy|xyz): x (.+)", definition)
        if not m or m[1] in seen:
            raise ValueError
        seen.add(m[1])
        if m[2] == "x":
            name = re.fullmatch(r"is (?:an? )?([a-z-]+)", m[3])
            if not name:
                raise ValueError
            for word in {name[1], _plural(name[1])}:
                if word in terms:
                    raise ValueError
                terms[word] = m[1]
        else:
            frame = m[3].split()
            if [v for v in frame if v in {"x", "y", "z"}] != list(m[2][1:]):
                raise ValueError
            roles.append((m[1], frame))
    if len(roles) != 1 or len(terms) < 2:
        raise ValueError
    return terms, roles[0]


def _phrase(text, terms):
    words = text.lower().split()
    if not 1 <= len(words) <= 2 or any(w not in terms for w in words):
        raise ValueError
    marks = tuple(sorted(terms[w] for w in words))
    if len(marks) != len(set(marks)):
        raise ValueError
    return marks


def _condition(predicates, variable):
    tests = [p + variable for p in predicates]
    return tests[0] if len(tests) == 1 else "(" + "•".join(tests) + ")"


def _reading(gloss, formula, choices):
    terms, (symbol, frame) = _key(gloss)
    if len(frame) < 3 or frame[0] != "is" or frame[-1] != "y":
        return
    verb = " ".join(frame[1:-1])
    if not re.fullmatch(r"[a-z]+(?: [a-z]+){0,2}", verb):
        return
    # Order of unary tests within each restrictor is immaterial.
    given = _formula(formula)
    if not given:
        return
    given = re.sub(r"\(([A-Z])([xy])•([A-Z])\2\)",
                   lambda m: _condition(sorted((m[1], m[3])), m[2]), given)
    invert = {"greater than": "less than", "bigger than": "smaller than",
              "taller than": "shorter than", "older than": "younger than"}
    invert.update({v: k for k, v in invert.items()})

    def read(sentence):
        clause = re.fullmatch(r"(no|every|all|some) ([a-z -]+?) (?:is|are) (.+?) "
                              r"(any|every|all|some) ([a-z -]+)", sentence.lower().rstrip("."))
        if not clause or clause[3] not in {verb, invert.get(verb)}:
            return
        try:
            left, right = _phrase(clause[2], terms), _phrase(clause[5], terms)
        except ValueError:
            return
        negative = clause[1] == "no"
        if negative != (clause[4] == "any"):
            return
        outer = "∃" if clause[1] == "some" else "∀"
        inner = "∃" if clause[4] == "some" else "∀"
        # Swapping the arguments of a converse is harmless only for like
        # quantifiers. A universal and an existential cannot be commuted.
        if clause[3] != verb:
            if outer != inner:
                return
            left, right = right, left
        body = ("~" if negative else "") + symbol + "xy"
        middle = _quantify(inner, "y", _condition(right,"y"), body)
        translated = _quantify(outer, "x", _condition(left,"x"), middle)
        if translated == given:
            return translated
    return _unique(choices, "keyed_reading", f"relation={symbol}/2; normalized={given}", read)


def _positive_signature(text):
    """Canonicalize an all-existential conjunction including passive voice."""
    data = _formula(text)
    if not data or len(data) > 140:
        return
    pos = 0
    variables, restrictions, roles = set(), {}, []

    def parse(bound):
        nonlocal pos
        m = re.match(r"\(∃([xyz])\)", data[pos:])
        if m:
            if m[1] in variables:
                raise ValueError
            variables.add(m[1])
            pos += 4
            parse(bound | {m[1]})
        elif data[pos] == "(":
            pos += 1
            parse(bound)
            while data[pos] == "•":
                pos += 1
                parse(bound)
            if data[pos] != ")":
                raise ValueError
            pos += 1
        else:
            leaf = re.match(r"([A-Z])([xyz]{1,3})", data[pos:])
            if not leaf or set(leaf[2]) - bound:
                raise ValueError
            pos += len(leaf[0])
            if len(leaf[2]) == 1:
                restrictions.setdefault(leaf[2], []).append(leaf[1])
            else:
                roles.append(leaf.groups())
    try:
        parse(set())
        if pos != len(data) or len(roles) != 1:
            return
        symbol, args = roles[0]
        if len(args) != len(variables) or set(args) != variables:
            return
        return symbol, tuple(tuple(sorted(restrictions[x])) for x in args)
    except (ValueError, IndexError, KeyError):
        return


def _existentials(sentence, glossary, choices):
    terms, (symbol, frame) = _key(glossary)
    if not re.fullmatch(r"[a-z]+", frame[0]) or frame[1:] != ["y"] and not (
            len(frame) == 4 and frame[1] == "y" and frame[3] == "z"):
        return
    if not sentence.lower().startswith("some "):
        return
    roots, participles = _forms(frame[0])
    active = "|".join(re.escape(w) for w in sorted(roots))
    passive = "|".join(re.escape(w) for w in sorted(participles))
    body = sentence.lower().removeprefix("some ")
    pair = re.fullmatch(r"([a-z -]+?) (?:" + active + r") (.+)", body)
    inverse = re.fullmatch(r"([a-z -]+?) (?:are|is) (?:" + passive + r") by (.+)", body)
    if bool(pair) == bool(inverse):
        return
    first, rest = (pair or inverse).groups()
    if len(frame) == 4:
        chunks = rest.split(" "+frame[2]+" ")
        if inverse or len(chunks) != 2:
            return
        phrases = [first, *chunks]
    else:
        phrases = [rest, first] if inverse else [first, rest]
    signature = symbol, tuple(_phrase(p.removeprefix("some "), terms) for p in phrases)
    return _unique(choices, "existential_roles", f"argument order={signature}; passive={bool(inverse)}",
                   lambda s: _formula(s) if _positive_signature(s) == signature else None)


def _named(text):
    """Return possible unary predicate initials and the individual constant."""
    person = re.fullmatch(r"(?:[A-Z]{2,4} )?([A-Z][a-z]+) (.+)", text)
    if not person:
        raise ValueError
    initial, action = person[1][0].lower(), person[2]
    if re.search(r"\b(?:no|not|never|and|or|some|all|unless|if|only|except|either)\b|n't", action):
        raise ValueError
    head = re.fullmatch(r"is (?:an? )?([a-z]+)(?: (?:to|of|with) [A-Z][a-z]+)?", action)
    if head:
        predicates = [head[1][0]]
    elif re.fullmatch(r"[a-z]+(?: [a-z]+){0,2}", action):
        # Textbook keys can name a VP after the verb or its complement.
        # Keep both readings and refuse competing symbolizations.
        predicates = [t[0] for t in action.split() if t not in {"a","an","the","his","her","their"}]
    else:
        raise ValueError
    return {p.upper()+initial for p in predicates}


def _unary(sentence, choices):
    sentence = sentence.replace("if, and only if,", "if and only if")
    prefix = re.fullmatch(r"If (.+?),? then (.+)", sentence)
    infix = re.fullmatch(r"(.+?) (only if|if and only if|if) (.+)", sentence)
    if prefix or infix:
        if prefix:
            a, b = prefix.groups()
            op = "⊃"
        else:
            a, link, b = infix.groups()
            op = "≡" if link == "if and only if" else "⊃"
            if link == "if":
                a, b = b, a
        forms = {x+op+y for x,y in product(_named(a), _named(b)) if x[1] != y[1]}
    elif m := re.fullmatch(r"(Some|All|Every|No) ([a-z-]+) ([a-z]+) ([a-z]+)",sentence):
        if re.search(r"\b(?:not|never|and|or|nor|is|are|can|may|must|should)\b",sentence):
            return
        adj, noun, action = [s[0].upper()+"x" for s in m.groups()[1:]]
        if len({adj,noun,action}) != 3:
            return
        scope = ("~" if m[1] == "No" else "")+action
        forms = {_quantify("∃" if m[1] == "Some" else "∀", "x", "("+l+"•"+r+")", scope)
                 for l,r in ((adj,noun),(noun,adj))}
    else:
        forms = _named(sentence)
    return _unique(choices, "unary_scope", "surface role bindings="+repr(sorted(forms)),
                   lambda s: _formula(s) if _formula(s) in forms else None)


def _proposition(sentence, choices):
    # A shared verb has scope over two objects. Keep the literal connective
    # tree to distinguish symbolization from the separate equivalence task.
    if m := re.fullmatch(r"(?:Everybody|Everyone|[A-Z][a-z]+) ([a-z]+) [A-Z][a-z]+,? or not", sentence):
        if m[1] in {"is","not","or","and","never"}:
            return
        x = m[1][0].upper()
        trees = [("∨",x,("¬",x))]
    elif m := re.fullmatch(r"[A-Z][a-z]+ [a-z]+ neither ([a-z]+) nor ([a-z]+)",sentence):
        a, b = m[1][0].upper(),m[2][0].upper()
        if a == b:
            return
        trees = [("∧",("¬",a),("¬",b)), ("¬",("∨",a,b))]
    else:
        return

    def read(s):
        try:
            node = _parse(s)
            return repr(node) if node in trees else None
        except (ValueError, IndexError):
            return None
    return _unique(choices,"shared_predicate",repr(trees),read)


def _all(text, *patterns):
    return all(re.search(r"\b(?:" + p + r")\b", text) for p in patterns)


def _mechanism(text):
    """Extract a premise-to-conclusion error, not a topic or named theory."""
    if _all(text, r"because|based (?:only )?on|since", r"claim|conclusion|statement",
            r"(?:is|must be) true", r"(?:claimed|asserted|repeated|said) (?:so |very )?(?:often|frequently|repeatedly)"):
        return "repetition-as-evidence"
    if _all(text, "comparison|analogy", "drawing a conclusion|inferring|infer",
            "insufficient similarity|not (?:sufficiently )?similar enough|too dissimilar"):
        return "insufficient-similarity"
    if _all(text, r"(?:one|first|earlier) event (?:came before|preceded|happened before) (?:a second|another|the second|the later)",
            r"(?:first|earlier)(?: event)? (?:must have |necessarily )(?:caused|led to) (?:the )?(?:second|later)",
            r"since|because|therefore|so"):
        return "temporal-order-as-cause"
    if _all(text, "ideas?|claims?|argument", r"presented .{0,24}(?:appealing|elegant|eloquent)",
            "correct|valid|true", r"(?:regardless of|ignoring) .{0,15}(?:content|substance|merits)"):
        return "presentation-as-proof"
    if _all(text, "claim|conclusion", r"(?:only|solely) by|based only on",
            r"(?:unidentified|unnamed|anonymous) (?:authorities|experts) (?:accept|endorse|agree|affirm)"):
        return "unidentified-authority"
    if _all(text, r"threatens?|threatening", r"(?:to|for) (?:gain|obtain|secure|force) (?:agreement|assent|acceptance)"):
        return "coerced-assent"
    transfer = re.search(r"\b(?:is true of|holds for) (.+?) (?:is (?:also )?true of|holds for) (.+)",text)
    if transfer:
        whole = r"(?:the )?whole|entire (?:object|group|class|collection)"
        units = r"(?:every|each)(?: individual)? (?:part|member|component)"
        if _all(transfer[1],whole) and _all(transfer[2],units):
            return "whole-to-components"
        if _all(transfer[1],units) and _all(transfer[2],whole):
            return "components-to-whole"
    if _all(text,"generalization|general rule","legitimate|usually valid|generally valid",
            r"necessarily applies to|must always apply to","particular case|individual case"):
        return "defeasible-as-universal"
    if _all(text, "cause of|caused by", r"single cause|simple cause",
            r"(?:actually|really) (?:more )?complex|multiple contributing factors"):
        return "single-factor-explanation"
    if _all(text,r"two[- ]part proposition|compound proposition",r"only supports one part|supports only one",
            r"(?:entire|whole) proposition (?:has been|is) supported"):
        return "one-conjunct-as-whole"
    # Distinguish adverse and favorable character judgments and require the
    # conclusion to deny the *opposite* kind of action in each case.
    refusal = re.search(r"\b(?:couldn't|could not|can't|cannot|would never) "
                        r"(?:have )?(?:done|do|perform|performed) (?:something |an? )?"
                        r"(good|bad|kind|evil|virtuous|wicked)\b", text)
    character = re.search(r"\b(?:because|since|given that) (?:he|she|they|he or she) "
                          r"(?:has|have|is|are) (?:an? )?(good|bad|positive|negative|kind|evil|virtuous|wicked)"
                          r"(?: (?:qualities|character|person|traits))?(?:[.?,!]|$)", text)
    if refusal and character:
        praise = {"good", "positive", "kind", "virtuous"}
        if (refusal[1] in praise) != (character[1] in praise):
            return "adverse-character" if refusal[1] in praise else "favorable-character"


# Standard terminology is used in both directions. The target sentence still
# has to establish all semantic roles of the corresponding inference above.
_NAMES = {
    "division": "whole-to-components",
    "composition": "components-to-whole",
    "accident": "defeasible-as-universal",
    "complex cause": "single-factor-explanation",
    "complex proposition": "one-conjunct-as-whole",
    "appeal to anonymous authority": "unidentified-authority",
    "appeal to force": "coerced-assent",
    "ad baculum": "coerced-assent",
    "false analogy": "insufficient-similarity",
    "ad nauseam": "repetition-as-evidence",
    "post hoc": "temporal-order-as-cause",
    "post hoc ergo propter hoc": "temporal-order-as-cause",
    "style over substance": "presentation-as-proof",
    "reprehensible personality": "adverse-character",
    "laudatory personality": "favorable-character",
}


def _label(text):
    word = text.lower().strip(" ._").replace("_","")
    word = re.sub(r"^(?:the )?(?:fallacy of )?| fallacy$", "", word)
    return _NAMES.get(word)


def _argument(q, choices):
    q = q.lower().replace("_","")
    if re.search(r"(?<!could )\bnot\b|(?<!would )\bnever\b", q):
        return
    if len(q) > 430 or re.search(r"\b(?:incorrect|except|avoids?|rejects?|false that|unlikely|refutes?|denies|doesn't|isn't|fails to)\b",q):
        return
    if _all(q,"disjunctive syllogism","major premise","valid") and "minor premise" not in q:
        # A single proposition has no disjunction; P or Q suffices.
        def alternatives(text):
            m = re.fullmatch(r"(?:includes|contains|has) (two|three|four|\d) or more (?:alternatives|disjuncts)",
                             text.lower().rstrip("."))
            if m and m[1] in {"two","2"}:
                return "minimum arity=2"
        return _unique(choices,"disjunctive_arity","P or Q; not P; therefore Q",alternatives)
    if not _all(q, r"fallacy|fallacies"):
        return
    rule = _mechanism(q)
    if rule:
        return _unique(choices,"argument_direction",rule,lambda s:_label(s) if _label(s)==rule else None)
    name = re.fullmatch(r"(?:the (.+?) fallacy is|which .{0,30}describes the fallacy of (.+?))[:?.]?",q)
    if name:
        target = _label(name[1] or name[2])
        if target:
            def matches(s):
                text = s.lower()
                if not re.search(r"\b(?:denies|rejects|avoids|never|does not|not true)\b",text):
                    if _mechanism(text) == target:
                        return target
            return _unique(choices,"argument_mechanism",target,matches)


def infer(question: str, choices: tuple[str, ...]) -> tuple[int, str, str, str] | None:
    if (not isinstance(question,str) or len(question)>2048 or not isinstance(choices,(tuple,list))
            or not 2<=len(choices)<=26 or not all(isinstance(s,str) and 0<len(s)<=420 for s in choices)):
        return
    q = " ".join(question.replace("’","'").split())
    if not q or not re.search(r"predicate logic|translation key|formulas of PL|fallac(?:y|ies)|disjunctive syllogism",q,re.I):
        return
    try:
        key = re.fullmatch(r"(?:select|choose) .{1,110}translation key: (.+?) (\([∀∃]x\).+)",q,re.I)
        if key:
            return _reading(*key.groups(), choices)
        pred = re.fullmatch(r"(?:select|choose|give) the best translation into predicate logic[.?:]+ (.+)",q,re.I)
        if pred:
            body = pred[1].removesuffix(".")
            keyed = re.fullmatch(r"(.+?)\. \((.+)\)",body)
            if keyed:
                return _existentials(*keyed.groups(),choices)
            return _unary(body, choices)
        pl = re.fullmatch(r"which .{1,30}formulas of pl .{1,80}sentence\? (.+)",q,re.I)
        if pl:
            return _proposition(pl[1].removesuffix("."),choices)
        return _argument(q, choices)
    except (IndexError,KeyError,ValueError,RecursionError):
        return None
