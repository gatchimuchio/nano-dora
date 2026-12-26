# SPDX-License-Identifier: Apache-2.0
"""Bibliographic authorship relations for philosophical and theoretical works."""
from mmlu_knowledge_relations import KnowledgeGraph,entity
ROWS="""
Plato|Apology;Crito;Euthyphro;Phaedo;Phaedrus;Gorgias;Protagoras;Meno;Theaetetus;Parmenides;Sophist;Statesman;Timaeus;Critias;Philebus;Lysis;Charmides;Laws
Aristotle|Eudemian Ethics;Magna Moralia;Politics;Categories;On Interpretation;Prior Analytics;Posterior Analytics;Topics;Sophistical Refutations;Physics;On the Heavens;On Generation and Corruption;Meteorology;On the Soul;History of Animals;Parts of Animals;Movement of Animals;Generation of Animals;Rhetoric;Poetics;Metaphysics
Cicero|On Duties;On the Republic;On the Laws;On the Nature of the Gods;Tusculan Disputations;On Friendship;On Old Age;On Divination;Academica
Plotinus|Enneads
Augustine of Hippo|On Christian Doctrine;On the Trinity;On Free Choice of the Will;The Literal Meaning of Genesis
Boethius|The Consolation of Philosophy
Anselm of Canterbury|Proslogion;Monologion
Thomas Aquinas|Summa Contra Gentiles;On Being and Essence;On Truth
William of Ockham|Summa Logicae
Niccolo Machiavelli|Discourses on Livy;The Art of War by Machiavelli;Florentine Histories
Francis Bacon|Novum Organum;The Advancement of Learning;New Atlantis
Rene Descartes|Discourse on the Method;Rules for the Direction of the Mind;Passions of the Soul;Principles of Philosophy
Thomas Hobbes|De Cive;De Corpore;De Homine;Behemoth
Baruch Spinoza|Theological-Political Treatise;Political Treatise;Treatise on the Emendation of the Intellect
John Locke|A Letter Concerning Toleration;Some Thoughts Concerning Education;The Reasonableness of Christianity
Gottfried Wilhelm Leibniz|Discourse on Metaphysics;Monadology;New Essays on Human Understanding
George Berkeley|Three Dialogues between Hylas and Philonous;A Treatise Concerning the Principles of Human Knowledge;Alciphron;An Essay towards a New Theory of Vision
David Hume|An Enquiry Concerning the Principles of Morals;Dialogues Concerning Natural Religion;The Natural History of Religion;Essays Moral Political and Literary
Jean-Jacques Rousseau|Discourse on Inequality;Discourse on the Arts and Sciences
Immanuel Kant|Prolegomena to Any Future Metaphysics;Critique of Practical Reason;Critique of Judgment;Metaphysics of Morals;Religion within the Bounds of Bare Reason;Perpetual Peace;What Is Enlightenment
Johann Gottlieb Fichte|Foundations of the Science of Knowledge;Addresses to the German Nation
Friedrich Wilhelm Joseph Schelling|System of Transcendental Idealism;Philosophical Investigations into the Essence of Human Freedom
Georg Wilhelm Friedrich Hegel|Science of Logic;Elements of the Philosophy of Right;Encyclopaedia of the Philosophical Sciences
Arthur Schopenhauer|On the Fourfold Root of the Principle of Sufficient Reason;Parerga and Paralipomena;On the Basis of Morality
Soren Kierkegaard|Fear and Trembling;Either Or;The Sickness unto Death;The Concept of Anxiety;Philosophical Fragments;Concluding Unscientific Postscript;Works of Love
Friedrich Nietzsche|Human All Too Human;Daybreak;The Gay Science;Thus Spoke Zarathustra;The Birth of Tragedy;Twilight of the Idols;Ecce Homo;The Antichrist
John Stuart Mill|A System of Logic;Principles of Political Economy;Utilitarianism;Considerations on Representative Government;The Subjection of Women
Charles Sanders Peirce|How to Make Our Ideas Clear;The Fixation of Belief
William James|The Will to Believe;The Varieties of Religious Experience;A Pluralistic Universe
John Dewey|Experience and Nature;The Public and Its Problems;Art as Experience;How We Think
Edmund Husserl|Logical Investigations;Ideas Pertaining to a Pure Phenomenology;Cartesian Meditations;The Crisis of European Sciences
Bertrand Russell|The Principles of Mathematics;Introduction to Mathematical Philosophy;The Analysis of Mind;Human Knowledge Its Scope and Limits
Ludwig Wittgenstein|On Certainty;The Blue and Brown Books
Martin Heidegger|Introduction to Metaphysics;The Question Concerning Technology;Letter on Humanism
Jean-Paul Sartre|Existentialism Is a Humanism;Critique of Dialectical Reason
Maurice Merleau-Ponty|Phenomenology of Perception;The Structure of Behavior;The Visible and the Invisible
Hannah Arendt|The Origins of Totalitarianism;On Revolution;Between Past and Future;The Life of the Mind
Simone de Beauvoir|The Ethics of Ambiguity
Karl Popper|The Open Society and Its Enemies;Objective Knowledge
Thomas Kuhn|The Essential Tension
John Rawls|Political Liberalism;The Law of Peoples
Michel Foucault|The Order of Things;The Archaeology of Knowledge;Discipline and Punish;The Birth of the Clinic;The History of Sexuality
Jacques Derrida|Of Grammatology;Writing and Difference;Speech and Phenomena;Margins of Philosophy
Jurgen Habermas|The Structural Transformation of the Public Sphere;Knowledge and Human Interests;The Theory of Communicative Action;Between Facts and Norms
Alasdair MacIntyre|Whose Justice Which Rationality;Dependent Rational Animals
G. E. Moore|A Defence of Common Sense;Proof of an External World
W. V. O. Quine|From a Logical Point of View
J. L. Austin|How to Do Things with Words;Sense and Sensibilia
John Searle|Speech Acts;The Construction of Social Reality
Donald Davidson|Truth and Meaning;Essays on Actions and Events
Hilary Putnam|Reason Truth and History;The Meaning of Meaning
Martha Nussbaum|The Fragility of Goodness
Charles Taylor|Sources of the Self;A Secular Age
Susan Sontag|Against Interpretation;On Photography;Regarding the Pain of Others
"""
G=KnowledgeGraph("r33h_philosophy_works",(),tuple(entity(title,creator=author) for author,titles in (r.split("|") for r in ROWS.strip().splitlines()) for title in titles.split(";")))
infer=G.infer
