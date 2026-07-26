"""Static contract checks for config-driven handoff brand routing."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "sendbox-protocol" / "SKILL.md"
VERBS = ROOT / "skills" / "sendbox-protocol" / "verbs.md"
FIXTURE = ROOT / "tests" / "outsider-scenarios" / "07-brand-compatible-routing.md"


def section(text: str, start: str, end: str | None = None) -> str:
    """Return a Markdown section delimited by exact heading text."""
    _, found, tail = text.partition(start)
    if not found:
        raise AssertionError(f"missing section heading: {start}")
    if end is None:
        return tail
    body, found, _ = tail.partition(end)
    if not found:
        raise AssertionError(f"missing section heading: {end}")
    return body


class BrandRoutingContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL.read_text(encoding="utf-8")
        cls.text = VERBS.read_text(encoding="utf-8")
        cls.fixture = FIXTURE.read_text(encoding="utf-8")
        cls.host_config = section(cls.text, "## Host config", "### Schema")
        cls.schema = section(cls.text, "### Schema", "---")
        cls.handoff_frontmatter = section(
            cls.text,
            "**Step 3 — Scaffold frontmatter**",
            "**Step 4 —",
        )
        cls.handoff_drafting = section(
            cls.text,
            "**Step 4 — Lay the mode skeleton and draft substantive sections**",
            "**Step 5 —",
        )
        cls.handoff_completion = section(
            cls.text,
            "### Completion criteria (checkable)",
            "---\n\n## inherit",
        )
        inherit = section(cls.text, "## inherit", None)
        cls.inherit_parse = section(
            inherit,
            "**Step 2 — Parse frontmatter**",
            "**Step 3 —",
        )
        cls.inherit_validation = section(
            inherit,
            "**Step 3 — Validate the brand and selected route policy**",
            "**Step 4 —",
        )
        cls.inherit_completion = section(
            inherit,
            "### Completion criteria (checkable)",
            None,
        )

    def test_host_schema_declares_complete_brand_policy(self) -> None:
        for token in (
            "task_executing_roles:",
            "supported_brands:",
            "same_brand_policy:",
            "route_policies:",
            "policy_id:",
            "route_fragment:",
            "agent:",
            "model:",
        ):
            with self.subTest(token=token):
                self.assertIn(token, self.schema)

    def test_handoff_frontmatter_records_selected_policy(self) -> None:
        for token in (
            "recipient_brand:",
            "route_policy:",
            "policy_id:",
            "lane:",
            "task_kind:",
            "agent:",
            "model:",
        ):
            with self.subTest(token=token):
                self.assertIn(token, self.handoff_frontmatter)

    def test_handoff_completion_rejects_missing_or_conflicting_routing(self) -> None:
        for phrase in (
            "task-executing",
            "recipient_brand",
            "selected route policy",
            "conflicting routing",
            "fail",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.handoff_completion)
        phrase = "Its presence in source context alone is not a failure"
        self.assertIn(phrase, self.skill)
        self.assertIn(phrase, self.handoff_drafting)
        self.assertIn(phrase, self.handoff_completion)

    def test_inherit_parses_and_completes_brand_validation(self) -> None:
        for token in ("recipient_brand", "route_policy", "policy_id"):
            with self.subTest(token=token):
                self.assertIn(token, self.inherit_parse)
        for phrase in (
            "actual recipient brand",
            "supported brand",
            "selected route policy",
            "conflicting routing",
            "stopped",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.inherit_completion)

    def test_config_path_resolution_is_explicit_and_fail_closed(self) -> None:
        for phrase in (
            "explicit absolute path",
            "takes precedence",
            "does not exist or is unreadable",
            "fail before",
            "non-task-executing",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.host_config)
        self.assertIn("docs/sendbox/_handoff-config.yaml", self.host_config)

    def test_handoff_and_inherit_gate_missing_default_config(self) -> None:
        handoff_resolution = section(
            self.text,
            "**Step 2 — Resolve the host config and recipient classification**",
            "**Step 3 —",
        )
        for body in (handoff_resolution, self.inherit_validation):
            for phrase in (
                "explicitly declared non-task-executing",
                "route-shaped",
                "stop",
            ):
                with self.subTest(phrase=phrase):
                    self.assertIn(phrase, body)
        self.assertIn("Failing open when host config is missing", self.skill)
        self.assertIn(
            "Emit a warning that host-specific onboarding fields are unavailable",
            self.skill,
        )

    def test_outsider_fixture_covers_config_discovery_failures(self) -> None:
        for heading in (
            "### S5 — explicit handoff config path is missing",
            "### S6 — explicit inherit config path is missing",
            "### S7 — default config missing with route-shaped inputs",
            "### S8 — default config missing and classification unknown",
            "### S9 — explicit non-task-executing fallback",
        ):
            with self.subTest(heading=heading):
                self.assertIn(heading, self.fixture)
        self.assertIn("Expected pass: **9 / 9**", self.fixture)


if __name__ == "__main__":
    unittest.main()
