import json

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from openai import AsyncOpenAI


def _openai_tools(mcp_tools):
    result = []
    for tool in mcp_tools:
        schema = tool.inputSchema or {"type": "object", "properties": {}}
        result.append(
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or tool.name,
                    "parameters": schema,
                },
            }
        )
    return result


async def run_agent(prompt, token, server_url, api_key, model="gpt-4o-mini"):
    """Discover MCP tools at runtime and let the model choose/call them."""
    if not all((prompt, token, server_url, api_key)):
        raise ValueError("Prompt, MCP token, server URL, and API key are required.")

    client = AsyncOpenAI(api_key=api_key)
    headers = {"Authorization": f"Bearer {token}"}

    async with streamablehttp_client(
        server_url, headers=headers, timeout=30, sse_read_timeout=300
    ) as (read_stream, write_stream, _session_id):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            discovered = await session.list_tools()
            tools = _openai_tools(discovered.tools)
            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a study-planning assistant. Use the available "
                        "MCP tools when the user asks to read or change tasks. "
                        "Never invent task results. Confirm completed actions "
                        "using the tool response."
                    ),
                },
                {"role": "user", "content": prompt},
            ]

            for _ in range(6):
                response = await client.chat.completions.create(
                    model=model,
                    messages=messages,
                    tools=tools or None,
                    tool_choice="auto" if tools else None,
                )
                message = response.choices[0].message
                if not message.tool_calls:
                    return message.content or ""
                messages.append(message.model_dump(exclude_none=True))
                for call in message.tool_calls:
                    arguments = json.loads(call.function.arguments or "{}")
                    tool_result = await session.call_tool(call.function.name, arguments)
                    content = [
                        item.text if hasattr(item, "text") else str(item)
                        for item in (tool_result.content or [])
                    ]
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": call.id,
                            "content": "\n".join(content),
                        }
                    )
            return "I reached the tool-call limit. Please narrow the request."
