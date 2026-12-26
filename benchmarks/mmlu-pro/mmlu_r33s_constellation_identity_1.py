# SPDX-License-Identifier: Apache-2.0
"""Official constellation identities and traditional figures."""
from mmlu_r30s_common import make_graph
G=make_graph("constellation_identity_1_r33","""
Andromeda constellation^^IAU constellation^IAU constellation abbreviation And;traditional figure chained princess^characteristic=IAU abbreviation And;characteristic=traditional figure chained princess
Antlia constellation^^IAU constellation^IAU constellation abbreviation Ant;traditional figure air pump^characteristic=IAU abbreviation Ant;characteristic=traditional figure air pump
Apus constellation^^IAU constellation^IAU constellation abbreviation Aps;traditional figure bird of paradise^characteristic=IAU abbreviation Aps;characteristic=traditional figure bird of paradise
Aquarius constellation^^IAU constellation^IAU constellation abbreviation Aqr;traditional figure water bearer^characteristic=IAU abbreviation Aqr;characteristic=traditional figure water bearer
Aquila constellation^^IAU constellation^IAU constellation abbreviation Aql;traditional figure eagle^characteristic=IAU abbreviation Aql;characteristic=traditional figure eagle
Ara constellation^^IAU constellation^IAU constellation abbreviation Ara;traditional figure altar^characteristic=IAU abbreviation Ara;characteristic=traditional figure altar
Aries constellation^^IAU constellation^IAU constellation abbreviation Ari;traditional figure ram^characteristic=IAU abbreviation Ari;characteristic=traditional figure ram
Auriga constellation^^IAU constellation^IAU constellation abbreviation Aur;traditional figure charioteer^characteristic=IAU abbreviation Aur;characteristic=traditional figure charioteer
Bootes constellation^^IAU constellation^IAU constellation abbreviation Boo;traditional figure herdsman^characteristic=IAU abbreviation Boo;characteristic=traditional figure herdsman
Caelum constellation^^IAU constellation^IAU constellation abbreviation Cae;traditional figure engraving tool^characteristic=IAU abbreviation Cae;characteristic=traditional figure engraving tool
Camelopardalis constellation^^IAU constellation^IAU constellation abbreviation Cam;traditional figure giraffe^characteristic=IAU abbreviation Cam;characteristic=traditional figure giraffe
Cancer constellation^^IAU constellation^IAU constellation abbreviation Cnc;traditional figure crab^characteristic=IAU abbreviation Cnc;characteristic=traditional figure crab
Canes Venatici constellation^^IAU constellation^IAU constellation abbreviation CVn;traditional figure hunting dogs^characteristic=IAU abbreviation CVn;characteristic=traditional figure hunting dogs
Canis Major constellation^^IAU constellation^IAU constellation abbreviation CMa;traditional figure greater dog^characteristic=IAU abbreviation CMa;characteristic=traditional figure greater dog
Canis Minor constellation^^IAU constellation^IAU constellation abbreviation CMi;traditional figure lesser dog^characteristic=IAU abbreviation CMi;characteristic=traditional figure lesser dog
Capricornus constellation^^IAU constellation^IAU constellation abbreviation Cap;traditional figure sea goat^characteristic=IAU abbreviation Cap;characteristic=traditional figure sea goat
Carina constellation^^IAU constellation^IAU constellation abbreviation Car;traditional figure ship keel^characteristic=IAU abbreviation Car;characteristic=traditional figure ship keel
Cassiopeia constellation^^IAU constellation^IAU constellation abbreviation Cas;traditional figure queen^characteristic=IAU abbreviation Cas;characteristic=traditional figure queen
Centaurus constellation^^IAU constellation^IAU constellation abbreviation Cen;traditional figure centaur^characteristic=IAU abbreviation Cen;characteristic=traditional figure centaur
Cepheus constellation^^IAU constellation^IAU constellation abbreviation Cep;traditional figure king^characteristic=IAU abbreviation Cep;characteristic=traditional figure king
Cetus constellation^^IAU constellation^IAU constellation abbreviation Cet;traditional figure sea monster^characteristic=IAU abbreviation Cet;characteristic=traditional figure sea monster
Chamaeleon constellation^^IAU constellation^IAU constellation abbreviation Cha;traditional figure chameleon^characteristic=IAU abbreviation Cha;characteristic=traditional figure chameleon
""")
infer=G.infer
