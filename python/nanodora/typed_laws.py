# SPDX-License-Identifier: Apache-2.0
"""Non-numeric law results with separate derivation and candidate verification."""

from fractions import Fraction
import math
import re
from unicodedata import normalize

from minidora.科学専門能力_行列 import _antihermitian, _density, _entry


_NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d{1,2})?"
_SYMBOL = r"[A-Za-z][A-Za-z0-9_]{0,11}"
_MATRIX_BINDING = re.compile(rf"\b({_SYMBOL})\s*(?:=|-)\s*\(([^()]*)\)")
_STATE = r"(?:quantum state|density (?:matrix|operator))"
_MATRIX_TARGET = re.compile(
    rf"(?:which\b[^?!]*?\b(?:is|remains|represents|gives|yields|produces)\b|"
    rf"(?:find|identify|select|determine)\b[^?!]*?\b(?:is|remains|represents|gives|yields|produces)\b)"
    rf"\s+(?:(?:a|the)\s+)?(?:valid\s+)?{_STATE}", re.IGNORECASE,
)
_MATRIX_ASSUMPTIONS = re.compile(
    r"\b(?:instead|otherwise|modified|replac(?:e|ed|ing)|approximat(?:e|ed|ely)|ignoring)\b", re.IGNORECASE,
)


def _clean(text: str) -> str:
    return normalize("NFKC", text).replace("−", "-").replace("–", "-").strip()


def _matrix(text: str):
    rows = tuple(row.split(",") for row in text.split(";"))
    if len(rows) != 3 or any(len(row) != 3 for row in rows):
        return None
    matrix = []
    exact = []
    for row in rows:
        values = []
        exact_values = []
        for entry in row:
            token = re.sub(r"\s+", "", entry).casefold()
            if len(token) > 128 or not re.fullmatch(rf"(?:{_NUMBER})i?|[+-]?i", token):
                return None
            value = _entry(token)
            if value is None or not math.isfinite(abs(value)) or abs(value) > 1e50:
                return None
            values.append(value)
            if token.endswith('i'):
                coefficient = {'': '1', '+': '1', '-': '-1'}.get(token[:-1], token[:-1])
                exact_values.append((Fraction(0), Fraction(coefficient)))
            else:
                exact_values.append((Fraction(token), Fraction(0)))
        matrix.append(values)
        exact.append(exact_values)
    return matrix, exact


def _exact_antihermitian(matrix):
    return all(matrix[i][j] == (-matrix[j][i][0], matrix[j][i][1]) for i in range(3) for j in range(3))


def _exact_density(matrix):
    if not all(matrix[i][j] == (matrix[j][i][0], -matrix[j][i][1]) for i in range(3) for j in range(3)):
        return False
    d0, d1, d2 = (matrix[i][i][0] for i in range(3))
    if min(d0, d1, d2) < 0 or d0 + d1 + d2 != 1:
        return False
    x, y = matrix[0][1]
    z, w = matrix[1][2]
    a, b = matrix[0][2]
    n01, n12, n02 = x*x + y*y, z*z + w*w, a*a + b*b
    if min(d0*d1 - n01, d1*d2 - n12, d0*d2 - n02) < 0:
        return False
    determinant = d0*d1*d2 - d0*n12 - d1*n02 - d2*n01 + 2*((x*z - y*w)*a + (x*w + y*z)*b)
    return determinant >= 0


def _matrix_law(question: str):
    if _MATRIX_ASSUMPTIONS.search(question):
        return None
    targets = [sentence.strip() for sentence in re.split(r"\.(?=\s|$)|[!?]", question)
               if _MATRIX_TARGET.fullmatch(sentence.strip())]
    if len(targets) != 1 or re.search(r"\b(?:not|except|unless|invalid|never|cannot)\b", targets[0], re.I):
        return None
    bindings = _MATRIX_BINDING.findall(question)
    if len(bindings) != 2 or len({name.casefold() for name, _ in bindings}) != 2:
        return None
    matrices = [(name, _matrix(raw)) for name, raw in bindings]
    if any(matrix is None for _, matrix in matrices):
        return None
    generators = [name for name, (numeric, exact) in matrices
                  if _antihermitian(numeric) and _exact_antihermitian(exact)]
    states = [name for name, (numeric, exact) in matrices if _density(numeric) and _exact_density(exact)]
    if len(generators) != 1 or len(states) != 1 or generators[0] == states[0]:
        return None
    return generators[0], states[0]


def _matrix_candidate(text: str, generator: str, state: str) -> str | None:
    # Parse just the complete proposition or expression. Matrix products do not commute.
    text = _clean(text).removesuffix('.').replace('\\(', '').replace('\\)', '').replace('$', '')
    text = re.sub(r"\\(?:left|right)\b", "", text)
    text = re.sub(r"\\exp\b", "exp", text).replace('\\mathrm{e}', 'e')
    text = re.sub(r"\\(?:cdot|times)\b", "*", text)
    text = re.sub(r"\\[,!;:]", " ", text)
    text = re.sub(rf"\s+(?:is|remains|represents)\s+(?:a\s+)?(?:valid\s+)?{_STATE}$", "", text, flags=re.I)
    g, s = re.escape(generator), re.escape(state)

    def exponential(sign: str) -> str:
        exponent = rf"{sign}\s*{g}"
        return rf"(?:exp\s*\(\s*{exponent}\s*\)|e\s*\^\s*(?:\{{\s*{exponent}\s*\}}|\(\s*{exponent}\s*\)|{exponent}))"

    times = r"\s*(?:[*·⋅×]\s*)?"
    positive = exponential(r'\+?')
    negative = exponential('-')
    if re.fullmatch(rf"{positive}{times}{s}{times}{negative}", text.strip()):
        return f'exp({generator}){state}exp(-{generator})'
    if re.fullmatch(rf"{negative}{times}{s}{times}{positive}", text.strip()):
        return f'exp(-{generator}){state}exp({generator})'
    if text.strip() == state:
        return state
    return None


_RATE_ADD = re.compile(
    r"\b(?:a\s+)?(?:new\s+)?statistically independent\s+positive\s+scattering rate\s+"
    r"(?:per unit length\s+)?is added\b", re.I,
)
_RATE_FIXED = re.compile(
    r"\ball\s+(?:other|existing)\s+(?:scattering\s+)?rates\s+"
    r"(?:and\s+(?:the\s+)?(?:particle\s+|beam\s+)?speed\s+)?"
    r"(?:remain\s+|are\s+)?(?:unchanged|the same)\b", re.I,
)
_LENGTH = re.compile(r"(?:lambda|λ|ℓ)\s*_?\s*([12])\b", re.I)
_BASE_LENGTH = r"(?:the old one|(?:the )?(?:(?:old|initial|original) )?mean free path(?:\s+(?:lambda|λ|ℓ)\s*_?\s*1)?)"
_NEW_LENGTH = r"(?:the )?new mean free path\s+(?:lambda|λ|ℓ)\s*_?\s*2"
_RATE_TARGET = re.compile(
    rf"(?:what is (?:the )?relation of {_NEW_LENGTH} to {_BASE_LENGTH}|"
    rf"how does {_NEW_LENGTH} compare (?:with|to) {_BASE_LENGTH}|"
    rf"compare {_NEW_LENGTH} (?:with|to) {_BASE_LENGTH})\s*\?\s*$", re.I,
)


def _rate_law(question: str) -> bool:
    if re.search(r"\b(?:not|except|unless|alternatively|instead|counterfactual|later|thereafter)\b", question, re.I):
        return False
    old = re.findall(r"\b(?:old |initial |original )?mean free path\s+(?:lambda|λ|ℓ)\s*_?\s*1\b", question, re.I)
    new = re.findall(r"\bnew mean free path\s+(?:lambda|λ|ℓ)\s*_?\s*2\b", question, re.I)
    if len(old) != 1 or len(new) != 1:
        return False
    changes = tuple(_RATE_ADD.finditer(question))
    fixed = tuple(_RATE_FIXED.finditer(question))
    if len(changes) != 1 or len(fixed) != 1 or changes[0].end() > fixed[0].start():
        return False
    if not re.fullmatch(r"\s*,?\s*(?:with|while|and)\s+", question[changes[0].end():fixed[0].start()], re.I):
        return False
    if 'per unit length' not in changes[0][0].casefold() and 'speed' not in fixed[0][0].casefold():
        return False
    return _RATE_TARGET.search(question) is not None


def _rate_candidate(choice: str) -> bool:
    choice = _clean(choice).rstrip('.').replace('\\lambda', 'lambda').replace('\\ell', 'ℓ')
    choice = _LENGTH.sub(r"lambda\1", choice).strip()
    return re.fullmatch(r"(?:lambda2\s*<\s*lambda1|lambda1\s*>\s*lambda2)", choice) is not None


def _unique(choices: tuple[str, ...], matches):
    indices = [index for index, choice in enumerate(choices) if matches(choice)]
    return indices[0] if len(indices) == 1 else None


def find_typed_laws(question: str, choices: tuple[str, ...]) -> tuple[tuple[int, str, str, tuple[str, ...]], ...]:
    """Derive isolated typed facts, and compare them to every full candidate."""
    question = _clean(question)
    found = []
    if (bound := _matrix_law(question)) is not None:
        generator, state = bound
        matching = [(index, value) for index, option in enumerate(choices)
                    if (value := _matrix_candidate(option, generator, state)) is not None]
        if len(matching) == 1 and matching[0][1] != state:
            index, value = matching[0]
            found.append((index, 'quantum_matrix_unitary_similarity', value,
                          (f'generator={generator}', 'generator_antihermitian=true', f'input_state={state}',
                           'density_matrix=true', 'conjugation=unitary')))
    if _rate_law(question):
        index = _unique(choices, _rate_candidate)
        if index is not None:
            found.append((index, 'mean_free_path_parallel_rates', 'lambda2<lambda1',
                          ('added_scattering_rate=independent_positive', 'existing_rates=same',
                           'length_normalized_or_speed_held=true', 'lambda1=prior', 'lambda2=updated')))
    return tuple(found)
