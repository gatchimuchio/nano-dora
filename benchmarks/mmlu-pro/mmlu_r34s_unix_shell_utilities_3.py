# SPDX-License-Identifier: Apache-2.0
"""Typed unix shell utilities 3 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("unix_shell_utilities_3_r34","""
uname utility^^command line utility^system identification utility;reports kernel and system information^characteristic=system identification utility;function=reports kernel and system information
uptime utility^^command line utility^running duration reporting utility;reports current uptime and system load^characteristic=running duration reporting utility;function=reports current uptime and system load
ps utility^^command line utility^process status utility;reports snapshot of existing processes^characteristic=process status utility;function=reports snapshot of existing processes
top utility^^command line utility^interactive process monitoring utility;displays dynamically updated process activity^characteristic=interactive process monitoring utility;function=displays dynamically updated process activity
nice utility^^command line utility^priority adjustment execution utility;starts command with modified niceness^characteristic=priority adjustment execution utility;function=starts command with modified niceness
renice utility^^command line utility^existing process priority adjustment utility;changes niceness of running processes^characteristic=existing process priority adjustment utility;function=changes niceness of running processes
time utility^^command line utility^process resource timing utility;reports elapsed and processor time for command^characteristic=process resource timing utility;function=reports elapsed and processor time for command
sleep utility^^command line utility^execution delay utility;waits for specified time interval^characteristic=execution delay utility;function=waits for specified time interval
test utility^^command line utility^conditional evaluation utility;evaluates string numeric or file predicates^characteristic=conditional evaluation utility;function=evaluates string numeric or file predicates
expr utility^^command line utility^expression evaluation utility;evaluates operands and expression operators^characteristic=expression evaluation utility;function=evaluates operands and expression operators
printf utility^^command line utility^formatted output utility;prints arguments according to format string^characteristic=formatted output utility;function=prints arguments according to format string
seq utility^^command line utility^number sequence utility;prints numerical progression^characteristic=number sequence utility;function=prints numerical progression
yes utility^^command line utility^repeated text emission utility;repeatedly emits specified string^characteristic=repeated text emission utility;function=repeatedly emits specified string
fold utility^^command line utility^line width formatting utility;wraps lines at specified width^characteristic=line width formatting utility;function=wraps lines at specified width
expand utility^^command line utility^tab expansion utility;converts tab characters to spaces^characteristic=tab expansion utility;function=converts tab characters to spaces
unexpand utility^^command line utility^space compression utility;converts appropriate spaces to tabs^characteristic=space compression utility;function=converts appropriate spaces to tabs
nl utility^^command line utility^line numbering utility;numbers lines according to specified rules^characteristic=line numbering utility;function=numbers lines according to specified rules
split utility^^command line utility^file segmentation utility;partitions input into smaller output files^characteristic=file segmentation utility;function=partitions input into smaller output files
csplit utility^^command line utility^context based file segmentation utility;splits file at context specified boundaries^characteristic=context based file segmentation utility;function=splits file at context specified boundaries
iconv utility^^command line utility^character encoding conversion utility;converts text from one character encoding to another^characteristic=character encoding conversion utility;function=converts text from one character encoding to another
""")
infer=G.infer
