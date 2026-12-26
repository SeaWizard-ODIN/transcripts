Scripts for turning Spotify transcript exports into Markdown with a table of contents, chapters and tags.
Transcripts and generated outputs are not stored in this repo.
# transcripts

Turns a Spotify podcast transcript into a single Markdown file with front matter, a linked table of contents, chapters and keyword tags.

## What you get

- Front matter: title, show, episode, date, guests, speakers, source link, tags and a summary placeholder
- A description section, read from `description.txt`
- A contents list where each entry jumps to its chapter
- Chapters with timestamps and speaker names

## Requirements

- Python 3.8 or newer, with no extra packages. Check with `python --version`.
- Chrome or Edge, to get the transcript file.
- Optional: VSCode with the Markdown All in One extension. If you use it, turn off `markdown.extension.toc.updateOnSave` so it doesn't rewrite the contents list.

## Getting the transcript JSON

1. Open the episode at open.spotify.com in Chrome or Edge, and log in.
2. Click **Transcript** under the episode.
3. Press **F12** to open DevTools, then click the **Sources** tab.

![DevTools open](docs/images/01-devtools.png)

4. Under `open.spotify.com > episode`, find the file whose name starts with the episode ID (for example `4hl1meRCraoCwJ1...`) and click it. This file holds the transcript data.

![Transcript file in Sources](docs/images/02-sources-file.png)

5. Click inside the file, then press **Ctrl+A** and **Ctrl+C** to copy everything.

![Everything selected](docs/images/03-copy.png)

6. Open Notepad and paste with **Ctrl+V**. Choose **File > Save as**, set the file type to **All files**, and save it in the project folder as `YYYY-MM-DD_episode-name.json`.

![Save as in Notepad](docs/images/04-save-as.png)

The file is large (around 7 to 8 MB), so the Sources view may take a moment to load. Keep the JSON and any generated Markdown private, because they contain the show's transcript. The `.gitignore` already excludes them.
The file is large, around 7 to 8 MB, so the Sources view may take a moment to load.

## Running on Windows

1. Put the JSON in the same folder as `spotify_to_md.py`.
2. Optional: paste the Spotify episode description into `description.txt` in the same folder.
3. Open `spotify_to_md.py` and edit the settings at the top: title, show, episode number, date, guests, source link, speaker names and tag keywords.
4. Run it from that folder:

```powershell
python spotify_to_md.py your-episode.json
```

The Markdown file appears next to the JSON, with the same name and a `.md` extension.

## Running on macOS

The script runs on macOS with Python 3 and no extra packages. The commands below use Terminal.

### Install

Check what's installed:

```bash
python3 --version
git --version
```

If `python3` isn't found, install Homebrew from brew.sh, then run:

```bash
brew install python gh
```

### Getting the transcript JSON

1. Open the episode at open.spotify.com in Chrome, and log in.
2. Click **Transcript** under the episode.
3. Press **Cmd+Option+I** to open DevTools, then click the **Sources** tab.

![DevTools open](docs/images/01-devtools.png)

4. Under `open.spotify.com > episode`, find the file whose name starts with the episode ID and click it.

![Transcript file in Sources](docs/images/02-sources-file.png)

5. Click inside the file, then press **Cmd+A** and **Cmd+C** to copy everything.

![Everything selected](docs/images/03-copy.png)

6. Open TextEdit and choose **Format > Make Plain Text** (or press **Cmd+Shift+T**). Paste with **Cmd+V**, then choose **File > Save**. Name the file `YYYY-MM-DD_episode-name.json`, and check that it doesn't end in `.txt`. Save it in the project folder. Or paste into VSCode and save from there.

The file is large, around 7 to 8 MB, so the Sources view may take a moment to load.

### Running the script

```bash
cd ~/Documents/transcripts
python3 spotify_to_md.py your-episode.json
```

The Markdown file appears next to the JSON, with the same name and a `.md` extension.

## Tags

Tags come from two places:

- **Chapter titles:** a keyword counts if it starts a chapter title.
- **Transcript text:** a keyword counts if it appears at least `MIN_TAG_HITS` times.

Edit `TAG_KEYWORDS` to change what gets tagged.

## Privacy and copyright

The transcript JSON and the generated Markdown contain the show's content. The `.gitignore` keeps them out of this repo, so keep them that way. Only use transcripts you have the right to use, and follow Spotify's terms and the creator's rights.

## Licence

MIT. See [LICENSE](LICENSE).
