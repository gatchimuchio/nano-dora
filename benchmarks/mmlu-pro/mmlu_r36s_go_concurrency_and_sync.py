# SPDX-License-Identifier: Apache-2.0
"""Typed go concurrency and sync identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("go_concurrency_and_sync_r36", """
go goroutine^^Go concurrent mechanism^lightweight independently scheduled function invocation;executes concurrently within Go runtime^characteristic=lightweight independently scheduled function invocation;function=executes concurrently within Go runtime
go unbuffered channel^^Go concurrent mechanism^message channel without stored queue slots;synchronizes matching sender with receiver^characteristic=message channel without stored queue slots;function=synchronizes matching sender with receiver
go buffered channel^^Go concurrent mechanism^message channel with finite storage capacity;allows send to finish before matching receive when capacity available^characteristic=message channel with finite storage capacity;function=allows send to finish before matching receive when capacity available
go receive only channel^^Go concurrent mechanism^directional channel view;restricts operations to receiving^characteristic=directional channel view;function=restricts operations to receiving
go send only channel^^Go concurrent mechanism^directional channel view;restricts operations to sending^characteristic=directional channel view;function=restricts operations to sending
go channel close^^Go concurrent mechanism^sender side stream completion operation;permits receivers to detect closed drained channel^characteristic=sender side stream completion operation;function=permits receivers to detect closed drained channel
go select statement^^Go concurrent mechanism^choice among channel communication operations;selects one ready communication case^characteristic=choice among channel communication operations;function=selects one ready communication case
go nil channel^^Go concurrent mechanism^uninitialized channel value;blocks forever on send or receive operations^characteristic=uninitialized channel value;function=blocks forever on send or receive operations
go sync WaitGroup^^Go concurrent mechanism^task completion counting primitive;waits until outstanding counter becomes zero^characteristic=task completion counting primitive;function=waits until outstanding counter becomes zero
go sync Once^^Go concurrent mechanism^single execution synchronization primitive;ensures function run once per instance^characteristic=single execution synchronization primitive;function=ensures function run once per instance
go sync Mutex^^Go concurrent mechanism^mutual exclusion lock;permits only one goroutine to hold lock at once^characteristic=mutual exclusion lock;function=permits only one goroutine to hold lock at once
go sync RWMutex^^Go concurrent mechanism^reader writer mutual exclusion lock;allows concurrent readers when no writer holds lock^characteristic=reader writer mutual exclusion lock;function=allows concurrent readers when no writer holds lock
go sync Cond^^Go concurrent mechanism^condition variable primitive;coordinates waiting on condition with associated lock^characteristic=condition variable primitive;function=coordinates waiting on condition with associated lock
go sync Pool^^Go concurrent mechanism^temporary object reuse facility;may retain and provide prior reusable objects^characteristic=temporary object reuse facility;function=may retain and provide prior reusable objects
go sync Map^^Go concurrent mechanism^concurrency safe associative store;allows concurrent loads and stores without external lock^characteristic=concurrency safe associative store;function=allows concurrent loads and stores without external lock
go context WithCancel^^Go concurrent mechanism^derived context with cancellation capability;notifies descendants on explicit parent cancellation^characteristic=derived context with cancellation capability;function=notifies descendants on explicit parent cancellation
go context WithDeadline^^Go concurrent mechanism^derived context with absolute time limit;signals completion when deadline arrives^characteristic=derived context with absolute time limit;function=signals completion when deadline arrives
go context WithTimeout^^Go concurrent mechanism^derived context with relative time limit;computes a deadline from duration^characteristic=derived context with relative time limit;function=computes a deadline from duration
go context Done^^Go concurrent mechanism^channel signaling cancellation of context;closes when cancellation or deadline takes effect^characteristic=channel signaling cancellation of context;function=closes when cancellation or deadline takes effect
go context Err^^Go concurrent mechanism^method exposing cancellation reason;returns error after context completion^characteristic=method exposing cancellation reason;function=returns error after context completion
go atomic CompareAndSwap^^Go concurrent mechanism^conditional atomic update operation;changes stored value only if expected value matches^characteristic=conditional atomic update operation;function=changes stored value only if expected value matches
go atomic Add^^Go concurrent mechanism^atomic arithmetic update operation;adds delta and returns resulting value^characteristic=atomic arithmetic update operation;function=adds delta and returns resulting value
go atomic Swap^^Go concurrent mechanism^atomic unconditional exchange operation;returns previously stored value^characteristic=atomic unconditional exchange operation;function=returns previously stored value
go runtime Gosched^^Go concurrent mechanism^scheduler yield request;permits other goroutines to execute^characteristic=scheduler yield request;function=permits other goroutines to execute
""")
infer=G.infer
