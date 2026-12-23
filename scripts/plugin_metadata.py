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
    "architecture requirements, and agent rules writing."
)

BUNDLE_NAME = "vaultia-skills"
BUNDLE_DISPLAY_NAME = "Vaultia Skills"
BUNDLE_DESCRIPTION = (
    "All Vaultia skills: product requirements, UI/UX design, architecture requirements, "
    "and agent rules writing for software teams."
)

LICENSE = "MIT"
REPOSITORY = "vaultia-app/vaultia-skills"
REPOSITORY_URL = f"https://github.com/{REPOSITORY}"
AUTHOR = {"name": "Vaultia", "url": REPOSITORY_URL}

# Public listing URLs (ChatGPT requires all four; HTTPS, same publisher).
WEBSITE_URL = REPOSITORY_URL
SUPPORT_URL = f"{REPOSITORY_URL}/issues"
PRIVACY_POLICY_URL = f"{REPOSITORY_URL}/blob/main/PRIVACY.md"
TERMS_OF_SERVICE_URL = f"{REPOSITORY_URL}/blob/main/TERMS.md"

# npm package (package.json is generated from these by scripts/npm_package.py).
NPM_PACKAGE_NAME = "@vaultia/skills"
NPM_COMMAND = "vaultia-skills"
NPM_KEYWORDS = ["agent-skills", "skills", "claude-code", "codex", "cursor"]
CLAUDE_CATEGORY = "developer-tools"
CURSOR_CATEGORY = "developer-tools"
OPENAI_PLUGIN_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
OPENAI_CATEGORY = "Developer Tools"
OPENAI_CAPABILITIES = ["Interactive", "Write"]

# Display names that title-casing the skill name gets wrong.
DISPLAY_NAMES = {
    "ui-ux-design": "UI/UX Design",
}

# Words that title-casing keeps upper case ("api-design" -> "API Design").
ACRONYMS = {"ui": "UI", "ux": "UX", "api": "API", "prd": "PRD"}

# Marketplace keywords per skill. The bundle gets the union, in skill order.
SKILL_KEYWORDS = {
    "product-spec": ["requirements", "prd", "product-management", "user-stories", "acceptance-criteria"],
    "ui-ux-design": ["ui-ux", "design-system", "react", "tailwind-css", "accessibility"],
    "system-design": ["architecture", "software-design", "system-design", "adr", "api-design"],
    "agent-tools": ["agents-md", "claude-md", "agent-rules", "ai-coding-agents", "mcp"],
}

# Store listing text for OpenAI plugins (ChatGPT requires longDescription).
#
# shortDescription is the summary users see first and the text store search
# matches: lead with the terms people search for (PRD, UI/UX, architecture),
# at most 30 characters, no full sentence. Limits are in OPENAI_LIMITS.

OPENAI_LIMITS = {"displayName": 30, "shortDescription": 30, "longDescription": 4000,
                 "developerName": 80, "defaultPrompt": 128, "defaultPrompts": 3, "keywords": 25}
#
# longDescription follows one shape for every plugin, built by listing():
#   one line on the outcome, one bullet per capability, one line on how it works.
HOW_IT_WORKS = "Works step by step with you: proposes options, shows diagrams, and asks only the decisions that matter."


def listing(outcome: str, features: list[str], how: str = HOW_IT_WORKS) -> str:
    """Plain-text store description: outcome, bulleted features, how it works."""
    return "\n".join([outcome, *(f"• {feature}" for feature in features), how])


OPENAI_LISTING = {
    "product-spec": {
        "shortDescription": "PRD & product requirements",
        "longDescription": listing(
            "Turn a product idea, meeting notes, or a feature request into a clear, testable PRD.",
            [
                "Goals, target users, and user journeys",
                "Functional requirements with acceptance criteria",
                "Non-functional requirements and SLAs",
                "Success metrics, scope, and rollout plan",
                "Reviews an existing PRD and lists what is missing",
            ],
        ),
        "defaultPrompt": [
            "Write a PRD for a personal expense tracking app",
            "Turn these meeting notes into requirements with acceptance criteria",
            "Review this PRD and list what is missing",
        ],
    },
    "ui-ux-design": {
        "shortDescription": "UI/UX design & React screens",
        "longDescription": listing(
            "Turn requirements into screens people can use, for portals, landing pages, and storefronts.",
            [
                "Screen maps, user flows, and page layouts",
                "Every UI state: loading, empty, error, and no permission",
                "Accessibility and brand themes, including dark mode",
                "React screens built with a Base UI and Tailwind CSS kit of about 60 components",
                "Usability and accessibility reviews of existing UIs",
            ],
        ),
        "defaultPrompt": [
            "Design the screens for this feature spec",
            "Build a landing page for our app launch",
            "Review this page for usability and accessibility",
        ],
    },
    "system-design": {
        "shortDescription": "System architecture & ADRs",
        "longDescription": listing(
            "Turn product requirements into a technical design your team can build from.",
            [
                "Components, integrations, and deployment",
                "API design and data models",
                "Non-functional requirements: performance, security, scalability, reliability",
                "Architecture decision records (ADRs) with trade-offs",
                "Reviews an existing architecture for gaps and risks",
            ],
        ),
        "defaultPrompt": [
            "Turn this PRD into a technical design",
            "Propose an architecture for a personal expense tracking app",
            "Review this architecture for gaps and risks",
        ],
    },
    "agent-tools": {
        "shortDescription": "Agent rules & tools",
        "longDescription": listing(
            "Write rules your AI coding agents follow: short, true, and in one place.",
            [
                "Creates a first AGENTS.md from your codebase and connects Claude, Cursor, and Copilot to it",
                "Adds a rule in the right place, or suggests a tool check that enforces it instead",
                "Audits existing rules for stale paths and commands, conflicts, and duplicates across tools",
                "Restructures rules into a short AGENTS.md, topic files, and skills",
                "Adds deny rules for irreversible actions such as reading secrets",
                "Recommends agent tools such as a code graph or library docs when the repository shows the need",
            ],
            "Shows the exact wording and its evidence first, then changes only what you approve.",
        ),
        "defaultPrompt": [
            "Write an AGENTS.md for this repository",
            "Our AGENTS.md is too long; split it into topic files",
            "Which agent tools should this repository set up?",
        ],
    },
    BUNDLE_NAME: {
        "shortDescription": "Software specs & coding rules",
        "longDescription": listing(
            "Developer tools for software teams working with AI coding agents. "
            "Plan software features, build React UI screens, design system architecture, "
            "and maintain repository instructions for coding agents.",
            [
                "PRD: goals, users, journeys, requirements, acceptance criteria, success metrics",
                "UI/UX design: screen maps, user flows, every UI state, React screens with a Base UI kit",
                "Architecture: components, APIs, data models, non-functional requirements, ADRs",
                "Agent rules: writes and audits AGENTS.md and other agent rules",
            ],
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
