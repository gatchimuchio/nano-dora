# SPDX-License-Identifier: Apache-2.0
"""Typed iso c library interfaces 3 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("iso_c_library_interfaces_3_r34","""
C isalpha^isalpha^C software interface^C ctype interface;tests character for alphabetic classification^characteristic=C ctype interface;function=tests character for alphabetic classification
C isdigit^isdigit^C software interface^C ctype interface;tests decimal digit classification^characteristic=C ctype interface;function=tests decimal digit classification
C isalnum^isalnum^C software interface^C ctype interface;tests alphabetic or digit classification^characteristic=C ctype interface;function=tests alphabetic or digit classification
C isxdigit^isxdigit^C software interface^C ctype interface;tests hexadecimal digit classification^characteristic=C ctype interface;function=tests hexadecimal digit classification
C isspace^isspace^C software interface^C ctype interface;tests whitespace character classification^characteristic=C ctype interface;function=tests whitespace character classification
C ispunct^ispunct^C software interface^C ctype interface;tests printing punctuation character classification^characteristic=C ctype interface;function=tests printing punctuation character classification
C isupper^isupper^C software interface^C ctype interface;tests uppercase alphabetic character classification^characteristic=C ctype interface;function=tests uppercase alphabetic character classification
C islower^islower^C software interface^C ctype interface;tests lowercase alphabetic character classification^characteristic=C ctype interface;function=tests lowercase alphabetic character classification
C toupper^toupper^C software interface^C ctype interface;maps lowercase character to uppercase counterpart^characteristic=C ctype interface;function=maps lowercase character to uppercase counterpart
C tolower^tolower^C software interface^C ctype interface;maps uppercase character to lowercase counterpart^characteristic=C ctype interface;function=maps uppercase character to lowercase counterpart
C frexp^frexp^C software interface^C math interface;decomposes floating point value into normalized fraction and binary exponent^characteristic=C math interface;function=decomposes floating point value into normalized fraction and binary exponent
C ldexp^ldexp^C software interface^C math interface;multiplies floating point value by integral power of two^characteristic=C math interface;function=multiplies floating point value by integral power of two
C modf^modf^C software interface^C math interface;separates floating point value into integral and fractional parts^characteristic=C math interface;function=separates floating point value into integral and fractional parts
C fmod^fmod^C software interface^C math interface;computes floating remainder with truncated quotient^characteristic=C math interface;function=computes floating remainder with truncated quotient
C remainder^remainder^C software interface^C math interface;computes floating remainder using nearest integer quotient^characteristic=C math interface;function=computes floating remainder using nearest integer quotient
C nextafter^nextafter^C software interface^C math interface;returns adjacent representable floating point value in specified direction^characteristic=C math interface;function=returns adjacent representable floating point value in specified direction
C copysign^copysign^C software interface^C math interface;combines magnitude of one value with sign of another^characteristic=C math interface;function=combines magnitude of one value with sign of another
C hypot^hypot^C software interface^C math interface;computes hypotenuse length avoiding undue overflow and underflow^characteristic=C math interface;function=computes hypotenuse length avoiding undue overflow and underflow
C fma^fma^C software interface^C math interface;computes fused product and sum with single rounding^characteristic=C math interface;function=computes fused product and sum with single rounding
C expm1^expm1^C software interface^C math interface;computes exponential minus one accurately near zero^characteristic=C math interface;function=computes exponential minus one accurately near zero
C log1p^log1p^C software interface^C math interface;computes natural logarithm of one plus argument accurately near zero^characteristic=C math interface;function=computes natural logarithm of one plus argument accurately near zero
C tgamma^tgamma^C software interface^C math interface;computes gamma function^characteristic=C math interface;function=computes gamma function
C lgamma^lgamma^C software interface^C math interface;computes natural logarithm of absolute gamma function^characteristic=C math interface;function=computes natural logarithm of absolute gamma function
C strftime^strftime^C software interface^C time interface;formats broken down time according to format string^characteristic=C time interface;function=formats broken down time according to format string
C difftime^difftime^C software interface^C time interface;computes difference in calendar time in seconds^characteristic=C time interface;function=computes difference in calendar time in seconds
C mktime^mktime^C software interface^C time interface;converts broken down local time to calendar time^characteristic=C time interface;function=converts broken down local time to calendar time
C gmtime^gmtime^C software interface^C time interface;converts calendar time to broken down UTC representation^characteristic=C time interface;function=converts calendar time to broken down UTC representation
C localtime^localtime^C software interface^C time interface;converts calendar time to broken down local representation^characteristic=C time interface;function=converts calendar time to broken down local representation
C clock^clock^C software interface^C time interface;reports approximation to processor time consumed by program^characteristic=C time interface;function=reports approximation to processor time consumed by program
C time^time^C software interface^C time interface;obtains current calendar time representation^characteristic=C time interface;function=obtains current calendar time representation
C wcslen^wcslen^C software interface^C wchar interface;counts wide characters before wide null terminator^characteristic=C wchar interface;function=counts wide characters before wide null terminator
C wcscmp^wcscmp^C software interface^C wchar interface;compares wide character strings^characteristic=C wchar interface;function=compares wide character strings
C wcstol^wcstol^C software interface^C wchar interface;parses wide character string to long integer^characteristic=C wchar interface;function=parses wide character string to long integer
C mbrtowc^mbrtowc^C software interface^C wchar interface;converts multibyte sequence to wide character with conversion state^characteristic=C wchar interface;function=converts multibyte sequence to wide character with conversion state
""")
infer=G.infer
