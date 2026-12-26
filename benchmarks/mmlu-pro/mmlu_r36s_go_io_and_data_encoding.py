# SPDX-License-Identifier: Apache-2.0
"""Typed go io and data encoding identities and mechanistic relations."""
from mmlu_r30s_common import make_graph
G=make_graph("go_io_and_data_encoding_r36", """
go io Reader^^Go standard library facility^byte sequence read interface;populates provided buffer and returns count with possible error^characteristic=byte sequence read interface;function=populates provided buffer and returns count with possible error
go io Writer^^Go standard library facility^byte sequence write interface;accepts buffer and returns count with possible error^characteristic=byte sequence write interface;function=accepts buffer and returns count with possible error
go io Closer^^Go standard library facility^resource close interface;exposes method to release resource^characteristic=resource close interface;function=exposes method to release resource
go io Seeker^^Go standard library facility^stream positioning interface;changes position relative to origin^characteristic=stream positioning interface;function=changes position relative to origin
go io MultiReader^^Go standard library facility^concatenated reader constructor;reads from component readers in sequence^characteristic=concatenated reader constructor;function=reads from component readers in sequence
go io MultiWriter^^Go standard library facility^duplicating writer constructor;writes supplied bytes to multiple writers^characteristic=duplicating writer constructor;function=writes supplied bytes to multiple writers
go io TeeReader^^Go standard library facility^reader with writing side effect;copies consumed data to writer while reading source^characteristic=reader with writing side effect;function=copies consumed data to writer while reading source
go io LimitReader^^Go standard library facility^reader limiting total delivered bytes;ends after specified number of bytes^characteristic=reader limiting total delivered bytes;function=ends after specified number of bytes
go io Pipe^^Go standard library facility^synchronous in memory read write pair;connects reading side directly to writing side^characteristic=synchronous in memory read write pair;function=connects reading side directly to writing side
go io Copy^^Go standard library facility^stream transfer helper;copies source reader content into destination writer^characteristic=stream transfer helper;function=copies source reader content into destination writer
go bufio Scanner^^Go standard library facility^token based buffered input reader;iterates tokens according to split function^characteristic=token based buffered input reader;function=iterates tokens according to split function
go bufio Writer Flush^^Go standard library facility^buffered writer completion operation;forwards retained buffered bytes to underlying writer^characteristic=buffered writer completion operation;function=forwards retained buffered bytes to underlying writer
go strings Builder^^Go standard library facility^incremental string construction facility;supports efficient accumulation of text^characteristic=incremental string construction facility;function=supports efficient accumulation of text
go strings Reader^^Go standard library facility^read only stream over string data;implements byte reading and seeking^characteristic=read only stream over string data;function=implements byte reading and seeking
go bytes Buffer^^Go standard library facility^variable sized in memory byte buffer;supports readable and writable byte stream^characteristic=variable sized in memory byte buffer;function=supports readable and writable byte stream
go encoding json Marshal^^Go standard library facility^JSON serialization function;converts supported Go values to JSON representation^characteristic=JSON serialization function;function=converts supported Go values to JSON representation
go encoding json Decoder^^Go standard library facility^streaming JSON parsing object;reads successive encoded values from byte stream^characteristic=streaming JSON parsing object;function=reads successive encoded values from byte stream
go encoding json RawMessage^^Go standard library facility^raw encoded JSON value container;allows delayed decoding of subvalue^characteristic=raw encoded JSON value container;function=allows delayed decoding of subvalue
go encoding xml Decoder^^Go standard library facility^XML token reader;parses successive elements and character data^characteristic=XML token reader;function=parses successive elements and character data
go encoding csv Reader^^Go standard library facility^comma separated record parser;reads parsed fields from textual input^characteristic=comma separated record parser;function=reads parsed fields from textual input
go encoding binary BigEndian^^Go standard library facility^byte order conversion implementation;encodes high significance byte first^characteristic=byte order conversion implementation;function=encodes high significance byte first
go encoding binary LittleEndian^^Go standard library facility^byte order conversion implementation;encodes low significance byte first^characteristic=byte order conversion implementation;function=encodes low significance byte first
go compress gzip Reader^^Go standard library facility^gzip format decompression stream;exposes uncompressed data through reader interface^characteristic=gzip format decompression stream;function=exposes uncompressed data through reader interface
go archive tar Reader^^Go standard library facility^sequential tar archive reader;advances through archived headers and file contents^characteristic=sequential tar archive reader;function=advances through archived headers and file contents
go hash Hash interface^^Go standard library facility^incremental digest calculation interface;supports appending digest to byte slice^characteristic=incremental digest calculation interface;function=supports appending digest to byte slice
""")
infer=G.infer
