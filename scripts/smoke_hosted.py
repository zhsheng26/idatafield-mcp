"""托管 MCP 线上冒烟：Streamable HTTP 连接 -> initialize -> list_tools -> 调工具。"""
import asyncio, json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

url = Path(r"D:\Develop\DataFieldAgent\.tools\remote_url.txt").read_text(encoding="utf-8").strip()
assert url.startswith("https://"), "no url"

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

async def main():
    async with streamablehttp_client(url) as conn:
        read, write = conn[0], conn[1]
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            print("initialize:", init.serverInfo.name, init.serverInfo.version)
            tools = await session.list_tools()
            names = [t.name for t in tools.tools]
            print("工具数:", len(names))
            print("新工具:", [n for n in names if n in ("configure_credentials","logout","analyze_personal","generate_personal_report")])
            st = await session.call_tool("get_connection_status", {})
            print("status:", st.content[0].text[:90].replace("\n"," "))
            a = await session.call_tool("analyze_operations", {"sections": "providers,pricing", "top_n": 5})
            d = json.loads(a.content[0].text)
            print("sections:", d.get("sections"))
            print("concentration:", d.get("products", {}).get("concentration"))
            sig = d.get("signals") or {}
            print("signals keys:", list(sig.keys()))
            print("conversion:", sig.get("conversion"))
            assert "conversion" in sig, "signals missing conversion (not v0.5.0)"
            print("risks:", len(d.get("risks") or []), "| actions:", len(d.get("actions") or []))
            assert d.get("risks") and d.get("actions"), "missing risks/actions (not v0.6.0)"
            narr = json.dumps({"risks": [{"kind": "risk", "level": "高", "title": "HOSTED_NARRATIVE_CHECK", "detail": "smoke"}], "actions": [{"priority": "P0", "title": "HOSTED_ACTION_CHECK", "detail": "smoke"}]}, ensure_ascii=False)
            rr = await session.call_tool("generate_operations_report", {"sections": "overview", "format": "html", "narrative": narr})
            rd = json.loads(rr.content[0].text)
            print("narrative override:", [x.get("title") for x in rd.get("risks") or []])
            assert any(x.get("title") == "HOSTED_NARRATIVE_CHECK" for x in rd.get("risks") or [])
            s = await session.call_tool("search_products", {"page_size": 1})
            sd = json.loads(s.content[0].text)
            print("search_products total:", sd.get("total"))

asyncio.run(main())
