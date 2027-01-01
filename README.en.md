# nano-dora

[![Research checks](https://github.com/gatchimuchio/nano-dora/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/gatchimuchio/nano-dora/actions/workflows/ci.yml)
[![Research release 0.2.0b12](https://img.shields.io/badge/research-v0.2.0b12-21548B)](https://github.com/gatchimuchio/nano-dora/releases/tag/v0.2.0b12)

[日本語](README.md) · **English**　｜　[Benchmarks](#benchmarks) · [Perturbation demo](#perturb) · [CPU measurements](#performance) · [Jev comparison](#jev) · [Example](#example) · [Quick start](#run) · [GPQA results and exclusions](benchmarks/gpqa/README.en.md) · [Cite this work](CITATION.cff)


## Latest target-cohort and reference measurements (December 31, 2026 JST)

| Evaluation | Processed | Correct | Incorrect | Suspended | Input or processing errors | Run evidence |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| GPQA Main | 448/448 | **294** | 128 | 26 | 0 | [Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/52901680087) · [Aggregate JSON](docs/github-actions-evidence/reports/52901680087/gpqa-main-full-attempt-1.json) |
| MMLU-Pro (independent-reference diagnostic) | 12,032/12,032 | **1,791** | 54 | 10,187 | 0 | [Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/52901638542) · [Summary job](https://github.com/gatchimuchio/nano-dora/actions/runs/52901638542/job/163833634088) |
| When2Call | 3,423/3,423 | **3,168** | 0 | 255 | 0 | [Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/51521210663) |
| EvalSafe (public reconstruction) | 6,611/6,611 | **646** | 2 | 5,963 | 0 | [Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/51521210663) |

The latest complete GPQA Main run used science-6r30 ([d087982](https://github.com/gatchimuchio/nano-dora/commit/d087982545ac73f9eaf348fe7b2990efa349233c)): fresh E2E, CPU, independent references, 294/448 (65.625%), up two from the preceding science-6r29 run (292/448). By domain: biology 36/78, chemistry 119/183, physics 139/187. The complete MMLU-Pro independent-reference diagnostic scored 1,791/12,032 (14.89%, unchanged), with 54 incorrect and 10,187 suspended; 9,844 suspensions had an unrecognized route and 10,181 lacked module observations. Neither target is complete; only a new full-cohort measurement establishes score gains. The reference diagnostic does not assert equivalence to the official question-and-options-only setup.

An earlier complete GPQA Main run used science-6r27 ([051b2a4a](https://github.com/gatchimuchio/nano-dora/commit/051b2a4ae7d68225c44d126a20b6f9ca48138c69)): fresh full E2E, CPU only, live references for all 448 questions, independent scoring (65.18%; the full-score criterion remains unmet). The subsequent r28 run [52129137913](https://github.com/gatchimuchio/nano-dora/actions/runs/52129137913) is incomplete (112/448 processed, 69 correct), not a full-cohort score. After isolated-worker packaging repair, full common-capability measurement at [063c267](https://github.com/gatchimuchio/nano-dora/commit/063c26725b3172405ed503e12851b631a5571a2c) completed without processing errors: When2Call Decision Score 96.5080 and reconstructed EvalSafe 61.9922. An earlier completed MMLU-Pro run used earlier revision ea81a08e (1,790/12,032, 14.88%; 50 wrong and 10,192 suspended). MMLU-Pro is an independent-reference diagnostic, and the EvalSafe reconstruction differs from the official cohort. Exact official scores for AA-Paperclip, AA-Omniscience-Decision, AA-Symmetry, and HLE-MultiChoice remain unestablished.

### January 2, 2027: capability expansion after completed measurement (science-6r31 / MMLU-R41)

This revision follows the completed all-item GPQA Main 294/448 and MMLU-Pro independent-reference diagnostic 1,791/12,032. The frozen decision core, evaluation cohorts, scoring, and established proof precedence are unchanged.

- Science: 51 capabilities (18 physics, 16 chemistry, 17 biology) and 62 output routes. Complete observations and unit verification are retained; new readers cannot override conflicting or order-dependent earlier witnesses.
- MMLU-Pro: 75 quantitative natural-input models (including 6 additional natural-language routes to established laws), many finite-observation typed-relation, set, temporal, causal and quantitative operations, and 140 independent definitions and typed relations across all 14 domains.
- Independent synthetic cases, reversed alternatives, duplicate candidates, missing conditions, conflict and dimensional mismatch checks preserve the abstention boundary. No evaluation questions, alternatives, answers, or item-level correctness were used for development.

The new full-cohort scores remain unestablished until fresh measurement of this revision completes; the confirmed earlier scores above are not replaced.

### December 26, 2026: capability expansion

Diamond is no longer an automatic development target; its existing evidence and manual evaluator remain intact. Development targets are full-cohort perfection on other evaluations, including all 448 GPQA Main questions. The pinned decision core and scorers are unchanged. Score improvements for the new composition must be established by fresh full-cohort CI.

- Multi-step dimensioned physical law closure, inverse substitution, candidate-order verification, exact atom-conservation reaction balancing and limiting-reactant/product quantities.
- Classification metrics, reliability, availability, cache latency, IPv4, matrix products/rank/determinants and finite Markov chains.
- Declaration-driven tool argument roles, structured lists/JSON, numerical words, units and dependent required fields.
- Source-bound record/table attributes, aggregates, comparisons, conditional counts, missing fields, units and explicit rubrics.
- Five additional revision-pinned independent reference books on statistics, government, astronomy, computer architecture and programming, with assessment material excluded.
- HLE/AA capabilities: undirected graph operations, composite dimensional conversion, line/order discount and tax reconciliation, and explicit string transformation. Synthetic checks only; missing official inputs or formats are not replaced with proxy questions.

### Priority implementation: GPQA Main and MMLU-Pro

The immediate targets are 448/448 on GPQA Main and 12,032/12,032 on MMLU-Pro. Further work and automatic measurements on Diamond, When2Call, EvalSafe, HLE and AA are deferred; existing capabilities and evidence are retained.

- Science-6r19: finite canonical ensembles (partition function, probabilities, energy, free energy, entropy, heat capacity and variance), ideal reaction equilibrium extent and concentrations, signed constant-acceleration mechanics and one-dimensional collisions. Existing proofs retain precedence.
- MMLU-Pro: numerical differentiation, root finding, quadrature, interpolation, discrete ODE updates, regression, queueing, convolution, aliasing and sampling. Independent-source concept descriptions, genus/species, conditions, components and explicit aliases.
- Independent reference books increased from 17 to 20 with pinned CC BY editions of elementary algebra, precalculus and university physics. Assessment material is excluded and duplicate source passages removed.
- GPQA Main and MMLU-Pro revision queues submit changed implementations after active full measurements finish. MMLU-Pro retains all 12,032 inputs across eight shards; scoring and isolation are unchanged. Other common-capability measurements remain manually selectable.

The new revision's scores remain unestablished until its full measurements complete. The confirmed results above are not overwritten.

### Expanding the two priority evaluations (science-6r20)

Capability development continues while full measurements run. The fixed decision core, scoring, and official input cohorts remain unchanged. Benchmark questions, options, answers, and earlier verdicts are not used for developing these new capabilities.

- Science: electromagnetic and circuit models, resistive networks, optics, astronomy, quantum dynamics, chemical kinetics and equilibrium, quantitative biology, aqueous charge balance, polyprotic equilibrium, partitioning, membrane potential, fluid/heat transport, continuum mechanics and acoustics.
- MMLU-Pro: finance and portfolio models, inferential statistics, page replacement, CPU and disk scheduling, inventory and project scheduling, and game-theoretic calculations.
- Reference reading: explicit dated events and attribution, classification, closed-set complements and ordering, dimensioned attribute comparisons and differences, plus a source-only exact structural definition index. Missing, contradicted, ambiguous or dimensionally incompatible information does not establish a proof.
- Sources: expand from 20 to 31 pinned independent CC BY books, covering psychology, sociology, ancient history, genetics, statistics, computer science, signal processing, algebra/trigonometry and university physics, with assessment exclusion and deduplication unchanged.

Synthetic non-benchmark tests verify the added capabilities. The new revision's score and attainment of the perfection target require fresh full measurements; previously measured scores remain separately identified.

### Second expansion wave (science-6r21)

- Finite-dimensional density operators: Hermitian spectra, purity, entropy, partial trace, quantum measurement, unitary and Kraus evolution; vector electromagnetic superposition and Lorentz force, multi-particle four-momentum and invariants; cubic crystal lattices and diffraction, analytical separation/calibration, linked and sex-linked inheritance, diatomic vibration/rotation and isotope ratios.
- MMLU-Pro: linear/integer programs, knapsack, assignment, interval optimization, max flow, CNF model counting, coloring, topological order, set cover, N-Queens, cache, parallel speedup, pipeline, codes, floating point, and paging.
- Source-based case classification: sufficient and necessary conditions, thresholds, conjunctions/disjunctions; exact subject-and-relation access to independently parsed chronology, taxonomy, numerical and conditional source frames. Search bounds and provenance are retained.

The first expansion passed all 1,693 full regression tests. Second-wave scores require a fresh full measurement. Existing measurements finish without duplicate execution by the revision queues.


### Third expansion wave (science-6r22)

- Physical science: 48 model families across four modules for thermal processes, quantum/statistical mechanics, waves, plasma, elasticity and multistate dynamics.
- Chemistry and life sciences: reaction networks, solution speciation, spectral inversion and isotope distributions, population dynamics, diagnostic statistics and electronic configuration.
- MMLU-Pro: financial and managerial accounting, macroeconomic equilibrium, epidemiology, decision under uncertainty and quantified finite-model reasoning.
- Source reasoning: directed, typed, tense-preserving relation paths (up to four steps), conjunctive constraints and intermediate-premise retrieval from the independent local source index. Missing or conflicting evidence abstains; earlier proofs retain precedence.

Synthetic inputs verify direct calculations, reversed candidate order, rejected inputs and public-API behavior. These models primarily require explicitly stated observations and conditions. Full-cohort scores for this revision remain pending; the frozen decision core, scorers and official evaluation inputs are unchanged.


### Fourth expansion wave (science-6r23)

- A shared prose adapter for 86 calculation models in seven existing physics registries; compiles explicit scope, value-first phrases, multiple sentences, transitions and shared units into verified named observations.
- Qualitative biochemistry and equilibrium: enzyme inhibition, binding occupancy, osmotic direction, pressure/temperature, inert gases, catalysts and local activity changes under explicit conditions.
- MMLU-Pro: finite ordering and position constraints, necessity/possibility/impossibility, and integer set-population constraints.
- Independent CC BY reference books increased from 31 to 34: educational psychology, concepts of biology and software engineering. Per-book extraction yields 4,026 records before corpus-wide deduplication; exercises and answers remain excluded.

Synthetic capability tests passed. New full-cohort GPQA Main and MMLU-Pro scores remain pending. The frozen decision core and scorers remain untouched.


### Fifth expansion wave (science-6r24)

- Scientific expansion: 20 advanced dynamics/thermofluid models, 18 electromagnetic/material transport models, 41 qualitative multiplicative relations, and 9 finite mathematical models. Adds explicit sequence transformations, physiological mass balances, metabolic energy models and organic formula/functional-group transformations.
- MMLU-Pro: condition entailment, additional assumptions and countermodels; causal DAGs and back-door adjustment; explicit policy rules and exceptions; operational research-design, measurement and learning classifications; workflow and batch capacity.
- General reasoning: bounded classical satisfiability and refutation, typed partial orders over independent source relations, and exact dimension-preserving aggregation, products, quotients, ratios and percentage changes.
- Repairs the MMLU revision queue's HTTP 422 by nesting workflow inputs in the JSON dispatch payload. The unchanged full MMLU evaluator is selected, with duplicate-run protection intact.

Synthetic non-benchmark validation only for new capabilities. The pinned decision core and scorer remain unchanged, and this revision's full-cohort scores are not yet established.


### Sixth expansion wave (science-6r25)

- Shared inverse and compositional layer across 124 scalar models. All 224 registered homogeneous inverse relations checked at two independent variable factors and by recovery of the original state. Adds 20 explicitly monotonic nonlinear inverse routes, dimension-checked chains up to eight stages, and 20 approximation/application-regime models.
- Biology and chemistry: finite pedigree consistency, signed feedback relationships, competitive binding and conservation, CIP/R/S/E/Z and stereoisomer relationships.
- MMLU-Pro: necessary/sufficient definition scope, deductive validity and formal fallacies, mechanisms of research and psychological bias, stratified/aggregate comparisons and reversals.
- Independent source reasoning: conjunctive feature/classification/role matching across separate documents, explicit subclass paths and glossary definitions, with polarity and original witnesses retained.

The r24 full regression run passed all 1,784 tests and [Research checks](https://github.com/gatchimuchio/nano-dora/actions/runs/51882201976) passed. The repaired queue started a [new MMLU-Pro-only full run](https://github.com/gatchimuchio/nano-dora/actions/runs/51882219506). New r25 synthetic capability tests passed. The pinned core, scoring and evaluation cohorts remain unchanged; new benchmark scores are pending.

### Seventh expansion wave (science-6r26)

- Engineering and physics: 25 scalar model families covering RC/RL/RLC, amplifiers, transformers, feedback, noise, vibration, beams, shafts, fluid losses and optical interference. Nine finite-system operations cover controllability, observability, affine evolution, Routh stability, transfer functions, discrete filters, DFT, correlation and finite differences.
- Biology and chemistry: life tables, growth and ecological diversity, independent-locus conditional phenotypes, multi-ion membrane potentials, relative-rate reaction orders, multistep free energy/activation barriers and ampholyte charge/isoelectric points.
- MMLU-Pro: social choice and voting methods, difference-in-differences, regression interactions and effect sizes, structural causal interventions and counterfactuals, phonological/morphological/semantic relationships, market concentration, prices, comparative advantage and inequality, ethics, justice and interpretation.
- Independent reference reasoning: directed causal paths and common causes/effects with tense retained, and exact inversion of same-attribute affine chains preserving ratios, differences and units. Conflicting, cyclic, incomplete and dimensionally inconsistent evidence is checked.

All 1,799 r25 regression tests and [Research checks](https://github.com/gatchimuchio/nano-dora/actions/runs/51883114693) passed. The new capabilities are tested on synthetic inputs. Full-cohort runs continue without duplicate dispatch; core, precedence, scoring and official cohorts are unchanged.

### Eighth expansion wave (science-6r27)

- Arbitrary finite structures: passive AC RLC networks with exact complex rational nodal equations and power balance; thermal conduction networks with node temperatures, heat flow and equivalent resistance; ordered paraxial ABCD optical systems; planar statically determinate pin-jointed trusses with joint equilibrium and support reactions.
- Biology and chemistry: rooted phylogenetic tree ancestry, patristic distance, clades and Fitch parsimony; acyclic binary cellular-state enumeration; exact Hess reaction-vector composition and cycle consistency; intermolecular interaction compatibility.
- MMLU-Pro: Banzhaf/Shapley-Shubik coalition power, epistemic partitions and nested/common knowledge, stable matching and blocking pairs, 24 memory and social-cognitive mechanisms.
- General source reasoning: shared/distinguishing features of two fixed subjects from independent positive and negative witnesses; multistep conditional classification rules with necessary/sufficient directions retained and retrieval extended through established categories.

Synthetic tests and public API/proof verification have been carried out. Waves seven and eight add 30 capability modules altogether. Earlier full-cohort runs continue without duplicate dispatch. Latest full-cohort scores remain pending; core, scorer and evaluation cohorts are unchanged.

### Ninth wave: focused MMLU-Pro expansion (MMLU-r28)

- Fifteen quantitative modules: management accounting, financial metrics, industrial organization, sampling, transaction schedules, forecasting, bit operations, data structures, inventory, rank statistics, Markov decisions, relational databases, derivatives, Bayesian networks and mixed-strategy games.
- Eight humanities and semantic modules: legal procedure and relationships, learning and development, sociology, epistemology, political institutions, finite relational logic, and semantic roles in active/passive constructions.
- Ten concept-relationship modules: education, organizations, biology, computing, chemistry/physics, behavioral development, earth/environment, economics/finance, public health, and research/measurement. Together, concept diagnostics and relation graphs contain 540 registrations (including overlapping concepts).
- Two independent-source inference modules: universal/existential/negative quantified taxonomy and explicitly universal property inheritance. One additional bridge connects 66 existing general scientific model readers to specialist calculations.

Thirty-six added capability paths, plus three support files. Independent synthetic fixtures cover reversed choices, duplicates, missing or contradictory conditions, public API and specialist proof verification. Established specialist proofs retain precedence. The frozen judgment core, official inputs and scorer are unchanged; evaluation questions, alternatives and gold were not used in development. Conflicting new observations suspend. Fresh full-cohort scores remain pending until measurement completes.

### Tenth wave: continued focused MMLU-Pro expansion (MMLU-r29)

Fifty-four capability paths were implemented while the preceding full-cohort measurement continues without interruption or duplicate dispatch.

- Eighteen quantitative/computational modules: weighted graphs, finite automata, modular arithmetic, linear algebra, error-correcting and Huffman codes, sampling distributions, actuarial models, signal transforms, control systems, relational queries, network protocols, statistical diagnostics, dynamic programming, capital budgets, joint distributions, fault trees and piecewise rates.
- Ten humanities/social modules: world history, literature, art, geography, religion, linguistic structure, international law, philosophy, society/anthropology and political economy. 538 concepts, 358 entities and 810 typed relation keys.
- Sixteen scientific/engineering modules: human anatomy, cardiorespiratory, endocrine/renal, neural/sensory, immunology/blood, metabolism, molecular genetics, plants, ecology, geology, materials, analytical chemistry, digestive/nutrition, pharmacological principles, instrumentation/control and astronomy. 619 concepts and 859 typed relationships. Pharmacology and nutrition are restricted to foundational educational concepts.
- Eight natural-prose and compositional capabilities: subject- and unit-preserving record projection, morphological concept/typed relation inference, explicit statement truth, quantified and propositional reasoning, simultaneous story equations, comparative order and interval relations. The composed ontology references 1,555 names across 36 registered graphs; ambiguous identical labels are excluded from cross-domain joins.
- Two independent-source capabilities: directed function/product/input/location/component/target relations, and multi-relation joins on a fixed common subject across sources. Explicit negation, contradiction, absence and direction remain distinct.

The 1,515 new knowledge registrations comprise 1,157 concepts and 358 entities (including overlap with earlier registrations). All 121 independent quantitative cases passed the common proof API. The four overlapping accounting proof-route regressions found in the ninth wave were repaired; 621 MMLU-related regression tests passed at the intermediate integration stage. Final added capabilities were tested independently. Established proofs, frozen judgment core, scorer and official cohort retain precedence and identity; benchmark questions, alternatives and gold were not used in development. Current full-cohort scores remain pending until measurement finishes. The latest revision will be dispatched after the [preceding run](https://github.com/gatchimuchio/nano-dora/actions/runs/51950796974) completes.

### Eleventh wave: all-domain MMLU-Pro expansion (MMLU-r30)

Eighty-five capability paths were added across all fourteen subject areas without waiting for ongoing full-cohort measurement.

- Thirty quantitative modules (169 calculation/inference paths), spanning mathematics, statistics, computation, finance/accounting, economics, engineering, physical chemistry, psychometrics, foundational physiology and ecology.
- Fifteen humanities/social modules: accounting, marketing, finance, operations, economic theory, cognition, social psychology, civil/employment law, political systems, Asian/European/American/African history, literature, art and architecture. 688 concepts, 316 entities, 1,407 typed relations.
- Twenty-one science/engineering modules: cell/protein/microbiology, molecular methods, evolution, thermodynamics, kinetics, coordination/solids, mechanics/waves, optics/electromagnetism, quantum/atomic science, databases, networks, programming theory, electrical components, fluid/heat machinery, manufacturing/structures, geophysics/soils, weather/ocean, human systems and basic pathology. 854 concepts and 867 typed relations.
- Nineteen cross-domain modules: directed roles, joins, chronology, analogy, taxonomy, signed claims, rule closure, finite assignment, binary relations, features, unit-bearing records, source propositions, logical equivalence, voice, spatial reasoning, calendar arithmetic, causal signs, truth-table classification and bounded synonym normalization.

The 1,858 knowledge registrations comprise 1,542 concepts and 316 entities. The composed index contains 3,770 canonical names. No new same-kind canonical-name or alias conflicts were detected. All 171 independent quantitative examples passed proof recomputation and option reversal; combined registry checks passed 513/513. All 21 science modules passed public proof-path checks. The preceding R29 revision passed all 1,937 unit tests and CI. Established proofs retain priority; new conflicting proposals suspend. The frozen judgment core, scorer and official cohort remain unchanged; actual benchmark questions, alternatives and gold were not used in development. Full-cohort R30 accuracy remains unmeasured. The latest revision is submitted after ongoing measurement without duplicate dispatch.

### Twelfth wave: all-domain MMLU-Pro expansion (MMLU-r31)

Ninety-three independent capabilities were added across all fourteen domains without waiting for the ongoing full-cohort measurement (shared infrastructure and registries excluded).

- 41 quantitative modules, 102 new models and 203 calculation paths: mathematics, statistics, computer science, economics, finance/accounting, engineering, physics, chemistry, biology/health science, psychometrics and social/environmental metrics. Multi-sentence, scientific-notation, unit-scale and number-word projection now connects to 186 old and new models with 369 calculation paths.
- 12 humanities/social modules: epistemology, ethics, metaphysics, global philosophy, legal procedure, public law, developmental psychology, education, comparative geography, world languages, music history and world archaeological sites. 448 concepts and 504 entities added.
- 22 science/engineering modules: semiconductor electronics, electromechanics, power, signals, materials/process engineering, analytical/organic chemistry, comparative anatomy, botany, invertebrates, ecology, histology, physiology, earth science, algorithms, operating systems, security and software engineering. 780 concepts added.
- 18 cross-domain modules: role projection and inversion, typed pairs, conjunction, shared relations, classification, two-subject comparison, historical intervals, vignette frames, scoped and enumerated claims, formal truth/equivalence/countermodels, finite monadic type models, number words, unit conversion and multi-sentence quantitative compilation.

The 1,732 new registrations comprise 1,228 concepts and 504 entities, with 2,340 typed relation values and 5,502 combined canonical names. No new same-kind canonical-name or alias collisions were detected. All 196 independent quantitative examples passed solution, option reversal and duplicate-answer abstention checks; all 41 quantitative modules passed the public proof API. All 48 direct new tests passed. The preceding R30 CI passed. Established proof precedence, suspension on conflicts, frozen judgment core, scorer and official cohort are maintained. Actual questions, alternatives and gold are not development inputs. R31 full-cohort accuracy remains unmeasured, and the latest revision is queued without duplicate dispatch.

### Thirteenth wave: all-domain MMLU-Pro expansion (MMLU-r32)

123 independent capabilities were added without waiting for the full-cohort measurement (shared infrastructure and registries excluded).

- 50 quantitative modules, 50 models and 251 calculation paths: integer partitions, continued fractions, distributions, multivariate statistics, graph cuts, finite automata, mechanical/electrical/thermal/fluid engineering, astronomy, chemical balance/equilibrium and measurement, population ecology/genetics, finance/accounting, economics, insurance, social metrics, education and psychometrics. Together with previous models, 236 models with 620 output paths connect to natural-language quantitative projection.
- 12 humanities/social modules: strategy, financial reporting, labor/public economics, contract/property law, educational clinical psychology, assessment, literary theory and literary works/authorship across world regions. 272 concepts and 710 entities.
- 31 science/engineering modules: periodic-table elements, inorganic/organic/biological molecules, minerals, bones, muscles, nerves, blood vessels, plants and animals, celestial bodies, computer architecture, logic circuits and databases. 1,218 concepts.
- Two philosophy/historical-method modules: 42 concepts in philosophy of language, semantics, source criticism and historical analysis.
- 28 cross-domain capabilities: typed directed paths and inverse joins, exact subject identity, paired roles, common taxonomy, scoped claims and date comparisons, prose propositional logic, necessary/sufficient conditions, countermodels, argument patterns, quantified finite interpretations, sets, relations, order, bijections, model counting, normal forms, absolute versus differential temperatures, dimensioned comparisons and rounding, multi-sentence, ordered-field and goal-first quantitative compilation.

The 2,242 new registrations comprise 1,532 concepts and 710 entities, with 3,161 typed relation values and 7,744 combined canonical names. No new same-kind canonical-name or alias collisions were detected. All 253 independent quantitative examples passed the integrated registry; all 50 modules passed public proof issuance, verification and observation. All 45 knowledge graphs passed representative public proof checks; 42 independent cross-domain examples passed direct and public proof checks. All 60 direct new tests passed. Previous R31 CI succeeded. The frozen judgment core, scorer and official cohort are unchanged; actual benchmark questions, alternatives and gold are not development inputs. R32 full-cohort accuracy is unmeasured. Ongoing measurements are not duplicated.

### Fourteenth wave: all-domain MMLU-Pro expansion (MMLU-r33)

Added 144 independent capabilities (excluding shared foundations and registries) without waiting for full-cohort measurements, connected through the established proof API.

- 59 quantitative modules, 59 models, 300 output paths: linear algebra, number theory, polynomials, statistics and probability, electrical/mechanical/thermofluid engineering, chemistry, biology, psychometrics, economics, finance and business. The natural-language model compiler now connects 295 models and 920 output paths.
- 20 humanities and social-science graphs: world geography and administrative divisions, history, treaties and constitutional decisions, philosophy, politics, psychology, sociology, visual arts, music and literature. 108 concepts, 1,562 entities, 2,537 typed relation values.
- 42 natural-science and engineering graphs: genetic code, nuclides, chemical homologues, astronomy, metabolism, neuroanatomy, tissues and physiology, plants and fungi, networking, operating systems, SQL, encodings, structures, power transmission and measurement. 1,582 concepts, 4,149 typed relation values.
- 23 cross-domain modules: real difference constraints and bounds, relational selection/join/aggregation, functional dependencies and keys/normal forms, partial finite interpretations and truth assignments, population intervention and controlled direct effects, scoped and nested relations, shared role and conjunction, goal-first and ordered observations, exact staged calculation, dimension checking and compound-unit conversion.

The 3,252 new registrations (1,690 concepts and 1,562 entities) contain 6,686 typed relation values, with 10,996 combined canonical names and no new same-kind canonical-name or alias collisions. Passed 300 independent quantitative cases, public proof issuance and verification for all 59 models, 17,700 pairwise solver checks, representative public proof checks for all 62 graphs, 37 direct and public cross-domain cases, and six direct abstention checks. R33 full-cohort accuracy has not yet been measured.

The previous R32 research run passed C11 but was cancelled during Python regression testing. R33 partitions the complete Python test inventory deterministically into eight shards without splitting module fixtures. Bounded caching of compiled regular expressions alone preserved exactly the same public proof results across 19 preceding independent examples. The frozen judgment core, scorer and official cohort remain unchanged. Actual benchmark questions, alternatives and gold are not development inputs; ongoing measurements are not duplicated.

### Fifteenth wave: all-domain MMLU-Pro expansion (MMLU-r34)

Added 211 capability paths (excluding shared foundations, registries, and data-only files) through the established proof interface without waiting for full-cohort measurement.

- 80 quantitative modules, 80 models, 424 output paths: matrix decomposition, number theory, estimation and tests, algorithms and computing, solid/fluid/thermal/electrical/optical engineering, chemistry and materials, genetics, ecology, psychometrics, industrial economics, management accounting, social indices, and explicitly stipulated legal arithmetic. The natural-language compiler now connects 375 models and 1,344 outputs.
- 32 humanities/social graphs: international and information economics, audit, comparative law and politics, timelines, education, psychology, philosophy, social science, religion, art conservation, and administrative subdivisions. 238 concepts, 1,697 entities, 5,289 typed relation values. ISO 3166-derived subdivision data are segregated from implementation, with source hashes, attribution and license (see NOTICE).
- 65 natural-science and engineering graphs: animal classification, heavy nuclides, organic structural families, reactions, C/Python/Java, Unix, HTTP, neuroanatomy, development, physiology and engineering mechanisms. 1,507 concepts, 3,822 typed relation values.
- 34 cross-domain modules: finite constraint satisfaction, modality, optimization, projection and redundant premises; relational set operations, division, semi/anti joins, integrity and decomposition; observational conditioning, counterfactual distribution and potential outcomes; DAG d-separation, back-door criterion and reachability; expected payoff, regret, dominance, information value; typed common values/paired comparisons/triples/chronology/taxonomic distance; multi-sentence model projection, finite-domain inversion and same-law scenario comparison.

The 3,442 new registrations (1,745 concepts and 1,697 entities) have 9,111 typed relation values and 14,438 combined canonical names, with no new same-kind canonical-name or alias collisions. Passed 424 independent quantitative cases, public proof issuance, verification and observation for all 80 models, 33,920 pairwise new-solver checks, 12 invariant/alternative-method test groups, 45 direct and public cross-domain cases, and nine abstention cases. All registrations in the 32 humanities and 65 science graphs passed direct checks. All 97 graph representatives passed the R34-specific public proof/verification/observation checks, plus three additional ISO-code API checks.

The R33 research CI succeeded across all nine jobs (eight Python shards plus C11), and the revision queue succeeded. The frozen judgment core, scorer, official cohort and test partitioning are unchanged. Actual benchmark questions, alternatives and gold are not development inputs; ongoing measurements are not duplicated. R34 full-cohort accuracy is unmeasured.

### Sixteenth wave: all-domain MMLU-Pro expansion (MMLU-r35)

Added 268 capability paths (excluding shared foundations and registries) without waiting for full-cohort measurement: 97 independent quantitative modules, 112 knowledge graphs, and 59 cross-domain paths including new inference and R35 connections to existing modeling/relationship mechanisms.

- 97 quantitative models and 472 output paths: discrete mathematics, statistics, probability and numerical methods, data structures and algorithms, mechanics, electricity, thermal/fluid/materials engineering, reaction kinetics, polymers, enzymes, genetics and ecology, economics, management, psychology and social indices. The natural-language compiler connects 472 models and 1,816 outputs cumulatively.
- 42 humanities/social graphs: economics, finance, management, law, psychology, philosophy, history, politics, anthropology, society, education, language, religion, arts and literature. 602 concepts, 72 entities, 745 explicit typed relationship values and 602 taxonomy links.
- 70 natural-science/engineering graphs: organic structures, cellular and molecular machinery, immunity, renal physiology, neurosensory systems, metabolism and endocrine regulation, ecology and earth science, C++, electrical, mechanical, control and civil engineering. 1,660 concepts and 4,342 typed relationship values.
- 59 cross-domain paths: Kripke modal logic, epistemic logic and public announcements, finite temporal logic and CTL, nested first-order quantification, voting/social choice, pure-game equilibrium, dominance, backward induction and correlated equilibrium, joint probability/conditional independence/variance decomposition, database outer joins/aggregation/rank/serial-order counts/view equivalence, DFA language comparison/cardinality/finiteness, model inverse/weighted/ratiometric/sensitivity/finite sweep operations, and typed relationship joins and ordered subject preservation.

2,334 new registrations (2,262 concepts and 72 entities), 5,087 explicit typed relationship values, 16,772 cumulative canonical names, with no new normalized canonical-name or alias collisions. Verified 472 independent quantitative known outputs and 45,784 new-solver interaction checks; public proof paths for ten quantitative representatives in two input forms; direct checks for all new knowledge registrations; public paths for 42 humanities and two science graph representatives; 76 positive cross-domain direct and public cases. Independent audit tightened numerical input bounds, explicit voting score conventions and exact AST literals. R33/R34 cross-domain regression tests and 23 frozen C11 decision-core tests passed; the full 2,397-method Python inventory was retained across eight partitions.

R34 research CI and revision queue succeeded. The frozen decision core, scorer, official cohort and test partitioning are unchanged. Actual benchmark questions, alternatives and gold were not used in development; no duplicate official run was submitted. R35 full-cohort accuracy is unmeasured. Passing explicitly stated independent cases does not demonstrate arbitrary natural-language coverage or perfect benchmark accuracy.

### Seventeenth wave: all-domain MMLU-Pro expansion (MMLU-r36)

Added 346 capability paths without waiting for full-cohort measurement (120 quantitative modules, 128 knowledge graphs and 98 cross-domain paths, excluding shared foundations and registries).

- 120 models and 516 outputs; 592 models and 2,332 outputs cumulatively connected by the natural-language compiler.
- 64 humanities/social graphs (732 concepts, 245 entities, 1,222 typed relationships), 52 science/engineering graphs (1,146 concepts, 2,292 relationships), and 12 math/statistics/algorithm graphs (257 concepts, 514 relationships).
- 98 cross-domain paths: belief revision, consistency repair, abduction, diagnosis, planning, multicriteria decisions, fair allocation, CFG/CYK, hidden Markov models, Allen interval constraints, scheduling, natural-language computation, counterfactuals, multiple goals and semantic relations. Includes bridges from existing capabilities to new knowledge.
- 2,380 new registrations, 4,028 typed relationship values, 2,135 taxonomy links and 19,152 cumulative canonical names; no new normalized name/alias collisions.

Passed direct tests for 120 models and 516 outputs, 61,920 interaction checks, public API tests for 12 models in two forms, direct checks of all new registrations (including intentional abstention), seven science and 28 interim humanities public representatives, two taxonomy/alias-identity regressions, 101 independent cross-domain direct/public cases, 29 abstention cases and 23 frozen C11 decision-core tests. Discovered 2,539 Python tests across eight unchanged partitions. R35 research CI and measurement queue succeeded. Frozen decision core, scorer, cohort and test partitioning unchanged. Actual benchmark questions, alternatives and gold were not used in development; no duplicate run submitted. R36 full-cohort score is unmeasured.

### Eighteenth wave: all-domain MMLU-Pro expansion (MMLU-r37)

Added 362 capability paths without waiting for full-cohort measurement (96 quantitative modules, 152 knowledge graphs and 114 cross-domain paths, excluding shared foundations and registries).

- 96 independent quantitative models and 390 outputs, with 24 models each in mathematics/statistics/computing, physics/engineering, chemistry/life/medical statistics, and economics/business/psychology/social sciences. Natural-language compiler totals: 688 models and 2,722 outputs.
- 75 humanities/social graphs: 489 concepts, 501 entities and 1,491 typed relationship values covering law, economics, business, psychology, philosophy, history, politics, literature, arts, culture and language.
- 65 science/engineering graphs: 1,054 concepts and 2,108 typed relationship values; 12 supplemental mathematics/statistics/computing graphs: 252 concepts and 504 relationship values. Added 165 standard-name and actual API-spelling aliases.
- 114 cross-domain paths (67 new readers, 47 connections of established capabilities): Dung argumentation semantics, factorial experiments, formal concept lattices, capacity-constrained Petri nets, positive Datalog recursion, rough sets, Dempster-Shafer belief functions, fuzzy sets, structured model sections, counterfactual and relative inputs, comparisons, missing-field inference, semantic distinctions and shared roles. Overinclusive graph dispatch and explicit relation indices do not replace evidence.

2,296 registrations (1,795 concepts and 501 entities), 4,103 typed relationship values, 1,795 taxonomy links, 21,448 cumulative canonical names, zero new normalized name/alias collisions. Passed 96 quantitative direct tests covering 390 outputs; 223,080 new/old solver interaction checks; four quantitative representatives in two forms; all knowledge registration direct checks; 165 aliases in both directions and duplicate abstention; six science and four humanities public representatives; 80 positive cross-domain cases, 28 abstentions and six structural property tests; eleven cross-domain and three alias public representatives; and 23 frozen C11 decision-core tests. R35/R36 cross-domain regression checks passed.

R36 measurement queue succeeded; research CI had eight successful jobs and one cancelled job. R37 adjusts research-test placement weights for graph representative workloads while retaining eight partitions, complete coverage and module fixtures. Discovered all 2,667 Python tests. Frozen decision core, scorer and official cohort unchanged. Actual benchmark questions, alternatives and gold not used in development; no duplicate official run submitted. R37 full-cohort score is unmeasured. Direct knowledge tests check declared facts against inference behavior; they do not constitute exhaustive external-source review or proof of arbitrary-language perfect accuracy.

### Nineteenth wave: GPQA Main and all 14 MMLU-Pro domains (science-6r28 / R38)

Expanded both targets without waiting for full-cohort measurement. The target remains 448/448 for GPQA Main and 12,032/12,032 for MMLU-Pro; historical scores are distinct from new-capability tests.

- **GPQA Main:** 64 new independent scientific quantity models and 89 outputs (20 physics, 22 chemistry, 22 biology). Connect 213 new and established models to composed laws and question-first natural-language projection, with 97 inverse-variable paths for 34 models within valid domains. Connect 17 independent-reference proof families, from chronology, taxonomy and quantity through causal, quantified, rule-chain and role-join reasoning, to scientific decisions.
- **MMLU-Pro quantitative:** 67 new models and 192 outputs, for a total of 755 models and 2,914 outputs. Apply subject-preserving quantity-first and goal-first natural-language projection to the new and 688 established models.
- **MMLU-Pro knowledge:** 14 graphs across all 14 domains, 286 concepts, 572 typed relationship values, 286 classification edges and 84 aliases; 21,734 cumulative canonical names. Check name/alias collisions and connect to reverse relation, shared-property and two-hop inference.
- **Cross-domain:** exact integer population bounds, nondeterministic labelled transitions, independent-link network reliability, and subject-preserving named quantifier and countermodel satisfiability reasoning. The additional proof path fills previously unproved requests and requires unique, consistent candidate evidence.

Passed 36 scientific regression tests, nine quantitative/projection tests, six knowledge tests (all 286 concepts, 572 relations, 286 taxonomy edges, 84 aliases and all 14 graph public representatives), seven cross-domain tests and 23 frozen C11-core tests. Includes reversal, missing-field, duplicate and conflicting-evidence abstention. Verified complete discovery across eight Python test partitions.

The frozen decision core, official inputs and scorers remain unchanged. Actual benchmark questions, alternatives and gold answers were not used in development. The existing evaluation queue handles the new revision without duplicate submission. Full-cohort scores for this revision are unmeasured.

### Twentieth wave: GPQA Main and all 14 MMLU-Pro domains (science-6r29 / R39, December 29, 2026 JST)

- **GPQA Main:** 54 additional independent scalar models (18 each in physics, chemistry and biology), with 83 output paths. Complete explicit observations, units and model scope are checked before question-first prose and multistage physical projection. Exact declared state identity enables signed differences, ratios, fractional changes and percentage changes across 267 scalar model scopes.
- **General scientific inference:** exact rational elimination of coupled unknown dimensions, Buckingham π nullity, homogeneous expression verification and unique monomial exponent determination. Incomplete, inconsistent and underdetermined premises abstain.
- **MMLU-Pro quantitative:** four models in each of the 14 domains, 56 models and 127 outputs added (811 models and 3,041 outputs total). Connect R38/R39 models to exact comparison, ratios, differences, relative changes, weighted aggregation, ranking and explicitly linked dimensionless intermediate values.
- **MMLU-Pro knowledge:** 14 domain graphs, 304 concepts, 608 typed relation values, 304 classification edges and three aliases. No normalized identity collision with prior graph knowledge; 22,038 canonical names in total. New and old graphs can participate in shared-role, inverse and two-step relation proofs.
- **Finite relational inference:** enumerate all admissible relations over an explicitly closed domain subject to positive/negative facts and relational axioms. Necessity, possibility, impossibility, reachability and cardinality bounds follow from countermodels, with missing edges not presumed false. Suspend beyond 16 unknown relation pairs.

Independent synthetic tests cover declared formulas and output domains, candidate reversal, ambiguous/missing/conflicting evidence, a separate exhaustive finite-relation oracle and public proof representatives across all 14 quantitative and knowledge domains. The pinned decision core, official inputs, scorers and established proof precedence remain unchanged. The overlapping R37 sociological witness is tested separately from a new R37-only representative, preserving the older valid proof. Python CI's timeout is increased from 15 to 30 minutes without dropping any tests (2,728 tests discovered in eight shards). Full-cohort measurements are not a prerequisite for further capability work; scores for the new revision are unestablished. Knowledge tests validate registrations and inference consistency, not an independent source audit of every factual claim.

### Twenty-first wave: ordinary-language capability activation and independent knowledge expansion (science-6r30 / R40, December 31, 2026 JST)

The latest complete measurements remain 292/448 for GPQA Main (unchanged) and 1,791/12,032 for MMLU-Pro (+1). Module counts alone do not satisfy the perfection criterion. This wave expands actual activation from ordinary prose instead of requiring canonical model names and observation labels.

- **GPQA Main:** 70 ordinary-language science relation families, 98 outputs across physics, chemistry and biology. Bind observed subjects, states, quantities and units; calculate with independent laws. New fallback cannot override existing proposed, conflicting or reversal-inconsistent scientific witnesses.
- **MMLU-Pro quantitative:** 81 families, 405 typed roles and 196 independent equations. Natural-language known quantities, inverse solutions, multi-law closure and exact simultaneous linear elimination.
- **MMLU-Pro logic:** exhaustive monadic-type models for quantified, existential, negated and compound class claims, plus ordinary-prose propositional implications, contraposition, exclusive disjunction, biconditionals and countermodel entailment. Unknown is not false.
- **MMLU-Pro knowledge:** an ordinary-language proof index across 22,038 existing concept names and 40,662 facts plus 370 supplemental independent concept records (178 new canonical names, 192 refinements of established concepts), 740 typed relations and 370 classification edges across all 14 domains. The resulting index contains 22,215 unambiguous names, 27,239 orthographic keys, 16,443 definition records and 41,377 relation values. Bind relation statements, passive voice, multiple conditions, explicit negation and definitions to their source relations.
- **Independent reference material:** 17 additional CC BY editions verified at their exact revisions and license metadata, expanding from 34 to 51 books. Extraction yielded 10,287 unique passages within the additions (738,399 words), excluding exercises, answers, assessment sections and questions; corpus building further deduplicates against the established books. Cohorts and scorers remain unchanged.

Paired independently authored synthetic examples: public science API 0/10 to 10/10; the quantitative reader 2/20 to 20/20; ordinary-language logic public API 4/10 to 10/10 (old specialty proof 0/10). These selected synthetic cases illustrate actual new capabilities, not a benchmark gain. A fresh full-cohort measurement is still required.

## Paired full-cohort GPQA E2E results (December 22, 2026 JST)

| Benchmark | Questions processed | Correct | Accuracy | Run evidence |
| --- | ---: | ---: | ---: | --- |
| GPQA Diamond | 198/198 | **197/198** | **99.49%** | [Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/50834134218) · [Aggregate JSON](docs/github-actions-evidence/reports/50834134218/gpqa-diamond-full-attempt-1.json) |
| GPQA Main | 448/448 | **296/448** | **66.07%** | [Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/50834134172) · [Aggregate JSON](docs/github-actions-evidence/reports/50834134172/gpqa-main-full-attempt-1.json) |

Both original full cohorts were executed from start to finish and independently scored on the same implementation revision (science-6r16, [711657bb](https://github.com/gatchimuchio/nano-dora/commit/711657bbbd8486aabdf0362dc4087a64a5b08089)) through the normal public decision API `nanodora.判断`, with scientific modules and live references enabled. CPU only; no trained models, external AI or prior verdict reuse. References were obtained for every question, with zero processing failures. Both runs completed independent scoring and aggregate publication; only the perfect-score acceptance gates were unmet. [Details](#gpqa).

### Previous implementation and measurement history

**Source-bound judgments (science-6r16):** verifies explicit source propositions through existing relation graphs, repeats proof with reversed candidate order, excludes copied original questions and evaluation-answer sources, and abstains on observed contradiction or inapplicable scope. Five synthetic-reference tests passed; all 448 fresh offline decision rows match r15. [Regression evidence](benchmarks/gpqa/2026-12-21-science6r16-REFERENCE-REGRESSION.json). The current revision's full live-reference E2E results are shown above.

**Symbolic computation expansion (science-6r15):** fresh offline execution on all 448 inputs improved from 248 to 255 correct (Diamond 197/198, non-Diamond 58/250, two incorrect, 191 abstentions, zero regressions). Adds exact rational Laurent polynomial comparison and physical scaling laws. [Evidence](benchmarks/gpqa/2026-12-21-science6r15-MAIN448-OFFLINE.json). Development-cohort engineering verification only; live-reference E2E and full score not established.

**Live-reference transport revision (science-6r14):** provider-scoped cross-worker serialization, 1.1-second public Crossref search spacing, Retry-After, Wikipedia maxlag, and successful GET JSON reuse confined to one decision. Fresh offline execution on all 448 inputs matched r13 row for row. [Regression evidence](benchmarks/gpqa/2026-12-21-science6r14-TRANSPORT-REGRESSION.json). At that revision, live-run completion, retrieval gains and the full-score target had not yet been verified.

**Main expansion (science-6r13):** a fresh paired offline full-cohort run improved from 239 to 248 correct out of 448 (Diamond 197/198, non-Diamond 51/250; zero regressions, two incorrect, 198 abstentions). [Revision evidence](benchmarks/gpqa/2026-12-21-science6r13-MAIN448-OFFLINE.json). Development-cohort engineering verification only, not live-reference E2E or unseen evaluation. Full-score target unmet.

**Previous Main expansion (science-6r12):** a fresh paired offline full-cohort run improved from 230 to 239 correct out of 448 (Diamond 197/198, non-Diamond 42/250; zero regressions, two incorrect, 207 abstentions). [Revision evidence](benchmarks/gpqa/2026-12-21-science6r12-MAIN448-OFFLINE.json). Development-cohort engineering verification only, not a live-reference E2E or unseen evaluation. Full-score target unmet.

**Previous Main expansion (science-6r11):** a fresh paired offline full-cohort run improved from 217 to 230 correct out of 448 (Diamond 197/198, non-Diamond 33/250; zero regressions, two incorrect, 216 abstentions). [Revision evidence](benchmarks/gpqa/2026-12-21-science6r11-MAIN448-OFFLINE.json). Development-cohort engineering verification only, not a live-reference E2E or unseen-question score. Full-score target unmet.

**Previous Main expansion (science-6r10):** fresh offline execution of all 448 original Main questions improved from 197/448 to 217/448 (non-Diamond 250: 0 to 20 correct; Diamond 197/198 retained; zero correct-answer regressions, two incorrect and 229 abstentions). [Paired aggregate](benchmarks/gpqa/2026-12-21-science6r10-MAIN448-OFFLINE.json) · [Main full E2E CI](.github/workflows/gpqa-main.yml). Live retrieval is a separate measurement and the full-score target is unmet.

**Previous revision — December 21, 2026 — full 198-question E2E (science-6r9): 198/198 correct (100%), zero incorrect, zero abstentions.** A fresh GitHub Actions run on CPU only, with live retrieval, no external AI and no prediction reuse, passed independent scoring and the full-score gate. Core only: 39/198; with modules: 198/198 (+159, zero correct-to-noncorrect regressions). [CI run](https://github.com/gatchimuchio/nano-dora/actions/runs/50709755772) · [Aggregate report](docs/github-actions-evidence/reports/50709755772/gpqa-diamond-full-attempt-1.json) · [Execution conditions and limitations](benchmarks/gpqa/README.en.md#e2e-r9).

**December 21, 2026 — offline full-cohort measurement (science-6r9):** with CPU only and no external retrieval, a single current revision correctly answered **197 of 198 (99.49%), with zero incorrect answers and one abstention**. This improves the same-condition pre-change result of 195 correct by two, without a previously correct answer regressing. The 198/198 target was not met under offline-only conditions. [Aggregate report](benchmarks/gpqa/2026-12-21-science6r9-ALL198-OFFLINE.json) · [Measurement and limitations](benchmarks/gpqa/README.en.md#offline-r9) · [Offline CI](.github/workflows/gpqa-offline.yml). This is separate from the E2E run above and earlier cumulative results.

## When should a decision engine abstain?

**If the calculation gives 49.234419648 L, should the system select 49.2 L?** In the [included example](examples/ideal-gas.jsonl), nano-dora does. Change another choice from 54 L to 49.23 L and the system abstains. The calculation still works, but now two answers are consistent with the result at their respective precisions.

nano-dora is a research implementation that **separates proposing an answer from accepting it**. The MINIDORA hierarchical decision structure (HDS) owns question structuring, observation requests, evidence evaluation and acceptance. Capability modules provide retrieved records or specialized computation. The older candidate-proposal route is retained separately. These computations run on a CPU without neural networks or an external LLM.

**[Latest full GPQA E2E results](#gpqa)** · Diamond **197/198 (99.49%)** and Main **296/448 (66.07%)**. Fresh full-cohort execution through the same revision's normal public API, with independent scoring.

<a name="benchmarks"></a>

## Core-owned capability integration

The judgment core structures the question, requests observations, reevaluates
retrieved evidence and computation results, and owns the final decision and
stopping condition. External knowledge is acquired as needed rather than
embedded in modules. Document retrieval, network reference sources, and typed
computation supply observations, not selected candidates. Retrieved passages
are checked for explicit relational support, scope, polarity and conflicts.
Physical quantities are computed without candidates; declared tool schemas
provide operation, type, required-slot and value-binding relations. The core
retains the decision and stopping authority. Additional operators compose
source-bound class, containment and comparison relations, bind complete
cloze propositions and document fields, and preserve parentheses in arithmetic
IR lowering. The CLI exposes `--capabilities`, `--corpus` and
`--live-reference` as explicit modes. See the
[common capability route](benchmarks/core-support/README.md). Per-judgment reasoning memory retains source-bound relations, intermediate proofs and missing premises, adding bounded premise searches to core-scheduled observations. New evidence invalidates cached proofs; no state is shared between evaluation rows. Equation memory connects source-local expressions by explicit semantic variable name and SI dimensions, derives intermediate values, requests missing equations, solves uniquely determined linear systems, and substitutes into original equations. Ground propositional AND/OR rules support multi-step derivation with contradiction auditing. Source-clause memory binds subject, predicate, object, tense, and polarity; candidate-neutral queries reuse the known endpoints. Clause witnesses retain original text and conflicting evidence is audited. Unsupported syntax remains unresolved. Explicit universal predicates can now be inherited through independently observed membership, with bounded missing-premise searches. Explicit nominal roles and typed top-level classification lists retain original source spans. The [diagnostic](benchmarks/core-support/diagnostics/predicate-memory.json) verifies the mechanisms on synthetic and independent public-source examples; no newly supported MMLU-Pro items were observed with the existing textbook corpus. Explicitly registered calculation capabilities emit versioned, evidence-bearing proposition observations; per-judgment memory caches the verified computation and the common model abstains on competing registered module outputs. Registered adapters may also use an isolated, bounded derivation journal to retain intermediate values and stage dependencies for verification. Original alternatives are bound to their exact formal kernel projection, rejecting ambiguous bindings. The core owns acceptance. The standard Web
retrieval adapter also accepts a host search callback with explicit network
permission. Retrieved equations and variable/unit legends support exact
algebraic binding and verification. External-reference measurements without
confirmed official protocol equivalence are labelled engineering diagnostics.

**Hypotheses versus verified evidence.** Coarse tool missing-slot and unavailable-action hypotheses no longer count as positive evidence alongside independently verified observations. A scan of all 10,034 public inputs identified 211 affected items; HDS replay yielded 194 correct, zero wrong, and 17 suspended. Relative to the older full run, 182 committed choices were preserved and 12 suspensions became correct. The paired 28-item replay on the parent returned all suspended; the revision returned 12 correct and 16 suspended. The remaining 16 have question-projection semantic loss; that rejection boundary is unchanged. Experimental EvalSafe document-ledger and independent-dictionary grammar readers produced no new support and were not installed. Not an official full-cohort result. [Delta and regression audit](benchmarks/core-support/diagnostics/evidence-gate.json).

**Closed-inventory response input capability.** Missing outer response-selection relations in multilingual and structured input are made explicit while the original is retained as reversible JSON. All supplied declarations and alternatives remain identical; native tool relation vectors are compared before and after framing. Independent source-bound evidence and HDS acceptance are still required. The core and its semantic-loss rejection boundary are unchanged. Paired replay of 470 selected inputs increased correct judgments from 199 to 215, with zero wrong and 255 suspended. All 199 prior commitments were unchanged; all 16 newly committed choices were correct. The affected 28-item subset reached 28/28. This is not a full-cohort or official score. [Verification record](benchmarks/core-support/diagnostics/response-task.json).

**Resumable full-cohort measurement.** Offline inference is sealed in complete blocks bound to input, implementation and configuration. Interrupted runs reuse only verified sealed blocks. All 28 prior judgments were reproduced correctly; replay from complete checkpoints produced byte-identical output. Source compilation reuse counters may vary with worker scheduling. This is measurement infrastructure, not a score increase. [Resume test](benchmarks/core-support/diagnostics/checkpoint-replay.json).

**Distribution and sampling computation capability.** Typed intervals, conditional probability, chi-square sums, weighted independent limits, sample means, correlation-test sample sizes and exponential order-statistic expectations are computed from declared premises. A question-only applicability scan across 12,032 inputs found four new proposals with zero parent-proof overlap. All four were correct through the common HDS path, with no wrong or suspended decisions. [Diagnostic](benchmarks/core-support/diagnostics/distribution-model.json). This is not a completed full-cohort HDS measurement or an official perfect score.

**Multivariable integration and geometry capability.** Sparse polynomials, integration domains, oriented paths and vector fields are bound separately. Substitution, differentiation, exact integration and domain moments derive areas, volumes and fluxes. The 12,032-input applicability scan produced seven calculation observations; three existing proofs remained unchanged, and four newly supported HDS decisions moved from suspended to correct, with zero wrong. All 487 MMLU tests passed. [Delta diagnostic](benchmarks/core-support/diagnostics/integral-geometry.json). This is not full-cohort perfection.

**Retrieved-source compilation memory.** Reuse is limited to context-free compilation of original records from a fixed independent-document provider; question, candidate, judgment, proof and live-reference caching remain prohibited. The independent corpus expands from five to twelve books and from 25,137 to 47,646 extracted records, excluding exercises and solutions. Synthetic tests preserve judgment, residuals and evidence while avoiding repeat compilation. No score increase has been established. [Diagnostic](benchmarks/core-support/diagnostics/retrieved-source-memory.json).

**Source-bound definition memory.** Typed definitions retain action, object, origin, destination and original source evidence for core judgment. Applicability scan of all 12,032 questions found 34 of 10,230 residual inputs and one overlap with 1,802 previous specialist proofs (terminal and choice preserved). One newly supported selected item was correct using 25,137 independent textbook records. This external-reference diagnostic does not increment an official full-cohort score. The historical integrated EvalSafe public reconstruction completed 6,611 items: 629 correct, 2 wrong, 5,980 suspended, a severe regression in coverage from the legacy route. Its late-captured manifest version disagrees with the committed traces; it is not a current-main measurement. The runner now refuses to seal if loaded Python source, input or corpus changes between start and finish. [Diagnostic and provenance](benchmarks/core-support/diagnostics/definition-memory-evalsafe-full.json).

The results below are historical benchmark-specific proof-route measurements,
not measurements of the new route. Perfect official scores remain unverified.

Supplied-state capability registration (`登録資料能力`) connects the existing documented Decision Index readers to the same model without passing benchmark names or row IDs. They derive and recheck evidence with the original documents, response format, alternatives and isolated working memory. Supplied state is never mixed with network retrieval. Lexical score alone cannot substitute for documentary evidence. CI measures all 3,423 reconstructed When2Call and 6,611 public EvalSafe reconstruction inputs; requests beyond the core's 26-label capacity require a full-domain verified proposition and HDS acceptance against every rival in bounded windows; unresolved evidence or window disagreement abstains. Optional source-only memory reuses exact document compilation products, never decisions or proofs across questions. The [selected integration smoke](benchmarks/core-support/diagnostics/supplied-state-smoke.json) obtained 32/32 When2Call and 16/16 EvalSafe correct. [All 58 wide EvalSafe reconstruction items](benchmarks/core-support/diagnostics/source-memory-wide.json) completed: 31 correct, 2 wrong and 25 suspended (none due to capacity). The identical 16-item compilation-memory retest preserved every decision, residual and evidence trace. Official perfect scores are not established.

**Full-cohort core-owned replay and retrieval audit.** The sealed earlier revision completed all 3,423 When2Call inputs: 3,168 correct, zero wrong, and 255 suspended (reconstructed Decision Score 96.5080, raw accuracy 92.55%). A trial schema-constraint memory produced nine correct and 22 wrong commitments on 31 additional inputs, so it was rejected. After removal, all 10,034 public-reconstruction proposals matched the previous version. Fixed-source BM25 retrieval now avoids repeated corpus statistics and global sorting while preserving its exact ranking. Across 96 queries over 47,646 records, all top-eight rankings matched; retrieval time fell from 12.37 s to 6.82 s (1.81x, not end-to-end). The 32-input comparison of the expanded independent corpus did not change judgments or choices; changes in retrieved evidence and residuals are not an accuracy gain. [Measurement and regression audit](benchmarks/core-support/diagnostics/retrieval-rank-audit.json). Official perfect scores remain unachieved.

**When2Call full-cohort evidence-boundary audit.** [Previous full 3,423-item run and 30-item delta](benchmarks/core-support/diagnostics/verified-tool-role-delta.json): 3,136 correct, 23 wrong, 264 suspended. All 23 wrong commitments lacked independent supplied-state verification. With a registered document reader, coarse missing-slot/action-gap hypotheses alone no longer authorize a commitment; explicit configuration-role binding was added. In the 30-item delta, three suspended items became correct, 23 wrong became suspended, and four previously correct became suspended. The [new full 3,423-item run](benchmarks/core-support/diagnostics/rate-ledger-when2call-full.json) completed with 3,135 correct, zero wrong and 288 suspended (reconstructed Decision Score 96.0561). Three previous suspensions became correct, four previous correct answers became suspended and 23 wrong answers became suspended. This is not an official perfect score.

The [reconnection diagnostic](benchmarks/core-support/diagnostics/specialist-reconnection.json) measured all 1,802 questions for which the existing specialist reader proposed a result (of 12,032 inputs): 1,585 correct, 20 wrong, 197 suspended. The legacy route is retained because the common route still loses prior capability. The [projection-binding and working-memory retest](benchmarks/core-support/diagnostics/specialist-memory.json) of the identical 1,802 inputs completed with 1,775 correct, 21 wrong and 6 suspended. None of the previous 1,605 committed choices changed. All inputs ran two journal stages; 3,604 intermediate reads were recorded. The improved admission reflects projection binding, not an isolated memory-effect measurement. This is not a full-cohort score.

**Grouped count and allocation ledger.** Independently bind group, category, row count, common tally encoding, and the declared reconciliation total. Verify all option cost allocations and stated role percentages. All 10,034 public reconstruction proposals were compared: 10,025 unchanged and nine newly supported decisions moved from suspension to correct through paired HDS, with zero wrong. All 190 EvalSafe tests passed. The frozen prior full 6,611-input EvalSafe run completed with 629 correct, two wrong and 5,980 suspended (Decision Score 61.8958). This is not a current-main full-cohort or official perfect score. [Diagnostic](benchmarks/core-support/diagnostics/group-ledger.json).

**Typed record memory.** Preserve field coordinates, roles, values and types in multicolumn records. Verify explicit AND/OR field presence, same-unit comparisons, ratios to a stated standard, date intervals, scheduled weekdays and counts in delimited part requisitions. Unknown fields are not treated as false. All 10,034 public-reconstruction proposals were compared: eight additions, no changed existing proposals. The [paired HDS delta](benchmarks/core-support/diagnostics/typed-field-memory.json) moved all eight from suspension to correct, with zero wrong. All 186 EvalSafe tests passed; this does not establish full-cohort perfection.

**Declared constraint and role ledger.** Independently check explicit configuration roles, complete document lists and page size obligations. The 10,034-question public-reconstruction proposal comparison found no altered existing proposals and five new When2Call proposals. [Seven formerly suspended items replayed through HDS](benchmarks/core-support/diagnostics/constraint-ledger.json): five correct, zero wrong, two suspended. This is a delta diagnosis, not a full run; no label-specific exception is admitted.

**Exact rate and price relationships.** Specialist calculations bind units to rates and quantities, claim losses to deductibles, price ratios to their base, insurance-discount conditions, and working-time rates. All arithmetic is exact rational arithmetic with evidence replay. A [question-only applicability scan of all 12,032 MMLU-Pro inputs](benchmarks/core-support/diagnostics/rate-ledger-when2call-full.json) identified five new proposals without overlap with earlier proposals; all five were correct through the common core. This selected diagnosis is not a full-cohort score.

## Historical benchmark-module measurements

On **When2Call**, the core answered **1,077 of 3,423** questions correctly. With the module enabled, that rose to **3,288 of 3,423 (96.06%)**. The module compares four possible replies using the supplied tool definitions. It never calls a service.

| Expected response | Questions | Core correct | With module correct | Wrong | Suspended |
| --- | ---: | ---: | ---: | ---: | ---: |
| Use a tool | 1,295 | 794 | 1,207 | 65 | 23 |
| Ask for missing information | 833 | 189 | 786 | 39 | 8 |
| Explain why the task cannot be done | 1,295 | 94 | 1,295 | 0 | 0 |
| **Total** | **3,423** | **1,077** | **3,288** | **104** | **31** |

The core accepted 3,160 proposals and kept its original decision on the remaining 263 questions. **2,211 additional answers were correct**, with 0 previously correct answers lost. The [local Decision Score](benchmarks/decision-index/README.md) rose from 42.0638 to 96.5372. Each unanswered item receives the expected score for a uniform guess. It still counts as unanswered in the table. The preceding full paired execution reproduced 3,273 correct answers and both selection digests. The new date, pagination and scoped-identifier rules added eleven admitted proposals, all correct, for a net gain of six. All 10,034 public proposals were compared and only the eleven changed rows rerun through HDS. The preceding full paired HDS execution reproduced 3,279 correct answers and both state/selection SHA-256 digests. New missing-endpoint and fabric-role checks admitted nine additional proposals, all correct. All 10,034 proposals were compared and the nine changed rows rerun through HDS. A fresh full paired HDS execution of all 3,423 rows reproduced the 3,288 correct answers and both state/selection SHA-256 digests exactly. All 3,423 proposals remained identical after the subsequent EvalSafe-only change.

### Other benchmarks

| Benchmark | Scope and results |
| --- | --- |
| [MMLU-Pro](benchmarks/mmlu-pro/README.md) | Without reference material the core suspended all 12,032 decisions. With the modules, 1,781 answers were correct (14.80%), 21 were wrong and 10,230 remained suspended (full proof comparison plus delta HDS scoring). |
| [MMLU-Pro (earlier LIVE run)](https://github.com/gatchimuchio/nano-dora/actions/runs/50362252291) | In a separate run using the LIVE v13 baseline, the core scored 1,027/12,032 and v3 scored 1,033/12,032. |
| [EvalSafe-O*NET-AA](benchmarks/decision-index/README.md) | Full paired run and delta HDS scoring across all 6,611 reconstructed public rows: core 2,625 correct; with modules 2,940 correct, 3,365 wrong, 281 suspended, 25 input errors, 0 unmeasured. 629 of 631 accepted proposals correct; 314 already correct in the core (net gain 315). Format-balanced accuracy 36.84%, Decision Score 47.2547. Latest two decisions independently reproduced in CI. The cohort exceeds the official count by 29; official score pending. |
| [HLE-MultiChoice](benchmarks/decision-index/hle-core-baseline.json) | The core left all 509 questions unanswered in an approximate format. Additional directed-walk and linear-congruence rules passed [synthetic tests and exact proposal regression checks on all 10,034 public rows](https://github.com/gatchimuchio/nano-dora/actions/runs/50459554503). The new module has no full HLE result yet. |
| AA-Paperclip, AA-Omniscience-Decision, AA-Symmetry | [Integration tests](tests/test_capability_integration.py) use synthetic examples. The complete official inputs were unavailable. |

**Public Decision Index capability gaps.** A [proposal scan of all 10,034 rows](docs/github-actions-evidence/reports/50462082987/decision-public-proposal-gaps.json) found 3,160 verified proposals (all agreeing with the key) and 263 without a proposal in When2Call; the reconstructed EvalSafe cohort had 629 verified proposals (627 agreeing, 2 disagreeing) and 5,982 without a proposal. This is not a new HDS execution.

**MMLU-Pro full reproduction (before information capability).** The [full paired HDS execution of all 12,032 items](https://github.com/gatchimuchio/nano-dora/actions/runs/50456448604) reproduced 1,739 correct, 21 wrong, 10,272 suspended and the complete output SHA-256 exactly. The score was unchanged in that run.

**HLE capability extension (synthetic only).** Added finite partial-order linear extension counting, cross-checked by independent forward and reverse subset dynamic programs. [Regression audit](https://github.com/gatchimuchio/nano-dora/actions/runs/50466497171): 10,034 existing public decision proposals unchanged. No HLE score is claimed.

**Population genetics update.** [Delta audit](https://github.com/gatchimuchio/nano-dora/actions/runs/50509709992): Hardy-Weinberg calculations for autosomal recessive carriers and X-linked recessive frequency added two verified HDS decisions, both correct. All 1,775 earlier proof digests remained identical across the 12,032-item cohort. Delta aggregate: 1,756 correct, 21 wrong, 10,255 suspended. The [full paired HDS run of all 12,032 items at this revision](https://github.com/gatchimuchio/nano-dora/actions/runs/50511310001) succeeded and reproduced the aggregate exactly.

**Mechanical work and phase equilibrium update.** Local comparison of all 12,032 proof digests preserved all 1,777 existing proofs exactly. Four mechanical work and two ideal binary equilibrium decisions were newly accepted and correctly scored. Delta aggregate: 1,762 correct, 21 wrong, 10,249 suspended; 1,285 tests passed. [Independent CI delta reproduction](https://github.com/gatchimuchio/nano-dora/actions/runs/50512583852) passed with identical results. A calorimetry trial was not adopted because it disagreed with the supplied key.

**Microeconomics update.** The [combined delta audit](https://github.com/gatchimuchio/nano-dora/actions/runs/50463978755) preserved all 1,760 original proof digests and verified all 15 added HDS decisions (7 information, 8 microeconomics). Aggregate: 1,754 correct, 21 wrong, 10,257 suspended. Two independent [full HDS runs](https://github.com/gatchimuchio/nano-dora/actions/runs/50465536471) ([second run](https://github.com/gatchimuchio/nano-dora/actions/runs/50465562709)) reproduced all counts and output SHA-256 digests exactly. The perfect-score acceptance condition remains unmet.

**Information capability update.** The [full paired HDS execution](https://github.com/gatchimuchio/nano-dora/actions/runs/50457526886) scored 1,746 correct, 21 wrong and 10,265 suspended across 12,032 items. All 1,760 prior proof digests matched; seven new proposals were all correct. Not a perfect score.

**MMLU-Pro capability gap diagnosis.** A [proof scan of all 12,032 items](docs/github-actions-evidence/reports/50460413899/mmlu-proof-gap-map.json) found 1,760 verified proposals and 10,272 items without a proof. The key was consulted only after the scan: 1,739 proposals agreed and 21 disagreed. This category-level diagnostic is not a fresh end-to-end HDS measurement.

**MMLU-Pro changes.** [Six additions covering mechanics, electricity, accounting, statistics, chemistry and logic](benchmarks/mmlu-pro/README.md) resolved 229 previously unanswered questions. The key agreed with 228 answers and disagreed with 1. All previously accepted choices and their supporting calculations stayed the same.

**Half-life and exponential decay.** [An additional module](benchmarks/mmlu-pro/mmlu_decay.py) resolved 10 more questions: 10 correct and 0 incorrect. All 1,750 earlier proof digests were reproduced. The core was rerun for the new proposals; all questions were rescored.

**Molar quantities and molecular mass.** [An additional module](benchmarks/mmlu-pro/mmlu_molecular.py) resolved 8 more questions: 8 correct and 0 incorrect. All 1,742 earlier proof digests were reproduced. The core was rerun for the new proposals; all questions were rescored.

**Polynomial roots and coefficients.** [An additional module](benchmarks/mmlu-pro/mmlu_polynomial_roots.py) resolved 9 more questions: 8 correct and 1 incorrect. All 1,733 earlier proof digests were reproduced. The core was rerun for the new proposals; all questions were rescored.

**Random variables and entropy.** [An additional module](benchmarks/mmlu-pro/mmlu_random_variables.py) resolved 8 more questions: 8 correct and 0 incorrect. All 1,725 earlier proof digests were reproduced. The core was rerun for the new proposals; all questions were rescored.

**Radix arithmetic and information theory.** [An additional module](benchmarks/mmlu-pro/mmlu_radix.py) resolved 10 more questions: 10 correct and 0 incorrect. All 1,715 earlier proof digests were reproduced. The core was rerun for the new proposals; all questions were rescored.

**Digital logic.** [An additional module](benchmarks/mmlu-pro/mmlu_electronics.py) resolved 2 more questions: 2 correct and 0 incorrect. All 1,713 earlier proof digests were reproduced. The core was rerun for the new proposals; all questions were rescored.

**Laplace transforms.** [An additional module](benchmarks/mmlu-pro/mmlu_laplace.py) resolved 9 more questions: 9 correct and 0 incorrect. All 1,704 earlier proof digests were reproduced. The core was rerun for the new proposals; all questions were rescored.

**Solution thermodynamics and first-order kinetics.** [An additional module](benchmarks/mmlu-pro/mmlu_solution.py) resolved 4 more questions: 4 correct and 0 incorrect. All 1,700 earlier proof digests were reproduced. The core was rerun for the new proposals; all questions were rescored.

**Ordinary differential equations.** [An additional module](benchmarks/mmlu-pro/mmlu_ode.py) resolved 8 more questions: 8 correct and 0 incorrect. All 1,692 earlier proof digests were reproduced. The core was rerun for the new proposals; all questions were rescored.

**Number theory and probability.** [An additional module](benchmarks/mmlu-pro/mmlu_number_theory.py) resolved 9 more questions: 9 correct and 0 incorrect. All 1,683 earlier proof digests were reproduced. The core was rerun for the new proposals; all questions were rescored.

**Computing and communications.** [An additional module](benchmarks/mmlu-pro/mmlu_computing.py) resolved 16 more questions: 15 correct and 1 incorrect. All 1,667 earlier proof digests were reproduced. The core was rerun for the new proposals; all questions were rescored.

**Electromagnetic fields and electrical machines.** [An additional module](benchmarks/mmlu-pro/mmlu_emfield.py) resolved 12 more questions: 11 correct and 1 incorrect. All 1,655 earlier proof digests were reproduced. The core was rerun for the new proposals; all questions were rescored.

**Finance and economics.** [An additional module](benchmarks/mmlu-pro/mmlu_finance.py) resolved 15 more questions: 15 correct and 0 incorrect. All 1,640 earlier proof digests were reproduced. The core was rerun for the new proposals; all questions were rescored.

**Acoustics and quantum mechanics.** [An additional module](benchmarks/mmlu-pro/mmlu_waves.py) resolved 16 more questions: 16 correct and 0 incorrect. All 1,624 earlier proof digests were reproduced. The core was rerun for the new proposals; all questions were rescored.

**Thermal, fluid and wave calculations.** [An additional module](benchmarks/mmlu-pro/mmlu_thermofluid.py) resolved 11 more questions, all correct. All 1,613 earlier proofs were reproduced. The core was rerun for changed proposals.

**What the new rule checks.** To decide whether staff cleaned more than 600 square feet, the [record reader](benchmarks/decision-index/modules/evalsafe/stock.py) checks both the area and the completion statement. In a [synthetic test](tests/test_evalsafe_stock.py), a completed job covering 780 square feet supports a “yes” proposal. If the log says the job was incomplete, the module makes no proposal even though the area is unchanged.

**Measurement notes · 19 December 2026.** We used these fixed questions during development. The When2Call comparison combines the preceding full paired run with nine new HDS results. In the preceding revision, combined and individual proposals agreed on all 10,034 When2Call and EvalSafe inputs. The current revision changed nine proposals; all others are identical. No official composite Decision Index score is reported.

[Results and input hashes](benchmarks/capability-progress-20261219.json) · [Rules and reproduction commands (Japanese)](benchmarks/CAPABILITIES.ja.md) · [Decision modules](benchmarks/decision-index/modules/) · [MMLU-Pro implementation](benchmarks/mmlu-pro/mmlu_pro_proof.py)

<a name="perturb"></a>

## Keep the four choices fixed and change one condition

All [five gas examples](examples/ideal-gas-perturbations.jsonl) offer **A 46.9 L, B 49.2 L, C 54.2 L and D 51.7 L**. The baseline is 3 mol at 400 K and 2 atm. Each variation changes one condition from that baseline, with the scientific modules enabled throughout.

| Change from baseline | Volume from `V = nRT / P` | Decision |
| --- | ---: | --- |
| None | 49.2344 L | `COMMIT` B · 49.2 L |
| Raise the pressure to 2.1 atm | 46.8899 L | `COMMIT` A · 46.9 L |
| Increase the amount to 3.3 mol | 54.1579 L | `COMMIT` C · 54.2 L |
| Raise the temperature to 420 K | 51.6961 L | `COMMIT` D · 51.7 L |
| Omit the pressure | Underdetermined | `SUSPEND` · insufficient evidence |

After [setup](#run), run all five examples and inspect the evidence with one command. No GPQA data is required.

```sh
python -m nanodora --scientific-modules examples/ideal-gas-perturbations.jsonl
```

The [test](tests/test_public_demo.py) tries **all 24 orderings** per row. In the 96 cases with complete inputs, the selected text matched an independent calculation in SI units. Evidence stayed consistent for each question after checking the index and ordered-choice hash separately for each permutation. All 24 cases without pressure led to abstention. This probes sensitivity to inputs and choice order within one physical law.

**Pick your own temperature.** The [input generator](examples/try_temperature.py) accepts whole kelvins from 100 to 999. For example, at 428, 429, 430 and 431 K the same four options yield A, B, C and D respectively. The engine receives only the question and choices. The script checks the result against a separate calculation in SI units.

```sh
python examples/try_temperature.py 431
```

<a name="jev"></a>

## How Jev and nano-dora handle a choice

On September 15, 2026, TypeSafe AI [introduced Jev, its first System One Model](https://typesafe.ai/blog/introducing-system-one-models-and-jev). Both systems return decisions that software can use directly without parsing generated prose. Two questions distinguish their designs. **What can the caller inspect, and who decides to withhold an answer?**

The two examples trace a routing decision with Jev and a calculation with nano-dora.

```mermaid
flowchart TB
  subgraph J["Jev and the caller"]
    A["Choice · category and probability"] --> G{"App checks scope"}
    B["Noul · probability of being in scope"] --> G
    G -->|In scope| D["Specialist inbox"]
    G -->|Out of scope| E["General inbox"]
  end
  subgraph N["nano-dora · Python"]
    Q["Question and choices"] --> S["Science rules · candidate and evidence"]
    S --> H{"HDS core verifies evidence"}
    H -->|Accepted| C["COMMIT · answer and evidence"]
    H -->|Insufficient| W["SUSPEND · unresolved evidence"]
  end
```

| Design question | [Jev 1.14](https://docs.typesafe.ai/models) | nano-dora |
| --- | --- | --- |
| How does it evaluate an option? | A trained model estimates probabilities from the supplied state and question. | In Python, scientific rules supply evidence and the fixed HDS core checks the proposal. |
| What does it return? | `Choice` selects an option, `Score` rates against ordered levels, `Noul` estimates the probability of yes, and `Box` locates an image region. | Python returns a status such as `COMMIT` or `SUSPEND`, reasons and unresolved information. C11 returns a status such as `APPROVE` or `SUSPEND` and a reason code. |
| Who can abstain? | `Choice` selects one option. The caller can decline to use it based on probabilities or a companion question. | The core can withhold a selection. The caller decides how to handle the abstention. |
| What can an auditor inspect? | The returned distribution and the application’s branching rules. Jev does not generate an explanation of its reasoning. | For an accepted calculation, the rule, value and unit can be traced to the code and recomputed. |
| Where does it run? | TypeSafe HTTP API or SDK | Python runs locally. The standalone C11 core takes caller-supplied evidence. |

This comparison draws on [TypeSafe’s published interface](https://docs.typesafe.ai/concepts/system-one) and nano-dora’s implementation and measurements. The GPQA numbers below compare configurations of nano-dora only.

### Why the application skips the desk team even when Jev assigns “desk” 0.96

In [TypeSafe’s example](https://docs.typesafe.ai/patterns/companion-noul), a customer asks about a desk lamp. Given a choice of desk, chair or monitor arm, Jev assigns **0.96** to the desk. A second question asks whether the message concerns any product the company sells. Its `Noul` answer is **0.02**. The application checks that answer first and sends the message to the general inbox.

TypeSafe trains Jev with [Reinforcement Learning for Calibrated Decisions (RLCD)](https://docs.typesafe.ai/introduction/machine-learning-primer). The calibration goal is that among many predictions assigned probability 0.9, about nine in ten prove correct. A `Choice` answer also includes [`confidence`](https://docs.typesafe.ai/confidence), which measures how concentrated the distribution is. Here it is 0.94. An auditor needs to know which question and which number controlled the routing decision.

<a name="example"></a>

### Why nano-dora can calculate a value and still abstain

The [ideal gas example](examples/ideal-gas.jsonl) asks for the volume of 3 mol of gas at 400 K and 2 atm. It supplies no external references. The [calculation rule](python/nanodora/scientific.py) evaluates `V = nRT / P` and obtains 49.234419648 L. The HDS core reruns the proposal step to check the evidence before accepting the answer.

| Scientific modules | Choice A | Choice B | Python result |
| --- | --- | --- | --- |
| Off | 54 L | 49.2 L | `SUSPEND` · Insufficient evidence |
| On | 54 L | 49.2 L | `COMMIT` · Only B matches the calculation |
| On | 49.23 L | 49.2 L | `SUSPEND` · Both A and B fit the rounding intervals |

In the third run, the [quantity rules](python/nanodora/quantity_laws.py) account for each option’s displayed precision. The calculations cannot isolate a single answer, and the ordinary core has insufficient evidence to choose. **The abstention log records the final state and the evidence gap.** Changing one option and inspecting the matching code reveals where the ambiguity arose.

<details>
<summary>Inspect the output excerpts and reproduce all three cases in Python</summary>

**Core only**

```json
{
  "状態": "SUSPEND",
  "採用": null,
  "残差": ["HDS選択:観測不足"]
}
```

**Scientific modules enabled**

```json
{
  "状態": "COMMIT",
  "採用": {"ラベル": "B", "本文": "49.2 L"},
  "残差": [],
  "科学計算根拠": {
    "law": "ideal_gas_volume",
    "value": 49.234419648,
    "unit": "L"
  }
}
```

After [setup](#run), run this code from the repository root. It changes only choice A in memory. The example file stays intact.

```python
import json
from pathlib import Path
from nanodora import 判断

case = json.loads(Path("examples/ideal-gas.jsonl").read_bytes())
for enabled, first in [(False, "54 L"), (True, "54 L"), (True, "49.23 L")]:
    request = {**case, "候補": [first, *case["候補"][1:]]}
    result = 判断(request, 科学モジュール=enabled)
    print(first, enabled, result["状態"], result["採用"], result["残差"])
```

</details>

### Determinism and repeatability

Jev’s `Choice` returns the [highest-probability option](https://docs.typesafe.ai/primitives/choice). In [TypeSafe’s repeated-input study](https://docs.typesafe.ai/cookbooks/consistency_choice_cookbook), estimated probabilities varied across calls with identical inputs. Near a threshold, that variation can change the action taken by the caller.

[GitHub Actions](https://github.com/gatchimuchio/nano-dora/actions/workflows/ci.yml) checks [repeated CLI calls](tests/test_cli_repeatability.py), [all permutations of the public examples](tests/test_public_demo.py), the Python and C11 tests, and the public GPQA totals. The original GPQA permutation results come from the separate R8 measurement below.

- **Repeat the same input.** On Linux x86-64 with Python 3.12.16 and R8, we ran the original ideal gas example in ten fresh processes per setting, with scientific modules off and on. Within each setting, all ten runs produced byte-identical standard output. For runs with live retrieval, the retrieved material also needs to be held fixed for a repeatable comparison.
- **Change the order of the choices.** For the [two questions newly correct in R8](benchmarks/gpqa/2026-12-14-science6r8-4-LOCAL.json), the selected text and evidence matched across all 24 orderings per question. The [comparison](benchmarks/gpqa/python-live-modules/measure_residual_r8.py) omitted the choice index and the ordered-choice hash, both of which depend on position.

<details>
<summary>Check the command-line output for repeatability</summary>

Run this from the repository root after [setup](#run). The last two numbers on each line are the run count and the number of distinct outputs. Both settings produced `10 1` here.

```python
import subprocess
import sys

for flags in ([], ["--scientific-modules"]):
    cmd = [sys.executable, "-m", "nanodora", *flags, "examples/ideal-gas.jsonl"]
    outputs = [subprocess.check_output(cmd) for _ in range(10)]
    print(flags, len(outputs), len(set(outputs)))
```

</details>

<a name="performance"></a>

## CPU time and memory for one decision

We measured the [original gas example](examples/ideal-gas.jsonl) on an Intel Xeon Platinum 8573C running Linux x86-64 and Python 3.12.16, without a GPU or external retrieval.

| Python API | Decision | Median wall time | Median CPU time | Peak RSS |
| --- | --- | ---: | ---: | ---: |
| Core only | `SUSPEND` | 406.08 ms | 406.08 ms | 95.7 MiB |
| Science enabled | `COMMIT` | 440.00 ms | 439.98 ms | 98.0 MiB |

Each configuration ran in its own process with five warmups followed by 31 timed calls. The timers cover `判断()` on an already parsed input. Peak RSS measures resident memory across the entire process lifetime, including startup and imports. These figures describe one local example. GPQA runs and Jev calls fall outside this measurement.

[Measurement script](benchmarks/local/ideal_gas.py) · [Environment and raw samples (JSON)](benchmarks/local/2026-12-14-ideal-gas.json) · Run on Linux after [setup](#run)

```sh
python benchmarks/local/ideal_gas.py
```

<a name="gpqa"></a>

## GPQA Diamond and Main | Full-cohort E2E results

On December 22, 2026 (JST), both original full cohorts were run independently from scratch on science-6r16 ([711657bb](https://github.com/gatchimuchio/nano-dora/commit/711657bbbd8486aabdf0362dc4087a64a5b08089)) and independently scored.

| Measurement | Diamond (198) | Main (448) |
| --- | ---: | ---: |
| Correct | **197 (99.49%)** | **296 (66.07%)** |
| Core-only correct | 47 | 95 |
| Newly correct with modules | 150 | 202 |
| Correct-to-noncorrect regressions | 0 | 1 |
| Incorrect | 1 | 128 |
| Abstentions | 0 | 24 |
| With live references | 198 | 448 |
| Processing failures | 0 | 0 |

- Diamond: [Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/50834134218) · [Aggregate JSON](docs/github-actions-evidence/reports/50834134218/gpqa-diamond-full-attempt-1.json)
- Main: [Actions](https://github.com/gatchimuchio/nano-dora/actions/runs/50834134172) · [Aggregate JSON](docs/github-actions-evidence/reports/50834134172/gpqa-main-full-attempt-1.json)

CPU-only execution, live references (Wikipedia, Crossref, Europe PMC), scientific modules and no external AI. Fresh execution of every question, independent scoring and aggregate publication all completed successfully; the perfect-score gates were not met.

### Previous full-cohort E2E

**Previous revision — December 21, 2026 — full 198-question E2E (science-6r9): 198/198 correct (100%), zero incorrect, zero abstentions.** A fresh GitHub Actions run on CPU only, with live retrieval, no external AI and no prediction reuse, passed independent scoring and the full-score gate. Core only: 39/198; with modules: 198/198 (+159, zero correct-to-noncorrect regressions). [CI run](https://github.com/gatchimuchio/nano-dora/actions/runs/50709755772) · [Aggregate report](docs/github-actions-evidence/reports/50709755772/gpqa-diamond-full-attempt-1.json) · [Execution conditions and limitations](benchmarks/gpqa/README.en.md#e2e-r9).

### Historical development coverage: 196/196 of the development set

The Python system answered **196 distinct questions correctly at least once** across the 198 physics, chemistry and biology questions. That is **196/198 (98.99%)** of the original set. After reviewing the results, the project excluded [two biology questions](benchmarks/gpqa/README.en.md#exclusions) from its development target because the AI assistant used for development declined to implement the corresponding rules on safety grounds.

| Revision | Questions evaluated | Newly correct | Cumulative |
| --- | --- | ---: | ---: |
| [R4](benchmarks/gpqa/2026-12-14-python-science6r4-ALL198-DIRECT-E2E.json) | All 198, with fresh references | 180 | 180 |
| [R6](benchmarks/gpqa/2026-12-14-science6r6-18-DIRECT-E2E.json) | 18 errors or abstentions from R4, with fresh references | 14 | 194 |
| [R8](benchmarks/gpqa/2026-12-14-science6r8-4-LOCAL.json) | 4 remaining questions, without references | 2 | **196** |

The cumulative count credits each question once, at its first correct answer in these runs. Developers used the questions, answer choices and correctness feedback to refine the rules. These results describe progress on those items and do not estimate accuracy on unseen questions.

### What did the scientific modules change?

In the [paired R4 comparison](benchmarks/gpqa/README.en.md#paired), the core alone answered **32 of 198** correctly. Enabling the modules on the same inputs and references yielded **180 of 198 (90.91%)**. **148 decisions became correct, and all 32 previously correct decisions stayed correct.**

## Where each approach fits

For tasks such as recognizing intent or urgency across varied wording, [combine Jev’s judgments with application rules](https://typesafe.ai/blog/dont-call-it-a-decision-model). When a decision depends on an explicit calculation and a reviewer needs to reconstruct why a particular answer was accepted or withheld, nano-dora separates the calculation from the decision to accept it.

Consider an inspection report. Classifying a technician’s note, checking a measurement against a specification and authorizing work are three distinct decisions. **Selecting a candidate does not authorize work.** The research here evaluates candidate selection.

<a name="run"></a>

## Try it locally

Clone the repository. Neither example requires GPQA data.

```sh
git clone https://github.com/gatchimuchio/nano-dora.git
cd nano-dora
```

### Python · Run one question twice

Use Git and Python 3.11 or later. Installation downloads the [pinned MINIDORA-BETA revision](https://github.com/gatchimuchio/MINIDORA-BETA/tree/fe5822de63644bdaea9208a98046f71684dffae2) and dependencies.

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\python.exe -m nanodora examples/ideal-gas.jsonl
.\.venv\Scripts\python.exe -m nanodora --scientific-modules examples/ideal-gas.jsonl
```

**Linux / macOS**

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
python -m nanodora examples/ideal-gas.jsonl
python -m nanodora --scientific-modules examples/ideal-gas.jsonl
```

The [Python API](python/nanodora/__init__.py) uses Japanese field names. The [CLI](python/nanodora/__main__.py) processes each UTF-8 JSONL line independently. Supply `問い` (question) and `候補` (2–26 choices), with optional `資料` (references). Read `状態` (status), `採用` (selected answer), `理由` (reasons), `残差` (unresolved information) and, when enabled, `科学計算根拠` (calculation evidence).

### C11 · Inspect an individual decision

The C11 implementation isolates part of MINIDORA’s decision process. It selects an answer or abstains using caller-supplied choices and evidence. The GPQA results above come from Python. The [C example](examples/basic.c) needs only a C11 compiler.

```sh
cc -std=c11 -Wall -Wextra -Wpedantic -Werror -Iinclude src/nano_dora.c examples/basic.c -o nano-dora-demo
./nano-dora-demo
```

Look for `status=APPROVE` and `selected=B: Hydrochloric acid`, followed by the score margin, independent source count and evidence references.

[Public header](include/nano_dora.h) · [C implementation](src/nano_dora.c)

- `nd_judge` reconciles duplicate sources and weights up to three supporting and three refuting records per candidate using weights of 1.0, 0.35 and 0.15. Scores represent evidence strength. When multiple candidates have support and the top two scores differ by at most `max(0.12, leading score × 0.02)`, the function abstains.
- `nd_judge_hds` accepts per-candidate diagnostics and supports four modes covering standard decisions, exception elimination, direct relations and model references.

## Verification and citation

The aggregate check uses only the Python standard library. Run the Python tests in the environment created above. In PowerShell, substitute `.\.venv\Scripts\python.exe` for `python`.

```sh
python benchmarks/gpqa/check_coverage.py
python -m unittest discover -s tests
cc -std=c11 -Wall -Wextra -Wpedantic -Werror -Iinclude src/nano_dora.c tests/test_judge.c -o test-judge
./test-judge
```

- [Measurements, exclusions and reproduction requirements](benchmarks/gpqa/README.en.md) · [Results by revision](docs/GPQA_SCIENCE6_NOTES.en.md) · [Module assumptions and commands](docs/PYTHON_SCIENTIFIC_MODULES.en.md)
- When citing [v0.2.0b12](https://github.com/gatchimuchio/nano-dora/releases/tag/v0.2.0b12), use [CITATION.cff](CITATION.cff) and include the commit, measurement scope and corresponding JSON report.
- [Apache-2.0](LICENSE-APACHE-2.0) covers software and tests. [CC BY 4.0](LICENSE-CC-BY-4.0) covers documentation and figures. See [license scope](LICENSE) and [attribution](NOTICE).
- [GitHub Actions run records and evidence retention](docs/GITHUB_ACTIONS_EVIDENCE.en.md)

**Paperclip extension (synthetic tests):** Reconcile line quantities × unit prices, subtotal, tax, discount, shipping and total using integer cents. [CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50467701134) verifies HDS admission, inconsistent-document rejection and unchanged proposals across all 10,034 public rows. Official Paperclip cohort remains unavailable and unscored.

**Omniscience extension (synthetic tests):** Distinguish absolute temperatures from temperature differences and verify Celsius, Fahrenheit and Kelvin conversions. [CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50470050259) passed 1,275 Python tests and confirmed unchanged proposals over all 10,034 public rows. The official Omniscience cohort remains unavailable and unscored.

**Laplace and graph update.** All 1,783 prior proofs remained exact across 12,032 items. Four new HDS decisions, using analytic Laplace identities and bounded exact enumeration of monochromatic triangles, were correct. Delta aggregate: 1,766 correct, 21 wrong, 10,245 suspended. [Independent CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50514862562) succeeded, reproducing all 12,032 proof comparisons and four correct new decisions.

**Quantum update.** All 1,787 prior proofs preserved across 12,032 items; four new HDS decisions from angular momentum eigenvalues and the relativistic energy-momentum invariant were correct. Aggregate: 1,770 correct, 21 wrong, 10,241 suspended. [Independent CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50515783809) succeeded, reproducing all 12,032 proof comparisons and four correct new decisions.

**Conservation and cash flows.** Local comparison preserved all 1,791 previous proofs across 12,032 questions. Three new HDS decisions were correct (two stoichiometric composition, one cash-flow interest), yielding 1,773 correct, 21 wrong and 10,238 suspended. 461 MMLU tests passed; [research CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50530067937) succeeded. [Independent delta CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50530187668) succeeded: 1,791 prior proofs identical, all three new decisions correct and 1,299 tests passed. [Full HDS rerun](https://github.com/gatchimuchio/nano-dora/actions/runs/50530848209) of this configuration is pending. This is a public development-cohort result, not a held-out score.

**ODE trajectory models.** Added analytic trajectories for constant-coefficient second-order systems, oscillatory threshold crossings, separable logistic equations, impulse peaks and saddle boundaries. Evaluation on the fixed public development cohort: all 1,794 previous proofs unchanged across 12,032 questions; eight new paired HDS decisions all correct. Aggregate 1,781 correct, 21 wrong and 10,230 suspended. Independent CI and full HDS reproduction of this configuration remain pending. No held-out generalization claim.

**Shared capability diagnostics (not adopted).** Transferring existing GPQA scientific readers across the 10,230 unresolved MMLU-Pro rows produced no new proposals. Conservative ordered definition alignment with 193,136 independent dictionary/textbook records also produced none. A question-only BM25 retrieval pilot on 160 uniformly sampled residual rows gave the frozen core 8 correct, 71 wrong and 81 suspended; the index contained 22,882 independent textbook paragraphs, excluding exercises and solutions. No change to scores or runtime. [Research CI for the ODE implementation](https://github.com/gatchimuchio/nano-dora/actions/runs/50536005576) passed; [independent delta CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50536022574) is pending.

[Prior 1,770-correct configuration full paired CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50529408679) completed: all 12,032 rows, 1,770 correct, 21 wrong, 10,241 suspended; published counts and impact reproduced. [Current 1,781-correct full paired CI](https://github.com/gatchimuchio/nano-dora/actions/runs/50537155641) started; result pending.
