import asyncio
import httpx
import xml.etree.ElementTree as ET

async def scan():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    client = httpx.AsyncClient(timeout=15.0, follow_redirects=True, headers=headers)
    
    # Check WeWorkRemotely RSS
    rss_res = await client.get("https://weworkremotely.com/categories/remote-full-stack-programming-jobs.rss")
    root = ET.fromstring(rss_res.text)
    channel = root.find("channel")
    items = channel.findall("item") if channel is not None else []
    
    freelance_items = []
    for item in items:
        title = item.findtext("title") or ""
        link = item.findtext("link") or ""
        desc = item.findtext("description") or ""
        
        # Check if freelance / contract / fixed price
        if any(w in (title + desc).lower() for w in ["freelance", "contractor", "gig", "fixed price", "project-based", "short term", "hourly project"]):
            freelance_items.append({"title": title, "link": link})
            
    print(f"WeWorkRemotely Total Items: {len(items)} | Freelance Task Items Found: {len(freelance_items)}")
    for f in freelance_items[:5]:
        print(f"  - {f['title']}: {f['link']}")
        
    await client.aclose()

if __name__ == "__main__":
    asyncio.run(scan())
