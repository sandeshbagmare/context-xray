"""Identify candidate hosts from bounded project metadata, without loading settings."""

from __future__ import annotations

import stat
from dataclasses import dataclass, replace
from os import stat_result
from pathlib import Path


@dataclass(frozen=True)
class HostCandidate:
    """Source-level guidance, not proof of installation or successful capture."""

    environment: str
    markers: tuple[str, ...]
    capabilities: tuple[str, ...]
    setup: tuple[str, ...]
    sources: tuple[str, ...]
    limitations: tuple[str, ...]
    environment_version: str = "unknown"
    sources_retrieved_at: str = "2026-11-29"
    confidence: str = "medium"


_COMMON_LIMITATIONS = (
    "Project markers identify candidates only; installation and runtime support are unverified.",
    (
        "Only known paths directly under the supplied project are checked; global settings, "
        "history, credentials, and file contents are not read."
    ),
    "File presence does not prove instructions were loaded or establish a complete model request.",
    "Installed host versions and configuration are unknown; setup is manual and version-sensitive.",
    "Detection is read-only metadata inspection and does not install skills or enable hooks.",
    (
        "Filesystem metadata checks are not an atomic snapshot; installed skill descriptions and "
        "invocations may add context cost."
    ),
)

_HOSTS = (
    HostCandidate(
        "generic",
        (),
        ("Candidate instruction and skill inventory; explicit single-request JSON import.",),
        (
            (
                "Select phase skills for a host that supports them, then copy each selected folder "
                "to <project>/.agents/skills/<skill-name>/ with its SKILL.md file."
            ),
            "Confirm the host's supported project skill path and invoke the selected skill manually.",
        ),
        (
            "https://learn.chatgpt.com/docs/build-skills",
            "https://opencode.ai/docs/skills/",
        ),
        _COMMON_LIMITATIONS
        + (
            "AGENTS.md, CLAUDE.md, and .agents/skills are shared conventions, not unique host identifiers.",
        ),
    ),
    HostCandidate(
        "codex",
        (),
        (
            "Candidate instruction and skill inventory; explicit single-request JSON import.",
            (
                "Native diagnostic traces and prompt-input projections are version-specific "
                "reference surfaces; this package does not register native capture hooks."
            ),
        ),
        (
            (
                "Copy each selected phase skill folder into "
                "<project>/.agents/skills/<skill-name>/, keeping SKILL.md and companion files."
            ),
            (
                "Invoke the selected skill manually in Codex. For request analysis, explicitly "
                "export one client request and import that JSON; prompt-input is a partial projection."
            ),
        ),
        (
            "https://learn.chatgpt.com/docs/build-skills",
            "https://learn.chatgpt.com/docs/agent-configuration/agents-md",
            "https://raw.githubusercontent.com/openai/codex/main/codex-rs/rollout-trace/README.md",
        ),
        _COMMON_LIMITATIONS,
    ),
    HostCandidate(
        "claude-code",
        (),
        (
            "Candidate instruction and skill inventory; explicit single-request JSON import.",
            "Native mods expose structured prompt surfaces; no JavaScript mod is installed by this package.",
        ),
        (
            (
                "Copy each selected phase skill folder into "
                "<project>/.claude/skills/<skill-name>/, keeping SKILL.md and companion files."
            ),
            (
                "Invoke the selected skill manually in Claude Code. Import an explicitly supplied "
                "single client request for request analysis."
            ),
        ),
        (
            "https://code.claude.com/docs/en/skills",
            "https://code.claude.com/docs/en/plugins/mods/reference",
        ),
        _COMMON_LIMITATIONS
        + (
            "Mod engine HTTP observation can require organizational authorization; no guard is bypassed.",
        ),
    ),
    HostCandidate(
        "opencode",
        (),
        (
            "Candidate instruction and skill inventory; explicit single-request JSON import.",
            "Native V2 context and HTTP hooks require JavaScript/TypeScript plugin registration, which is not implemented here.",
        ),
        (
            (
                "Copy each selected phase skill folder into "
                "<project>/.opencode/skills/<skill-name>/, keeping SKILL.md and companion files."
            ),
            (
                "Invoke the selected skill manually in OpenCode. Import one explicitly exported "
                "client request; no opencode.json(c) changes are required by this package."
            ),
        ),
        (
            "https://opencode.ai/docs/skills/",
            "https://opencode.ai/docs/build/plugins/server/",
            "https://opencode.ai/docs/build/plugins/migrate-v1/",
        ),
        _COMMON_LIMITATIONS
        + (
            "V1 and V2 plugin contracts differ; assembled context hooks do not establish final wire payloads.",
        ),
    ),
    HostCandidate(
        "cursor",
        (),
        (
            "Candidate rule and skill inventory; explicit single-request JSON import.",
            "Documented prompt and tool lifecycle hooks expose partial events; no native hook is installed here.",
        ),
        (
            (
                "Copy each selected phase skill folder into "
                "<project>/.cursor/skills/<skill-name>/, keeping SKILL.md and companion files."
            ),
            (
                "In Agent chat, type / and select the skill. Import one explicitly supplied "
                "client request separately when available."
            ),
        ),
        ("https://cursor.com/docs/skills", "https://cursor.com/docs/hooks"),
        _COMMON_LIMITATIONS
        + ("Documented lifecycle events do not establish a complete provider request.",),
    ),
    HostCandidate(
        "copilot-vscode",
        (),
        (
            "Candidate instruction and skill inventory; explicit single-request JSON import.",
            "VS Code Chat Debug View is a user-operated diagnostic surface; this is not CLI or cloud integration.",
        ),
        (
            (
                "Copy each selected phase skill folder into "
                "<project>/.github/skills/<skill-name>/, keeping SKILL.md and companion files."
            ),
            (
                "Use Developer: Show Chat Debug View in VS Code to inspect a request and export "
                "one raw request body when available. Import that body separately; multi-call exports are rejected."
            ),
        ),
        (
            "https://docs.github.com/en/copilot/reference/customization-cheat-sheet",
            "https://code.visualstudio.com/docs/agents/agent-troubleshooting/chat-debug-view",
        ),
        _COMMON_LIMITATIONS
        + (
            "Debug exports and command availability vary; no VS Code, CLI, or cloud runtime session was verified.",
        ),
    ),
)

# The bounded list deliberately avoids walking arbitrary trees or reading configuration.
_MARKERS: tuple[tuple[str, tuple[tuple[str, bool], ...]], ...] = (
    (
        "generic",
        (("AGENTS.md", False), ("CLAUDE.md", False), (".agents/skills", True)),
    ),
    ("codex", ((".codex", True),)),
    ("claude-code", ((".claude", True),)),
    (
        "opencode",
        ((".opencode", True), ("opencode.json", False), ("opencode.jsonc", False)),
    ),
    ("cursor", ((".cursor", True), (".cursorrules", False))),
    (
        "copilot-vscode",
        (
            (".github/copilot-instructions.md", False),
            (".github/instructions", True),
            (".github/prompts", True),
            (".github/agents", True),
            (".github/skills", True),
        ),
    ),
)


def _is_link(status: stat_result) -> bool:
    return stat.S_ISLNK(status.st_mode) or bool(
        getattr(status, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def _safe_root(root: Path) -> Path:
    absolute = root.absolute()
    try:
        for current in (absolute, *absolute.parents):
            status = current.lstat()
            if _is_link(status) or not stat.S_ISDIR(status.st_mode):
                raise ValueError("project root must be a directory without linked ancestors")
    except OSError as error:
        raise ValueError("project root cannot be inspected safely") from error
    return absolute


def _has_marker(root: Path, relative: str, directory: bool) -> bool:
    current = root
    parts = relative.split("/")
    try:
        for index, part in enumerate(parts):
            current = current / part
            status = current.lstat()
            if _is_link(status):
                return False
            expected_directory = index < len(parts) - 1 or directory
            if expected_directory and not stat.S_ISDIR(status.st_mode):
                return False
            if not expected_directory and not stat.S_ISREG(status.st_mode):
                return False
    except OSError:
        return False
    return True


def detect(root: Path) -> tuple[HostCandidate, ...]:
    """Return source-linked candidates from known direct project marker paths.

    No executables are run and no marker content, global settings, or history is read.
    Missing or linked roots raise ValueError; absent/inaccessible markers are omitted.
    """
    safe_root = _safe_root(root)
    candidates = []
    for host, (environment, marker_definitions) in zip(_HOSTS, _MARKERS, strict=True):
        markers = tuple(
            path
            for path, directory in marker_definitions
            if _has_marker(safe_root, path, directory)
        )
        if markers:
            candidates.append(replace(host, environment=environment, markers=markers))
    return tuple(candidates)
