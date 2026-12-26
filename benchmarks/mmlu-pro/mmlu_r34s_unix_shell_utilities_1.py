# SPDX-License-Identifier: Apache-2.0
"""Typed unix shell utilities 1 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("unix_shell_utilities_1_r34","""
grep utility^^command line utility^regular expression line selection utility;prints lines containing matching text pattern^characteristic=regular expression line selection utility;function=prints lines containing matching text pattern
sed utility^^command line utility^stream editor utility;applies scripted substitutions and line transformations^characteristic=stream editor utility;function=applies scripted substitutions and line transformations
awk utility^^command line utility^record and field processing utility;executes pattern action rules against input records^characteristic=record and field processing utility;function=executes pattern action rules against input records
cut utility^^command line utility^line field selection utility;extracts specified bytes characters or fields^characteristic=line field selection utility;function=extracts specified bytes characters or fields
paste utility^^command line utility^parallel line merging utility;combines corresponding lines from input files^characteristic=parallel line merging utility;function=combines corresponding lines from input files
join utility^^command line utility^sorted key table utility;joins matching records from two input files^characteristic=sorted key table utility;function=joins matching records from two input files
comm utility^^command line utility^sorted line comparison utility;reports lines unique or common to sorted inputs^characteristic=sorted line comparison utility;function=reports lines unique or common to sorted inputs
diff utility^^command line utility^text comparison utility;reports changes needed to transform one file into another^characteristic=text comparison utility;function=reports changes needed to transform one file into another
cmp utility^^command line utility^byte comparison utility;reports first differing bytes or file length difference^characteristic=byte comparison utility;function=reports first differing bytes or file length difference
sort utility^^command line utility^line ordering utility;sorts records according to comparison keys^characteristic=line ordering utility;function=sorts records according to comparison keys
uniq utility^^command line utility^adjacent line comparison utility;filters or counts adjacent matching lines^characteristic=adjacent line comparison utility;function=filters or counts adjacent matching lines
tr utility^^command line utility^character transformation utility;translates deletes or squeezes characters^characteristic=character transformation utility;function=translates deletes or squeezes characters
wc utility^^command line utility^text counting utility;counts lines words bytes or characters^characteristic=text counting utility;function=counts lines words bytes or characters
head utility^^command line utility^initial record selection utility;prints first portion of input^characteristic=initial record selection utility;function=prints first portion of input
tail utility^^command line utility^final record selection utility;prints last portion of input^characteristic=final record selection utility;function=prints last portion of input
tee utility^^command line utility^stream duplication utility;copies standard input to standard output and files^characteristic=stream duplication utility;function=copies standard input to standard output and files
xargs utility^^command line utility^argument construction utility;constructs command arguments from input items^characteristic=argument construction utility;function=constructs command arguments from input items
find utility^^command line utility^filesystem traversal utility;searches directory tree according to predicates^characteristic=filesystem traversal utility;function=searches directory tree according to predicates
du utility^^command line utility^disk usage reporting utility;estimates storage consumed by files and directories^characteristic=disk usage reporting utility;function=estimates storage consumed by files and directories
df utility^^command line utility^filesystem capacity reporting utility;reports filesystem storage availability^characteristic=filesystem capacity reporting utility;function=reports filesystem storage availability
stat utility^^command line utility^file metadata reporting utility;displays file attributes and status information^characteristic=file metadata reporting utility;function=displays file attributes and status information
file utility^^command line utility^file type identification utility;classifies file contents using signatures and heuristics^characteristic=file type identification utility;function=classifies file contents using signatures and heuristics
od utility^^command line utility^binary display utility;dumps input data in octal or other formats^characteristic=binary display utility;function=dumps input data in octal or other formats
hexdump utility^^command line utility^hexadecimal display utility;formats input bytes as numeric representations^characteristic=hexadecimal display utility;function=formats input bytes as numeric representations
strings utility^^command line utility^printable string extraction utility;extracts sequences of printable characters from binary files^characteristic=printable string extraction utility;function=extracts sequences of printable characters from binary files
ln utility^^command line utility^link creation utility;creates hard or symbolic filesystem links^characteristic=link creation utility;function=creates hard or symbolic filesystem links
readlink utility^^command line utility^symbolic link reporting utility;reports stored target of symbolic link^characteristic=symbolic link reporting utility;function=reports stored target of symbolic link
""")
infer=G.infer
