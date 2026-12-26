# SPDX-License-Identifier: Apache-2.0
"""Historical US constitutional amendments and decided landmark cases; educational chronology only."""
from mmlu_knowledge_relations import KnowledgeGraph,entity_rows
G=KnowledgeGraph("r33h_constitutional_history",(),entity_rows("""
first amendment to the united states constitution~~year=1791;domain=freedom of religion speech press assembly and petition
second amendment to the united states constitution~~year=1791;domain=constitutional right to keep and bear arms
third amendment to the united states constitution~~year=1791;domain=quartering of soldiers
fourth amendment to the united states constitution~~year=1791;domain=unreasonable searches and seizures
fifth amendment to the united states constitution~~year=1791;domain=due process and self-incrimination
sixth amendment to the united states constitution~~year=1791;domain=criminal trial rights
seventh amendment to the united states constitution~~year=1791;domain=civil jury trial
eighth amendment to the united states constitution~~year=1791;domain=excessive bail fines and cruel and unusual punishments
ninth amendment to the united states constitution~~year=1791;domain=unenumerated rights
tenth amendment to the united states constitution~~year=1791;domain=reserved powers
eleventh amendment to the united states constitution~~year=1795;domain=state sovereign immunity
twelfth amendment to the united states constitution~~year=1804;domain=electoral college procedure
thirteenth amendment to the united states constitution~~year=1865;domain=abolition of slavery
fourteenth amendment to the united states constitution~~year=1868;domain=citizenship due process and equal protection
fifteenth amendment to the united states constitution~~year=1870;domain=voting rights regardless of race
sixteenth amendment to the united states constitution~~year=1913;domain=federal income tax
seventeenth amendment to the united states constitution~~year=1913;domain=direct election of senators
eighteenth amendment to the united states constitution~~year=1919;domain=prohibition
nineteenth amendment to the united states constitution~~year=1920;domain=women's voting rights
twentieth amendment to the united states constitution~~year=1933;domain=beginning and ending federal terms
twenty-first amendment to the united states constitution~~year=1933;domain=repeal of prohibition
twenty-second amendment to the united states constitution~~year=1951;domain=presidential term limits
twenty-third amendment to the united states constitution~~year=1961;domain=presidential electors for district of columbia
twenty-fourth amendment to the united states constitution~~year=1964;domain=poll taxes in federal elections
twenty-fifth amendment to the united states constitution~~year=1967;domain=presidential succession and disability
twenty-sixth amendment to the united states constitution~~year=1971;domain=voting age eighteen
twenty-seventh amendment to the united states constitution~~year=1992;domain=congressional compensation timing
Marbury v. Madison~~year=1803;domain=judicial review
McCulloch v. Maryland~~year=1819;domain=implied federal powers
Gibbons v. Ogden~~year=1824;domain=interstate commerce
Dartmouth College v. Woodward~~year=1819;domain=contract clause
Fletcher v. Peck~~year=1810;domain=contract clause
Worcester v. Georgia~~year=1832;domain=tribal sovereignty
Dred Scott v. Sandford~~year=1857;domain=slavery and citizenship
Slaughter-House Cases~~year=1873;domain=privileges or immunities clause
Plessy v. Ferguson~~year=1896;domain=racial segregation
Lochner v. New York~~year=1905;domain=liberty of contract
Schenck v. United States~~year=1919;domain=wartime speech
Gitlow v. New York~~year=1925;domain=incorporation of free speech
Near v. Minnesota~~year=1931;domain=prior restraint
Powell v. Alabama~~year=1932;domain=right to counsel
West Coast Hotel Co. v. Parrish~~year=1937;domain=minimum wage and due process
United States v. Carolene Products Co.~~year=1938;domain=constitutional review
Wickard v. Filburn~~year=1942;domain=commerce clause
West Virginia State Board of Education v. Barnette~~year=1943;domain=compelled speech
Korematsu v. United States~~year=1944;domain=wartime incarceration
Shelley v. Kraemer~~year=1948;domain=racially restrictive covenants
Brown v. Board of Education~~year=1954;domain=school segregation
Mapp v. Ohio~~year=1961;domain=exclusionary rule
Baker v. Carr~~year=1962;domain=legislative apportionment
Engel v. Vitale~~year=1962;domain=public school prayer
Gideon v. Wainwright~~year=1963;domain=right to counsel
New York Times Co. v. Sullivan~~year=1964;domain=defamation and free speech
Heart of Atlanta Motel v. United States~~year=1964;domain=commerce clause and civil rights
Griswold v. Connecticut~~year=1965;domain=marital privacy
Miranda v. Arizona~~year=1966;domain=custodial interrogation rights
Loving v. Virginia~~year=1967;domain=interracial marriage
Terry v. Ohio~~year=1968;domain=search and seizure
Tinker v. Des Moines~~year=1969;domain=student expression
Brandenburg v. Ohio~~year=1969;domain=incitement and free speech
New York Times Co. v. United States~~year=1971;domain=prior restraint and press freedom
Wisconsin v. Yoder~~year=1972;domain=free exercise of religion
Roe v. Wade~~year=1973;domain=historical abortion rights decision
United States v. Nixon~~year=1974;domain=executive privilege
Regents of the University of California v. Bakke~~year=1978;domain=admissions and equal protection
Texas v. Johnson~~year=1989;domain=symbolic speech
Employment Division v. Smith~~year=1990;domain=free exercise clause
United States v. Lopez~~year=1995;domain=commerce clause limits
District of Columbia v. Heller~~year=2008;domain=second amendment interpretation
Citizens United v. Federal Election Commission~~year=2010;domain=political speech and campaign finance
Obergefell v. Hodges~~year=2015;domain=same-sex marriage
Dobbs v. Jackson Women's Health Organization~~year=2022;domain=overruling Roe v. Wade
"""))
infer=G.infer
