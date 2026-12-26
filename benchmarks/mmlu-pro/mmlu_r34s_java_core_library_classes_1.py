# SPDX-License-Identifier: Apache-2.0
"""Typed java core library classes 1 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("java_core_library_classes_1_r34","""
Java ArrayList^ArrayList^Java software interface^Java collection class interface;provides resizable indexed list backed by array^characteristic=Java collection class interface;function=provides resizable indexed list backed by array
Java LinkedList^LinkedList^Java software interface^Java collection class interface;provides doubly linked list and deque implementation^characteristic=Java collection class interface;function=provides doubly linked list and deque implementation
Java HashMap^HashMap^Java software interface^Java collection class interface;stores key value mappings with hash based indexing^characteristic=Java collection class interface;function=stores key value mappings with hash based indexing
Java TreeMap^TreeMap^Java software interface^Java collection class interface;stores sorted key value mappings through red black tree^characteristic=Java collection class interface;function=stores sorted key value mappings through red black tree
Java LinkedHashMap^LinkedHashMap^Java software interface^Java collection class interface;maintains defined encounter order of key value mappings^characteristic=Java collection class interface;function=maintains defined encounter order of key value mappings
Java HashSet^HashSet^Java software interface^Java collection class interface;stores unique elements using hash based backing^characteristic=Java collection class interface;function=stores unique elements using hash based backing
Java TreeSet^TreeSet^Java software interface^Java collection class interface;stores unique elements in sorted order^characteristic=Java collection class interface;function=stores unique elements in sorted order
Java LinkedHashSet^LinkedHashSet^Java software interface^Java collection class interface;stores unique elements with defined encounter order^characteristic=Java collection class interface;function=stores unique elements with defined encounter order
Java ArrayDeque^ArrayDeque^Java software interface^Java collection class interface;provides resizable array double ended queue^characteristic=Java collection class interface;function=provides resizable array double ended queue
Java PriorityQueue^PriorityQueue^Java software interface^Java collection class interface;retrieves elements by configured priority ordering^characteristic=Java collection class interface;function=retrieves elements by configured priority ordering
Java EnumMap^EnumMap^Java software interface^Java collection class interface;stores keys belonging to single enum type^characteristic=Java collection class interface;function=stores keys belonging to single enum type
Java EnumSet^EnumSet^Java software interface^Java collection class interface;stores members of single enum type efficiently^characteristic=Java collection class interface;function=stores members of single enum type efficiently
Java WeakHashMap^WeakHashMap^Java software interface^Java collection class interface;stores keys through weak references^characteristic=Java collection class interface;function=stores keys through weak references
Java IdentityHashMap^IdentityHashMap^Java software interface^Java collection class interface;compares keys by object reference identity^characteristic=Java collection class interface;function=compares keys by object reference identity
Java ConcurrentHashMap^ConcurrentHashMap^Java software interface^Java concurrent class interface;provides concurrent hash map operations^characteristic=Java concurrent class interface;function=provides concurrent hash map operations
Java CopyOnWriteArrayList^CopyOnWriteArrayList^Java software interface^Java concurrent class interface;creates new backing array upon mutation^characteristic=Java concurrent class interface;function=creates new backing array upon mutation
Java ArrayBlockingQueue^ArrayBlockingQueue^Java software interface^Java concurrent class interface;provides bounded array backed blocking queue^characteristic=Java concurrent class interface;function=provides bounded array backed blocking queue
Java LinkedBlockingQueue^LinkedBlockingQueue^Java software interface^Java concurrent class interface;provides linked node blocking queue^characteristic=Java concurrent class interface;function=provides linked node blocking queue
Java SynchronousQueue^SynchronousQueue^Java software interface^Java concurrent class interface;hands item directly from producer to consumer^characteristic=Java concurrent class interface;function=hands item directly from producer to consumer
Java DelayQueue^DelayQueue^Java software interface^Java concurrent class interface;delays consumption until element delay expires^characteristic=Java concurrent class interface;function=delays consumption until element delay expires
Java Semaphore^^Java software interface^Java concurrent class interface;controls access to shared permits^characteristic=Java concurrent class interface;function=controls access to shared permits
Java CountDownLatch^CountDownLatch^Java software interface^Java concurrent class interface;waits until specified count reaches zero^characteristic=Java concurrent class interface;function=waits until specified count reaches zero
Java CyclicBarrier^CyclicBarrier^Java software interface^Java concurrent class interface;allows threads to rendezvous at reusable barrier^characteristic=Java concurrent class interface;function=allows threads to rendezvous at reusable barrier
Java Phaser^Phaser^Java software interface^Java concurrent class interface;provides reusable phased synchronization^characteristic=Java concurrent class interface;function=provides reusable phased synchronization
Java Exchanger^Exchanger^Java software interface^Java concurrent class interface;exchanges objects between paired threads^characteristic=Java concurrent class interface;function=exchanges objects between paired threads
Java CompletableFuture^CompletableFuture^Java software interface^Java concurrent class interface;represents completion stage with composable asynchronous actions^characteristic=Java concurrent class interface;function=represents completion stage with composable asynchronous actions
Java ForkJoinPool^ForkJoinPool^Java software interface^Java concurrent class interface;executes tasks using work stealing^characteristic=Java concurrent class interface;function=executes tasks using work stealing
Java AtomicInteger^AtomicInteger^Java software interface^Java concurrent class interface;provides atomic operations on integer value^characteristic=Java concurrent class interface;function=provides atomic operations on integer value
""")
infer=G.infer
