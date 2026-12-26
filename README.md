# Thief II: The Metal Age Wiki

Hub repository for the **Thief II: The Metal Age** player wiki — mission guides, keys, safes, switches, hidden loot, easter eggs, and gameplay notes verified directly against retail *Thief II* mission (`.mis`), gamesys (`dark.gam`), and string files.

> [!NOTE]
> Wiki pages and reference tables were compiled and verified directly against retail *Thief II* game files with AI assistance.

## Browse the Wiki

- **[Thief II Wiki (GitHub Pages)](https://aftonstjarna.github.io/Thief-2-Wiki/)** — public site built with Material for MkDocs, featuring clickable sortable tables and full-text search across all campaign mission guides.
- **[Thief II Wiki (GitHub Wiki)](https://github.com/Aftonstjarna/Thief-2-Wiki/wiki)** — editable Markdown source wiki.

Key sections:

- **[Home](https://aftonstjarna.github.io/Thief-2-Wiki/)** — overview and mission summaries
- **[Mission Index](https://aftonstjarna.github.io/Thief-2-Wiki/Missions/)** — all 15 campaign missions in official play order with `.mis` mappings
- **[Easter Eggs & Hidden Treasures](https://aftonstjarna.github.io/Thief-2-Wiki/Easter-Eggs-and-Hidden-Treasures/)** — cross-mission secrets, Soulforge manufacturing recipes, and notable unused developer strings
- **[Campaign Missions](https://aftonstjarna.github.io/Thief-2-Wiki/Missions/)** — detailed guides from *01: Running Interference* through *15: Sabotage at Soulforge*

## How GitHub Pages Mirroring Works

The [Deploy GitHub Pages](.github/workflows/deploy-pages.yml) workflow runs automatically on every wiki edit (`gollum`), on pushes to `main`, or via manual dispatch. It checks out `Thief-2-Wiki.wiki.git`, runs `scripts/prepare_docs.py` to rewrite wiki links and generate the navigation tree, builds the site with `mkdocs build --strict`, and attaches `tablesort.js` for client-side column sorting.

### Local Preview

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
python3 scripts/prepare_docs.py \
  --wiki-dir /path/to/Thief-2-Wiki.wiki \
  --out-dir docs \
  --base-config mkdocs.base.yml \
  --out-config mkdocs.generated.yml
.venv/bin/mkdocs serve -f mkdocs.generated.yml
```
