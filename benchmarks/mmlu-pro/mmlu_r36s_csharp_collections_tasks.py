# SPDX-License-Identifier: Apache-2.0
"""Typed csharp collections tasks identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("csharp_collections_tasks_r36", """
dotnet ConcurrentDictionary^^Dotnet library facility^thread safe associative container;supports atomic update methods for entries^characteristic=thread safe associative container;function=supports atomic update methods for entries
dotnet ConcurrentQueue^^Dotnet library facility^thread safe first in first out collection;allows concurrent enqueue and dequeue^characteristic=thread safe first in first out collection;function=allows concurrent enqueue and dequeue
dotnet ConcurrentStack^^Dotnet library facility^thread safe last in first out collection;allows concurrent push and pop^characteristic=thread safe last in first out collection;function=allows concurrent push and pop
dotnet BlockingCollection^^Dotnet library facility^blocking concurrent collection wrapper;supports bounded producer consumer exchanges^characteristic=blocking concurrent collection wrapper;function=supports bounded producer consumer exchanges
dotnet ImmutableDictionary^^Dotnet library facility^persistent immutable key value collection;updates produce new collection without modifying old^characteristic=persistent immutable key value collection;function=updates produce new collection without modifying old
dotnet ImmutableArray^^Dotnet library facility^immutable array based collection;offers fixed element storage with indexed access^characteristic=immutable array based collection;function=offers fixed element storage with indexed access
dotnet LinkedList^^Dotnet library facility^doubly linked node collection;supports insertion around existing node^characteristic=doubly linked node collection;function=supports insertion around existing node
dotnet SortedList^^Dotnet library facility^sorted associative container backed by ordered arrays;supports index access according to key order^characteristic=sorted associative container backed by ordered arrays;function=supports index access according to key order
dotnet SortedDictionary^^Dotnet library facility^tree based sorted key value container;iterates pairs in key order^characteristic=tree based sorted key value container;function=iterates pairs in key order
dotnet HashSet^^Dotnet library facility^hash based collection of unique values;implements unordered set membership and operations^characteristic=hash based collection of unique values;function=implements unordered set membership and operations
dotnet PriorityQueue^^Dotnet library facility^priority ordered queue collection;dequeues element with least associated priority by default^characteristic=priority ordered queue collection;function=dequeues element with least associated priority by default
dotnet ArrayPool^^Dotnet library facility^reusable array renting facility;reduces repeated allocation when buffers returned appropriately^characteristic=reusable array renting facility;function=reduces repeated allocation when buffers returned appropriately
dotnet CancellationToken^^Dotnet library facility^cooperative cancellation observation value;signals requested cancellation to callable operations^characteristic=cooperative cancellation observation value;function=signals requested cancellation to callable operations
dotnet CancellationTokenSource^^Dotnet library facility^cancellation signaling owner;issues cancellation notifications to associated tokens^characteristic=cancellation signaling owner;function=issues cancellation notifications to associated tokens
dotnet TaskCompletionSource^^Dotnet library facility^external task completion controller;sets corresponding task completion result or exception^characteristic=external task completion controller;function=sets corresponding task completion result or exception
dotnet Task WhenAll^^Dotnet library facility^aggregate asynchronous completion operation;finishes after all supplied tasks terminate^characteristic=aggregate asynchronous completion operation;function=finishes after all supplied tasks terminate
dotnet Task WhenAny^^Dotnet library facility^first completion selection operation;finishes with one completed supplied task^characteristic=first completion selection operation;function=finishes with one completed supplied task
dotnet ConfigureAwait^^Dotnet library facility^await customization method;controls whether continuation attempts context capture^characteristic=await customization method;function=controls whether continuation attempts context capture
dotnet SemaphoreSlim^^Dotnet library facility^lightweight counting semaphore;limits concurrent entry and supports asynchronous wait^characteristic=lightweight counting semaphore;function=limits concurrent entry and supports asynchronous wait
dotnet ReaderWriterLockSlim^^Dotnet library facility^reader writer synchronization primitive;supports multiple readers or exclusive writer^characteristic=reader writer synchronization primitive;function=supports multiple readers or exclusive writer
dotnet ManualResetEventSlim^^Dotnet library facility^resettable signaled state synchronization primitive;releases waiters while signaled^characteristic=resettable signaled state synchronization primitive;function=releases waiters while signaled
dotnet Interlocked Exchange^^Dotnet library facility^atomic value replacement method;returns original value after atomic exchange^characteristic=atomic value replacement method;function=returns original value after atomic exchange
dotnet Interlocked CompareExchange^^Dotnet library facility^conditional atomic replacement method;exchanges only when comparison value matches^characteristic=conditional atomic replacement method;function=exchanges only when comparison value matches
""")
infer=G.infer
