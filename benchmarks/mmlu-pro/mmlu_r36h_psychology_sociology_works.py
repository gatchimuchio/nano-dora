# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: psychology sociology works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_psychology_sociology_works",concept_rows("""

"""),entity_rows("""
The Principles of Psychology (James work)~~creator=William James;genre=psychological work
Talks to Teachers on Psychology~~creator=William James;genre=psychological work
The Will to Believe (James essay)~~creator=William James;genre=philosophical essay
Psychology from an Empirical Standpoint~~creator=Franz Brentano;genre=psychological work
Three Essays on the Theory of Sexuality~~creator=Sigmund Freud;genre=psychoanalytic work
Beyond the Pleasure Principle~~creator=Sigmund Freud;genre=psychoanalytic work
Symbols of Transformation~~creator=Carl Jung;genre=psychological work
Escape from Freedom~~creator=Erich Fromm;genre=social psychology
The Sane Society~~creator=Erich Fromm;genre=social psychology
Man for Himself~~creator=Erich Fromm;genre=psychology
To Have or to Be~~creator=Erich Fromm;genre=social psychology
The Art of Loving~~creator=Erich Fromm;genre=psychological work
Young Man Luther~~creator=Erik Erikson;genre=psychobiography
The Nature of Prejudice~~creator=Gordon Allport;genre=social psychology
Pattern and Growth in Personality~~creator=Gordon Allport;genre=psychological work
Social Learning Theory (Bandura work)~~creator=Albert Bandura;genre=psychological work
Aggression A Social Learning Analysis~~creator=Albert Bandura;genre=psychological work
Interaction Ritual (Goffman work)~~creator=Erving Goffman;genre=sociology
Stigma (Goffman work)~~creator=Erving Goffman;genre=sociology
Frame Analysis (Goffman work)~~creator=Erving Goffman;genre=sociology
"""))
infer=G.infer
