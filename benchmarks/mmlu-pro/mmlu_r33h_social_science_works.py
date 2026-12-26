# SPDX-License-Identifier: Apache-2.0
"""Authorship of sociology, politics, economics and psychology classics."""
from mmlu_knowledge_relations import KnowledgeGraph,entity
ROWS="""
Adam Smith|The Theory of Moral Sentiments
John Maynard Keynes|The Economic Consequences of the Peace;A Treatise on Money
Alfred Marshall|Principles of Economics;Industry and Trade
Leon Walras|Elements of Pure Economics
William Stanley Jevons|The Theory of Political Economy
Carl Menger|Principles of Economics by Carl Menger
Irving Fisher|The Purchasing Power of Money;The Theory of Interest
Joseph Schumpeter|The Theory of Economic Development;History of Economic Analysis
Friedrich Hayek|The Constitution of Liberty;The Use of Knowledge in Society
Ludwig von Mises|Human Action;Socialism An Economic and Sociological Analysis
Milton Friedman|A Theory of the Consumption Function
John Kenneth Galbraith|The New Industrial State
Oliver Williamson|Markets and Hierarchies;The Economic Institutions of Capitalism
Douglass North|Institutions Institutional Change and Economic Performance
Elinor Ostrom|Understanding Institutional Diversity
Thomas Piketty|Capital in the Twenty-First Century
Albert Hirschman|Exit Voice and Loyalty;The Strategy of Economic Development
Thorstein Veblen|The Theory of the Leisure Class;The Theory of Business Enterprise
Max Weber|Science as a Vocation;Politics as a Vocation
Emile Durkheim|The Rules of Sociological Method;Suicide
Georg Simmel|The Philosophy of Money;The Metropolis and Mental Life
Ferdinand Tonnies|Community and Society
W. E. B. Du Bois|The Souls of Black Folk;Black Reconstruction in America
Charles Horton Cooley|Human Nature and the Social Order
Talcott Parsons|The Structure of Social Action;The Social System
Robert K. Merton|Social Theory and Social Structure;The Sociology of Science
Erving Goffman|Asylums;Stigma Notes on the Management of Spoiled Identity;Frame Analysis
C. Wright Mills|White Collar
Howard Becker|Outsiders;Art Worlds
Pierre Bourdieu|Distinction;Outline of a Theory of Practice;Homo Academicus
Anthony Giddens|The Constitution of Society;The Consequences of Modernity
Ulrich Beck|Risk Society
Zygmunt Bauman|Liquid Modernity
Immanuel Wallerstein|The Modern World-System
Benedict Anderson|Imagined Communities
Seymour Martin Lipset|Political Man
Robert Dahl|Polyarchy;Who Governs
Samuel Huntington|Political Order in Changing Societies
James C. Scott|Seeing Like a State;Weapons of the Weak;The Moral Economy of the Peasant
Theda Skocpol|States and Social Revolutions
Barrington Moore Jr.|Social Origins of Dictatorship and Democracy
Robert Putnam|Bowling Alone
Alexis de Tocqueville|Democracy in America;The Old Regime and the Revolution
Margaret Mead|Sex and Temperament in Three Primitive Societies
Bronislaw Malinowski|Coral Gardens and Their Magic
Franz Boas|The Mind of Primitive Man
Ruth Benedict|The Chrysanthemum and the Sword
Claude Levi-Strauss|Structural Anthropology;The Savage Mind;Tristes Tropiques;The Elementary Structures of Kinship
Clifford Geertz|The Interpretation of Cultures;Local Knowledge
Mary Douglas|Purity and Danger
Edward Said|Orientalism;Culture and Imperialism
Frantz Fanon|Black Skin White Masks;The Wretched of the Earth
Maria Montessori|The Montessori Method;The Absorbent Mind
Jean Piaget|The Language and Thought of the Child
Lev Vygotsky|Thought and Language
B. F. Skinner|The Behavior of Organisms;Science and Human Behavior;Verbal Behavior;Beyond Freedom and Dignity
Sigmund Freud|The Interpretation of Dreams;Totem and Taboo;Civilization and Its Discontents;The Ego and the Id;The Psychopathology of Everyday Life
Carl Jung|Psychological Types;The Archetypes and the Collective Unconscious
Alfred Adler|Understanding Human Nature;The Practice and Theory of Individual Psychology
Carl Rogers|On Becoming a Person;Client-Centered Therapy
Abraham Maslow|Toward a Psychology of Being
Albert Bandura|Social Learning Theory;Self-Efficacy The Exercise of Control
Leon Festinger|A Theory of Cognitive Dissonance
Daniel Kahneman|Thinking Fast and Slow
Jonathan Haidt|The Righteous Mind;The Happiness Hypothesis
"""
# Exclude a jointly authored title instead of assigning it to one author.
EXCLUDE={"The Civic Culture","Making Democracy Work"}
G=KnowledgeGraph("r33h_social_science_works",(),tuple(entity(title,creator=author) for author,titles in (r.split("|") for r in ROWS.strip().splitlines()) for title in titles.split(";") if title not in EXCLUDE))
infer=G.infer
