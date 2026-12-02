from fastmcp import FastMCP

from team_skills_mcp.tools.hello import register_hello
from team_skills_mcp.tools.skills import register_skills


def register_tools(server: FastMCP) -> None:
    register_hello(server)
    register_skills(server)
