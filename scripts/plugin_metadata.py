"""Store listing metadata for the generated plugins and marketplaces.

This is the one file to edit when a skill is added, renamed, or repositioned:
display names, keywords, and OpenAI store text live here. Everything else
(skill name, description, files) comes from skills/<skill>/SKILL.md.

A skill missing from these tables still builds: it falls back to a title-cased
display name, its own name as the only keyword, and its SKILL.md description.

Standard library only.
"""

from __future__ import annotations

MARKETPLACE_NAME = "vaultia-skills"
MARKETPLACE_DESCRIPTION = (
    "Reusable AI Agent Skills for software teams: product requirements, UI/UX design, "
    "architecture requirements, and agent rules audits."
)

BUNDLE_NAME = "vaultia-skills"
BUNDLE_DISPLAY_NAME = "Vaultia"
BUNDLE_DESCRIPTION = (
    "All Vaultia skills: product requirements, UI/UX design, architecture requirements, "
    "and agent rules audits for software teams."
)

AUTHOR = {"name": "Vaultia"}
CLAUDE_CATEGORY = "productivity"
OPENAI_PLUGIN_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
OPENAI_CATEGORY = "Productivity"
OPENAI_CAPABILITIES = ["Interactive", "Write"]

# Display names that title-casing the skill name gets wrong.
DISPLAY_NAMES = {
    "ui-ux-design": "UI/UX Design",
}

# Words that title-casing keeps upper case ("api-design" -> "API Design").
ACRONYMS = {"ui": "UI", "ux": "UX", "api": "API", "prd": "PRD"}

# Marketplace keywords per skill. The bundle gets the union, in skill order.
SKILL_KEYWORDS = {
    "product-requirements": ["requirements", "prd", "product-management", "user-stories", "acceptance-criteria"],
    "ui-ux-design": ["ui-ux", "design-system", "react", "tailwind-css", "accessibility"],
    "architecture-requirements": ["architecture", "software-design", "system-design", "adr", "api-design"],
    "agent-rules-audit": ["agents-md", "claude-md", "agent-rules", "ai-coding-agents", "documentation"],
}

# Store listing text for OpenAI plugins (ChatGPT requires longDescription).
# shortDescription stays short (~30 characters), like official plugins.
OPENAI_LISTING = {
    "product-requirements": {
        "shortDescription": "Write and review PRDs",
        "longDescription": (
            "Turn a product idea, notes, or a feature request into a clear, testable product "
            "requirements document: goals, target users, user journeys, functional requirements, "
            "acceptance criteria, success metrics, scope, and rollout. Works step by step with you: "
            "proposes options, shows a diagram, and asks one decision at a time before drafting."
        ),
        "defaultPrompt": [
            "Write a PRD for a personal expense tracking app",
            "Turn these meeting notes into requirements with acceptance criteria",
            "Review this PRD and list what is missing",
        ],
    },
    "architecture-requirements": {
        "shortDescription": "Design system architecture",
        "longDescription": (
            "Turn product requirements into an architecture document: drivers, components, APIs, "
            "data models, integrations, security, performance, scalability, reliability, and "
            "architecture decision records (ADRs). Works step by step with you: proposes a design, "
            "shows a diagram, and asks one blocking decision at a time."
        ),
        "defaultPrompt": [
            "Turn this PRD into a technical design",
            "Propose an architecture for a personal expense tracking app",
            "Review this architecture for gaps and risks",
        ],
    },
    "ui-ux-design": {
        "shortDescription": "Design and build UI screens",
        "longDescription": (
            "Turn requirements into screens people can use. Pages are grouped by design intent: "
            "polished, animated landing pages; clear, specific storefronts; and portals focused on "
            "business logic and interaction. Plans screen maps, user flows, every UI state, "
            "accessibility, and brand themes, then builds the screens "
            "in React with a ready-made "
            "Base UI and Tailwind CSS kit of about 60 components, so projects start from a complete "
            "design system instead of from scratch. Also reviews existing UIs for usability problems."
        ),
        "defaultPrompt": [
            "Design the screens for this feature spec",
            "Build a landing page for our app launch",
            "Review this page for usability and accessibility",
        ],
    },
    "agent-rules-audit": {
        "shortDescription": "Audit agent rule files",
        "longDescription": (
            "Review the rules a repository gives AI coding agents (AGENTS.md, CLAUDE.md, Cursor and "
            "Copilot rules, topic rule files, repository skills, and permission settings) and bring them "
            "to one standard: a short AGENTS.md that every tool points to, topic files loaded by path, "
            "procedures as skills, and deny rules for irreversible actions. Reports stale paths and "
            "commands, missing essentials, conflicts, duplicates, and redundant content with evidence, "
            "then applies only the fixes you choose."
        ),
        "defaultPrompt": [
            "Audit the agent rules in this repository",
            "Our AGENTS.md is too long; split it into topic files",
            "Make Cursor, Copilot, and Claude follow the same rules",
        ],
    },
    BUNDLE_NAME: {
        "shortDescription": "Specs, UI, and agent rules",
        "longDescription": (
            "Skills for software teams. product-requirements turns an idea into a testable PRD (WHAT and "
            "WHY); ui-ux-design turns it into screens built with a ready-made Base UI React kit; "
            "architecture-requirements turns it into a system design with APIs, data models, "
            "non-functional requirements, and ADRs (HOW and CONSTRAINTS); agent-rules-audit keeps the "
            "rules your AI coding agents follow short, true, and in one place. They work step by step "
            "with you: they propose options, show diagrams, and ask only the decisions that matter."
        ),
        "defaultPrompt": [
            "Write a PRD for a personal expense tracking app",
            "Design the screens for this feature spec",
            "Turn this PRD into a technical design",
        ],
    },
}


def display_name(skill: str) -> str:
    """Human-readable plugin name for a skill."""
    if skill in DISPLAY_NAMES:
        return DISPLAY_NAMES[skill]
    return " ".join(ACRONYMS.get(word, word.capitalize()) for word in skill.split("-"))


def skill_keywords(skill: str) -> list[str]:
    """Marketplace keywords for one skill."""
    return list(SKILL_KEYWORDS.get(skill, [skill]))


def bundle_keywords(skills: list[str]) -> list[str]:
    """Union of the skills' keywords, first occurrence wins."""
    return list(dict.fromkeys(k for skill in skills for k in skill_keywords(skill)))
