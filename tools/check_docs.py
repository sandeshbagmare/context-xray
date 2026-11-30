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
from dataclasses import dataclass
from datetime import date
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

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
SITE_ASSETS = ("robots.txt", "sitemap.xml", "llms.txt", "assets/og-context-xray.png")


@dataclass(frozen=True)
class SeoPage:
    title: str
    description: str


@dataclass(frozen=True)
class SeoSite:
    name: str
    base_url: str
    language: str
    repository: str
    license: str
    programming_language: str
    software_description: str
    image_path: str
    image_width: int
    image_height: int
    image_alt: str
    pages: dict[str, SeoPage]


def _site_pages(source: Path) -> list[Path]:
    pages = [source / name for name in PAGES if (source / name).is_file()]
    pages.extend(sorted((source / "environments").glob("*.md")))
    return pages


def _https_url(value: str) -> bool:
    try:
        parsed = urlsplit(value)
        _ = parsed.port
        return bool(parsed.scheme == "https" and parsed.netloc and parsed.hostname
                    and not parsed.username and not parsed.password
                    and not parsed.query and not parsed.fragment
                    and not re.search(r"[\s\\<>]", value)
                    and not any(part in (".", "..") for part in unquote(parsed.path).split("/")))
    except ValueError:
        return False


def _seo_metadata(source: Path, paths: set[str], errors: list[str]) -> SeoSite | None:
    """Validate reviewed strings before they become attributes or structured data."""
    before = len(errors)
    raw = _read_json(source / "seo.json", errors)

    def text(data: dict[str, object], key: str, label: str) -> str:
        value = data.get(key)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"SEO {label}.{key}: nonempty text required")
            return ""
        return value

    if type(raw.get("schema_version")) is not int or raw.get("schema_version") != 1:
        errors.append("SEO schema_version must be 1")
    site_value = raw.get("site")
    site = site_value if isinstance(site_value, dict) else {}
    name, base_url, language = (text(site, key, "site")
                                for key in ("name", "base_url", "language"))
    repository, license_url = (text(site, key, "site") for key in ("repository", "license"))
    programming_language = text(site, "programming_language", "site")
    software_description = text(site, "software_description", "site")
    for key, value in (("base_url", base_url), ("repository", repository), ("license", license_url)):
        if not _https_url(value) or (key == "base_url" and not value.endswith("/")):
            errors.append(f"SEO site.{key}: absolute HTTPS URL without query/fragment required"
                          + ("; base_url must end in /" if key == "base_url" else ""))
    if not re.fullmatch(r"[a-z]{2}(?:-[A-Z]{2})?", language):
        errors.append("SEO site.language: language tag required")
    image_value = site.get("social_image")
    image = image_value if isinstance(image_value, dict) else {}
    image_path, image_alt = (text(image, key, "site.social_image") for key in ("path", "alt"))
    if image_path != "assets/og-context-xray.png":
        errors.append("SEO site.social_image.path: expected reviewed social PNG asset")
    width, height = image.get("width"), image.get("height")
    if type(width) is not int or width <= 0 or type(height) is not int or height <= 0:
        errors.append("SEO site.social_image: positive integer width/height required")
    pages_value = raw.get("pages")
    records = pages_value if isinstance(pages_value, dict) else {}
    for missing in sorted(paths - records.keys()):
        errors.append(f"SEO missing page metadata: {missing}")
    for extra in sorted(records.keys() - paths):
        errors.append(f"SEO unknown page metadata: {extra}")
    pages: dict[str, SeoPage] = {}
    titles: set[str] = set()
    descriptions: set[str] = set()
    for path in sorted(paths & records.keys()):
        record = records[path]
        if not isinstance(record, dict):
            errors.append(f"SEO page {path}: expected an object")
            continue
        title, description = (text(record, key, path) for key in ("title", "description"))
        for label, value, seen in (("title", title, titles),
                                   ("description", description, descriptions)):
            normalized = " ".join(value.split()).casefold()
            if normalized in seen:
                errors.append(f"SEO duplicate page {label}: {path}")
            seen.add(normalized)
        pages[path] = SeoPage(title, description)
    if len(errors) != before:
        return None
    assert isinstance(width, int) and isinstance(height, int)
    return SeoSite(name, base_url, language, repository, license_url, programming_language,
                   software_description, image_path, width, height, image_alt, pages)


def _canonical_url(site: SeoSite, path: str) -> str:
    return site.base_url + (path[:-len("index.html")] if Path(path).name == "index.html" else path)


def _xml_name(value: str) -> tuple[str, str]:
    """Return an XML tag's namespace and local name."""
    if value.startswith("{") and "}" in value:
        namespace, local = value[1:].split("}", 1)
        return namespace, local
    return "", value


def _sitemap(source: Path, site: SeoSite, paths: set[str], errors: list[str]) -> None:
    """Require the reviewed sitemap to enumerate the exact canonical page set."""
    label = "sitemap.xml"
    try:
        root = ElementTree.fromstring(source.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ElementTree.ParseError) as exc:
        errors.append(f"{label}: invalid XML: {exc}")
        return
    namespace, local = _xml_name(root.tag)
    expected_namespace = "http://www.sitemaps.org/schemas/sitemap/0.9"
    if (namespace, local) != (expected_namespace, "urlset"):
        errors.append(f"{label}: root must be the standard sitemap urlset")
        return
    locations: list[str] = []
    for child in root:
        child_namespace, child_local = _xml_name(child.tag)
        if (child_namespace, child_local) != (expected_namespace, "url"):
            errors.append(f"{label}: urlset may contain only url elements")
            continue
        locs = [node for node in child
                if _xml_name(node.tag) == (expected_namespace, "loc")]
        if len(locs) != 1 or not (locs[0].text and locs[0].text.strip()):
            errors.append(f"{label}: each url requires exactly one nonempty loc")
            continue
        locations.append(locs[0].text.strip())
    actual = set(locations)
    if len(locations) != len(actual):
        errors.append(f"{label}: duplicate loc URL")
    expected = {_canonical_url(site, path) for path in paths}
    invalid = sorted(url for url in actual if not _https_url(url))
    if invalid:
        errors.append(f"{label}: loc URLs must be absolute HTTPS URLs: {', '.join(invalid)}")
    if actual != expected:
        missing = ", ".join(sorted(expected - actual)) or "none"
        extra = ", ".join(sorted(actual - expected)) or "none"
        errors.append(f"{label}: URL set differs from canonical pages (missing: {missing}; extra: {extra})")


def _seo_head(site: SeoSite, path: str) -> str:
    page = site.pages[path]
    canonical = _canonical_url(site, path)
    image = site.base_url + site.image_path
    values = {
        "description": page.description,
        "og:type": "website", "og:site_name": site.name,
        "og:title": page.title, "og:description": page.description,
        "og:url": canonical, "og:image": image, "og:image:type": "image/png",
        "og:image:width": str(site.image_width), "og:image:height": str(site.image_height),
        "og:image:alt": site.image_alt,
        "twitter:card": "summary_large_image", "twitter:title": page.title,
        "twitter:description": page.description, "twitter:image": image,
        "twitter:image:alt": site.image_alt,
    }
    head = [f"<title>{escape(page.title)}</title>",
            f'<link rel="canonical" href="{escape(canonical, quote=True)}">',
            f'<link rel="describedby" href="{escape(site.base_url, quote=True)}llms.txt" '
            'type="text/plain">']
    head.extend(f'<meta {"property" if key.startswith("og:") else "name"}="{key}" '
                f'content="{escape(value, quote=True)}">' for key, value in values.items())
    website = {"@type": "WebSite", "@id": site.base_url + "#website", "name": site.name,
               "url": site.base_url, "inLanguage": site.language}
    webpage: dict[str, object] = {
        "@type": "WebPage", "@id": canonical + "#webpage", "url": canonical,
        "name": page.title, "description": page.description, "inLanguage": site.language,
        "isPartOf": {"@id": site.base_url + "#website"},
    }
    graph: list[dict[str, object]] = [website, webpage]
    if path == "index.html":
        webpage["about"] = {"@id": site.base_url + "#source-code"}
        graph.append({"@type": "SoftwareSourceCode", "@id": site.base_url + "#source-code",
                      "name": site.name, "description": site.software_description,
                      "codeRepository": site.repository, "programmingLanguage": site.programming_language,
                      "license": site.license})
    structured = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=True)
    structured = structured.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    head.append(f'<script type="application/ld+json">{structured}</script>')
    return "\n".join(head)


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
    source = root / "docs"
    paths = {"index.html", *(page.relative_to(source).with_suffix(".html").as_posix()
                              for page in _site_pages(source))}
    seo = _seo_metadata(source, paths, errors)
    if seo is not None:
        _sitemap(source / "sitemap.xml", seo, paths, errors)
    for name in SITE_ASSETS:
        if not (source / name).is_file():
            errors.append(f"missing public site source {source / name}")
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
    section_title = "Documentation"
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
            section_title = re.sub(r"[`*]", "", title)
            anchor = re.sub(r"[^\w\s-]", "", title.lower()).strip().replace(" ", "-")
            output.append(f'<h{level} id="{escape(anchor, quote=True)}">'
                          f"{_inline(title)}</h{level}>")
            index += 1
            continue
        if (index + 1 < len(lines) and "|" in line
                and re.fullmatch(r"[| :\-]+", lines[index + 1]) and "-" in lines[index + 1]):
            headers = line.strip().strip("|").split("|")
            output.append('<div class=table-wrap tabindex="0" role="region" '
                          f'aria-label="{escape(section_title, quote=True)} table">'
                          '<table><thead><tr>' + "".join(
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
    if any(token not in template for token in ("{seo_head}", "{prefix}", "{content}")):
        return ["page template requires seo_head, prefix and content placeholders"]
    if template.count("{seo_head}") != 1:
        return ["page template requires exactly one seo_head placeholder"]
    pages = _site_pages(source)
    paths = {"index.html", *(page.relative_to(source).with_suffix(".html").as_posix()
                              for page in pages)}
    metadata_errors: list[str] = []
    seo = _seo_metadata(source, paths, metadata_errors)
    for name in SITE_ASSETS:
        if not (source / name).is_file():
            metadata_errors.append(f"missing public site source {source / name}")
    if seo is None or metadata_errors:
        return metadata_errors
    files: dict[Path, str] = {}
    for name in ("index.html", "style.css", "evidence.json", "capabilities.json"):
        path = source / name
        if not path.is_file():
            return [f"missing public site source {path}"]
        content = path.read_text(encoding="utf-8")
        if name == "index.html":
            if content.count("{seo_head}") != 1:
                return ["public homepage requires exactly one seo_head placeholder"]
            content = content.replace("{seo_head}", _seo_head(seo, "index.html"))
            content = re.sub(r'href="([^"]+)"',
                             lambda match: f'href="{_web_link(match[1])}"', content)
        files[Path(name)] = content
    for page in pages:
        relative = page.relative_to(source).with_suffix(".html")
        prefix = "../" if relative.parent != Path(".") else ""
        slots = {"prefix": prefix, "seo_head": _seo_head(seo, relative.as_posix()),
                 "content": _markdown(page.read_text(encoding="utf-8"))}
        files[relative] = re.sub(r"\{(prefix|seo_head|content)\}",
                                 lambda match, slots=slots: slots[match[1]], template)
    for relative, content in files.items():
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")
    for name in SITE_ASSETS:
        destination = output / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((source / name).read_bytes())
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
