# SPDX-License-Identifier: Apache-2.0
"""European constituent regions and capitals."""
from mmlu_knowledge_relations import KnowledgeGraph,entity
ROWS="""
Baden-Wurttemberg|Stuttgart|Germany
Bavaria|Munich|Germany
Berlin State|Berlin|Germany
Brandenburg|Potsdam|Germany
Bremen State|Bremen|Germany
Hamburg State|Hamburg|Germany
Hesse|Wiesbaden|Germany
Lower Saxony|Hanover|Germany
Mecklenburg-Vorpommern|Schwerin|Germany
North Rhine-Westphalia|Dusseldorf|Germany
Rhineland-Palatinate|Mainz|Germany
Saarland|Saarbrucken|Germany
Saxony|Dresden|Germany
Saxony-Anhalt|Magdeburg|Germany
Schleswig-Holstein|Kiel|Germany
Thuringia|Erfurt|Germany
Abruzzo|L'Aquila|Italy
Aosta Valley|Aosta|Italy
Apulia|Bari|Italy
Basilicata|Potenza|Italy
Calabria|Catanzaro|Italy
Campania|Naples|Italy
Emilia-Romagna|Bologna|Italy
Friuli Venezia Giulia|Trieste|Italy
Lazio|Rome|Italy
Liguria|Genoa|Italy
Lombardy|Milan|Italy
Marche|Ancona|Italy
Molise|Campobasso|Italy
Piedmont|Turin|Italy
Sardinia|Cagliari|Italy
Sicily|Palermo|Italy
Trentino-Alto Adige|Trento|Italy
Tuscany|Florence|Italy
Umbria|Perugia|Italy
Veneto|Venice|Italy
Andalusia|Seville|Spain
Aragon|Zaragoza|Spain
Asturias|Oviedo|Spain
Balearic Islands|Palma|Spain
Basque Country|Vitoria-Gasteiz|Spain
Cantabria|Santander|Spain
Castilla-La Mancha|Toledo|Spain
Catalonia|Barcelona|Spain
Extremadura|Merida|Spain
Galicia|Santiago de Compostela|Spain
La Rioja|Logrono|Spain
Community of Madrid|Madrid|Spain
Region of Murcia|Murcia|Spain
Navarre|Pamplona|Spain
Valencian Community|Valencia|Spain
Auvergne-Rhone-Alpes|Lyon|France
Bourgogne-Franche-Comte|Dijon|France
Brittany|Rennes|France
Centre-Val de Loire|Orleans|France
Corsica|Ajaccio|France
Grand Est|Strasbourg|France
Hauts-de-France|Lille|France
Ile-de-France|Paris|France
Normandy|Rouen|France
Nouvelle-Aquitaine|Bordeaux|France
Occitanie|Toulouse|France
Pays de la Loire|Nantes|France
Provence-Alpes-Cote d'Azur|Marseille|France
Burgenland|Eisenstadt|Austria
Carinthia|Klagenfurt|Austria
Lower Austria|Sankt Polten|Austria
Salzburg State|Salzburg|Austria
Styria|Graz|Austria
Tyrol|Innsbruck|Austria
Upper Austria|Linz|Austria
Vienna State|Vienna|Austria
Vorarlberg|Bregenz|Austria
"""
G=KnowledgeGraph("r33h_europe_regions",(),tuple(entity(n,capital=c,location=l) for n,c,l in (r.split("|") for r in ROWS.strip().splitlines())))
infer=G.infer
