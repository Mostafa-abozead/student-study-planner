import argparse
import asyncio
import os

from mcp_server.agent import run_agent


def main():
    parser = argparse.ArgumentParser(
        description="Run the AI study agent using tools discovered from the MCP server."
    )
    parser.add_argument("prompt", help="What you want the study agent to do")
    args = parser.parse_args()

    answer = asyncio.run(
        run_agent(
            prompt=args.prompt,
            token=os.environ.get("MCP_ACCESS_TOKEN", ""),
            server_url=os.environ.get("MCP_SERVER_URL", "http://mcp:8001/mcp"),
            api_key=os.environ.get("GEMINI_API_KEY", ""),
            model=os.environ.get("GEMINI_MODEL", "gemini-3.8-flash"),
        )
    )
    print(answer)


if __name__ == "__main__":
    main()
