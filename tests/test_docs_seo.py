"""Exercise public metadata rendering and its offline input boundary."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

CHECKER = Path(__file__).resolve().parents[1] / "tools" / "check_docs.py"
SPEC = importlib.util.spec_from_file_location("docs_seo_checker", CHECKER)
assert SPEC is not None and SPEC.loader is not None
CHECK_DOCS = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = CHECK_DOCS
SPEC.loader.exec_module(CHECK_DOCS)


class Head(HTMLParser):
    def __init__(self, html: str) -> None:
        super().__init__()
        self.meta: dict[str, str] = {}
        self.canonicals: list[str] = []
        self.scripts: list[str] = []
        self.titles: list[str] = []
        self._script = False
        self._title = False
        self.feed(html)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "meta":
            name = values.get("name") or values.get("property")
            if name:
                self.meta[name] = values.get("content") or ""
        if tag == "link" and values.get("rel") == "canonical":
            self.canonicals.append(values.get("href") or "")
        if tag == "script":
            self.scripts.append("")
            self._script = True
        if tag == "title":
            self.titles.append("")
            self._title = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "script":
            self._script = False
        if tag == "title":
            self._title = False

    def handle_data(self, data: str) -> None:
        if self._script:
            self.scripts[-1] += data
        if self._title:
            self.titles[-1] += data


def metadata() -> dict[str, object]:
    """Synthetic metadata is deliberately independent of the live site's copy."""
    return {
        "schema_version": 1,
        "site": {
            "name": "Fixture audit", "base_url": "https://example.org/project/",
            "language": "en", "repository": "https://example.org/code",
            "license": "https://example.org/code/LICENSE", "programming_language": "Python",
            "software_description": "An offline fixture for selected review.",
            "social_image": {
                "path": "assets/og-context-xray.png", "width": 1200, "height": 630,
                "alt": "Fixture audit: inspect and review.",
            },
        },
        "pages": {
            "index.html": {"title": "Fixture home", "description": "Inspect the fixture locally."},
            "environments/index.html": {
                "title": "Fixture observation paths", "description": "Choose an explicit path.",
            },
        },
    }


class SeoBuildTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.docs = self.root / "docs"
        self.docs.mkdir()
        self.write("index.html", "<html><head>{seo_head}</head><body>Original home</body></html>")
        self.write("page-template.html", "<html><head>{seo_head}"
                   '<link rel="stylesheet" href="{prefix}style.css"></head>'
                   "<body>{content}</body></html>")
        self.write("environments/index.md", "# Choose a path\n\nOriginal documentation.\n")
        self.write("style.css", "body{color:#111}")
        self.write("evidence.json", "{}")
        self.write("capabilities.json", "{}")
        for name in ("robots.txt", "sitemap.xml", "llms.txt"):
            self.write(name, f"Fixture {name}\n")
        image = self.docs / "assets/og-context-xray.png"
        image.parent.mkdir()
        image.write_bytes(b"\x89PNG\r\n\x1a\nfixture-binary\x00\xff")
        self.data = metadata()
        self.write_metadata()

    def write(self, name: str, content: str) -> None:
        path = self.docs / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def write_metadata(self) -> None:
        self.write("seo.json", json.dumps(self.data))

    def build(self) -> tuple[list[str], Path]:
        output = self.root / "public"
        return CHECK_DOCS.build_site(self.root, output), output

    def test_build_renders_unique_heads_and_semantic_schema_without_changing_body(self) -> None:
        errors, output = self.build()
        self.assertEqual(errors, [])
        home = Head((output / "index.html").read_text(encoding="utf-8"))
        nested = Head((output / "environments/index.html").read_text(encoding="utf-8"))
        self.assertEqual(home.titles, ["Fixture home"])
        self.assertEqual(nested.titles, ["Fixture observation paths"])
        self.assertEqual(home.canonicals, ["https://example.org/project/"])
        self.assertEqual(nested.canonicals, ["https://example.org/project/environments/"])
        self.assertEqual(home.meta["description"], "Inspect the fixture locally.")
        self.assertEqual(home.meta["og:url"], "https://example.org/project/")
        self.assertEqual(home.meta["og:image"],
                         "https://example.org/project/assets/og-context-xray.png")
        self.assertEqual(nested.meta["twitter:title"], "Fixture observation paths")
        self.assertEqual(nested.meta["twitter:description"], "Choose an explicit path.")
        self.assertEqual(home.meta["twitter:card"], "summary_large_image")
        graph = json.loads(home.scripts[0])["@graph"]
        self.assertEqual([node["@type"] for node in graph],
                         ["WebSite", "WebPage", "SoftwareSourceCode"])
        self.assertEqual(graph[2]["codeRepository"], "https://example.org/code")
        self.assertNotIn("offers", graph[2])
        self.assertEqual([node["@type"] for node in json.loads(nested.scripts[0])["@graph"]],
                         ["WebSite", "WebPage"])
        self.assertIn("<body>Original home</body>",
                      (output / "index.html").read_text(encoding="utf-8"))

    def test_head_escapes_markup_and_script_terminators(self) -> None:
        pages = self.data["pages"]
        assert isinstance(pages, dict)
        pages["index.html"]["title"] = 'Fixture "title" < & >'
        pages["index.html"]["description"] = '</script><script>alert("x")</script> & \u2028'
        self.write_metadata()
        errors, output = self.build()
        self.assertEqual(errors, [])
        raw = (output / "index.html").read_text(encoding="utf-8")
        head = Head(raw)
        self.assertEqual(len(head.scripts), 1)
        self.assertEqual(head.titles, ['Fixture "title" < & >'])
        self.assertEqual(json.loads(head.scripts[0])["@graph"][1]["description"],
                         '</script><script>alert("x")</script> & \u2028')
        self.assertNotIn('<script>alert', raw)

    def test_missing_extra_or_duplicate_page_metadata_fails_before_writing(self) -> None:
        pages = self.data["pages"]
        assert isinstance(pages, dict)
        pages.pop("environments/index.html")
        pages["missing.html"] = {"title": "Fixture home", "description": ""}
        self.write_metadata()
        errors, output = self.build()
        self.assertTrue(any("missing page metadata: environments/index.html" in e for e in errors))
        self.assertTrue(any("unknown page metadata: missing.html" in e for e in errors))
        self.assertFalse(output.exists())

    def test_duplicate_titles_and_descriptions_are_rejected(self) -> None:
        pages = self.data["pages"]
        assert isinstance(pages, dict)
        pages["environments/index.html"] = dict(pages["index.html"])
        self.write_metadata()
        errors, output = self.build()
        self.assertTrue(any("duplicate page title" in e for e in errors))
        self.assertTrue(any("duplicate page description" in e for e in errors))
        self.assertFalse(output.exists())

    def test_unsafe_base_and_image_paths_are_rejected(self) -> None:
        site = self.data["site"]
        assert isinstance(site, dict)
        for value in ("http://example.org/project/", "https://user:secret@example.org/project/",
                      "https://example.org/project/?a=1", "https://example.org/project/../",
                      "https://example.org:invalid/project/", "https://example.org:99999/project/"):
            with self.subTest(base=value):
                site["base_url"] = value
                self.write_metadata()
                errors, output = self.build()
                self.assertTrue(any("base_url" in e for e in errors), errors)
                self.assertFalse(output.exists())
        site["base_url"] = "https://example.org/project/"
        site["social_image"]["path"] = "../private.png"
        self.write_metadata()
        errors, output = self.build()
        self.assertTrue(any("social_image" in e for e in errors), errors)
        self.assertFalse(output.exists())

    def test_build_copies_discovery_files_and_image_as_exact_bytes(self) -> None:
        errors, output = self.build()
        self.assertEqual(errors, [])
        for name in ("robots.txt", "sitemap.xml", "llms.txt", "assets/og-context-xray.png"):
            with self.subTest(asset=name):
                self.assertEqual((output / name).read_bytes(), (self.docs / name).read_bytes())
        self.assertFalse((output / "seo.json").exists())

    def test_missing_asset_preserves_empty_destination(self) -> None:
        (self.docs / "llms.txt").unlink()
        errors, output = self.build()
        self.assertTrue(any("llms.txt" in e for e in errors), errors)
        self.assertFalse(output.exists())

    def test_metadata_placeholder_text_is_preserved_as_data(self) -> None:
        pages = self.data["pages"]
        assert isinstance(pages, dict)
        pages["index.html"]["description"] = "Literal {prefix} and {content} text."
        pages["environments/index.html"]["description"] = "Nested {prefix} and {content} text."
        self.write_metadata()
        errors, output = self.build()
        self.assertEqual(errors, [])
        nested = Head((output / "environments/index.html").read_text(encoding="utf-8"))
        self.assertEqual(nested.meta["description"], "Nested {prefix} and {content} text.")
        self.assertEqual(json.loads(nested.scripts[0])["@graph"][1]["description"],
                         "Nested {prefix} and {content} text.")

    def test_template_duplicate_head_placeholder_is_rejected(self) -> None:
        self.write("page-template.html", "{seo_head}{seo_head}{prefix}{content}")
        errors, output = self.build()
        self.assertTrue(any("exactly one seo_head" in error for error in errors), errors)
        self.assertFalse(output.exists())

    def test_generated_table_scroll_region_can_receive_keyboard_focus(self) -> None:
        rendered = CHECK_DOCS._markdown('# Supported "paths"\n\n| Host | Path |\n'
                                        '| --- | --- |\n| Generic | Import |\n')
        self.assertIn('tabindex="0"', rendered)
        self.assertIn('role="region"', rendered)
        self.assertIn('aria-label="Supported &quot;paths&quot; table"', rendered)


if __name__ == "__main__":
    unittest.main()
