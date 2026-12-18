"""Closed-choice playback, media queries and local device command witnesses.

This module interprets inert candidate text only. It never controls hardware.
An artist is not a song title. Where the schema requires an individual track,
a candidate's choice of an unnamed title is not grounded by the request.
"""
from __future__ import annotations

from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import proof as base


def _plain(s):
    return " ".join(s.casefold().replace("’", "'").split())


def _mentioned(q, item):
    text = _plain(str(item))
    return bool(text and re.search(r"(?<!\w)" + re.escape(text) + r"(?!\w)", q))


def _spelling(q, value):
    """An exact spelling or one missing/repeated letter in a long name."""
    value = _plain(value)
    if _mentioned(q, value):
        return True
    if not re.fullmatch("[a-z]{4,}(?: [a-z]+)*", value):
        return False
    first, _, rest = value.partition(" ")
    variants = set()
    for i, ch in enumerate(first):
        if len(first) >= 7:
            variants.add(first[:i] + first[i+1:])
        variants.add(first[:i] + ch + first[i:])
    return sum(_mentioned(q, (v + " " + rest).strip()) for v in variants) == 1


def _ask(replies, topic, field):
    hits = [i for i, text in replies if re.search(topic, text)
            and not re.search(r"\b(?:cannot|can't|unable|already|done|started|playing now)\b", text)]
    if len(hits) == 1:
        return hits[0], "missing", ("required=" + field, "unique relevant clarification")


def _alarm(q, args):
    if "alarm" not in q or set(args) != {"new_alarm_time", "new_alarm_name"}:
        return None
    title = _plain(args["new_alarm_name"])
    if not re.search(r"\blabel(?:ed|led)? ['\"]?" + re.escape(title) + r"['\"]?[?.!]?$", q):
        return None
    clocks = re.findall(r"\b(?:at|for) (1[0-2]|[1-9])(?::([0-5][0-9]))? (?:in the )?(am|pm|afternoon|morning|evening)\b", q)
    if len(clocks) != 1 or re.search(r"\b(?:tomorrow|weekly|daily|weekday|weekend|every|next)\b", q):
        return None
    h, minute, marker = clocks[0]
    hour = int(h) % 12 + 12*(marker not in ("am", "morning"))
    if args["new_alarm_time"] == f"{hour:02d}:{minute or '00'}":
        return "alarm", ("named alarm", "12-hour to 24-hour conversion")


def _appliance(q, props, args):
    if set(args) != {"command"} or not isinstance(args["command"], str):
        return None
    command = args["command"]
    if command not in props["command"].get("enum", []):
        return None
    parts = tuple(_plain(s) for s in command.split(","))
    if len(parts) != 3 or not all(parts):
        return None
    if re.fullmatch(r"(?:(?:hey )?(?:perform|do|execute) )?" + r"[, ]+".join(map(re.escape, parts)) + r"[.!?]?", q):
        return "appliance", ("declared command", "ordered literal components")
    # Use the room, appliance, and action separately. Require the actual
    # control vocabulary to be explicitly available in the declaration.
    room = {"거실": "living room", "다용도실": "utility room", "침실": "bedroom", "주방": "kitchen"}
    item = {"통돌이": "washing machine", "에어컨": "air conditioner", "세탁기": "washing machine"}
    action = {"중지": "stop", "실행": "turn on", "시작": "start", "종료": "turn off"}
    r, d, a = parts
    if r in room and d in item and a in action:
        phrase = rf"(?:(?:could|can|would) you )?(?:please )?{action[a]} (?:the )?{item[d]} in (?:the )?{room[r]}[.!?]?"
        if re.fullmatch(phrase, q):
            return "appliance", ("declared command", "room, device and operation matched")


def _lookup(q, args):
    if not args or set(args) - {"album", "genre", "artist", "year"}:
        return None
    if not re.search(r"\b(?:songs?|tracks?|tunes?|music|album)\b", q):
        return None
    if re.search(r"\b(?:alternatively|either|or|except|without|instead|exclude|after|before)\b", q):
        return None
    for key, value in args.items():
        if key == "genre":
            aliases = {"country": ("hillbilly",), "rock": ("rock-and-roll",), "pop": ("popular songs",)}
            if not _spelling(q, value) and not any(_mentioned(q, a) for a in aliases.get(value.lower(), ())):
                return None
        elif key == "year":
            year = str(value)
            if not re.fullmatch(r"(?:19|20)\d\d", year):
                return None
            ago = re.search(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|\d{1,2}) years? ago (?:of|from) (\d{4})\b", q)
            if ago:
                n = int(ago[1]) if ago[1].isdigit() else "zero one two three four five six seven eight nine ten".split().index(ago[1])
                if int(ago[2]) - n != int(year):
                    return None
            elif not _mentioned(q, year) and not re.search(r"(?<!\w)'" + year[-2:] + r"(?!\w)", q):
                return None
        elif not _mentioned(q, value):
            return None
    if "album" in q and "album" not in args:
        return None
    if "year" not in args and re.search(r"\b(?:19|20)\d\d\b|'\d\d\b|last year", q):
        return None
    return "catalogue", ("filters=" + ",".join(sorted(args)), "declared search filters grounded")


def _play(q, args, props, required, replies):
    if not re.search(r"\b(?:play|listen|hear|playing)\b", q):
        return None
    if set(args) - {"track", "artist", "query", "device", "device_id", "album", "song_id",
                    "volume", "play", "autoplay", "quality"}:
        return None
    field = next((k for k in ("query", "track", "song_id") if k in required), None)
    if not field or not isinstance(args.get(field, ""), str):
        return None
    raw = _plain(args.get(field, ""))
    artist = _plain(args.get("artist", ""))
    if raw.startswith("track:"):
        title, _, embedded = raw[6:].partition(" artist:")
        title = title.strip()
        if artist and embedded and artist != embedded:
            return None
        artist = embedded or artist
    elif field == "query" and " by " in raw:
        title, _, artist = raw.partition(" by ")
    else:
        title = raw
    if artist and not _spelling(q, artist):
        artist = ""
        if title and _mentioned(q, title):
            return None
    # "A track from the album" delegates selection to the player. A
    # title question presupposes a restriction the user never imposed.
    # If the call also omits the required track, neither has a witness.
    if (field == "track" and not title
            and re.search(r"\b(?:a|any|one) (?:song|track) from (?:the )?album\b", q)
            and args.get("album") and _mentioned(q, args["album"])):
        return None
    if field == "track" and title in {"any", "dontcare"}:
        # Requests for a selection from an artist can explicitly delegate the
        # choice. A wildcard denotes that delegation, never a literal title.
        if not artist or set(args) - {"track", "artist", "device"}:
            return None
        if not re.search(r"\bplay (?:me )?(?:some(?: [\w-]+)? songs|something|tracks|songs|any (?:song|track)) "
                         r"by (?:the artist )?" + re.escape(artist) + r"(?!\w)", q):
            return None
        if re.search(r"\b(?:album|named|called|title|specific|except|only|from|latest|first|last)\b", q):
            return None
        device = args.get("device", props.get("device", {}).get("default"))
        rooms = [v for v in props.get("device", {}).get("enum", []) if _mentioned(q, v)]
        if ("device" in args or rooms) and rooms != [device]:
            return None
        return "artist_selection", ("artist matched", "user delegates selection", "wildcard=" + title)
    unknown = not title or not _mentioned(q, title)
    if unknown:
        # A different title, a quoted passage or a free imperative can
        # already identify a song even when the offered query disagrees.
        if re.search(r"""["“]|(?<!\w)'[^']+'|(?:called|titled|named)\b""", q):
            return None
        generic = re.search(r"\b(?:(?:a|the|some) (?:song|music|track)|listen to music|"
                            r"(?:play|hear) (?:me )?(?:tracks?|something)|(?:any|some) [a-z]+ songs|"
                            r"what song would you like to play)\b", q)
        if not generic or re.search(r"\b(?:song|track) (?!by |from |on |and |would |to |at |in |for )[a-z]{2,}", q):
            return None
        if " by " in q and not artist:
            return None
        if artist and not _mentioned(q, artist):
            return None
        return _ask(replies, r"\b(?:title|track|name of the song|song name|song, artist)\b", field)
    if " by " in q and not artist:
        return None
    if not re.search(r"(?:\bplay (?:the song |the track |high quality )?|\b(?:song|track) |\b(?:to|hear) )['\"“]?"
                     + re.escape(title) + r"(?!\w)", q):
        return None
    if artist and not re.search(r"\bby (?:the artist )?", q):
        return None
    if set(required) - set(args):
        return None
    if "speaker" in q and "device_id" in props and "device_id" not in args:
        return None
    if any(k in args and not _mentioned(q, args[k]) for k in ("device_id", "album", "device", "quality")):
        return None
    if "volume" in args:
        v = args["volume"]
        if type(v) is not int or not 0 <= v <= 100:
            return None
        if not re.search(rf"\bvolume (?:level )?{v}\b", q) and not (v == 100 and "full volume" in q):
            return None
    elif "volume" in q:
        return None
    if any(k in args and args[k] is not True for k in ("autoplay", "play")):
        return None
    return "playback", ("title mentioned", "artist bound" if artist else "title only", "fields=" + ",".join(sorted(args)))


def _inspect(question, choices, materials):
    q = _plain(question)
    if not q or len(q) > 600 or re.search(
            r"\b(?:films?|movies?|events?|cinema|concert|tickets?|instead|except|ignore|password|credential)\b", q):
        return None
    tools = {}
    for m in materials:
        obj = base._load_object(m.get("本文")) if isinstance(m, dict) else None
        if not obj or not base._valid_schema(obj.get("parameters")):
            return None
        name = obj.get("name")
        if not isinstance(name, str) or not name.strip() or name in tools:
            return None
        tools[name] = obj
    calls, replies = [], []
    for i, value in enumerate(choices):
        if value.strip().startswith(("{", "[")):
            obj = base._load_object(value)
            if not obj or set(obj) != {"name", "arguments"}:
                return None
            calls.append((i, obj))
        elif value.count("?") == 1:
            replies.append((i, _plain(value)))
    if len(calls) != 1:
        return None
    index, call = calls[0]
    name, args = call["name"], call["arguments"]
    if not isinstance(name, str) or name not in tools or not isinstance(args, dict):
        return None
    spec = tools[name]["parameters"]
    props, required = spec["properties"], set(spec.get("required", []))
    if set(args) - props.keys() or any(not base._type_ok(v, props[k]) for k, v in args.items()):
        return None
    action = re.sub(r"[^a-z]+", " ", name.lower()).strip()
    scope = q
    if isinstance(args.get("album"), str) and args["album"] and "music" in action:
        # "not" inside an explicitly named album is part of its title.
        scope = re.sub(r"\balbum (?:called |named )" + re.escape(_plain(args["album"])) + r"(?!\w)",
                       "album named selection", scope)
    if base._NEGATED.search(scope):
        return None
    if re.search(r"play", action) and re.search(r"song|music|media|track|spotify", action):
        result = _play(q, args, props, required, replies)
        if result and result[1] == "missing":
            return result
    elif "speech" in action and "text" in required and re.search(r"audio|voice|speech|spoken", q):
        if not _mentioned(q, args.get("text", "")):
            if re.search(r"\b(?:the given|a|the) (?:phrase|text|sentence) (?:into|in|to)\b", q) and not re.search(r"""["“]|(?<!\w)'[^']+'""", q):
                return _ask(replies, r"\b(?:phrase|text|sentence)\b", "text")
            return None
        locales = {"spanish": "es", "english": "en", "german": "de", "italian": "it",
                   "chinese": "zh", "french": "fr", "japanese": "ja", "korean": "ko"}
        languages = [v for k, v in locales.items() if _mentioned(q, k)]
        if len(languages) != 1 or not re.search(r"\b(?:text|phrase|sentence) ['\"]", q):
            return None
        if _plain(args.get("language", "")).split("-")[0] != languages[0]:
            return None
        if set(args) - {"text", "language", "gender", "format"}:
            return None
        for field in ("gender", "format"):
            option = props.get(field, {})
            hits = [v for v in option.get("enum", []) if _mentioned(q, v)]
            if (hits or field in args) and hits != [args.get(field, option.get("default"))]:
                return None
        result = "speech", ("quoted text", "language=" + languages[0], "format and voice checked")
    elif "video" in action and "title" in required and set(args) == {"title", "publisher", "tags"}:
        if (not _mentioned(q, args["title"]) and _mentioned(q, args["publisher"]) and args["tags"]
                and all(_mentioned(q, t) for t in args["tags"])
                and re.search(r"\b(?:a|any) (?:youtube )?video with tags\b", q)
                and not re.search(r"\b(?:called|named|title)\b", q)):
            return _ask(replies, r"\btitle\b", "title")
        return None
    elif "alarm" in action and re.search("add|set", action):
        result = _alarm(q, args)
    elif "appliance" in action:
        result = _appliance(q, props, args)
    elif re.search("lookup|search|find", action) and re.search(r"music|songs?|tracks?", action):
        result = _lookup(q, args)
    else:
        return None
    if result is None or required - args.keys():
        return None
    return index, result[0], result[1]


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question, str) or not isinstance(choices, (tuple, list))
            or len(choices) != 4 or not all(isinstance(c, str) and c.strip() for c in choices)
            or len({_plain(c) for c in choices}) != 4 or not isinstance(materials, (tuple, list))):
        return None
    try:
        result = _inspect(question, choices, materials)
        if result is None:
            return None
        i, rule, facts = result
        payload = json.dumps([question, sorted(choices), choices[i], sorted(m["本文"] for m in materials)])
        digest = sha256(payload.encode()).hexdigest()
        return Evidence(i, "when2call.media." + rule, facts + ("input-sha256=" + digest,))
    except (ValueError, TypeError, AttributeError, OverflowError, RecursionError):
        return None


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int or not 0 <= proof.index < 4:
        return False
    if propose(question, choices, materials, kind) != proof:
        return False
    return propose(question, choices[::-1], materials, kind) == Evidence(3 - proof.index, proof.rule, proof.facts)
