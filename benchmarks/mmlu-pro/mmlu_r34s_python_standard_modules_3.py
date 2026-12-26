# SPDX-License-Identifier: Apache-2.0
"""Typed python standard modules 3 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("python_standard_modules_3_r34","""
Python socket^socket^Python software interface^Python standard library interface;provides low level network sockets^characteristic=Python standard library interface;function=provides low level network sockets
Python ssl^ssl^Python software interface^Python standard library interface;wraps sockets with TLS facilities^characteristic=Python standard library interface;function=wraps sockets with TLS facilities
Python selectors^selectors^Python software interface^Python standard library interface;provides multiplexed readiness notification^characteristic=Python standard library interface;function=provides multiplexed readiness notification
Python urllib.parse^urllib.parse^Python software interface^Python standard library interface;parses and combines URL components^characteristic=Python standard library interface;function=parses and combines URL components
Python http.client^http.client^Python software interface^Python standard library interface;provides HTTP client connection classes^characteristic=Python standard library interface;function=provides HTTP client connection classes
Python email^email^Python software interface^Python standard library interface;parses and constructs internet message objects^characteristic=Python standard library interface;function=parses and constructs internet message objects
Python html^html^Python software interface^Python standard library interface;provides escaping and unescaping for HTML entities^characteristic=Python standard library interface;function=provides escaping and unescaping for HTML entities
Python xml.etree.ElementTree^xml.etree.ElementTree^Python software interface^Python standard library interface;parses and constructs XML element trees^characteristic=Python standard library interface;function=parses and constructs XML element trees
Python threading^threading^Python software interface^Python standard library interface;provides high level threading primitives^characteristic=Python standard library interface;function=provides high level threading primitives
Python multiprocessing^multiprocessing^Python software interface^Python standard library interface;supports process based parallel computation^characteristic=Python standard library interface;function=supports process based parallel computation
Python concurrent.futures^concurrent.futures^Python software interface^Python standard library interface;provides executor and future abstractions^characteristic=Python standard library interface;function=provides executor and future abstractions
Python queue^^Python software interface^Python standard library interface;provides synchronized multi producer multi consumer queues^characteristic=Python standard library interface;function=provides synchronized multi producer multi consumer queues
Python asyncio^asyncio^Python software interface^Python standard library interface;provides asynchronous event loop and coroutines^characteristic=Python standard library interface;function=provides asynchronous event loop and coroutines
Python subprocess^subprocess^Python software interface^Python standard library interface;creates child processes and captures their streams^characteristic=Python standard library interface;function=creates child processes and captures their streams
Python signal^signal^Python software interface^Python standard library interface;provides signal handler interfaces^characteristic=Python standard library interface;function=provides signal handler interfaces
Python unittest^unittest^Python software interface^Python standard library interface;provides test cases suites and assertions^characteristic=Python standard library interface;function=provides test cases suites and assertions
Python doctest^doctest^Python software interface^Python standard library interface;verifies interactive examples in documentation^characteristic=Python standard library interface;function=verifies interactive examples in documentation
Python pdb^pdb^Python software interface^Python standard library interface;provides interactive source debugger^characteristic=Python standard library interface;function=provides interactive source debugger
Python traceback^traceback^Python software interface^Python standard library interface;formats exception stack traces^characteristic=Python standard library interface;function=formats exception stack traces
Python logging^logging^Python software interface^Python standard library interface;provides configurable event logging^characteristic=Python standard library interface;function=provides configurable event logging
Python warnings^warnings^Python software interface^Python standard library interface;controls presentation of warning messages^characteristic=Python standard library interface;function=controls presentation of warning messages
Python timeit^timeit^Python software interface^Python standard library interface;measures execution time of small code snippets^characteristic=Python standard library interface;function=measures execution time of small code snippets
Python cProfile^cProfile^Python software interface^Python standard library interface;provides deterministic function call profiling^characteristic=Python standard library interface;function=provides deterministic function call profiling
Python tracemalloc^tracemalloc^Python software interface^Python standard library interface;traces memory blocks allocated by Python^characteristic=Python standard library interface;function=traces memory blocks allocated by Python
Python pprint^pprint^Python software interface^Python standard library interface;formats nested Python objects for readability^characteristic=Python standard library interface;function=formats nested Python objects for readability
Python copy^copy^Python software interface^Python standard library interface;provides shallow and deep object copying^characteristic=Python standard library interface;function=provides shallow and deep object copying
Python reprlib^reprlib^Python software interface^Python standard library interface;provides character limited object representations^characteristic=Python standard library interface;function=provides character limited object representations
Python types^types^Python software interface^Python standard library interface;defines names for built in object types and type helpers^characteristic=Python standard library interface;function=defines names for built in object types and type helpers
Python graphlib^graphlib^Python software interface^Python standard library interface;provides topological sorting dependency graph^characteristic=Python standard library interface;function=provides topological sorting dependency graph
Python venv^venv^Python software interface^Python standard library interface;creates isolated Python virtual environments^characteristic=Python standard library interface;function=creates isolated Python virtual environments
""")
infer=G.infer
