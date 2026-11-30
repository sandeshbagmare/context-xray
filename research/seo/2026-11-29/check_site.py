"""Offline, standard-library audit of this project's built documentation.

Research/build tooling only: no HTTP requests, application changes or SEO outcome
claims. The before mode permits planned metadata/discovery/accessibility absences.
"""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
import zlib
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

EXPECTED = {
    "index.html", "installation.html", "analyzers.html", "techniques.html", "reference.html",
    "limitations.html", "updating.html", "environments/index.html", "environments/generic.html",
    "environments/codex.html", "environments/claude-code.html", "environments/opencode.html",
    "environments/cursor.html", "environments/copilot.html",
}
DEFAULT_METADATA = Path(__file__).resolve().parents[3] / "docs/seo.json"
ROBOTS_WARNING = (
    "Project /context-xray/robots.txt is informational: only /robots.txt at the origin "
    "governs crawler policy. This offline audit does not measure origin policy, indexing, "
    "traffic, field Core Web Vitals or AI citations. llms.txt is experimental discovery."
)
INSTALLATION_ADDITION = (
    "Clone the public repository to create a source checkout: git clone "
    "https://github.com/sandeshbagmare/context-xray.git cd context-xray"
)


class Page(HTMLParser):
    def __init__(self, html: str) -> None:
        super().__init__(convert_charrefs=True)
        self.titles: list[str] = []
        self.meta: dict[str, list[str]] = {}
        self.link_tags: list[dict[str, str]] = []
        self.refs: list[str] = []
        self.ids: list[str] = []
        self.headings: list[int] = []
        self.scripts: list[dict[str, str]] = []
        self.images: list[dict[str, str]] = []
        self.table_regions: list[dict[str, str]] = []
        self.body_text: list[str] = []
        self.lang = ""
        self.events = 0
        self.javascript_urls = 0
        self._title = False
        self._body = False
        self._skip = 0
        self._script = False
        self.feed(html)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {key: value or "" for key, value in attrs}
        self.events += sum(key.startswith("on") for key in a)
        if tag == "html":
            self.lang = a.get("lang", "")
        if tag == "body":
            self._body = True
        if tag == "title":
            self.titles.append("")
            self._title = True
        if tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            self.meta.setdefault(key, []).append(a.get("content", ""))
        if tag == "link":
            self.link_tags.append(a)
        for key in ("href", "src"):
            if a.get(key):
                self.refs.append(a[key])
                self.javascript_urls += a[key].strip().lower().startswith("javascript:")
        if "id" in a:
            self.ids.append(a["id"])
        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))
        if tag == "img":
            self.images.append(a)
        if tag == "div" and "table-wrap" in a.get("class", "").split():
            self.table_regions.append(a)
        if tag in ("script", "style"):
            self._skip += 1
        if tag == "script":
            self._script = True
            self.scripts.append({**a, "_text": ""})

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._title = False
        if tag == "body":
            self._body = False
        if tag in ("script", "style"):
            self._skip = max(0, self._skip - 1)
        if tag == "script":
            self._script = False

    def handle_data(self, data: str) -> None:
        if self._title:
            self.titles[-1] += data
        if self._script:
            self.scripts[-1]["_text"] += data
        if self._body and not self._skip:
            self.body_text.append(data)

    def links(self, relation: str) -> list[str]:
        return [a.get("href", "") for a in self.link_tags if relation in a.get("rel", "").split()]

    def normalized_body(self) -> str:
        return " ".join(" ".join(self.body_text).split())


def mapping(value: object, label: str) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError(f"{label}: expected object")
    return value


def text(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: expected nonempty text")
    return value


def read_pages(root: Path) -> dict[str, Page]:
    return {path.relative_to(root).as_posix(): Page(path.read_text(encoding="utf-8"))
            for path in sorted(root.rglob("*.html"))}


def schema_errors(page: Page, relative: str, canonical: str, site: dict[str, object],
                  record: dict[str, object], required: bool) -> list[str]:
    errors: list[str] = []
    blocks = [s["_text"] for s in page.scripts if s.get("type") == "application/ld+json"]
    if not blocks and not required:
        return errors
    if len(blocks) != 1:
        return [f"{relative}: expected exactly one JSON-LD block"]
    try:
        graph = mapping(json.loads(blocks[0]), "JSON-LD")
        nodes = graph.get("@graph")
        if graph.get("@context") != "https://schema.org" or not isinstance(nodes, list):
            raise ValueError("expected Schema.org @graph")
        types = [mapping(node, "JSON-LD node").get("@type") for node in nodes]
        wanted = ["WebSite", "WebPage"] + (["SoftwareSourceCode"] if relative == "index.html" else [])
        if Counter(types) != Counter(wanted):
            raise ValueError("unexpected graph types or duplicate nodes")
        by_type = {node["@type"]: node for node in nodes}
        base = text(site.get("base_url"), "site.base_url")
        expected = {
            "WebSite": {"@id": base + "#website", "name": site["name"], "url": base,
                        "inLanguage": site["language"]},
            "WebPage": {"@id": canonical + "#webpage", "url": canonical,
                        "name": record["title"], "description": record["description"],
                        "inLanguage": site["language"], "isPartOf": {"@id": base + "#website"}},
        }
        if relative == "index.html":
            expected["SoftwareSourceCode"] = {
                "@id": base + "#source-code", "name": site["name"],
                "description": site["software_description"], "codeRepository": site["repository"],
                "programmingLanguage": site["programming_language"], "license": site["license"],
            }
            expected["WebPage"]["about"] = {"@id": base + "#source-code"}
        for kind, fields in expected.items():
            if by_type[kind] != {"@type": kind, **fields}:
                errors.append(f"{relative}: JSON-LD {kind} differs from reviewed contract")
    except (ValueError, KeyError, TypeError) as exc:
        errors.append(f"{relative}: invalid JSON-LD: {exc}")
    return errors


def audit(root: Path, metadata_path: Path, mode: str, before: Path | None,
          allow_installation_addition: bool = False) -> dict[str, object]:
    errors: list[str] = []
    counts: Counter[str] = Counter()
    required = mode == "after"
    metadata = mapping(json.loads(metadata_path.read_text(encoding="utf-8")), "metadata")
    site = mapping(metadata.get("site"), "metadata.site")
    records = mapping(metadata.get("pages"), "metadata.pages")
    base = text(site.get("base_url"), "site.base_url")
    image = mapping(site.get("social_image"), "site.social_image")
    image_url = base + text(image.get("path"), "social_image.path")
    pages = read_pages(root)
    counts["html_pages"] = len(pages)
    if set(pages) != EXPECTED or set(records) != EXPECTED:
        errors.append("built HTML and reviewed metadata must each contain the exact 14-page inventory")
    canonicals = {rel: base + (rel[:-10] if Path(rel).name == "index.html" else rel) for rel in pages}
    seen_titles: set[str] = set()
    seen_descriptions: set[str] = set()
    for relative, page in pages.items():
        prefix = f"{relative}: "
        title = page.titles[0].strip() if len(page.titles) == 1 else ""
        counts["title_pages"] += bool(title)
        if not title or title in seen_titles:
            errors.append(prefix + "missing, duplicate or multiple title")
        seen_titles.add(title)
        counts["h1_pages"] += page.headings.count(1) == 1
        if page.headings.count(1) != 1:
            errors.append(prefix + "expected exactly one H1")
        previous = 0
        for level in page.headings:
            if level > previous + 1:
                counts["heading_gaps"] += 1
                errors.append(prefix + f"heading gap H{previous} to H{level}")
            previous = level
        duplicates = sum(value - 1 for value in Counter(page.ids).values() if value > 1)
        counts["duplicate_ids"] += duplicates
        if duplicates:
            errors.append(prefix + "duplicate IDs")
        counts["lang_pages"] += page.lang == site.get("language")
        if page.lang != site.get("language"):
            errors.append(prefix + "language differs from reviewed site")
        viewport = page.meta.get("viewport", [])
        valid_viewport = len(viewport) == 1 and "width=device-width" in viewport[0].replace(" ", "")
        counts["viewport_pages"] += valid_viewport
        if not valid_viewport:
            errors.append(prefix + "missing or invalid viewport")
        noindex = any("noindex" in value.lower() for key in ("robots", "googlebot")
                      for value in page.meta.get(key, []))
        counts["noindex_pages"] += noindex
        if noindex:
            errors.append(prefix + "unexpected noindex")
        executable = sum(bool(s.get("src")) or s.get("type", "").lower() in
                         ("", "module", "text/javascript", "application/javascript", "text/ecmascript")
                         for s in page.scripts) + page.events + page.javascript_urls
        counts["executable_js"] += executable
        if executable:
            errors.append(prefix + "executable JavaScript or event handler found")
        counts["image_elements"] += len(page.images)
        missing_alt = sum("alt" not in a for a in page.images)
        counts["images_missing_alt"] += missing_alt
        if missing_alt:
            errors.append(prefix + "image missing alt attribute")
        if relative != "index.html":
            for region in page.table_regions:
                counts["generated_table_regions"] += 1
                valid = (region.get("tabindex") == "0" and region.get("role") == "region"
                         and bool(region.get("aria-label", "").strip()))
                counts["focusable_generated_table_regions"] += valid
                if required and not valid:
                    errors.append(prefix + "table scroll region requires focus and accessible label")
        record = mapping(records.get(relative, {}), f"page {relative}")
        canonical = canonicals[relative]
        description = page.meta.get("description", [])
        counts["description_pages"] += len(description) == 1 and bool(description[0].strip())
        if description:
            if len(description) != 1 or not description[0].strip() or description[0] in seen_descriptions:
                errors.append(prefix + "empty, duplicate or multiple descriptions")
            seen_descriptions.update(description)
        counts["canonical_pages"] += bool(page.links("canonical"))
        counts["jsonld_pages"] += any(s.get("type") == "application/ld+json" for s in page.scripts)
        if required and (title != record.get("title") or description != [record.get("description")]):
            errors.append(prefix + "title/description differs from reviewed metadata")
        if (required or page.links("canonical")) and page.links("canonical") != [canonical]:
            errors.append(prefix + "canonical differs from exact project URL")
        contracts = {
            "og:type": "website", "og:site_name": site.get("name"), "og:title": record.get("title"),
            "og:description": record.get("description"), "og:url": canonical, "og:image": image_url,
            "og:image:type": "image/png", "og:image:width": str(image.get("width")),
            "og:image:height": str(image.get("height")), "og:image:alt": image.get("alt"),
            "twitter:card": "summary_large_image", "twitter:title": record.get("title"),
            "twitter:description": record.get("description"), "twitter:image": image_url,
            "twitter:image:alt": image.get("alt"),
        }
        for key, value in contracts.items():
            counts[key.replace(":", "_") + "_pages"] += page.meta.get(key) == [value]
            if required and page.meta.get(key) != [value]:
                errors.append(prefix + key + " differs from reviewed contract")
        if required and page.links("describedby") != [base + "llms.txt"]:
            errors.append(prefix + "missing exact llms describedby discovery link")
        errors.extend(schema_errors(page, relative, canonical, site, record, required))
        for ref in page.refs:
            url = urlsplit(ref)
            if url.scheme or url.netloc:
                base_parts = urlsplit(base)
                if (url.scheme, url.netloc) != (base_parts.scheme, base_parts.netloc):
                    continue
                if not url.path.startswith(base_parts.path):
                    continue
                target = root / unquote(url.path[len(base_parts.path):])
            elif url.path.startswith("/"):
                errors.append(prefix + f"project-unsafe root reference: {ref}")
                counts["broken_local_refs"] += 1
                continue
            else:
                target = (root / relative).parent / unquote(url.path) if url.path else root / relative
            target = target.resolve()
            if target.is_dir():
                target /= "index.html"
            counts["local_refs_checked"] += 1
            if not target.is_relative_to(root) or not target.is_file():
                errors.append(prefix + f"missing/outside local reference: {ref}")
                counts["broken_local_refs"] += 1
            elif url.fragment and target.suffix == ".html":
                target_page = pages.get(target.relative_to(root).as_posix())
                if target_page is None or unquote(url.fragment) not in target_page.ids:
                    errors.append(prefix + f"missing fragment: {ref}")
                    counts["broken_local_refs"] += 1
    expected_urls = set(canonicals.values())
    sitemap = root / "sitemap.xml"
    counts["sitemap_present"] = sitemap.is_file()
    if sitemap.is_file():
        try:
            xml = ET.fromstring(sitemap.read_bytes())
            namespace = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
            urls = [node.text for node in xml.findall(namespace + "url/" + namespace + "loc")]
            counts["sitemap_urls"] = len(urls)
            if xml.tag != namespace + "urlset" or len(urls) != 14 or set(urls) != expected_urls:
                errors.append("sitemap.xml: URLs must equal the exact 14 canonical URLs without duplicates")
        except ET.ParseError as exc:
            errors.append(f"sitemap.xml: invalid XML: {exc}")
    elif required:
        errors.append("missing sitemap.xml")
    robots = root / "robots.txt"
    counts["project_robots_present"] = robots.is_file()
    if robots.is_file():
        rules = robots.read_text(encoding="utf-8")
        if not all(token in rules.lower() for token in ("origin", "/robots.txt", "does not govern")):
            errors.append("robots.txt: missing explicit nonoperative project/origin warning")
        if re.findall(r"(?im)^Sitemap:\s*(\S+)\s*$", rules) != [base + "sitemap.xml"]:
            errors.append("robots.txt: sitemap declaration differs from project URL")
    elif required:
        errors.append("missing informational project robots.txt")
    llms = root / "llms.txt"
    counts["llms_present"] = llms.is_file()
    if llms.is_file():
        urls = set(re.findall(r"\[[^\]]+\]\((https://[^\s)]+)\)", llms.read_text(encoding="utf-8")))
        counts["llms_html_urls"] = len(urls & expected_urls)
        if not expected_urls <= urls:
            errors.append("llms.txt: missing one or more of the exact 14 canonical HTML URLs")
    elif required:
        errors.append("missing llms.txt")
    png = root / text(image.get("path"), "social_image.path")
    counts["social_png_present"] = png.is_file()
    if png.is_file():
        data = png.read_bytes()[:33]
        valid = (len(data) == 33 and data[:8] == b"\x89PNG\r\n\x1a\n"
                 and data[8:16] == b"\x00\x00\x00\rIHDR"
                 and zlib.crc32(data[12:29]) == struct.unpack(">I", data[29:33])[0])
        if valid:
            width, height = struct.unpack(">II", data[16:24])
            counts["social_png_width"], counts["social_png_height"] = width, height
            valid = width == image.get("width") and height == image.get("height")
        counts["valid_social_png_header"] = valid
        if not valid:
            errors.append("social PNG: invalid signature/IHDR/CRC or dimensions differ from metadata")
    elif required:
        errors.append("missing social PNG")
    if before is not None:
        original = read_pages(before)
        if set(original) != set(pages):
            errors.append("before/after HTML inventories differ")
        for relative in sorted(original.keys() & pages.keys()):
            prior_body = original[relative].normalized_body()
            current_body = pages[relative].normalized_body()
            if relative == "installation.html" and allow_installation_addition:
                if current_body.count(INSTALLATION_ADDITION) != 1:
                    errors.append("installation.html: expected one exact approved checkout addition")
                else:
                    current_body = " ".join(
                        current_body.replace(INSTALLATION_ADDITION, "", 1).split())
            equal = prior_body == current_body
            counts["body_text_compared_pages"] += 1
            counts["unchanged_body_text_pages"] += equal
            if not equal:
                errors.append(relative + ": body text changed")
    for key in ("heading_gaps", "duplicate_ids", "broken_local_refs", "executable_js",
                "images_missing_alt", "sitemap_urls", "llms_html_urls"):
        counts.setdefault(key, 0)
    return {"mode": mode, "built_directory": str(root), "metadata": str(metadata_path),
            "counts": dict(sorted(counts.items())), "errors": errors, "warnings": [ROBOTS_WARNING]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("built", type=Path, help="existing built documentation directory")
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA,
                        help="reviewed metadata source (default: repository docs/seo.json)")
    parser.add_argument("--mode", choices=("before", "after"), default="after")
    parser.add_argument("--before", type=Path, help="compare normalized visible body text with this build")
    parser.add_argument("--allow-installation-checkout-addition", action="store_true",
                        help="permit only the reviewed clone paragraph and commands on installation.html")
    args = parser.parse_args()
    try:
        result = audit(args.built.resolve(), args.metadata.resolve(), args.mode,
                       args.before.resolve() if args.before else None,
                       args.allow_installation_checkout_addition)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        result = {"mode": args.mode, "counts": {}, "errors": [str(exc)], "warnings": [ROBOTS_WARNING]}
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return bool(result["errors"])


if __name__ == "__main__":
    sys.exit(main())
