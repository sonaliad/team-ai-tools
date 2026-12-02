from fastmcp import FastMCP


def register_hello(server: FastMCP) -> None:
    @server.tool
    def hello(name: str) -> str:
        """Return a friendly greeting."""
        return f"Hello, {name}!"
