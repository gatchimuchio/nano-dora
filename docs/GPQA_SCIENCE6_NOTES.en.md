# GPQA Diamond measurement notes for science-6

[日本語](GPQA_SCIENCE6_NOTES.md) · [Research overview](../README.en.md) · [Methods and commands](PYTHON_SCIENTIFIC_MODULES.en.md)

How much does adding scientific knowledge change the decisions of a fixed core? The first science-6 release added eleven files of scientific rules while keeping the [MINIDORA-BETA Python core](https://github.com/gatchimuchio/MINIDORA-BETA/tree/fe5822de63644bdaea9208a98046f71684dffae2) and its ordinary selection logic unchanged. A module proposes a choice with a derivation. The core decides whether to accept it. Earlier modules retain priority.

## Reading the records

- **Paired runs** compare the core alone with the same core plus modules on the same question and references. A gain means only the second configuration answered correctly. A regression means only the first did.
- **LIVE** means the system requested external references. Their availability and content can change. Comparing revisions on the same saved references isolates changes in the modules.
- **A suspension** means the system withheld a choice. The full-set denominator includes all 198 questions, including suspensions and items outside the scope of the added rules.
- **Development checks** used the questions, shuffled options and feedback on correctness to refine the rules. Inference receives no answer key or question ID. The results describe development on these items and do not estimate performance on unseen questions.

For the sequence used in the [cumulative count](../benchmarks/gpqa/README.en.md), see [R4](#science-6r4), [R6](#science-6r6) and [R8](#science-6r8). Each question counts once, on its first correct answer in that sequence. R5 checks, R7 observations and option permutations contribute no extra questions.

## science-6

### Development comparison with fixed references

Both revisions used the same references from an earlier run. Each result column counts correct choices.

| Domain | Questions | Core alone | science-5 | science-6 |
| --- | ---: | ---: | ---: | ---: |
| Physics | 86 | 19 | 68 | 86 |
| Chemistry | 93 | 18 | 36 | 82 |
| Biology | 19 | 5 | 5 | 13 |
| **Total** | **198** | **42** | **109** | **181** |

The system retained all 109 earlier correct choices and gained 72. All 157 choices for which the core accepted a scientific proposal matched the key. [Development record](../benchmarks/gpqa/2026-12-13-python-science6-development.json)

### Fresh retrieval for all 198 questions

The core alone answered 42 correctly. With modules enabled it answered **174**, with 132 gains, no regressions and no execution failures. Retrieval ran for every question and returned references for 194. Four completed normally without references.

The seven-answer difference from the fixed-reference comparison arose entirely on questions where the system fell back to the ordinary core. For all 157 accepted module proposals, the choice and rule were identical in both runs and every choice matched the key. [Full LIVE record](../benchmarks/gpqa/2026-12-13-python-science6-ALL198-LIVE.json)

## science-6r2 and science-6r3

Both revisions used the science-6 LIVE references for the same set of 198 questions. The runner repeated decisions that changed and carried forward a result only when the choice, rule and proof hash matched. The core alone scored 42/198 throughout.

| Revision and record | Repeated | Carried forward | Correct with modules | Correct among accepted proposals | Tests passed |
| --- | ---: | ---: | ---: | ---: | ---: |
| [R2](../benchmarks/gpqa/2026-12-13-python-science6r2-ALL198-LIVE-SAME-COHORT.json) | 5 | 193 | 179/198 (90.40%) | 162/162 | 249 |
| [R3](../benchmarks/gpqa/2026-12-14-python-science6r3-ALL198-LIVE-SAME-COHORT.json) | 4 | 194 | 183/198 (92.42%) | 166/166 | 262 |

Each repeated decision became correct. Neither revision recorded a regression or execution failure. R3 had nine incorrect choices and six suspensions.

## science-6r4

### Direct end-to-end comparison on all 198 questions

With fresh references for every question, the core alone answered **32/198** correctly. Enabling the modules raised the count to **180/198 (90.91%)**, with 148 gains and no regressions. Of 170 accepted proposals, 169 matched the key. The run recorded 14 incorrect choices, four suspensions and no execution failures.

Each question went directly from input through retrieval to both decisions. The runner used no prefetched references, replays or previous runs. After an interruption it retained 152 completed rows under the same run ID and resumed the other 46 with unchanged settings. A separate process scored the complete ledger after the runner closed it. The integration suite passed 271 tests.

[Full R4 record](../benchmarks/gpqa/2026-12-14-python-science6r4-ALL198-DIRECT-E2E.json)

## science-6r5

Development focused on the 18 questions R4 missed or suspended. With synthetic references, the comparison covered proposals on all 198 questions after revising physics, chemistry and biology rules. All seven changed proposals matched the key. The other 191 stayed the same. The test suite passed 286 tests.

This check measured proposals. The direct R4 result remains 180/198. [R5 proposal comparison](../benchmarks/gpqa/2026-12-14-python-science6r5-COVERAGE-PREFLIGHT.json)

### Where the evidence runs out

A missing quantity, solvent or model condition may change which answer follows. For example, emission energy determines emission wavelength but leaves absorption wavelength open. Where the system ranks choices under a narrower model, the trace records its assumptions and the broader alternative. A conclusion under a formal rule alone does not establish physical feasibility. The evaluation keeps the original questions and does not use answer-label lookups or fill gaps by guessing.

## science-6r6

### Development checks with synthetic references

The core kept the 176 R5 proposals and accepted 16 more. Each new choice and its evidence were stable across all 24 option orders, giving 384 checks. All 192 accepted proposals matched the key. Six questions went to the ordinary core. The test suite passed 325 tests.

Three of the first 13 new proposals disagreed with the key. That feedback influenced the choice of rules for hydrogen balance, relative positions under an assumed directing group and approximation by an abstract group. A separate observation rule was deferred because an absent signal in one channel could not establish absence in another. Runtime modules received no answer keys, question numbers or previous correctness labels.

[R6 proposal comparison and rule evidence](../benchmarks/gpqa/2026-12-14-python-science6r6-COVERAGE-PREFLIGHT.json)

### Local check on 13 recovered cases

Among the 14 incorrect choices and four suspensions from R4, seven matched the key after R5 and six more after R6. The packaged public API reproduced these 13 matches from questions and options alone. Ten had been incorrect and three had been suspensions. The local API check covered only the 13 recovered cases. Five others remained unresolved at that stage. [Local check](../benchmarks/gpqa/2026-12-14-python-science6r6-TARGETED.json)

### Direct end-to-end comparison on those 18 questions

The runner fetched new references for all 18 questions in 2,202.424 seconds. Some individual retrieval requests failed or ran in a degraded mode, but every question reached a decision or suspension.

| Decision source with modules enabled | Questions | Correct with core alone | Correct with modules enabled | Incorrect with modules enabled | Suspended with modules enabled |
| --- | ---: | ---: | ---: | ---: | ---: |
| Accepted proposal | 13 | 3 | 13 | 0 | 0 |
| Ordinary core | 5 | 1 | 1 | 3 | 1 |
| **Total** | **18** | **4** | **14** | **3** | **1** |

The same rules as in the development check produced ten paired gains and zero regressions. In addition to the 13 accepted proposals, one fallback decision was correct. The 14 matches extend cumulative coverage across runs. The denominator of this direct comparison is 18.

[Targeted R6 record](../benchmarks/gpqa/2026-12-14-science6r6-18-DIRECT-E2E.json) · [R6 procedure](../benchmarks/gpqa/python-live-modules/TARGETED_R6.en.md)

## science-6r7

The new rule distinguishes a single observed signal from overlap between signals. It assumes comparison at first visibility and leaves absolute timing unresolved. The relevant question had already been answered correctly by the ordinary core in R4, outside the 18 R6 retests. With fresh references the core alone missed it. The new rule recovered the match, so this check adds no new question to the cumulative count.

| Evidence | Observation |
| --- | --- |
| [Direct comparison](../benchmarks/gpqa/2026-12-14-science6r7-observation-DIRECT-E2E.json) | One eligible question. Core alone 0/1 and modules enabled 1/1 on the same fresh references. |
| [Proposal comparison](../benchmarks/gpqa/2026-12-14-science6r7-CANDIDATES.json) | The 192 prior proposals stayed unchanged. One more matched the key, bringing the total to 193. |
| [R6](../benchmarks/gpqa/2026-12-14-science6r6-FALLBACK.json) and [R7](../benchmarks/gpqa/2026-12-14-science6r7-FALLBACK.json) fallback checks | Both versions read the choices for all five R6 fallback cases. Neither proposed a choice for any of those five. |

[Observation and comparison procedure](../benchmarks/gpqa/python-live-modules/OBSERVATION_R7.en.md)

## science-6r8

### Local comparison on the four remaining questions

The [R6 direct comparison](../benchmarks/gpqa/2026-12-14-science6r6-18-DIRECT-E2E.json) left three incorrect choices and one suspension. The R7 and R8 public APIs received only the questions and options for those same four cases. Both ran without external references, which changes the conditions from R6.

| Revision | Correct | Incorrect | Suspended | Proposals accepted |
| --- | ---: | ---: | ---: | ---: |
| R7 | 0 | 0 | 4 | 0 |
| R8 | 2 | 0 | 2 | 2 |

Each R8 match retained its answer text and derivation across all 24 option orders. The 48 comparisons ignored only the option position and the hash of the ordered options. These are stability checks on two questions.

- The point group match assumed two equivalent endpoints and a central site in a bent geometry. Counts alone establish neither equivalence nor angle. A linear model would give a different answer. The result establishes no actual molecular structure.
- The other match evaluated how the genome type corresponded to the first information source named in each choice. The comparison did not evaluate later steps or diagnostic performance.
- The two remaining questions received no new rule. Both returned to the ordinary core, which suspended judgment.

[Local R8 record](../benchmarks/gpqa/2026-12-14-science6r8-4-LOCAL.json) · [R8 procedure](PYTHON_SCIENTIFIC_MODULES.en.md#science-6r8)
