# SPDX-License-Identifier: Apache-2.0
"""Typed java core library classes 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("java_core_library_classes_2_r34","""
Java ReentrantLock^ReentrantLock^Java software interface^Java concurrent class interface;provides explicitly managed reentrant mutual exclusion^characteristic=Java concurrent class interface;function=provides explicitly managed reentrant mutual exclusion
Java StampedLock^StampedLock^Java software interface^Java concurrent class interface;supports optimistic reading and read write locking^characteristic=Java concurrent class interface;function=supports optimistic reading and read write locking
Java FileInputStream^FileInputStream^Java software interface^Java io class interface;reads bytes from file^characteristic=Java io class interface;function=reads bytes from file
Java FileOutputStream^FileOutputStream^Java software interface^Java io class interface;writes bytes to file^characteristic=Java io class interface;function=writes bytes to file
Java BufferedInputStream^BufferedInputStream^Java software interface^Java io class interface;buffers bytes read from underlying input stream^characteristic=Java io class interface;function=buffers bytes read from underlying input stream
Java BufferedOutputStream^BufferedOutputStream^Java software interface^Java io class interface;buffers bytes to underlying output stream^characteristic=Java io class interface;function=buffers bytes to underlying output stream
Java DataInputStream^DataInputStream^Java software interface^Java io class interface;decodes primitive Java values from binary input^characteristic=Java io class interface;function=decodes primitive Java values from binary input
Java DataOutputStream^DataOutputStream^Java software interface^Java io class interface;encodes primitive Java values to binary output^characteristic=Java io class interface;function=encodes primitive Java values to binary output
Java InputStreamReader^InputStreamReader^Java software interface^Java io class interface;converts bytes into characters using charset^characteristic=Java io class interface;function=converts bytes into characters using charset
Java OutputStreamWriter^OutputStreamWriter^Java software interface^Java io class interface;converts characters into bytes using charset^characteristic=Java io class interface;function=converts characters into bytes using charset
Java BufferedReader^BufferedReader^Java software interface^Java io class interface;buffers character input and reads lines^characteristic=Java io class interface;function=buffers character input and reads lines
Java BufferedWriter^BufferedWriter^Java software interface^Java io class interface;buffers character output^characteristic=Java io class interface;function=buffers character output
Java ObjectInputStream^ObjectInputStream^Java software interface^Java io class interface;deserializes Java objects and primitive data^characteristic=Java io class interface;function=deserializes Java objects and primitive data
Java ObjectOutputStream^ObjectOutputStream^Java software interface^Java io class interface;serializes Java objects and primitive data^characteristic=Java io class interface;function=serializes Java objects and primitive data
Java PrintWriter^PrintWriter^Java software interface^Java io class interface;writes formatted character output^characteristic=Java io class interface;function=writes formatted character output
Java ByteBuffer^ByteBuffer^Java software interface^Java nio class interface;stores bytes with position limit and capacity^characteristic=Java nio class interface;function=stores bytes with position limit and capacity
Java FileChannel^FileChannel^Java software interface^Java nio class interface;reads writes maps and transfers file data^characteristic=Java nio class interface;function=reads writes maps and transfers file data
Java Selector^Selector^Java software interface^Java nio class interface;multiplexes selectable channel readiness^characteristic=Java nio class interface;function=multiplexes selectable channel readiness
Java Path^Path^Java software interface^Java nio class interface;represents hierarchical file path^characteristic=Java nio class interface;function=represents hierarchical file path
Java Files^Files^Java software interface^Java nio class interface;provides static filesystem operations on paths^characteristic=Java nio class interface;function=provides static filesystem operations on paths
Java StringBuilder^StringBuilder^Java software interface^Java text class interface;builds mutable character sequence without synchronization^characteristic=Java text class interface;function=builds mutable character sequence without synchronization
Java StringBuffer^StringBuffer^Java software interface^Java text class interface;builds mutable character sequence with synchronized methods^characteristic=Java text class interface;function=builds mutable character sequence with synchronized methods
Java Pattern^Pattern^Java software interface^Java text class interface;represents compiled regular expression^characteristic=Java text class interface;function=represents compiled regular expression
Java Matcher^Matcher^Java software interface^Java text class interface;performs matching operations using compiled regular expression^characteristic=Java text class interface;function=performs matching operations using compiled regular expression
Java BreakIterator^BreakIterator^Java software interface^Java text class interface;locates boundaries of text units according to locale^characteristic=Java text class interface;function=locates boundaries of text units according to locale
Java Collator^Collator^Java software interface^Java text class interface;compares strings using locale sensitive ordering^characteristic=Java text class interface;function=compares strings using locale sensitive ordering
Java Normalizer^Normalizer^Java software interface^Java text class interface;converts Unicode text among normalization forms^characteristic=Java text class interface;function=converts Unicode text among normalization forms
Java BigInteger^BigInteger^Java software interface^Java numeric class interface;represents arbitrary precision signed integers^characteristic=Java numeric class interface;function=represents arbitrary precision signed integers
""")
infer=G.infer
