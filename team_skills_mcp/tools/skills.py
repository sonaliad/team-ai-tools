from collections.abc import Callable
import logging
from pathlib import Path

from fastmcp import FastMCP
import yaml

SKILLS_DIR = Path(__file__).parent.parent.parent / "skills"
logger = logging.getLogger(__name__)


def _skill_tool(instructions: str) -> Callable[[], str]:
    def read_instructions() -> str:
        """Return the full instructions for this skill."""
        return instructions

    return read_instructions


def _skill_metadata(contents: str, folder_name: str) -> tuple[str, str] | None:
    lines = contents.splitlines()
    if not lines or lines[0].strip() != "---":
        logger.warning("Skipping skill %r: missing YAML frontmatter", folder_name)
        return None

    try:
        closing_line = lines.index("---", 1)
        metadata = yaml.safe_load("\n".join(lines[1:closing_line]))
    except (ValueError, yaml.YAMLError) as error:
        logger.warning("Skipping skill %r: invalid YAML frontmatter: %s", folder_name, error)
        return None

    if not isinstance(metadata, dict):
        logger.warning("Skipping skill %r: frontmatter must be a YAML mapping", folder_name)
        return None

    description = metadata.get("description")
    if not isinstance(description, str) or not description.strip():
        logger.warning("Skipping skill %r: frontmatter is missing a description", folder_name)
        return None

    name = metadata.get("name")
    tool_name = name.strip() if isinstance(name, str) and name.strip() else folder_name
    return tool_name, description


def register_skills(server: FastMCP) -> None:
    if not SKILLS_DIR.is_dir():
        return

    for skill_dir in sorted(SKILLS_DIR.iterdir()):
        skill_file = skill_dir / "SKILL.md"
        if not skill_dir.is_dir() or not skill_file.is_file():
            continue

        instructions = skill_file.read_text(encoding="utf-8")
        metadata = _skill_metadata(instructions, skill_dir.name)
        if metadata is None:
            continue

        tool_name, description = metadata
        server.tool(name=tool_name, description=description)(_skill_tool(instructions))
