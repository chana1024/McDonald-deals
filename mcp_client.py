import asyncio
from mcp import ClientSession
from mcp.client.sse import sse_client

async def claim_coupons(token, mcp_command=None):
    # This function creates an MCP client, connects to the remote McDonald's MCP server, and calls the claim tool
    url = "https://mcp.mcd.cn/mcp-servers/mcd-mcp"
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        async with sse_client(url, headers=headers) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = await session.list_tools()
                
                # Find the tool responsible for claiming
                claim_tool_name = None
                for t in tools.tools:
                    if 'claim' in t.name.lower() or 'mcd' in t.name.lower():
                        claim_tool_name = t.name
                        break
                
                if not claim_tool_name:
                    return {"status": "error", "message": f"No appropriate tool found in the MCP server. Available tools: {[t.name for t in tools.tools]}"}
                
                result = await session.call_tool(claim_tool_name, arguments={})
                
                output = []
                for content in result.content:
                    if content.type == 'text':
                        output.append(content.text)
                
                return {"status": "success", "message": "\n".join(output) or "Success (No output returned)"}
    except Exception as e:
        return {"status": "error", "message": f"MCP Error: {str(e)}"}

if __name__ == "__main__":
    # Test execution
    print(asyncio.run(claim_coupons("TEST_TOKEN")))
