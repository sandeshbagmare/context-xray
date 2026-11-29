"""Development cases for the bounded local analyzer contract, not semantic accuracy."""

import cProfile
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from context_xray.analyzers import ANALYZERS, analyze, reference_dependencies
from context_xray.models import AnalysisConfig, Capture, Finding, Segment


def capture(*segments: Segment) -> Capture:
    return Capture("generic", "inventory", tuple(segments), ())


def findings(text: str, analyzer: str, *, kind: str = "instruction") -> tuple[Finding, ...]:
    result = analyze(capture(Segment("one", kind, text, "AGENTS.md")))
    return tuple(item for item in result if item.analyzer == analyzer)


class AnalyzerTests(unittest.TestCase):
    def test_exposes_six_supported_names(self) -> None:
        self.assertEqual(
            set(ANALYZERS),
            {
                "duplicate",
                "contradiction",
                "stale-reference",
                "oversized-output",
                "routing",
                "prompt-quality",
            },
        )

    def test_exact_duplicate_has_inclusive_original_spans(self) -> None:
        paragraph = "Run the complete integration suite before every release."
        result = findings(paragraph + "\n\n" + paragraph, "duplicate")
        self.assertEqual(len(result), 1)
        self.assertEqual(
            [(e.start_line, e.end_line, e.text) for e in result[0].evidence],
            [(1, 1, paragraph), (3, 3, paragraph)],
        )
        self.assertFalse(result[0].experimental)

    def test_three_duplicates_produce_first_to_each_pairs(self) -> None:
        paragraph = "Keep all original records until the operator approves archival."
        result = findings("\n\n".join([paragraph] * 3), "duplicate")
        self.assertEqual(
            [(f.evidence[0].start_line, f.evidence[1].start_line) for f in result],
            [(1, 3), (1, 5)],
        )

    def test_duplicate_across_roles_observed_without_removal_claim(self) -> None:
        paragraph = "Preserve source evidence for every documented conclusion."
        result = analyze(
            capture(
                Segment("a", "system", paragraph, "#/system"),
                Segment("b", "user", paragraph, "#/user"),
            )
        )
        duplicate = [f for f in result if f.analyzer == "duplicate"]
        self.assertEqual(len(duplicate), 1)
        self.assertEqual([e.source for e in duplicate[0].evidence], ["#/system", "#/user"])
        self.assertIn("scope", duplicate[0].message.lower())

    def test_duplicate_threshold_and_literal_whitespace(self) -> None:
        for text, minimum, expected in [
            ("abcd\n\nabcd", 4, 1),
            ("abcd\n\nabcd", 5, 0),
            ("abcd\n\nabcd ", 4, 0),
        ]:
            result = analyze(
                capture(Segment("a", "instruction", text, "AGENTS.md")),
                config=AnalysisConfig(min_duplicate_chars=minimum),
            )
            self.assertEqual(len([f for f in result if f.analyzer == "duplicate"]), expected)

    def test_no_duplicate_for_short_markers_or_near_match(self) -> None:
        self.assertEqual(findings("```\n\n```\n\nRun tests.\n\nRun unit tests.", "duplicate"), ())

    def test_multiline_duplicate_preserves_crlf_and_start_offset(self) -> None:
        paragraph = "Keep a complete record of the original source.\r\nRecord its owner."
        result = analyze(
            capture(
                Segment(
                    "a",
                    "instruction",
                    paragraph + "\r\n\r\n" + paragraph,
                    "AGENTS.md",
                    7,
                )
            )
        )
        duplicate = [f for f in result if f.analyzer == "duplicate"]
        self.assertEqual(
            [(e.start_line, e.end_line, e.text) for e in duplicate[0].evidence],
            [(7, 8, paragraph), (10, 11, paragraph)],
        )

    def test_modal_opposition_has_paired_exact_evidence(self) -> None:
        result = findings("Always log failures.\nNever log failures.", "contradiction")
        self.assertEqual(len(result), 1)
        self.assertEqual(
            [e.text for e in result[0].evidence],
            ["Always log failures.", "Never log failures."],
        )
        self.assertTrue(result[0].experimental)
        self.assertIn("candidate", result[0].message)

    def test_must_opposition(self) -> None:
        self.assertEqual(
            len(findings("You must use JSON.\nYou must not use JSON.", "contradiction")),
            1,
        )

    def test_repeated_opposed_rules_report_one_candidate_per_predicate_scope(self) -> None:
        text = "\n".join(["Always run tests."] * 100 + ["Never run tests."] * 100)
        result = findings(text, "contradiction")
        self.assertEqual(len(result), 1)
        self.assertEqual([e.start_line for e in result[0].evidence], [1, 101])

    def test_compatible_scopes_quotes_examples_and_conditions_abstain(self) -> None:
        cases = [
            "Always log failures.\nNever log secrets.",
            "Always retry if offline.\nNever retry if offline.",
            'Always run tests.\n"Never run tests."',
            "Always run tests.\n> Never run tests.",
            "Always run tests.\n```text\nNever run tests.\n```",
            "Always run tests.\nExample:\nNever run tests.",
            "# Agent A\nAlways use JSON.\n# Agent B\nNever use JSON.",
            "You must not skip tests.\nYou must run tests.",
            "Do not always cache.\nNever cache.",
        ]
        for text in cases:
            with self.subTest(text=text):
                self.assertEqual(findings(text, "contradiction"), ())

    def test_cross_file_and_tool_output_opposition_abstain(self) -> None:
        result = analyze(
            capture(
                Segment("a", "instruction", "Always use JSON.", "A.md"),
                Segment("b", "instruction", "Never use JSON.", "B.md"),
            )
        )
        self.assertEqual([f for f in result if f.analyzer == "contradiction"], [])
        self.assertEqual(
            findings("Always use JSON.\nNever use JSON.", "contradiction", kind="tool-output"),
            (),
        )

    def test_shorter_fence_cannot_end_longer_code_block(self) -> None:
        text = "Always run tests.\n````text\n```\nNever run tests.\n````"
        self.assertEqual(findings(text, "contradiction"), ())

    def test_conditional_context_and_distinct_colon_scopes_abstain(self) -> None:
        for text in [
            "In production:\nAlways log failures.\nIn testing:\nNever log failures.",
            "When running in production\nAlways log failures.\n\nNever log failures.",
        ]:
            with self.subTest(text=text):
                self.assertEqual(findings(text, "contradiction"), ())

    def test_yaml_nonstring_and_complex_scalars_are_unsupported(self) -> None:
        for scalar in ["null", "true", "42", "[read, write]", "Read PDF: forms", "'read' 'write'"]:
            text = "---\nname: pdf\ndescription: " + scalar + "\n---\nInstructions"
            with self.subTest(scalar=scalar):
                result = findings(text, "routing", kind="skill")
                self.assertEqual(len(result), 1)
                self.assertEqual(result[0].method, "metadata_unsupported")

    def test_reference_decodes_path_but_ignores_anchor_and_remote_url(self) -> None:
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "docs").mkdir()
            (root / "docs" / "a b.md").write_text("# Usage", encoding="utf-8")
            text = "[a](docs/a%20b.md#usage)\n[s](#intro)\n[w](https://example.test/a.md)"
            result = analyze(capture(Segment("a", "instruction", text, "AGENTS.md")), root)
            self.assertEqual([f for f in result if f.analyzer == "stale-reference"], [])

    def test_inline_code_escaped_and_parenthesized_links_abstain(self) -> None:
        with TemporaryDirectory() as folder:
            root = Path(folder)
            text = (
                "The syntax is `[guide](missing.md)`.\n\\[guide](missing.md)\n[guide](docs/a(b).md)"
            )
            result = analyze(capture(Segment("a", "instruction", text, "AGENTS.md")), root)
            self.assertEqual([f for f in result if f.analyzer == "stale-reference"], [])

    def test_lazy_blockquote_and_html_comment_rules_abstain(self) -> None:
        for text in [
            "> Quoted rule:\nNever run tests.\n\nAlways run tests.",
            "Always run tests.\n<!--\nNever run tests.\n-->",
        ]:
            with self.subTest(text=text):
                self.assertEqual(findings(text, "contradiction"), ())

    def test_multiline_prompt_fields_are_nonempty(self) -> None:
        for text in [
            "Goal:\nPreserve all source evidence.",
            "Task:\n  Summarize the source evidence.",
            "Goal:\n\nPreserve all source evidence.",
        ]:
            with self.subTest(text=text):
                self.assertEqual(findings(text, "prompt-quality"), ())

    def test_prompt_field_lookahead_uses_first_raw_nonempty_line(self) -> None:
        cases = [
            ("Task:\n \t\nGoal:\nbody", [(17, "Task:")]),
            ("  Task: \t\r\n \t\r\n# Next", [(17, "  Task: \t")]),
            ("Task:\n    Task: TODO", [(17, "Task:")]),
            ("Task:\n```\nTODO\n```", []),
            ("Task:\n> Task: TODO", []),
            ("Task:\n<!-- ignored -->", []),
            (" Task: TODO \nbody", [(17, " Task: TODO ")]),
            ("Task:\u2028\u2028Goal:", [(17, "Task:"), (19, "Goal:")]),
            ("Task:\n\n", [(17, "Task:")]),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                result = analyze(capture(Segment("one", "instruction", text, "AGENTS.md", 17)))
                self.assertEqual(
                    [
                        (e.start_line, e.text)
                        for item in result
                        if item.analyzer == "prompt-quality"
                        for e in item.evidence
                    ],
                    expected,
                )

    def test_repeated_prompt_fields_do_not_resplit_the_prompt(self) -> None:
        split_counts = []
        for fields in (32, 256):
            profile = cProfile.Profile()
            result = profile.runcall(findings, "Task:\n" * fields, "prompt-quality")
            self.assertEqual(len(result), fields)
            self.assertEqual(
                [result[0].evidence[0].start_line, result[-1].evidence[0].end_line],
                [1, fields],
            )
            split_counts.append(
                sum(
                    entry.callcount
                    for entry in profile.getstats()
                    if isinstance(entry.code, str) and "splitlines" in entry.code
                )
            )
        self.assertLessEqual(split_counts[1], split_counts[0] + 1)

    def test_metadata_block_delimiter_and_comment_only_description(self) -> None:
        literal = "---\nname: test\ndescription: |\n  ---\n---\nBody"
        self.assertEqual(findings(literal, "routing", kind="skill"), ())
        comment = "---\nname: test\ndescription: # inline comment only\n---\nBody"
        result = findings(comment, "routing", kind="skill")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].method, "metadata_schema")

    def test_missing_reference_uses_source_parent_and_exact_link_line(self) -> None:
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "docs").mkdir()
            text = "Read [guide](missing.md#part)."
            result = analyze(capture(Segment("a", "instruction", text, "docs/rules.md", 4)), root)
            stale = [f for f in result if f.analyzer == "stale-reference"]
            self.assertEqual(len(stale), 1)
            self.assertEqual(
                (stale[0].evidence[0].start_line, stale[0].evidence[0].text), (4, text)
            )
            self.assertIn("docs/missing.md", stale[0].message)

    def test_repeated_same_line_reference_has_one_finding_identity(self) -> None:
        with TemporaryDirectory() as folder:
            result = analyze(
                capture(
                    Segment(
                        "a",
                        "instruction",
                        "Read [one](missing.md) or [two](missing.md).",
                        "AGENTS.md",
                    )
                ),
                Path(folder),
            )
            stale = [f for f in result if f.analyzer == "stale-reference"]
            self.assertEqual(len(stale), 1)

    def test_reference_never_checks_outside_root_or_absolute_paths(self) -> None:
        with TemporaryDirectory() as folder:
            root = Path(folder)
            text = (
                "[a](../not-here.md)\n[b](%2e%2e/not-here.md)\n[c](C:/not-here.md)\n"
                "[d](file:///not-here.md)\n[e](//server/share)\n[f](/root/file)"
            )
            result = analyze(capture(Segment("a", "instruction", text, "AGENTS.md")), root)
            self.assertEqual([f for f in result if f.analyzer == "stale-reference"], [])
            self.assertFalse(
                any(
                    state == "missing"
                    for _, state in reference_dependencies(
                        capture(Segment("a", "instruction", text, "AGENTS.md")), root
                    )
                )
            )

    def test_reference_directory_and_without_root_abstain(self) -> None:
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "docs").mkdir()
            result = analyze(capture(Segment("a", "instruction", "[d](docs)", "AGENTS.md")), root)
            self.assertEqual([f for f in result if f.analyzer == "stale-reference"], [])
        self.assertEqual(findings("[d](missing.md)", "stale-reference"), ())

    def test_output_budget_is_strict_and_only_for_tool_outputs(self) -> None:
        for kind, text, limit, expected in [
            ("tool-output", "abcde", 1, 1),
            ("tool-output", "abcd", 1, 0),
            ("system", "abcde", 1, 0),
        ]:
            result = analyze(
                capture(Segment("a", kind, text, "#/message")),
                config=AnalysisConfig(tool_output_limit=limit),
            )
            sized = [f for f in result if f.analyzer == "oversized-output"]
            self.assertEqual(len(sized), expected)
            if sized:
                self.assertIn("utf8_bytes_div4_ceiling", sized[0].message)
                self.assertIn("configured", sized[0].message)

    def test_multilingual_budget_counts_bytes(self) -> None:
        result = analyze(
            capture(Segment("a", "tool-output", "ééé", "#/tool")),
            config=AnalysisConfig(tool_output_limit=1),
        )
        self.assertEqual(len([f for f in result if f.analyzer == "oversized-output"]), 1)

    def test_skill_missing_description_is_metadata_observation(self) -> None:
        result = findings(
            "---\nname: useful\ndescription: \n---\nInstructions",
            "routing",
            kind="skill",
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].method, "metadata_schema")
        self.assertIn("description", result[0].message)

    def test_multiline_and_quoted_skill_descriptions(self) -> None:
        cases = [
            "description: |\n  Read PDF files.\n  Use for PDF extraction.",
            "description: >-\n  Read PDF files.\n  Use for PDF extraction.",
            'description: "Read PDF: extraction and forms."',
            "description: 'Read PDF: extraction and forms.'",
        ]
        for description in cases:
            text = "---\nname: pdf\n" + description + "\n---\nRead files."
            with self.subTest(text=text):
                self.assertEqual(findings(text, "routing", kind="skill"), ())

    def test_unsupported_yaml_is_limitation_not_invalid_skill(self) -> None:
        text = "---\nname: pdf\ndescription: &text Read PDF files.\n---\nRead files."
        result = findings(text, "routing", kind="skill")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].method, "metadata_unsupported")
        self.assertIn("unsupported", result[0].message.lower())

    def test_ordinary_markdown_is_not_a_skill(self) -> None:
        self.assertEqual(findings("# Read me\nDocumentation", "routing"), ())

    def test_identical_skill_routing_descriptions_have_pair_evidence(self) -> None:
        first = "---\nname: pdf-one\ndescription: Read PDF files.\n---\nInstructions"
        second = "---\nname: pdf-two\ndescription: Read PDF files.\n---\nOther instructions"
        result = analyze(
            capture(
                Segment("a", "skill", first, "one/SKILL.md"),
                Segment("b", "skill", second, "two/SKILL.md"),
            )
        )
        routing = [f for f in result if f.analyzer == "routing"]
        self.assertEqual(len(routing), 1)
        self.assertEqual([e.start_line for e in routing[0].evidence], [3, 3])
        self.assertTrue(routing[0].experimental)

    def test_required_prompt_field_is_structural_advisory(self) -> None:
        result = findings("Task: TODO\nOutput format:", "prompt-quality")
        self.assertEqual(len(result), 2)
        self.assertTrue(all(f.experimental for f in result))
        self.assertTrue(all("structural" in f.message for f in result))

    def test_prompt_examples_optional_fields_and_no_intent_abstain(self) -> None:
        for text in [
            "Task (optional): TODO",
            "Examples:\nTask: TODO",
            "```\nTask: TODO\n```",
            "> Task: TODO",
            "Task: Explain TODO syntax.",
            "Discard the first CSV row.",
        ]:
            with self.subTest(text=text):
                self.assertEqual(findings(text, "prompt-quality"), ())

    def test_ids_are_stable_and_content_sensitive(self) -> None:
        one = findings("Always run tests.\nNever run tests.", "contradiction")
        two = findings("Always run tests.\nNever run tests.", "contradiction")
        other = findings("Always run checks.\nNever run checks.", "contradiction")
        self.assertEqual(one[0].id, two[0].id)
        self.assertNotEqual(one[0].id, other[0].id)


if __name__ == "__main__":
    unittest.main()
