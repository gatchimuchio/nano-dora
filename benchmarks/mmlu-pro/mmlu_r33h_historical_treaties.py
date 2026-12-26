# SPDX-License-Identifier: Apache-2.0
"""Chronology of major historical treaties, conferences and constitutional instruments."""
from mmlu_knowledge_relations import KnowledgeGraph,entity_rows
G=KnowledgeGraph("r33h_historical_treaties",(),entity_rows("""
Treaty of Mersen~~year=870;location=Meerssen
Treaty of Paris of 1259~~year=1259;location=Paris
Treaty of Brétigny~~year=1360;location=Brétigny
Treaty of Troyes~~year=1420;location=Troyes
Treaty of Lodi~~year=1454;location=Lodi
Treaty of Zaragoza~~year=1529;location=Zaragoza
Peace of Augsburg~~year=1555;location=Augsburg
Treaty of Cateau-Cambrésis~~year=1559;location=Le Cateau-Cambrésis
Union of Utrecht~~year=1579;location=Utrecht
Treaty of London of 1604~~year=1604;location=London
Treaty of Oliva~~year=1660;location=Oliwa
Treaty of Breda~~year=1667;location=Breda
Treaty of Dover~~year=1670;location=Dover
Treaty of Karlowitz~~year=1699;location=Sremski Karlovci
Treaty of Passarowitz~~year=1718;location=Požarevac
Treaty of Nystad~~year=1721;location=Uusikaupunki
Treaty of Paris of 1763~~year=1763;location=Paris
Treaty of Hubertusburg~~year=1763;location=Hubertusburg
Treaty of Küçük Kaynarca~~year=1774;location=Kaynardzha
Treaty of Paris of 1783~~year=1783;location=Paris
Jay Treaty~~year=1794;location=London
Pinckney's Treaty~~year=1795;location=San Lorenzo de El Escorial
Treaty of Campo Formio~~year=1797;location=Campoformido
Treaty of Lunéville~~year=1801;location=Lunéville
Treaty of Amiens~~year=1802;location=Amiens
Treaty of Pressburg~~year=1805;location=Bratislava
Treaties of Tilsit~~year=1807;location=Tilsit
Treaty of Schönbrunn~~year=1809;location=Vienna
Treaty of Ghent~~year=1814;location=Ghent
Treaty of Kiel~~year=1814;location=Kiel
Treaty of Paris of 1814~~year=1814;location=Paris
Treaty of Paris of 1815~~year=1815;location=Paris
Rush-Bagot Treaty~~year=1817;location=Washington
Adams-Onís Treaty~~year=1819;location=Washington
Treaty of Adrianople~~year=1829;location=Edirne
Webster-Ashburton Treaty~~year=1842;location=Washington
Treaty of Paris of 1856~~year=1856;location=Paris
Treaty of Tianjin~~year=1858;location=Tianjin
Convention of Peking~~year=1860;location=Beijing
Treaty of London of 1867~~year=1867;location=London
Treaty of Frankfurt~~year=1871;location=Frankfurt
Treaty of San Stefano~~year=1878;location=San Stefano
Treaty of Berlin of 1878~~year=1878;location=Berlin
Treaty of Paris of 1898~~year=1898;location=Paris
Hay-Pauncefote Treaty~~year=1901;location=Washington
Treaty of London of 1913~~year=1913;location=London
Treaty of Bucharest of 1913~~year=1913;location=Bucharest
Treaty of Brest-Litovsk~~year=1918;location=Brest
Treaty of Saint-Germain-en-Laye~~year=1919;location=Saint-Germain-en-Laye
Treaty of Neuilly-sur-Seine~~year=1919;location=Neuilly-sur-Seine
Treaty of Trianon~~year=1920;location=Versailles
Treaty of Sèvres~~year=1920;location=Sèvres
Treaty of Rapallo of 1922~~year=1922;location=Rapallo
Washington Naval Treaty~~year=1922;location=Washington
Treaty of Lausanne~~year=1923;location=Lausanne
Locarno Treaties~~year=1925;location=Locarno
Kellogg-Briand Pact~~year=1928;location=Paris
London Naval Treaty~~year=1930;location=London
Potsdam Agreement~~year=1945;location=Potsdam
Treaty of San Francisco~~year=1951;location=San Francisco
Austrian State Treaty~~year=1955;location=Vienna
Antarctic Treaty~~year=1959;location=Washington
Partial Nuclear Test Ban Treaty~~year=1963;location=Moscow
Outer Space Treaty~~year=1967
Treaty of Tlatelolco~~year=1967;location=Mexico City
Treaty of Non-Proliferation of Nuclear Weapons~~year=1968
Treaty of Maastricht~~year=1992;location=Maastricht
Treaty of Amsterdam~~year=1997;location=Amsterdam
Treaty of Nice~~year=2001;location=Nice
Treaty of Lisbon~~year=2007;location=Lisbon
"""))
infer=G.infer
