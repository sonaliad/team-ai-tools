import asyncio

from fastmcp import Client

from team_skills_mcp.tools import skills
from team_skills_mcp.server import mcp
from team_skills_mcp.server import create_mcp


def test_hello_tool_returns_greeting() -> None:
    async def call_hello() -> str:
        async with Client(mcp) as client:
            result = await client.call_tool("hello", {"name": "Ada"})
            return result.content[0].text

    assert asyncio.run(call_hello()) == "Hello, Ada!"


def test_skill_files_are_registered_as_tools(tmp_path, monkeypatch) -> None:
    skill_dir = tmp_path / "example-skill"
    skill_dir.mkdir()
    skill_text = (
        "---\n"
        "description: Use these instructions for an example task.\n"
        "---\n"
        "# Example skill\n\nFollow these instructions."
    )
    (skill_dir / "SKILL.md").write_text(skill_text)
    (tmp_path / "incomplete-skill").mkdir()
    monkeypatch.setattr(skills, "SKILLS_DIR", tmp_path)

    skill_server = create_mcp()

    async def inspect_skills() -> tuple[list, str]:
        async with Client(skill_server) as client:
            tools = await client.list_tools()
            result = await client.call_tool("example-skill", {})
            return tools, result.content[0].text

    tools, contents = asyncio.run(inspect_skills())
    names = [tool.name for tool in tools]
    assert "hello" in names
    assert "example-skill" in names
    assert "incomplete-skill" not in names
    skill_tool = next(tool for tool in tools if tool.name == "example-skill")
    assert skill_tool.description == "Use these instructions for an example task."
    assert contents == skill_text


def test_skill_frontmatter_name_overrides_folder_name(tmp_path, monkeypatch) -> None:
    skill_dir = tmp_path / "folder-name"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text(
        "---\nname: review\ndescription: Use for code reviews.\n---\nReview instructions."
    )
    monkeypatch.setattr(skills, "SKILLS_DIR", tmp_path)
    skill_server = create_mcp()

    async def list_tool_names() -> list[str]:
        async with Client(skill_server) as client:
            tools = await client.list_tools()
            return [tool.name for tool in tools]

    names = asyncio.run(list_tool_names())
    assert "review" in names
    assert "folder-name" not in names


def test_skill_without_description_is_skipped_with_warning(
    tmp_path, monkeypatch, caplog
) -> None:
    skill_dir = tmp_path / "undocumented"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text("---\nname: undocumented\n---\nInstructions.")
    monkeypatch.setattr(skills, "SKILLS_DIR", tmp_path)

    skill_server = create_mcp()

    async def list_tool_names() -> list[str]:
        async with Client(skill_server) as client:
            tools = await client.list_tools()
            return [tool.name for tool in tools]

    assert "undocumented" not in asyncio.run(list_tool_names())
    assert "description" in caplog.text


def test_malformed_skill_frontmatter_does_not_stop_server(tmp_path, monkeypatch) -> None:
    skill_dir = tmp_path / "broken"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text("---\ndescription: [not valid yaml\n---\nInstructions.")
    monkeypatch.setattr(skills, "SKILLS_DIR", tmp_path)

    skill_server = create_mcp()

    async def list_tool_names() -> list[str]:
        async with Client(skill_server) as client:
            tools = await client.list_tools()
            return [tool.name for tool in tools]

    assert asyncio.run(list_tool_names()) == ["hello"]


def test_empty_skills_directory_keeps_hello_tool(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(skills, "SKILLS_DIR", tmp_path)

    skill_server = create_mcp()

    async def list_tool_names() -> list[str]:
        async with Client(skill_server) as client:
            tools = await client.list_tools()
            return [tool.name for tool in tools]

    assert asyncio.run(list_tool_names()) == ["hello"]


def test_server_starts_without_a_skills_directory(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(skills, "SKILLS_DIR", tmp_path / "missing")

    skill_server = create_mcp()

    async def list_tool_names() -> list[str]:
        async with Client(skill_server) as client:
            tools = await client.list_tools()
            return [tool.name for tool in tools]

    assert asyncio.run(list_tool_names()) == ["hello"]
