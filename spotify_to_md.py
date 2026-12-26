import json, re, sys  # json reads the transcript, re handles speaker titles, anchors and tags, sys reads the file name
from pathlib import Path

src = Path(sys.argv[1])                       # the transcript JSON
dst = src.with_suffix(".md")                  # output file, same name with .md
desc_file = src.with_name("description.txt")  # optional: the Spotify description, pasted as plain text
data = json.loads(src.read_text(encoding="utf-8"))

# ---- Settings you can edit ----
TITLE = ""
HEADING = ""  # shorter title shown in the body
SHOW = ""
EPISODE =  "" # episode number
PUBLISHED = "" # YYYY-MM-DD
GUESTS = [""]
SOURCE = "" # website or podcast feed URL, e.g. https://www.spotify.com/podcast/episode/abc123
SPEAKER_NAMES = {                             # replace Spotify's "Speaker N" labels once you know who is who
    "Speaker 1": "Speaker 1",
    "Speaker 2": "Speaker 2",
}
TAG_KEYWORDS = {                              # tag: word starts that suggest it
    "identity": ["identity"],
    "entrepreneurship": ["entrepreneur", "business"],
    "running": ["run", "marathon"],
    "stories": ["story", "stories"],
}
MIN_TAG_HITS = 5        # a keyword must appear this often in the transcript to count as a text tag
PARA_SECONDS = 60       # start a new paragraph about every minute within one speaker's turn
SPEAKER_RE = re.compile(r"^Speaker \d+$")

def ts(ms):
    # Convert milliseconds into m:ss, or h:mm:ss after one hour
    s = ms // 1000
    h, rem = divmod(s, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

def slug(title):
    # Build a heading anchor the way GitHub and VSCode do: lowercase, drop punctuation, spaces become hyphens
    return re.sub(r"[^\w\s-]", "", title.lower()).replace(" ", "-")

chapters = []                                                  # every chapter, in order
chapter = {"title": "Introduction", "start": 0, "paras": []}   # holds any text before the first chapter title
chapters.append(chapter)
speaker = None        # the speaker currently talking
seen_speakers = []    # speakers in the order they first appear
para = None           # the paragraph being built, or None
last_name = None      # who spoke the previous paragraph; reset at each chapter start

def finish_para():
    """Store the paragraph collected so far in the current chapter. Show the speaker and timestamp only when the speaker changes."""
    global para, last_name
    if not para:
        return  # nothing collected, so nothing to store
    text = " ".join(para["parts"]).strip()
    name = SPEAKER_NAMES.get(para["speaker"])
    if name is None:
        # Only two people speak, so an unmapped label must be whoever did not speak last
        name = next(n for n in SPEAKER_NAMES.values() if n != last_name)
    if name != last_name:
        chapter["paras"].append(f"**[{ts(para['start'])}] {name}:** {text}")
        last_name = name
    else:
        chapter["paras"].append(text)  # same speaker carrying on: no label
    para = None

# Walk through the transcript in order
for section in data.get("section", []):

    # Title sections are either chapter titles or speaker changes
    if "title" in section:
        title_obj = section["title"]
        title = title_obj.get("title", "") if isinstance(title_obj, dict) else ""
        finish_para()
        if SPEAKER_RE.match(title):
            speaker = title
            if speaker not in seen_speakers:
                seen_speakers.append(speaker)
        elif title:
            chapter = {"title": title, "start": section.get("startMs", 0), "paras": []}
            chapters.append(chapter)
            last_name = None  # the first paragraph of this chapter shows its speaker

    # Text sections hold one spoken sentence
    elif isinstance(section.get("text"), dict) and "sentence" in section["text"]:
        sent = section["text"]["sentence"]
        if para is None:
            para = {"start": sent["startMs"], "speaker": speaker, "parts": []}
        para["parts"].append(sent["text"].strip())
        if sent["startMs"] - para["start"] >= PARA_SECONDS * 1000:
            finish_para()

finish_para()
print("chapters:", len(chapters), "with text:", sum(1 for c in chapters if c["paras"]))
real = [ch for ch in chapters if ch["paras"]]   # chapters that actually contain text

# ---- Tags: from chapter titles (the TOC) and from the transcript text ----
full_text = " ".join(p for ch in real for p in ch["paras"]).lower()
toc_tags, text_tags = set(), set()
for tag, stems in TAG_KEYWORDS.items():
    for ch in real:
        if any(re.search(r"\b" + re.escape(s), ch["title"].lower()) for s in stems):
            toc_tags.add(tag)
    hits = sum(len(re.findall(r"\b" + re.escape(s), full_text)) for s in stems)
    if hits >= MIN_TAG_HITS:
        text_tags.add(tag)
tags = sorted(toc_tags | text_tags)

# ---- Description ----
description = (desc_file.read_text(encoding="utf-8").strip() if desc_file.exists()
               else "(Paste the Spotify episode description into description.txt next to the JSON.)")

# ---- Front matter ----
speakers = [SPEAKER_NAMES.get(s, s) for s in seen_speakers]
out = ["---", f'title: "{TITLE}"', f'show: "{SHOW}"', f"episode: {EPISODE}", f"published: {PUBLISHED}", "guests:"]
out += [f'  - "{g}"' for g in GUESTS]
out += ["speakers:"] + [f'  - "{s}"' for s in speakers]
out += [f'source: "{SOURCE}"', "tags:"] + [f"  - {t}" for t in tags]
out += ["summary: >", "  Write your summary here in your own words.", "---", ""]

# ---- Body: heading, description, contents, chapters ----
out += [f"# {HEADING} <!-- omit in toc -->", "", "## Description <!-- omit in toc -->", "", description, ""]
out += ["## Episode Chapters <!-- omit in toc -->", ""]
out += [f"- [{ch['title']}](#{slug(ch['title'])})" for ch in real]
out.append("")
for ch in real:
    out += [f"## {ch['title']}", ""]
    for p in ch["paras"]:
        out += [p, ""]

dst.write_text("\n".join(out), encoding="utf-8")
print(f"Wrote {dst} with tags: {', '.join(tags)}")