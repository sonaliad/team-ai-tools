from fastmcp import FastMCP

from team_skills_mcp.tools import register_tools


def create_mcp() -> FastMCP:
    server = FastMCP("team-ai-tools")
    register_tools(server)
    return server


mcp = create_mcp()


if __name__ == "__main__":
    mcp.run()
