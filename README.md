# Team Skills

This project is a small local server for sharing your team's AI playbook with
Claude Code. The playbook is made of plain-text instruction files: your team
writes its preferred checklists and practices once, and commits them so
everyone can use the same guidance.

For example, a code-review skill can tell the assistant what to check and how
to report findings. When Claude Code is connected to this server and a task
matches that skill, Claude can call its tool, read the instructions, and use
them in its response. The skill is guidance for the assistant; it does not
run the checklist or make code changes on its own.

## Add a skill

Create `skills/<skill_name>/SKILL.md` with YAML frontmatter and the instructions
below it:

```markdown
---
name: review_local_changes
description: Use when the user asks to review, check, or critique local code changes.
---

1. Review the uncommitted changes.
2. Check for missing tests, unclear names, and security problems.
3. List the most important findings first.
```

The `description` is required. Claude uses it to help decide when the tool is
relevant, so write it to describe the situations that should trigger the skill.
The optional `name` becomes the MCP tool name; if omitted, the folder name is
used. Each valid skill is exposed as a tool that returns the full `SKILL.md`.
Folders without `SKILL.md`, and files with missing descriptions or malformed
frontmatter, are ignored (invalid frontmatter is logged as a warning).

## Connect Claude Code

Claude Code must be told to use this server. From a developer's machine, run
the following from the repository, replacing `/path/to/repo` with its absolute
path:

```sh
claude mcp add team-skills -- poetry run --directory /path/to/repo python -m team_skills_mcp.server
```

Once connected, Claude Code can discover the skill tools. A useful prompt is
“Review my changes”; Claude can match that request against the skill
description and read the team's review instructions. The server does not
guarantee that Claude will call a skill for every matching request. A project
`CLAUDE.md` can make this more consistent by asking Claude to use the team
skills for the relevant tasks.

Currently each tool returns its skill text when called. The server does not
automatically choose a skill, execute its checklist, or install itself for
teammates; each developer needs to register the server with Claude Code.

## Development

Requires Python 3.12, Poetry, and Task.

```sh
task install
task test
```

Run the server directly over stdio with:

```sh
poetry run python -m team_skills_mcp.server
```

The `hello` tool is retained as a basic example and smoke test.

## Add another server tool

Keep each server tool in its own module under
`team_skills_mcp/tools/`. Give the module a `register_<tool>` function that
accepts the FastMCP server and registers the tool. Then import and call that
function from `team_skills_mcp/tools/__init__.py` inside `register_tools`.
`server.py` stays focused on creating the server and starting it.

For example, a future `status.py` would define `register_status(server)`;
`register_tools` would call it alongside `register_hello` and `register_skills`.
