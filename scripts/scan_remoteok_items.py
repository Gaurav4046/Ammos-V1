import asyncio
import httpx
import json

async def scan_remoteok():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    client = httpx.AsyncClient(timeout=15.0, follow_redirects=True, headers=headers)
    
    res = await client.get("https://remoteok.com/api")
    data = res.json() if res.status_code == 200 else []
    
    freelance_items = []
    if isinstance(data, list):
        for job in data[1:]:
            if isinstance(job, dict):
                title = job.get("position") or job.get("slug") or ""
                desc = job.get("description") or ""
                url = job.get("url") or ""
                job_type = job.get("job_type") or ""
                
                # Check for freelance / project / contract keywords
                if "freelance" in (title + desc + job_type).lower() or "contract" in (title + desc + job_type).lower() or "gig" in (title + desc + job_type).lower():
                    freelance_items.append({
                        "job_id": job.get("id"),
                        "title": title,
                        "url": url,
                        "company": job.get("company"),
                        "salary_min": job.get("salary_min"),
                        "salary_max": job.get("salary_max"),
                        "description": desc[:300]
                    })

    print(f"RemoteOK Total Items: {len(data)-1} | Freelance Task Items Found: {len(freelance_items)}")
    for f in freelance_items[:5]:
        print(f"\nTitle: {f['title']}")
        print(f"URL: {f['url']}")
        print(f"Company: {f['company']}")

    await client.aclose()

if __name__ == "__main__":
    asyncio.run(scan_remoteok())
