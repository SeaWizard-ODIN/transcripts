Scripts for turning Spotify transcript exports into Markdown with a table of contents, chapters and tags.
Transcripts and generated outputs are not stored in this repo.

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