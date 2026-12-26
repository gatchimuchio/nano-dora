# SPDX-License-Identifier: Apache-2.0
"""Typed unix shell utilities 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("unix_shell_utilities_2_r34","""
realpath utility^^command line utility^pathname canonicalization utility;resolves pathname to absolute canonical representation^characteristic=pathname canonicalization utility;function=resolves pathname to absolute canonical representation
basename utility^^command line utility^pathname component utility;removes directories and optional suffix from pathname^characteristic=pathname component utility;function=removes directories and optional suffix from pathname
dirname utility^^command line utility^pathname directory utility;extracts directory portion of pathname^characteristic=pathname directory utility;function=extracts directory portion of pathname
mktemp utility^^command line utility^temporary pathname creation utility;creates temporary file or directory with unique name^characteristic=temporary pathname creation utility;function=creates temporary file or directory with unique name
chmod utility^^command line utility^permission alteration utility;sets filesystem permission mode bits^characteristic=permission alteration utility;function=sets filesystem permission mode bits
chown utility^^command line utility^ownership alteration utility;changes owner and optionally group of files^characteristic=ownership alteration utility;function=changes owner and optionally group of files
chgrp utility^^command line utility^group alteration utility;changes group ownership of files^characteristic=group alteration utility;function=changes group ownership of files
umask utility^^command line utility^file creation permission mask utility;controls permissions removed from newly created objects^characteristic=file creation permission mask utility;function=controls permissions removed from newly created objects
touch utility^^command line utility^timestamp alteration utility;updates file access or modification timestamps^characteristic=timestamp alteration utility;function=updates file access or modification timestamps
cp utility^^command line utility^file duplication utility;copies file data and optionally metadata^characteristic=file duplication utility;function=copies file data and optionally metadata
mv utility^^command line utility^file relocation utility;moves or renames files^characteristic=file relocation utility;function=moves or renames files
mkdir utility^^command line utility^directory creation utility;creates directories^characteristic=directory creation utility;function=creates directories
rmdir utility^^command line utility^empty directory removal utility;removes directories that are empty^characteristic=empty directory removal utility;function=removes directories that are empty
tar utility^^command line utility^archive manipulation utility;creates lists extracts or updates tape archives^characteristic=archive manipulation utility;function=creates lists extracts or updates tape archives
gzip utility^^command line utility^deflate compression utility;compresses or decompresses gzip streams^characteristic=deflate compression utility;function=compresses or decompresses gzip streams
bzip2 utility^^command line utility^block sorting compression utility;compresses or decompresses bzip2 files^characteristic=block sorting compression utility;function=compresses or decompresses bzip2 files
xz utility^^command line utility^LZMA2 compression utility;compresses or decompresses xz streams^characteristic=LZMA2 compression utility;function=compresses or decompresses xz streams
unzip utility^^command line utility^ZIP archive extraction utility;lists or extracts ZIP archives^characteristic=ZIP archive extraction utility;function=lists or extracts ZIP archives
date utility^^command line utility^calendar display utility;prints or sets system date and time^characteristic=calendar display utility;function=prints or sets system date and time
cal utility^^command line utility^calendar layout utility;shows calendar in month or year format^characteristic=calendar layout utility;function=shows calendar in month or year format
env utility^^command line utility^environment execution utility;runs program with modified environment variables^characteristic=environment execution utility;function=runs program with modified environment variables
printenv utility^^command line utility^environment reporting utility;prints environment variable values^characteristic=environment reporting utility;function=prints environment variable values
pwd utility^^command line utility^working directory reporting utility;prints current working directory pathname^characteristic=working directory reporting utility;function=prints current working directory pathname
which utility^^command line utility^program path locating utility;reports external executable selected from path search^characteristic=program path locating utility;function=reports external executable selected from path search
id utility^^command line utility^identity reporting utility;reports user and group identifiers^characteristic=identity reporting utility;function=reports user and group identifiers
whoami utility^^command line utility^effective user reporting utility;prints effective user name^characteristic=effective user reporting utility;function=prints effective user name
groups utility^^command line utility^group membership reporting utility;prints group names for users^characteristic=group membership reporting utility;function=prints group names for users
""")
infer=G.infer
