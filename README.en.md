# nano-dora

### Showing MINIDORA judgment in a small C core

This repository extracts a JEV-like judgment capability already demonstrated by MINIDORA and makes it runnable as a small, dependency-light C11 implementation. The goal is to show the judgment capability evidenced by GPQA in a smaller and easier-to-read implementation.

The Python runtime is separate from the C11 port. It adds [optional scientific calculation](docs/PYTHON_SCIENTIFIC_MODULES.md) to the frozen MINIDORA-BETA judgment core.

## GPQA Diamond results for Python

The [R8 local comparison](benchmarks/gpqa/2026-12-14-science6r8-4-LOCAL.json) covers only the four questions missed in the R6 subset. With no external references, R7 suspended on all four. R8 **answered two correctly and suspended on two**. One match used an assumed geometry. The full R8 score remains unmeasured. [Assumptions and reproduction steps](docs/PYTHON_SCIENTIFIC_MODULES.md#science-6r8)

### Previous runs with external references

| Direct run | Core only | Modules enabled |
| --- | ---: | ---: |
| [science-6r4, full run](benchmarks/gpqa/2026-12-14-python-science6r4-ALL198-DIRECT-E2E.json) | 32/198 | 180/198 |
| [science-6r6, previous misses only](benchmarks/gpqa/2026-12-14-science6r6-18-DIRECT-E2E.json) | 4/18 | 14/18 |

Each run retrieved fresh references and paired both decisions on the same input. R6 made three incorrect selections and suspended once. Its full-set score remains unmeasured. Development used the questions, options and correctness feedback. Several modules use conditional approximations. [Measurement notes](docs/GPQA_SCIENCE6_NOTES.md) · [Targeted rerun](benchmarks/gpqa/python-live-modules/TARGETED_R6.md)

The [R7 observation check](benchmarks/gpqa/2026-12-14-science6r7-observation-DIRECT-E2E.json) covered one additional case outside those 18. The core scored 0/1 and the module-enabled run scored 1/1.

## Implementation status

The C core accepts candidate evidence scores with source and proof information, then:

- Prefers direct > fact > document when multiple evidence paths share a candidate and source
- Removes common evidence that does not distinguish candidates
- Applies the Beta Python low-effort weights (1.0, 0.35, 0.15) to the top three independent sources
- Returns SUSPEND when proof is absent, a contradiction is unresolved, the margin is narrow, or evidence is missing
- Returns APPROVE only when proof supports a uniquely selected candidate with a decisive margin
- Suspends when the lead is no greater than max(0.12, 2% of the leading score)
- Covers standard choice judgment; N-minus-one exception elimination is not implemented

score is an upstream candidate/evidence match score, not a probability. The C core returns a judgment only; it does not retrieve sources, compile natural-language meaning, or update memory. A GPQA measurement has not been run on this C implementation.

## Build and run

A C11 compiler is the only build requirement.

~~~sh
cc -std=c11 -Wall -Wextra -Wpedantic -Werror -Iinclude \
  src/nano_dora.c examples/basic.c -o nano-dora-demo
./nano-dora-demo
~~~

To run the tests:

~~~sh
cc -std=c11 -Wall -Wextra -Wpedantic -Werror -Iinclude \
  src/nano_dora.c tests/test_judge.c -o test-judge
./test-judge
~~~

## API

The public header is [include/nano_dora.h](include/nano_dora.h). The caller passes choices and candidate-specific evidence scores, sources, and proof references. The result is either APPROVE with a choice index or SUSPEND with a reason code.

## License

This repository assigns licenses by artifact type.

- C and Python code, tests, and build-related files: [Apache-2.0](LICENSE-APACHE-2.0)
- Explanatory documents such as this README: [CC-BY-4.0](LICENSE-CC-BY-4.0)

See [LICENSE](LICENSE) for scope and [NOTICE](NOTICE) for attribution.
---
[日本語](README.md)
