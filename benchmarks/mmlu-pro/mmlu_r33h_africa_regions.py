# SPDX-License-Identifier: Apache-2.0
"""Provincial and state capitals of selected African federations."""
from mmlu_knowledge_relations import KnowledgeGraph,entity
ROWS="""
Eastern Cape|Bhisho|South Africa
Free State Province|Bloemfontein|South Africa
Gauteng|Johannesburg|South Africa
KwaZulu-Natal|Pietermaritzburg|South Africa
Limpopo Province|Polokwane|South Africa
Mpumalanga|Mbombela|South Africa
North West Province South Africa|Mahikeng|South Africa
Northern Cape|Kimberley|South Africa
Western Cape|Cape Town|South Africa
Abia State|Umuahia|Nigeria
Adamawa State|Yola|Nigeria
Akwa Ibom|Uyo|Nigeria
Anambra|Awka|Nigeria
Bauchi State|Bauchi|Nigeria
Bayelsa|Yenagoa|Nigeria
Benue State|Makurdi|Nigeria
Borno State|Maiduguri|Nigeria
Cross River State|Calabar|Nigeria
Delta State|Asaba|Nigeria
Ebonyi|Abakaliki|Nigeria
Edo State|Benin City|Nigeria
Ekiti|Ado Ekiti|Nigeria
Enugu State|Enugu|Nigeria
Gombe State|Gombe|Nigeria
Imo State|Owerri|Nigeria
Jigawa|Dutse|Nigeria
Kaduna State|Kaduna|Nigeria
Kano State|Kano|Nigeria
Katsina State|Katsina|Nigeria
Kebbi|Birnin Kebbi|Nigeria
Kogi|Lokoja|Nigeria
Kwara|Ilorin|Nigeria
Lagos State|Ikeja|Nigeria
Nasarawa|Lafia|Nigeria
Niger State|Minna|Nigeria
Ogun State|Abeokuta|Nigeria
Ondo State|Akure|Nigeria
Osun State|Osogbo|Nigeria
Oyo State|Ibadan|Nigeria
Plateau State|Jos|Nigeria
Rivers State|Port Harcourt|Nigeria
Sokoto State|Sokoto|Nigeria
Taraba|Jalingo|Nigeria
Yobe|Damaturu|Nigeria
Zamfara|Gusau|Nigeria
Federal Capital Territory Nigeria|Abuja|Nigeria
"""
G=KnowledgeGraph("r33h_africa_regions",(),tuple(entity(n,capital=c,location=l) for n,c,l in (r.split("|") for r in ROWS.strip().splitlines())))
infer=G.infer
