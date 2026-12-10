# Kindle Interview Prep

Build an OPDS catalog for KOReader from Markdown. The starter catalog has one DSA topic, Arrays, with a study guide and a Kotlin Two Sum question.

## Build and preview

From the repository root with Python 3.12 or newer:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
CATALOG_BASE_URL=http://localhost:8000 python build.py
python -m http.server 8000 --directory dist
```

Open the [local catalog](http://localhost:8000/opds/index.xml). To preview on a Kindle on the same Wi-Fi, replace localhost in the build command and catalog address with the computer's LAN IP. Select the track, topic and pack in KOReader.

## Publish with GitHub Pages

Set `base_url` in `sources.yaml` to the public site URL, for example `https://YOUR_USERNAME.github.io/kindle-prep`. Running `python build.py` uses this value by default. The workflow uses the URL supplied by Pages so repository names and custom domains resolve correctly.

Push the project to a GitHub repository. Under Settings → Pages, select **GitHub Actions** as the source. Push to main or run **Publish Kindle catalog** from the Actions tab. In KOReader's OPDS catalog menu, add `https://YOUR_USERNAME.github.io/kindle-prep/opds/index.xml`, substituting your owner and repository.

## Add content

Append a topic to a track's topics list in sources.yaml, in the desired reading order. Follow the Arrays entry for the id, title, summary, study and questions fields. Use simple ASCII IDs with letters, digits, underscores or hyphens. Give each source either a local path relative to the repository root or a raw Markdown URL. Each source becomes a chapter in list order. Its first level-one heading supplies the chapter title. An empty list skips that pack.

Place `<!-- pagebreak -->` on its own line between sections to start hints or solutions on a fresh page. Rebuild after editing. Treat dist/books and dist/opds as generated output.
