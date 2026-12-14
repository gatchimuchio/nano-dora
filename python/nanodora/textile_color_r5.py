# SPDX-License-Identifier: Apache-2.0
"""Conditional subtractive-color interpretation for everyday dye descriptions."""

import re
from unicodedata import normalize


_HC_EV_NM = 1239.8419843320026
_DEC = r"[0-9]{1,6}(?:\.[0-9]{1,10})?"
# Traditional six-hue textile color wheel, not an optical complement table.
# Leave intervals around hue boundaries unclassified.
_OPPONENTS = (
    (405, 425, "yellow"),
    (432, 453, "orange"),
    (462, 479, "orange"),
    (486, 509, "red"),
    (515, 546, "red"),
    (550, 567, "red"),
    (572, 588, "violet"),
    (596, 613, "blue"),
    (638, 690, "green"),
)
_NAME = {
    "purple":"purple","magenta":"purple","red-purple":"purple","violet":"violet",
    "yellow-green":"yellowgreen","yellowgreen":"yellowgreen","blue-green":"cyan","cyan":"cyan",
    "red":"red","blue":"blue","orange":"orange","yellow":"yellow","green":"green",
}


def _choice_name(text):
    match = re.fullmatch(r"([a-z]+(?:-[a-z]+)?)(?:\s+light)?[.]?",text.strip().casefold())
    return _NAME.get(match[1]) if match else None


def find_textile_color_r5(question,choices):
    if not isinstance(question,str) or not 0<len(question)<=1000 or not 3<=len(choices)<=6:
        return ()
    q=" ".join(normalize("NFKC",question).casefold().split())
    if not (re.search(r"\b(?:textile|fabric|cloth) dye\b|\b(?:textile|fabric) pigment\b",q) and
            re.search(r"\b(?:colou?r of (?:the )?light.{0,28}absorbed|colou?r (?:is|was) absorbed|absorption colou?r)\b",q)):
        return ()
    if re.search(r"\b(?:fluorescen\w*|phosphorescen\w*|luminescen\w*|excitat\w*|laser|stokes|"
                 r"illumination wavelength|absorption peak|absorbs at|thermal emission|blackbody|not absorbed|except)\b",q):
        return ()
    wavelengths=re.findall(rf"\b(?:light|visible colou?r|observed colou?r)\b\s*(?:with|of|has|at|peak at)\s*"
                            rf"(?:(?:an? )?(?:photon )?(?:energy|wavelength)\s*(?:of|=|:|is)\s*)?"
                            rf"({_DEC})\s*(nm|ev)\b",q)
    if len(wavelengths)!=1:
        return ()
    value,unit=wavelengths[0]
    numeric=float(value)
    if not numeric>0:
        return ()
    wl=numeric if unit=="nm" else _HC_EV_NM/numeric
    opponents=[name for low,high,name in _OPPONENTS if low<=wl<=high]
    if len(opponents)!=1:
        return ()
    options=[_choice_name(c) for c in choices]
    if None in options or len(set(options))!=len(options):
        return ()
    complement=opponents[0]
    exact=[i for i,c in enumerate(options) if c==complement]
    if len(exact)!=1:
        return ()
    return ((exact[0],"textile_subtractive_color_conditional_opponent",wl,"nm",(
        "assume ordinary observed textile color under white light in the absence of a specified luminescence mechanism",
        "rank with the traditional red-yellow-blue pigment-wheel complementary hue; not an optical complement or absorption measurement",
        f"observed_narrow_band_color_coordinate_nm={wl:.6g}",
        f"color_family={complement}; map to available palette",
        "source=https://cbseacademic.nic.in/web_material/Curriculum21/publication/srsec/837-FashionStudies_XI.pdf",
    )),)
