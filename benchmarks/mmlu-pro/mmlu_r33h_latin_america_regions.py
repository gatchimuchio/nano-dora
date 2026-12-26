# SPDX-License-Identifier: Apache-2.0
"""Federal units and government seats in Latin America."""
from mmlu_knowledge_relations import KnowledgeGraph,entity
ROWS="""
Acre|Rio Branco|Brazil
Alagoas|Maceio|Brazil
Amapa|Macapa|Brazil
Amazonas State Brazil|Manaus|Brazil
Bahia|Salvador|Brazil
Ceara|Fortaleza|Brazil
Espirito Santo|Vitoria|Brazil
Goias|Goiania|Brazil
Maranhao|Sao Luis|Brazil
Mato Grosso|Cuiaba|Brazil
Mato Grosso do Sul|Campo Grande|Brazil
Minas Gerais|Belo Horizonte|Brazil
Para State|Belem|Brazil
Paraiba|Joao Pessoa|Brazil
Parana State|Curitiba|Brazil
Pernambuco|Recife|Brazil
Piaui|Teresina|Brazil
Rio de Janeiro State|Rio de Janeiro|Brazil
Rio Grande do Norte|Natal|Brazil
Rio Grande do Sul|Porto Alegre|Brazil
Rondonia|Porto Velho|Brazil
Roraima|Boa Vista|Brazil
Santa Catarina|Florianopolis|Brazil
Sao Paulo State|Sao Paulo|Brazil
Sergipe|Aracaju|Brazil
Tocantins|Palmas|Brazil
Aguascalientes State|Aguascalientes|Mexico
Baja California|Mexicali|Mexico
Baja California Sur|La Paz|Mexico
Campeche State|San Francisco de Campeche|Mexico
Chiapas|Tuxtla Gutierrez|Mexico
Chihuahua State|Chihuahua|Mexico
Coahuila|Saltillo|Mexico
Colima State|Colima|Mexico
Durango State|Victoria de Durango|Mexico
Guanajuato State|Guanajuato|Mexico
Guerrero|Chilpancingo|Mexico
Hidalgo State|Pachuca|Mexico
Jalisco|Guadalajara|Mexico
State of Mexico|Toluca|Mexico
Michoacan|Morelia|Mexico
Morelos|Cuernavaca|Mexico
Nayarit|Tepic|Mexico
Nuevo Leon|Monterrey|Mexico
Oaxaca State|Oaxaca de Juarez|Mexico
Puebla State|Puebla|Mexico
Queretaro State|Santiago de Queretaro|Mexico
Quintana Roo|Chetumal|Mexico
San Luis Potosi State|San Luis Potosi|Mexico
Sinaloa|Culiacan|Mexico
Sonora|Hermosillo|Mexico
Tabasco|Villahermosa|Mexico
Tamaulipas|Ciudad Victoria|Mexico
Tlaxcala State|Tlaxcala|Mexico
Veracruz State|Xalapa|Mexico
Yucatan State|Merida|Mexico
Zacatecas State|Zacatecas|Mexico
Buenos Aires Province|La Plata|Argentina
Catamarca Province|San Fernando del Valle de Catamarca|Argentina
Chaco Province|Resistencia|Argentina
Chubut Province|Rawson|Argentina
Cordoba Province Argentina|Cordoba|Argentina
Corrientes Province|Corrientes|Argentina
Entre Rios|Parana|Argentina
Formosa Province|Formosa|Argentina
Jujuy|San Salvador de Jujuy|Argentina
La Pampa|Santa Rosa|Argentina
La Rioja Province Argentina|La Rioja|Argentina
Mendoza Province|Mendoza|Argentina
Misiones|Posadas|Argentina
Neuquen Province|Neuquen|Argentina
Rio Negro Province Argentina|Viedma|Argentina
Salta Province|Salta|Argentina
San Juan Province Argentina|San Juan|Argentina
San Luis Province|San Luis|Argentina
Santa Cruz Province Argentina|Rio Gallegos|Argentina
Santa Fe Province|Santa Fe|Argentina
Santiago del Estero Province|Santiago del Estero|Argentina
Tierra del Fuego Province Argentina|Ushuaia|Argentina
Tucuman Province|San Miguel de Tucuman|Argentina
"""
G=KnowledgeGraph("r33h_latin_america_regions",(),tuple(entity(n,capital=c,location=l) for n,c,l in (r.split("|") for r in ROWS.strip().splitlines())))
infer=G.infer
