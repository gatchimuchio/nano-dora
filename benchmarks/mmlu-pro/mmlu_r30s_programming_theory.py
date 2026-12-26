# SPDX-License-Identifier: Apache-2.0
"""Programming languages, software abstractions and complexity concepts."""
from mmlu_r30s_common import make_graph
G=make_graph("programming_theory_r30","""
imperative programming^^programming paradigm^explicit commands change state|sequence of state-changing instructions;describes how computation proceeds|steps update variables^characteristic=state-changing commands
declarative programming^^programming paradigm^specifies desired result|states what should hold;leaves execution strategy implicit|does not prescribe exact procedure^characteristic=result-oriented specification
functional programming^^programming paradigm^computation expressed by function evaluation|composes functions;emphasis on immutable values|emphasis on avoiding side effects^characteristic=function composition
logic programming^^programming paradigm^facts and logical rules|declarative clauses;query solved by inference|logical deduction finds answers^characteristic=logical inference
event-driven programming^^programming paradigm^execution responds to events|event-triggered behavior;handlers registered for events|callbacks react to input^characteristic=event dispatch
procedural programming^^programming paradigm^program organized into procedures|subroutines decompose computations;imperative sequence of instructions|procedural control flow^characteristic=procedure decomposition
object-oriented programming^^programming paradigm^objects combine data and behavior|state and methods together;interaction through method calls|message passing between objects^characteristic=objects encapsulate state and behavior
pure function^^function type^same arguments give same result|deterministic mapping;no observable side effects|does not modify external state^characteristic=referential transparency
higher-order function^^function type^functions treated as first-class values|functions used as values;takes functions as arguments|receives function argument|returns a function|can produce function value^characteristic=functions as values
closure^^programming abstraction^function retains lexical environment|captures surrounding bindings;can access free variables later|retains referenced enclosing variables^component=function and captured environment
recursion^^control technique^function invokes itself|procedure calls itself;base case terminates recursion|termination base condition^characteristic=self-referential invocation
tail recursion^^control technique^recursive call in tail position|last operation is recursive invocation;no pending computation after return|returns recursive result directly^part of=recursion
static typing^^typing discipline^type checking before execution|compile-time type checking;variables or expressions have declared or inferred types|pre-execution type constraints^characteristic=pre-execution type checking
dynamic typing^^typing discipline^types associated with runtime values|type tests during execution;type validity checked at runtime|runtime type checking^characteristic=runtime type checking
lexical scope^static scope^scope rule^binding determined by textual nesting|source code nesting;name resolved using definition environment|lexically enclosing region^characteristic=source structure determines bindings
dynamic scope^^scope rule^binding determined by call stack|runtime caller environment;name resolved through active calls|searches dynamic calling chain^characteristic=call chain determines bindings
variable shadowing^^scope phenomenon^inner declaration has same identifier|nested declaration with same name;hides outer binding in inner scope|inner binding takes precedence^effect=outer binding hidden
type inference^^typing technique^derives types without explicit annotation|infers expression types;constraints from program usage|typing rules determine types^function=infer static types
type conversion^^programming operation^value changed from one type|converts representation to other type;explicit cast or implicit conversion|value represented in target type^product=value of target type
generics^^programming abstraction^parameterized types|type parameter abstraction;reuse algorithm across types|compile-time type-safe reuse^function=parameterize code by type
interface abstraction^^programming abstraction^declares supported operations|specifies method contract;implementation details hidden|multiple implementations permitted^function=specify behavior contract
abstract class^^programming abstraction^class not directly instantiable|cannot instantiate itself;may define abstract and concrete methods|partially implemented class^characteristic=noninstantiable class
method overriding^^programming technique^subclass supplies new implementation|derived class defines behavior;inherited method signature|same inherited operation replaced^function=specialize inherited behavior
method overloading^^programming technique^same method name|shared function identifier;different parameter signatures|different argument lists^characteristic=signature-based distinction
composition over inheritance^^design principle^build behavior from collaborating objects|delegate to contained components;prefer has-a relationship|avoid unnecessary subclassing^function=compose reusable behaviors
exception handling^^programming mechanism^abnormal condition signaled|runtime exceptional event;transfers control to handler|catch or handler mechanism^function=manage exceptional control flow
assertion^^programming construct^states expected program condition|predicate expected true;signals violation when predicate fails|checks invariant^function=check program assumptions
loop invariant^^verification concept^predicate true before loop iteration|holds at start of iteration;preserved by each iteration|maintained through loop body^function=reason about loop correctness
precondition^^verification concept^assumption before operation execution|required starting condition;caller must establish condition|condition on input state^characteristic=required prior condition
postcondition^^verification concept^guarantee after operation completes|required resulting state;follows when preconditions respected|condition after successful operation^characteristic=guaranteed result condition
compiler^^language translation system^translates source code to target representation|source-to-target code translation;produces output program|compilation occurs before or during execution^function=translate program representation
interpreter^^language execution system^executes source or intermediate instructions|evaluates program representation;translation not required as standalone executable|direct program execution^function=execute program representation
just-in-time compilation^jit compilation^language translation technique^compilation during program execution|runtime code generation;translates frequently executed portions|native code emitted at runtime^function=reduce runtime execution overhead
abstract syntax tree^ast^program representation^tree captures grammatical constructs|hierarchical syntactic representation;omits irrelevant concrete punctuation|abstract program structure^function=represent program syntax
lexical analyzer^lexer^language processing component^reads character stream|scans input characters;groups characters into tokens|outputs tokens^product=tokens
parser^^language processing component^consumes token sequence|reads syntactic tokens;recognizes grammar structure|builds syntax tree^product=syntactic structure
constant folding^^compiler optimization^evaluates constant expressions during compilation|compile-time evaluation of known constants;replaces expression with computed value|substitutes constant result^function=eliminate runtime constant computation
dead code elimination^^compiler optimization^removes code unable to affect observable output|eliminates unused computation;preserves program behavior|semantic-preserving optimization^function=remove dead computation
common subexpression elimination^^compiler optimization^same computation occurs repeatedly|duplicate expression evaluations;reuse previously computed result|avoid repeated calculation^function=reduce duplicate computations
memoization^^algorithmic technique^stores prior function results|caches computed values;reuses result for repeated arguments|repeat subproblem lookup^function=avoid repeated computation
immutability^^data property^value or object state cannot change after creation|state is unmodifiable;updates create new value|new value replaces old^characteristic=unchangeable state
""")
infer=G.infer
