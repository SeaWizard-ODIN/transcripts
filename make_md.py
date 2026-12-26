import json, re, sys  # json reads the transcript, re matches speaker titles, sys reads the file name from the command line
from pathlib import Path

src = Path(sys.argv[1])                  # the transcript JSON, e.g. 2026-09-30_charlieRocket.json
dst = src.with_suffix(".md")             # the output file, same name with .md
data = json.loads(src.read_text(encoding="utf-8"))  # load the whole transcript

SPEAKER_RE = re.compile(r"^Speaker \d+$")  # matches Spotify's speaker-change titles, such as "Speaker 2"
PARA_SECONDS = 60                          # start a new paragraph about every minute within one speaker's turn

def ts(ms):
    # Convert milliseconds into m:ss, or h:mm:ss after one hour
    s = ms // 1000
    h, rem = divmod(s, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

chapters = []                                                 # every chapter, in order
chapter = {"title": "Introduction", "start": 0, "paras": []}  # holds any text before the first chapter title
chapters.append(chapter)
speaker = None   # the speaker currently talking
para = None      # the paragraph being built, or None

def finish_para():
    # Save the open paragraph into the current chapter, then clear it
    global para
    if para and para["parts"]:
        head = f"[{ts(para['start'])}]"
        if para["speaker"]:
            head += f" {para['speaker']}:"
        chapter["paras"].append(f"**{head}** " + " ".join(para["parts"]))
    para = None

# Walk through every section of the transcript in order
for section in data.get("section", []):

    # Title sections are either chapter titles or speaker changes
    if "title" in section:
        title_obj = section["title"]
        title = title_obj.get("title", "") if isinstance(title_obj, dict) else ""  # safely read the name
        finish_para()                       # end the current paragraph before anything changes
        if SPEAKER_RE.match(title):
            speaker = title                 # a new speaker starts talking
        elif title:
            # A real chapter title starts a new chapter
            chapter = {"title": title, "start": section.get("startMs", 0), "paras": []}
            chapters.append(chapter)

    # Text sections hold one spoken sentence
    elif isinstance(section.get("text"), dict) and "sentence" in section["text"]:
        sent = section["text"]["sentence"]
        if para is None:                    # first sentence of a new paragraph
            para = {"start": sent["startMs"], "speaker": speaker, "parts": []}
        para["parts"].append(sent["text"].strip())
        # Close the paragraph once it has run for about a minute
        if sent["startMs"] - para["start"] >= PARA_SECONDS * 1000:
            finish_para()

finish_para()  # save any paragraph still open at the end

# Build the single output file: title, contents list, then each chapter
out = [f"# {src.stem.replace('_', ' ')}", "", "## Contents", ""]
for ch in chapters:
    if ch["paras"]:                         # skip empty chapters
        out.append(f"- {ts(ch['start'])} {ch['title']}")
out.append("")

for ch in chapters:
    if not ch["paras"]:
        continue
    out += [f"## {ch['title']}", "", f"*Starts at {ts(ch['start'])}*", ""]
    for p in ch["paras"]:
        out += [p, ""]                      # blank line between paragraphs

dst.write_text("\n".join(out), encoding="utf-8")
print(f"Wrote {dst}")