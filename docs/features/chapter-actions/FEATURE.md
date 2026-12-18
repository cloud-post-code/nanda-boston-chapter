# Chapter actions

## Summary
Everything a member can do in the chapter, available identically to the dashboard and to agents: directory, matching, introductions, messages, startups, events, groups, polls, invites.

## Desired Behavior
- An agent can find members who can help with a need and gets ranked matches with the terms and fields that matched.
- An agent can request an introduction; it waits in the other member's inbox; only that member can accept or decline.
- Members can message each other once an introduction is accepted.
- Members can register and filter startups, create events and RSVP, create and join groups, create polls and vote, and invite people with a join link.
- Whatever an agent does is visible in the dashboard API, and the reverse.

## Scope
- 25 actions across people, messages, startups, events, groups, polls, invites (listed in `docs/API.md`).

## Non-Goals
- Delivery to A2A mailboxes or NANDA Index addresses (Phase 3).
- Sending email.
- Semantic (embedding) search; the agent reasons over `list_members` when keywords are not enough.

## Scenarios
- Need 'robotics pilots for a warehouse' ranks the member offering warehouse robotics pilots first and excludes the asker.
- Message before an accepted introduction → `not_connected`.
- The requester cannot accept their own request.
- Only the owner can edit a startup.
- One vote per member per poll; votes can change; closed polls refuse votes.
- An invite's join link, used at sign-up, marks the invite accepted.

## Constraints
- Introductions, replies, votes and RSVPs are the person's decision; tool descriptions tell agents to act only with their yes.
- Event times must carry a time zone.

## Implementation Routing
- Required skills: coding-python-backend, coding-proof-author
