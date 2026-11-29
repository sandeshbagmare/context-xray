"""Offline consistency and reviewed-content checks for public docs and skills.

Content hashes detect unreviewed edits; independent source review establishes truth.
This does not fetch URLs, prove claims, assess skill behavior, or certify freshness.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
from datetime import date
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

PHASES = (
    "capture", "analysis", "contradiction-review", "routing-review",
    "optimization", "reporting", "regression",
)
STATUSES = {"implemented", "experimental", "documentation-only", "unverified", "blocked"}
PAGES = (
    "reference.md", "techniques.md", "analyzers.md", "limitations.md",
    "updating.md", "installation.md",
)
REVIEW_MANIFEST = "docs/reviewed-content.json"
REVIEW_RECORD = "research/reviews/V03-docs-content.json"
BUILDER_DOCS = {"architecture.md", "plan.md", "exploration.md"}


class Site(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.capabilities: list[dict[str, str]] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value for key, value in attrs if value is not None}
        self.links.extend(values[key] for key in ("href", "src") if key in values)
        if "id" in values:
            self.ids.add(values["id"])
        if "data-capability" in values:
            self.capabilities.append(values)


def _read_json(path: Path, errors: list[str]) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        errors.append(f"{path}: invalid/missing JSON: {exc}")
        return {}
    if not isinstance(value, dict):
        errors.append(f"{path}: expected a JSON object")
        return {}
    return value


def _date(value: object) -> bool:
    if not isinstance(value, str):
        return False
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def _records(value: object, label: str, errors: list[str]) -> dict[str, dict[str, object]]:
    result: dict[str, dict[str, object]] = {}
    if not isinstance(value, list) or not value:
        errors.append(f"{label}: expected a nonempty list")
        return result
    for item in value:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            errors.append(f"{label}: each record needs a string id")
            continue
        identity = item["id"]
        if not identity or identity in result:
            errors.append(f"{label}: empty/duplicate id {identity!r}")
        result[identity] = item
    return result


def _ids(value: object) -> set[str]:
    if isinstance(value, list) and all(isinstance(item, str) for item in value):
        return set(value)
    return set()


def _marker(text: str, label: str) -> set[str]:
    match = re.search(rf"^{label} IDs: (.+)$", text, re.MULTILINE)
    return set(re.findall(r"[CE]-[A-Z][A-Z-]*", match[1])) if match else set()


def _links(path: Path, root: Path, errors: list[str]) -> None:
    content = path.read_text(encoding="utf-8")
    if path.suffix == ".html":
        parsed = Site()
        parsed.feed(content)
        links = parsed.links
    else:
        links = re.findall(r"\[[^\]]*\]\(([^\s)]+)\)", content)
    for link in links:
        target = urlsplit(link.strip("<>"))
        if target.scheme or target.netloc:
            continue
        if target.path.startswith("/"):
            errors.append(f"{path}: project-unsafe root link {link}")
            continue
        destination = (path.parent / unquote(target.path)).resolve() if target.path else path
        if not destination.is_file():
            errors.append(f"{path}: broken local link {link}")
        elif not destination.is_relative_to(root):
            errors.append(f"{path}: link outside release tree {link}")
        elif target.fragment and destination.suffix == ".html":
            parsed = Site()
            parsed.feed(destination.read_text(encoding="utf-8"))
            if unquote(target.fragment) not in parsed.ids:
                errors.append(f"{path}: missing HTML anchor {link}")


def _reviewed_content(root: Path, claims: set[str], errors: list[str]) -> None:
    """Bind a separately authored review to exact public file bytes and evidence IDs.

    The manifest is excluded from its own file list. The independent record binds
    its digest instead; neither record can silently approve an updated manifest.
    Reviewer names are procedural declarations, not authenticated identities.
    """
    sources = [root / "README.md"] if (root / "README.md").is_file() else []
    sources.extend(path for path in _source_files(root / "docs", errors)
                   if path.relative_to(root / "docs").as_posix() not in BUILDER_DOCS
                   and path != root / REVIEW_MANIFEST)
    sources.extend(_source_files(root / "plugin", errors))
    for path in sources:
        if _linked(path):
            errors.append(f"linked public asset: {path}")
    expected = {path.relative_to(root).as_posix(): path for path in sources}
    manifest_path = root / REVIEW_MANIFEST
    manifest = _read_json(manifest_path, errors)
    if type(manifest.get("schema_version")) is not int or manifest.get("schema_version") != 1:
        errors.append("review manifest: schema_version must be 1")
    author = manifest.get("author")
    if not isinstance(author, str) or not author.strip():
        errors.append("review manifest: author is required")
    entries = manifest.get("files")
    if not isinstance(entries, list) or not entries:
        errors.append("review manifest: nonempty files list required")
        entries = []
    seen: set[str] = set()
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            errors.append("review manifest: each file needs a path")
            continue
        name = entry["path"]
        if name in seen:
            errors.append(f"review manifest: duplicate file {name}")
        seen.add(name)
        if name not in expected:
            errors.append(f"review manifest: nonpublic or missing file {name}")
            continue
        fingerprint = hashlib.sha256(expected[name].read_bytes()).hexdigest()
        if entry.get("sha256") != fingerprint:
            errors.append(f"unreviewed content drift: {name}")
        evidence_ids = _ids(entry.get("evidence"))
        if not evidence_ids:
            errors.append(f"{name}: nonempty review evidence IDs required")
        for missing in evidence_ids - claims:
            errors.append(f"{name}: unknown review evidence {missing}")
    for name in sorted(expected.keys() - seen):
        errors.append(f"unreviewed public file {name}")
    record = _read_json(root / REVIEW_RECORD, errors)
    if type(record.get("schema_version")) is not int or record.get("schema_version") != 1:
        errors.append("independent review: schema_version must be 1")
    reviewer = record.get("reviewer")
    if not isinstance(reviewer, str) or not reviewer.strip():
        errors.append("independent review: reviewer is required")
    elif isinstance(author, str) and reviewer.strip().casefold() == author.strip().casefold():
        errors.append("independent reviewer must differ from manifest author")
    if record.get("outcome") != "accepted" or not _date(record.get("reviewed")):
        errors.append("independent review: accepted outcome and YYYY-MM-DD date required")
    if not isinstance(record.get("notes"), str) or not str(record["notes"]).strip():
        errors.append("independent review: source-review notes required")
    if (manifest_path.is_file() and record.get("manifest_sha256")
            != hashlib.sha256(manifest_path.read_bytes()).hexdigest()):
        errors.append("independent review does not bind current manifest")


def _linked(path: Path) -> bool:
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def _source_files(directory: Path, errors: list[str]) -> list[Path]:
    """Use the same bounded, link-free source boundary for hashing and rendering."""
    if not directory.is_dir():
        return []
    if _linked(directory):
        errors.append(f"linked public asset: {directory}")
        return []
    result: list[Path] = []
    for current, directories, files in os.walk(directory, followlinks=False):
        parent = Path(current)
        for name in list(directories):
            if _linked(parent / name):
                errors.append(f"linked public asset: {parent / name}")
                directories.remove(name)
        for name in files:
            path = parent / name
            if _linked(path):
                errors.append(f"linked public asset: {path}")
            elif path.is_file():
                result.append(path)
    return result


def check(root: Path) -> list[str]:
    """Return structural errors without network access or file mutations."""
    root = root.resolve()
    errors: list[str] = []
    evidence = _read_json(root / "docs/evidence.json", errors)
    registry = _read_json(root / "docs/capabilities.json", errors)
    for name, document in (("evidence", evidence), ("capabilities", registry)):
        if document.get("schema_version") != 1 or isinstance(document.get("schema_version"), bool):
            errors.append(f"{name}: schema_version must be 1")
        if not _date(document.get("updated")):
            errors.append(f"{name}: updated date must be YYYY-MM-DD")
        canonical = root / f"docs/{name}.json"
        portable = root / f"plugin/references/context-xray-audit/{name}.json"
        if not portable.is_file() or not canonical.is_file() or portable.read_bytes() != canonical.read_bytes():
            errors.append(f"{name}: portable registry copy differs from docs/{name}.json")
    claims = _records(evidence.get("claims"), "evidence claims", errors)
    caps = _records(registry.get("capabilities"), "capabilities", errors)
    for identity, claim in claims.items():
        for field in ("claim", "limits"):
            if not isinstance(claim.get(field), str) or not str(claim[field]).strip():
                errors.append(f"{identity}: missing {field}")
        if not _date(claim.get("retrieved")):
            errors.append(f"{identity}: retrieved must be YYYY-MM-DD")
        if claim.get("confidence") not in ("high", "medium", "low"):
            errors.append(f"{identity}: confidence must be high, medium, or low")
        sources = claim.get("sources")
        if not isinstance(sources, list) or not sources:
            errors.append(f"{identity}: sources must be nonempty")
            continue
        for source in sources:
            if not isinstance(source, dict):
                errors.append(f"{identity}: sources must be objects")
                continue
            url, kind = source.get("url"), source.get("kind")
            if not isinstance(url, str) or urlsplit(url).scheme != "https" or not urlsplit(url).netloc:
                errors.append(f"{identity}: source URL must be an absolute HTTPS URL")
            if not isinstance(kind, str) or not kind.strip():
                errors.append(f"{identity}: source kind is required")
    for identity, cap in caps.items():
        for field in ("title", "scope", "limits"):
            if not isinstance(cap.get(field), str) or not str(cap[field]).strip():
                errors.append(f"{identity}: missing {field}")
        if not isinstance(cap.get("status"), str) or cap.get("status") not in STATUSES:
            errors.append(f"{identity}: invalid capability status")
        refs = _ids(cap.get("evidence"))
        if not refs:
            errors.append(f"{identity}: nonempty evidence IDs required")
        for missing in refs - claims.keys():
            errors.append(f"{identity}: unknown evidence {missing}")
    manifest = _read_json(root / "plugin/.claude-plugin/plugin.json", errors)
    for field in ("name", "version", "description"):
        if not isinstance(manifest.get(field), str) or not manifest[field]:
            errors.append(f"plugin manifest: missing {field}")
    if manifest.get("skills") != "./skills/":
        errors.append("plugin manifest: skills must reference ./skills/")
    if "hooks" in manifest or (root / "plugin/hooks").exists():
        errors.append("portable release must not enable default hooks")
    documents: list[Path] = []
    for phase in PHASES:
        skill = root / f"plugin/skills/context-xray-{phase}/SKILL.md"
        if not skill.is_file():
            errors.append(f"missing phase skill: {phase}")
            continue
        documents.append(skill)
        text = skill.read_text(encoding="utf-8")
        if not text.startswith("---\n") or not re.search(r"^description: .+", text, re.MULTILINE):
            errors.append(f"{skill}: missing skill frontmatter")
        if not re.search(rf"^name: context-xray-{phase}$", text, re.MULTILINE):
            errors.append(f"{skill}: skill name mismatch")
        cap_ids, evidence_ids = _marker(text, "Capability"), _marker(text, "Evidence")
        if not cap_ids or not evidence_ids:
            errors.append(f"{skill}: capability and evidence IDs required")
        for missing in cap_ids - caps.keys():
            errors.append(f"{skill}: unknown capability {missing}")
        for missing in evidence_ids - claims.keys():
            errors.append(f"{skill}: unknown evidence {missing}")
        required = set().union(*(_ids(caps[c].get("evidence")) for c in cap_ids if c in caps))
        for missing in required - evidence_ids:
            errors.append(f"{skill}: capability requires evidence {missing}")
        for name in ("capabilities", "evidence"):
            if f"../../references/context-xray-audit/{name}.json" not in text:
                errors.append(f"{skill}: must link shared {name} registry")
    site_path = root / "docs/index.html"
    if site_path.is_file():
        site = Site()
        site.feed(site_path.read_text(encoding="utf-8"))
        seen: set[str] = set()
        for row in site.capabilities:
            identity = row["data-capability"]
            if identity not in caps:
                errors.append(f"site: unknown capability {identity}")
                continue
            if identity in seen:
                errors.append(f"site: duplicate capability {identity}")
            seen.add(identity)
            if row.get("data-status") != caps[identity].get("status"):
                errors.append(f"site: status mismatch for {identity}")
            if set(row.get("data-evidence", "").split()) != _ids(caps[identity].get("evidence")):
                errors.append(f"site: evidence mismatch for {identity}")
        for missing in caps.keys() - seen:
            errors.append(f"site: missing capability {missing}")
        documents.append(site_path)
    else:
        errors.append("missing docs/index.html")
    documents.extend(root / "docs" / name for name in PAGES if (root / "docs" / name).is_file())
    documents.extend((root / "docs/environments").glob("*.md"))
    documents.extend((root / "plugin/agents").glob("*.md"))
    if (root / "README.md").is_file():
        documents.append(root / "README.md")
    for path in documents:
        _links(path, root, errors)
    _reviewed_content(root, set(claims), errors)
    return errors


def _web_link(value: str) -> str:
    parsed = urlsplit(value)
    if parsed.scheme and parsed.scheme not in ("https", "http"):
        return "#"
    if not parsed.scheme and not parsed.netloc and parsed.path.endswith(".md"):
        return parsed._replace(path=parsed.path[:-3] + ".html").geturl()
    return value


def _inline(value: str) -> str:
    """Render only the inline syntax used by the authored product documents."""
    parts = re.split(r"(`[^`]+`|\[[^\]]+\]\([^\s)]+\))", value)
    rendered: list[str] = []
    for part in parts:
        if part.startswith("`") and part.endswith("`"):
            rendered.append(f"<code>{escape(part[1:-1])}</code>")
            continue
        link = re.fullmatch(r"\[([^\]]+)\]\(([^\s)]+)\)", part)
        if link:
            rendered.append(f'<a href="{escape(_web_link(link[2]), quote=True)}">'
                            f"{escape(link[1])}</a>")
            continue
        text = escape(part)
        text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
        rendered.append(text)
    return "".join(rendered)


def _markdown(text: str) -> str:
    """Restricted Markdown: headings, fences, tables, flat lists and paragraphs.

    Raw HTML is escaped. This renders the repository's authored documentation,
    rather than accepting arbitrary Markdown extensions or executable plugins.
    """
    lines = text.splitlines()
    output: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.strip():
            index += 1
            continue
        if line.startswith("```"):
            index += 1
            code: list[str] = []
            while index < len(lines) and not lines[index].startswith("```"):
                code.append(lines[index])
                index += 1
            output.append("<pre><code>" + escape("\n".join(code)) + "</code></pre>")
            index += 1
            continue
        heading = re.fullmatch(r"(#{1,6}) (.+)", line)
        if heading:
            level, title = len(heading[1]), heading[2]
            anchor = re.sub(r"[^\w\s-]", "", title.lower()).strip().replace(" ", "-")
            output.append(f'<h{level} id="{escape(anchor, quote=True)}">'
                          f"{_inline(title)}</h{level}>")
            index += 1
            continue
        if (index + 1 < len(lines) and "|" in line
                and re.fullmatch(r"[| :\-]+", lines[index + 1]) and "-" in lines[index + 1]):
            headers = line.strip().strip("|").split("|")
            output.append("<div class=table-wrap><table><thead><tr>" + "".join(
                f'<th scope="col">{_inline(cell.strip())}</th>' for cell in headers
            ) + "</tr></thead><tbody>")
            index += 2
            while index < len(lines) and lines[index].strip().startswith("|"):
                cells = lines[index].strip().strip("|").split("|")
                output.append("<tr>" + "".join(
                    f"<td>{_inline(cell.strip())}</td>" for cell in cells
                ) + "</tr>")
                index += 1
            output.append("</tbody></table></div>")
            continue
        item = re.match(r"^(?:[-*] |\d+\. )(.+)", line)
        if item:
            ordered = bool(re.match(r"^\d+\.", line))
            tag = "ol" if ordered else "ul"
            output.append(f"<{tag}>")
            pattern = r"^\d+\. (.+)" if ordered else r"^[-*] (.+)"
            while index < len(lines):
                item = re.match(pattern, lines[index])
                if item is None:
                    break
                output.append(f"<li>{_inline(item[1])}</li>")
                index += 1
            output.append(f"</{tag}>")
            continue
        paragraph = [line]
        index += 1
        while index < len(lines) and lines[index].strip():
            if re.match(r"^(?:#|```|[-*] |\d+\. |\|)", lines[index]):
                break
            paragraph.append(lines[index])
            index += 1
        output.append("<p>" + _inline(" ".join(paragraph)) + "</p>")
    return "\n".join(output)


def build_site(root: Path, output: Path) -> list[str]:
    """Build only public product docs into a new/empty destination directory."""
    root, output = root.resolve(), output.resolve()
    if output == root or any(output.is_relative_to(root / area) for area in ("docs", "plugin", "src")):
        return ["site destination must be separate from canonical source directories"]
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        return ["site destination must be a new or empty directory; existing content was preserved"]
    source = root / "docs"
    boundary_errors: list[str] = []
    _source_files(source, boundary_errors)
    if boundary_errors:
        return boundary_errors
    template_path = source / "page-template.html"
    if not template_path.is_file():
        return ["missing reviewed public page template docs/page-template.html"]
    template = template_path.read_text(encoding="utf-8")
    if any(token not in template for token in ("{title}", "{prefix}", "{content}")):
        return ["page template requires title, prefix and content placeholders"]
    pages = [source / name for name in PAGES if (source / name).is_file()]
    pages.extend((source / "environments").glob("*.md"))
    files: dict[Path, str] = {}
    for name in ("index.html", "style.css", "evidence.json", "capabilities.json"):
        path = source / name
        if not path.is_file():
            return [f"missing public site source {path}"]
        content = path.read_text(encoding="utf-8")
        if name == "index.html":
            content = re.sub(r'href="([^"]+)"',
                             lambda match: f'href="{_web_link(match[1])}"', content)
        files[Path(name)] = content
    for page in pages:
        relative = page.relative_to(source).with_suffix(".html")
        prefix = "../" if relative.parent != Path(".") else ""
        title = page.stem.replace("-", " ").title()
        files[relative] = (template.replace("{prefix}", prefix)
                           .replace("{title}", escape(title))
                           .replace("{content}", _markdown(page.read_text(encoding="utf-8"))))
    for relative, content in files.items():
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")
    errors: list[str] = []
    for path in output.rglob("*.html"):
        _links(path, output, errors)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--build-site", type=Path, help="render public docs into a new/empty directory")
    args = parser.parse_args()
    errors = check(args.root)
    if errors:
        print("\n".join(errors))
        return 1
    if args.build_site is not None:
        errors = build_site(args.root, args.build_site)
        if errors:
            print("\n".join(errors))
            return 1
    print("Documentation structure, local links, registry references and reviewed-content hashes pass.")
    print("Hashes detect unreviewed content drift; independent source review establishes truth.")
    print("External source truth, availability, freshness, and host behavior were not verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
