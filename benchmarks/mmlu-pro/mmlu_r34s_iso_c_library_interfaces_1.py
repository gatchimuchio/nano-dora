# SPDX-License-Identifier: Apache-2.0
"""Typed iso c library interfaces 1 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("iso_c_library_interfaces_1_r34","""
C fopen^fopen^C software interface^C stdio interface;opens named file with specified stream access mode^characteristic=C stdio interface;function=opens named file with specified stream access mode
C freopen^freopen^C software interface^C stdio interface;reassociates stream with named file and mode^characteristic=C stdio interface;function=reassociates stream with named file and mode
C fclose^fclose^C software interface^C stdio interface;flushes and closes file stream^characteristic=C stdio interface;function=flushes and closes file stream
C fflush^fflush^C software interface^C stdio interface;writes pending output from stream buffer^characteristic=C stdio interface;function=writes pending output from stream buffer
C setvbuf^setvbuf^C software interface^C stdio interface;controls stream buffering before ordinary input or output^characteristic=C stdio interface;function=controls stream buffering before ordinary input or output
C setbuf^setbuf^C software interface^C stdio interface;sets stream buffer or unbuffered mode^characteristic=C stdio interface;function=sets stream buffer or unbuffered mode
C fread^fread^C software interface^C stdio interface;reads array elements from file stream^characteristic=C stdio interface;function=reads array elements from file stream
C fwrite^fwrite^C software interface^C stdio interface;writes array elements to file stream^characteristic=C stdio interface;function=writes array elements to file stream
C fgetc^fgetc^C software interface^C stdio interface;reads one character as unsigned char converted to int^characteristic=C stdio interface;function=reads one character as unsigned char converted to int
C fputc^fputc^C software interface^C stdio interface;writes one character to stream^characteristic=C stdio interface;function=writes one character to stream
C fgets^fgets^C software interface^C stdio interface;reads bounded sequence including terminating newline if encountered^characteristic=C stdio interface;function=reads bounded sequence including terminating newline if encountered
C fputs^fputs^C software interface^C stdio interface;writes string to stream without terminating null^characteristic=C stdio interface;function=writes string to stream without terminating null
C ungetc^ungetc^C software interface^C stdio interface;pushes character back onto input stream^characteristic=C stdio interface;function=pushes character back onto input stream
C fseek^fseek^C software interface^C stdio interface;repositions file stream using offset and origin^characteristic=C stdio interface;function=repositions file stream using offset and origin
C ftell^ftell^C software interface^C stdio interface;reports current file position indicator^characteristic=C stdio interface;function=reports current file position indicator
C fgetpos^fgetpos^C software interface^C stdio interface;stores file position as fpos_t object^characteristic=C stdio interface;function=stores file position as fpos_t object
C fsetpos^fsetpos^C software interface^C stdio interface;restores saved file position indicator^characteristic=C stdio interface;function=restores saved file position indicator
C rewind^rewind^C software interface^C stdio interface;moves file position to beginning and clears error indicator^characteristic=C stdio interface;function=moves file position to beginning and clears error indicator
C feof^feof^C software interface^C stdio interface;tests stream end of file indicator^characteristic=C stdio interface;function=tests stream end of file indicator
C ferror^ferror^C software interface^C stdio interface;tests stream error indicator^characteristic=C stdio interface;function=tests stream error indicator
C clearerr^clearerr^C software interface^C stdio interface;clears stream error and end of file indicators^characteristic=C stdio interface;function=clears stream error and end of file indicators
C perror^perror^C software interface^C stdio interface;writes error message associated with errno^characteristic=C stdio interface;function=writes error message associated with errno
C fprintf^fprintf^C software interface^C stdio interface;formats and writes output to specified stream^characteristic=C stdio interface;function=formats and writes output to specified stream
C fscanf^fscanf^C software interface^C stdio interface;performs formatted input from specified stream^characteristic=C stdio interface;function=performs formatted input from specified stream
C snprintf^snprintf^C software interface^C stdio interface;writes formatted text with specified destination size bound^characteristic=C stdio interface;function=writes formatted text with specified destination size bound
C vsnprintf^vsnprintf^C software interface^C stdio interface;writes bounded formatted text using va_list argument^characteristic=C stdio interface;function=writes bounded formatted text using va_list argument
C tmpfile^tmpfile^C software interface^C stdio interface;opens temporary binary update stream for automatic deletion^characteristic=C stdio interface;function=opens temporary binary update stream for automatic deletion
C remove^remove^C software interface^C stdio interface;deletes named file^characteristic=C stdio interface;function=deletes named file
C rename^rename^C software interface^C stdio interface;changes file pathname^characteristic=C stdio interface;function=changes file pathname
C malloc^malloc^C software interface^C stdlib interface;allocates memory with indeterminate initial contents^characteristic=C stdlib interface;function=allocates memory with indeterminate initial contents
C calloc^calloc^C software interface^C stdlib interface;allocates array storage initialized to all bits zero^characteristic=C stdlib interface;function=allocates array storage initialized to all bits zero
C realloc^realloc^C software interface^C stdlib interface;changes size of allocated memory object preserving initial portion if successful^characteristic=C stdlib interface;function=changes size of allocated memory object preserving initial portion if successful
C free^free^C software interface^C stdlib interface;deallocates object allocated by memory allocation function^characteristic=C stdlib interface;function=deallocates object allocated by memory allocation function
C aligned_alloc^aligned_alloc^C software interface^C stdlib interface;allocates storage with requested alignment and supported size^characteristic=C stdlib interface;function=allocates storage with requested alignment and supported size
""")
infer=G.infer
