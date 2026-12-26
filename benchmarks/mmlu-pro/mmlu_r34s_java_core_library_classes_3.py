# SPDX-License-Identifier: Apache-2.0
"""Typed java core library classes 3 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("java_core_library_classes_3_r34","""
Java BigDecimal^BigDecimal^Java software interface^Java numeric class interface;represents arbitrary precision decimal numbers^characteristic=Java numeric class interface;function=represents arbitrary precision decimal numbers
Java Optional^Optional^Java software interface^Java util class interface;represents nullable presence through explicit container operations^characteristic=Java util class interface;function=represents nullable presence through explicit container operations
Java Spliterator^Spliterator^Java software interface^Java util class interface;partitions and traverses elements of source^characteristic=Java util class interface;function=partitions and traverses elements of source
Java Scanner^Scanner^Java software interface^Java util class interface;parses primitive values and strings from text^characteristic=Java util class interface;function=parses primitive values and strings from text
Java Formatter^Formatter^Java software interface^Java util class interface;interprets formatted output specifiers^characteristic=Java util class interface;function=interprets formatted output specifiers
Java ResourceBundle^ResourceBundle^Java software interface^Java util class interface;loads locale specific resources^characteristic=Java util class interface;function=loads locale specific resources
Java BitSet^BitSet^Java software interface^Java util class interface;represents growable sequence of bits^characteristic=Java util class interface;function=represents growable sequence of bits
Java UUID^^Java software interface^Java util class interface;represents immutable universally unique identifier^characteristic=Java util class interface;function=represents immutable universally unique identifier
Java Instant^Instant^Java software interface^Java time class interface;represents point on UTC timeline^characteristic=Java time class interface;function=represents point on UTC timeline
Java LocalDate^LocalDate^Java software interface^Java time class interface;represents calendar date without time zone^characteristic=Java time class interface;function=represents calendar date without time zone
Java LocalTime^^Java software interface^Java time class interface;represents time of day without date or zone^characteristic=Java time class interface;function=represents time of day without date or zone
Java LocalDateTime^LocalDateTime^Java software interface^Java time class interface;represents calendar date and time absent zone^characteristic=Java time class interface;function=represents calendar date and time absent zone
Java OffsetDateTime^OffsetDateTime^Java software interface^Java time class interface;represents date time with fixed UTC offset^characteristic=Java time class interface;function=represents date time with fixed UTC offset
Java ZonedDateTime^ZonedDateTime^Java software interface^Java time class interface;represents date time with time zone rules^characteristic=Java time class interface;function=represents date time with time zone rules
Java Duration^Duration^Java software interface^Java time class interface;represents time based amount of seconds and nanoseconds^characteristic=Java time class interface;function=represents time based amount of seconds and nanoseconds
Java Period^Period^Java software interface^Java time class interface;represents calendar based amount of years months days^characteristic=Java time class interface;function=represents calendar based amount of years months days
Java DateTimeFormatter^DateTimeFormatter^Java software interface^Java time class interface;formats and parses date time values^characteristic=Java time class interface;function=formats and parses date time values
Java ZoneId^ZoneId^Java software interface^Java time class interface;identifies time zone rule set^characteristic=Java time class interface;function=identifies time zone rule set
Java Stream^Stream^Java software interface^Java stream class interface;represents sequence supporting aggregate operations^characteristic=Java stream class interface;function=represents sequence supporting aggregate operations
Java IntStream^IntStream^Java software interface^Java stream class interface;represents primitive int stream^characteristic=Java stream class interface;function=represents primitive int stream
Java Collector^Collector^Java software interface^Java stream class interface;specifies mutable reduction operations^characteristic=Java stream class interface;function=specifies mutable reduction operations
Java Collectors^Collectors^Java software interface^Java stream class interface;provides common aggregation collector implementations^characteristic=Java stream class interface;function=provides common aggregation collector implementations
""")
infer=G.infer
