# SPDX-License-Identifier: Apache-2.0
"""Typed iso c library interfaces 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("iso_c_library_interfaces_2_r34","""
C strtol^strtol^C software interface^C stdlib interface;parses string to long integer using specified base^characteristic=C stdlib interface;function=parses string to long integer using specified base
C strtoul^strtoul^C software interface^C stdlib interface;parses string to unsigned long using specified base^characteristic=C stdlib interface;function=parses string to unsigned long using specified base
C strtod^strtod^C software interface^C stdlib interface;parses string to double precision floating point number^characteristic=C stdlib interface;function=parses string to double precision floating point number
C strtof^strtof^C software interface^C stdlib interface;parses string to single precision floating point number^characteristic=C stdlib interface;function=parses string to single precision floating point number
C strtoll^strtoll^C software interface^C stdlib interface;parses string to long long integer^characteristic=C stdlib interface;function=parses string to long long integer
C qsort^qsort^C software interface^C stdlib interface;sorts array according to comparison callback^characteristic=C stdlib interface;function=sorts array according to comparison callback
C bsearch^bsearch^C software interface^C stdlib interface;searches sorted array according to comparison callback^characteristic=C stdlib interface;function=searches sorted array according to comparison callback
C atexit^atexit^C software interface^C stdlib interface;registers function to execute during normal program termination^characteristic=C stdlib interface;function=registers function to execute during normal program termination
C exit^exit^C software interface^C stdlib interface;causes normal program termination with exit status^characteristic=C stdlib interface;function=causes normal program termination with exit status
C abort^abort^C software interface^C stdlib interface;causes abnormal program termination^characteristic=C stdlib interface;function=causes abnormal program termination
C getenv^getenv^C software interface^C stdlib interface;looks up value of environmental variable^characteristic=C stdlib interface;function=looks up value of environmental variable
C abs^abs^C software interface^C stdlib interface;computes absolute value of int^characteristic=C stdlib interface;function=computes absolute value of int
C labs^labs^C software interface^C stdlib interface;computes absolute value of long^characteristic=C stdlib interface;function=computes absolute value of long
C div^div^C software interface^C stdlib interface;computes quotient and remainder of int division^characteristic=C stdlib interface;function=computes quotient and remainder of int division
C strlen^strlen^C software interface^C string interface;reports length before first null character^characteristic=C string interface;function=reports length before first null character
C strcpy^strcpy^C software interface^C string interface;copies null terminated string including terminating byte^characteristic=C string interface;function=copies null terminated string including terminating byte
C strncpy^strncpy^C software interface^C string interface;copies at most specified count padding with null bytes when needed^characteristic=C string interface;function=copies at most specified count padding with null bytes when needed
C strcmp^strcmp^C software interface^C string interface;compares strings lexicographically as unsigned characters^characteristic=C string interface;function=compares strings lexicographically as unsigned characters
C strncmp^strncmp^C software interface^C string interface;compares bounded prefix of two strings^characteristic=C string interface;function=compares bounded prefix of two strings
C strchr^strchr^C software interface^C string interface;finds first occurrence of character in string^characteristic=C string interface;function=finds first occurrence of character in string
C strrchr^strrchr^C software interface^C string interface;finds last occurrence of character in string^characteristic=C string interface;function=finds last occurrence of character in string
C strstr^strstr^C software interface^C string interface;finds first occurrence of substring^characteristic=C string interface;function=finds first occurrence of substring
C strspn^strspn^C software interface^C string interface;counts initial characters belonging to accepted set^characteristic=C string interface;function=counts initial characters belonging to accepted set
C strcspn^strcspn^C software interface^C string interface;counts initial characters outside rejected set^characteristic=C string interface;function=counts initial characters outside rejected set
C strpbrk^strpbrk^C software interface^C string interface;locates initial character belonging to accepted set^characteristic=C string interface;function=locates initial character belonging to accepted set
C strtok^strtok^C software interface^C string interface;splits mutable string using delimiter set and saved traversal state^characteristic=C string interface;function=splits mutable string using delimiter set and saved traversal state
C strcat^strcat^C software interface^C string interface;appends source string to end of destination^characteristic=C string interface;function=appends source string to end of destination
C strncat^strncat^C software interface^C string interface;appends bounded prefix and null terminator to destination^characteristic=C string interface;function=appends bounded prefix and null terminator to destination
C memcpy^memcpy^C software interface^C string interface;copies byte sequence between nonoverlapping memory areas^characteristic=C string interface;function=copies byte sequence between nonoverlapping memory areas
C memmove^memmove^C software interface^C string interface;copies overlapping or nonoverlapping byte sequence safely^characteristic=C string interface;function=copies overlapping or nonoverlapping byte sequence safely
C memset^memset^C software interface^C string interface;fills bytes with converted unsigned character value^characteristic=C string interface;function=fills bytes with converted unsigned character value
C memcmp^memcmp^C software interface^C string interface;compares sequences of unsigned bytes^characteristic=C string interface;function=compares sequences of unsigned bytes
C memchr^memchr^C software interface^C string interface;searches byte sequence for first specified value^characteristic=C string interface;function=searches byte sequence for first specified value
C strerror^strerror^C software interface^C string interface;obtains string describing error number^characteristic=C string interface;function=obtains string describing error number
""")
infer=G.infer
