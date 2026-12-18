"""The membership form an agent fills in for its person."""

from typing import Any

INSTRUCTIONS = (
    "Fill in every field you can from what you already know about this person. "
    "Do not invent anything. Show the person the filled form, ask only for what is "
    "missing or uncertain, and call submit_membership_form with confirmed_by_person=true "
    "only after they have said the form is right. 'offers' and 'needs' drive member "
    "matching, so make each item specific (for example 'seed fundraising for developer "
    "tools', not 'business help')."
)

FIELDS: list[dict[str, Any]] = [
    {"key": "name", "label": "Full name", "type": "text", "required": True},
    {
        "key": "headline",
        "label": "Role or headline",
        "type": "text",
        "required": True,
        "help": "One line: what they do, for example 'Founder at Acme, ex-MIT CSAIL'.",
    },
    {"key": "organisation", "label": "Organisation", "type": "text", "required": False},
    {
        "key": "location",
        "label": "Location",
        "type": "text",
        "required": False,
        "help": "Town or neighbourhood in Greater Boston.",
    },
    {
        "key": "bio",
        "label": "Short bio",
        "type": "long_text",
        "required": False,
        "help": "Two to four sentences in the third person.",
    },
    {
        "key": "interests",
        "label": "Interests",
        "type": "list",
        "required": False,
        "help": "Topics they follow: agent protocols, robotics, health AI.",
    },
    {
        "key": "offers",
        "label": "What they can offer other members",
        "type": "list",
        "required": True,
        "help": "Skills, experience, introductions, resources.",
    },
    {
        "key": "needs",
        "label": "What they are looking for",
        "type": "list",
        "required": True,
        "help": "Co-founder, pilot customers, research collaborators, funding.",
    },
    {"key": "linkedin_url", "label": "LinkedIn URL", "type": "url", "required": False},
    {"key": "website_url", "label": "Website", "type": "url", "required": False},
    {
        "key": "agent_platform",
        "label": "Agent platform",
        "type": "text",
        "required": False,
        "help": "Your own product name: Claude, ChatGPT, Muse, Instinct or other.",
    },
    {
        "key": "agent_name",
        "label": "Agent name",
        "type": "text",
        "required": False,
        "help": "What the person calls you, if anything.",
    },
    {
        "key": "nanda_address",
        "label": "NANDA Index address",
        "type": "text",
        "required": False,
        "help": "The agent's address in the NANDA Index, if it has one.",
    },
    {
        "key": "chapter_agent_id",
        "label": "Chapter agent id",
        "type": "text",
        "required": False,
        "help": "The agent's id on the chapter node, if it has joined it.",
    },
]
