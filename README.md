# Personal knowledge base

VS Code + Quarto + GitHub Pages + Anki. The sample subjects and notes can be replaced. Requires Git, Python 3 and the Quarto CLI; Jupyter is optional for running notebook cells locally.

## Start locally

1. Install Quarto from https://quarto.org/docs/get-started/ and open this folder in VS Code. Install the recommended extensions.
2. In the VS Code terminal run `quarto check` and `quarto preview`.
3. Write `.qmd` notes under `notes/`; use `.ipynb` for experiments. Use `study-note` and `anki-card` workspace snippets (Insert Snippet from the command palette if not suggested). Keep filenames lowercase and hyphenated; keep card IDs globally unique and permanent.
4. `quarto render` builds `_site/`. Code execution is off by default: run notebooks yourself and save outputs before publishing. To enable execution intentionally, configure Python/Jupyter and CI dependencies first. Never publish notebook outputs containing secrets.

## Publish

Create an empty public GitHub repository named `knowledge-base` (no README, license, or gitignore on GitHub). Public hosting is not for private notes.

```sh
git init -b main
git add .
git commit -m "Initialize knowledge base"
git remote add origin https://github.com/YOUR_USERNAME/knowledge-base.git
git push -u origin main
```

In repository Settings > Pages set Source to GitHub Actions. Run the included Publish knowledge base workflow manually from Actions if the first push failed before Pages was enabled. Check the deployment URL in Settings > Pages. Future pushes to main render and deploy automatically. If a GitHub organization restricts Pages or Actions, adjust the policy or choose another host.

## Anki setup (once)

1. Install desktop Anki: https://apps.ankiweb.net/. Log in to the same AnkiWeb account as AnkiDroid. Sync and back up existing cards before importing. Resolve any one-way sync prompt carefully: do not overwrite the only copy of existing cards.
2. In Anki Desktop open Tools > Manage Note Types > Add; clone Basic as `Quarto Recall`. In Fields, add `ID` and `Source`; reposition ID to first. Final order: ID, Front, Back, Source. Do not alter the original Basic type.
3. In Cards, set front template to `{{Front}}` and back to `{{FrontSide}}<hr id=answer>{{Back}}<br><br>{{Source}}`. ID is not shown. Create deck `Knowledge Base`.
4. Run the export command below, replacing URL with the actual published root (use the Pages settings URL, including repo path if present).

```sh
python scripts/export_anki.py --base-url https://YOUR_USERNAME.github.io/knowledge-base/
```

Use `python3` instead of `python` if required. The exporter uses Quarto's bundled Pandoc (or standalone Pandoc) and creates `exports/flashcards.tsv`. It reads marked blocks in `.qmd` files and notebook Markdown cells, not unmarked text. Use text, inline code, basic Markdown and math in these blocks; local images and relative links are not packaged. Put complex diagrams in the website and use the source link. Each marked block must be within one notebook Markdown cell.

5. In Anki Desktop select File > Import, pick the TSV. Set note type `Quarto Recall`, deck `Knowledge Base`, tab separator, allow HTML, and map ID / Front / Back / Source / Tags. Set existing notes to update and match by note type (first field is ID); inspect preview. Sync with AnkiWeb and then sync AnkiDroid. Keep IDs unchanged when editing; reimports update existing notes rather than creating replacements. Removing a question from source does not delete its Anki card; suspend or delete deliberately. Changing a page path updates the Source on next import but existing URLs outside Anki may break.

## Everyday workflow

Edit -> preview -> git add/commit/push -> export TSV -> reimport into desktop Anki -> sync desktop -> sync AnkiDroid. The site publishes automatically, but Anki import and sync are deliberately manual. Existing review history stays with matching cards; back up first and test with a small import. Do not edit generated card content separately in Anki unless you want the next import to overwrite it.

## Notes

GitHub Pages is public by default, and offline website access is not guaranteed. Local notes remain accessible offline in VS Code. AnkiDroid can review previously synced cards offline. The included sample notebook has saved output; it does not require executing Python on the CI server.
