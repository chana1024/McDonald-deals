import asyncio
from mcp.client.sse import sse_client
from mcp import ClientSession

async def test():
    try:
        async with sse_client("https://mcp.mcd.cn/mcp-servers/mcd-mcp", headers={"Authorization": "Bearer TEST"}) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                print("Initialized")
    except Exception as e:
        print("Error:", e)

asyncio.run(test())
