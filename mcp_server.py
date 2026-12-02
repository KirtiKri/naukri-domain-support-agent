from fastmcp import FastMCP
from app.tools import check_job_application_status

mcp = FastMCP("NaukriApplicationSupportMCP")


@mcp.tool()
def lookup_application_status(record_id: str) -> dict:
    """Look up a Naukri.com job application status, expected salary in INR, and escalation score by record_id (e.g. NKR-1001)."""
    return check_job_application_status(record_id)


if __name__ == "__main__":
    # Exposes streamable HTTP MCP endpoint at http://127.0.0.1:8000/mcp
    mcp.run(transport="http", host="127.0.0.1", port=8000, path="/mcp")