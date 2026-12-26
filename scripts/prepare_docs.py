#!/usr/bin/env python3
"""Prepare MkDocs docs/ and navigation YAML from a Thief II GitHub Wiki checkout."""

import argparse
import re
import shutil
from pathlib import Path

SKIP_FILES = {"_Sidebar.md", "_Footer.md", "_Header.md"}
ALERT_TYPES = {"NOTE", "TIP", "IMPORTANT", "WARNING", "CAUTION"}
LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")


def yaml_quote(text: str) -> str:
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def convert_github_alerts(text: str) -> str:
    lines = text.splitlines()
    out = []
    i = 0
    while i < len(lines):
        m = re.match(r"^>\s*\[!([A-Z]+)\]\s*$", lines[i])
        if m and m.group(1) in ALERT_TYPES:
            kind = m.group(1).lower()
            out.append(f"!!! {kind}")
            i += 1
            body = []
            while i < len(lines) and lines[i].startswith(">"):
                content = re.sub(r"^>\s?", "", lines[i])
                body.append(f"    {content}" if content else "")
                i += 1
            if not body:
                out.append("    ")
            else:
                out.extend(body)
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out) + ("\n" if text.endswith("\n") else "")


def rewrite_wiki_links(text: str, page_map: dict[str, str]) -> str:
    def replace(match: re.Match) -> str:
        label, target = match.group(1), match.group(2)
        if target.startswith(("http://", "https://", "mailto:", "#")):
            return match.group(0)
        if "#" in target:
            stem, anchor = target.split("#", 1)
            suffix = f"#{anchor}"
        else:
            stem, suffix = target, ""
        if stem in page_map:
            return f"[{label}]({page_map[stem]}{suffix})"
        return match.group(0)

    return LINK_RE.sub(replace, text)


def parse_missions_from_sidebar(wiki_dir: Path, available: set[str]) -> list[tuple[str, str]]:
    sidebar = wiki_dir / "_Sidebar.md"
    missions = []
    if sidebar.exists():
        text = sidebar.read_text(encoding="utf-8")
        in_missions = False
        for line in text.splitlines():
            if line.strip().startswith("### "):
                in_missions = line.strip() == "### Campaign Missions"
                continue
            if in_missions:
                m = re.match(r"^-\s*\[([^\]]+)\]\((Mission-[^)#\s]+)\)", line.strip())
                if m and m.group(2) in available:
                    missions.append((m.group(1), m.group(2)))
    if not missions:
        for stem in sorted(s for s in available if s.startswith("Mission-")):
            missions.append((stem.replace("-", " "), stem))
    return missions


def build_nav_yaml(wiki_dir: Path, page_map: dict[str, str]) -> str:
    available = set(page_map.keys())
    used: set[str] = set()
    lines = ["nav:"]

    if "Home" in available:
        lines.append(f"  - Home: {page_map['Home']}")
        used.add("Home")

    if "Missions" in available:
        lines.append(f"  - Mission Index: {page_map['Missions']}")
        used.add("Missions")

    if "Easter-Eggs-and-Hidden-Treasures" in available:
        lines.append(
            f"  - {yaml_quote('Easter Eggs & Hidden Treasures')}: {page_map['Easter-Eggs-and-Hidden-Treasures']}"
        )
        used.add("Easter-Eggs-and-Hidden-Treasures")

    missions = parse_missions_from_sidebar(wiki_dir, available)
    if missions:
        lines.append("  - Campaign Missions:")
        for lbl, stem in missions:
            lines.append(f"      - {yaml_quote(lbl)}: {page_map[stem]}")
            used.add(stem)

    extras = sorted(available - used)
    if extras:
        lines.append("  - Other Pages:")
        for stem in extras:
            lines.append(f"      - {yaml_quote(stem.replace('-', ' '))}: {page_map[stem]}")

    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wiki-dir", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--base-config", required=True, type=Path)
    parser.add_argument("--out-config", required=True, type=Path)
    parser.add_argument("--assets-dir", default=Path("site_assets"), type=Path)
    args = parser.parse_args()

    wiki_dir: Path = args.wiki_dir
    out_dir: Path = args.out_dir
    if not wiki_dir.is_dir():
        raise SystemExit(f"Wiki directory not found: {wiki_dir}")

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for subdir in ("javascripts", "stylesheets", "images"):
        src = args.assets_dir / subdir
        if src.is_dir():
            shutil.copytree(src, out_dir / subdir)

    md_files = sorted(f for f in wiki_dir.glob("*.md") if f.name not in SKIP_FILES)
    page_map = {f.stem: ("index.md" if f.stem == "Home" else f.name) for f in md_files}

    for f in md_files:
        text = f.read_text(encoding="utf-8")
        text = convert_github_alerts(text)
        text = rewrite_wiki_links(text, page_map)
        (out_dir / page_map[f.stem]).write_text(text, encoding="utf-8")

    base_yml = args.base_config.read_text(encoding="utf-8").rstrip()
    nav_yml = build_nav_yaml(wiki_dir, page_map)
    args.out_config.write_text(f"{base_yml}\n\n{nav_yml}", encoding="utf-8")

    print(f"Prepared {len(md_files)} pages in {out_dir} and wrote {args.out_config}.")


if __name__ == "__main__":
    main()
