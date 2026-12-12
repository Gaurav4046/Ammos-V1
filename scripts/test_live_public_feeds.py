import asyncio
import httpx
import json

async def test_feeds():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    client = httpx.AsyncClient(timeout=10.0, follow_redirects=True, headers=headers)
    
    urls = [
        ("RemoteOK API", "https://remoteok.com/api"),
        ("Reddit r/forhire", "https://www.reddit.com/r/forhire/new.json?limit=5"),
        ("WeWorkRemotely RSS", "https://weworkremotely.com/categories/remote-full-stack-programming-jobs.rss"),
    ]
    
    for name, url in urls:
        try:
            res = await client.get(url)
            print(f"Feed [{name}]: Status={res.status_code}, Length={len(res.text)} bytes")
            if res.status_code == 200:
                if "json" in res.headers.get("content-type", ""):
                    data = res.json()
                    print(f"   Data type: {type(data)}")
                    if isinstance(data, list) and len(data) > 1:
                        print(f"   Sample Item 1 Title: {data[1].get('position') or data[1].get('slug')}")
                        print(f"   Sample Item 1 URL: {data[1].get('url')}")
                    elif isinstance(data, dict):
                        children = data.get("data", {}).get("children", [])
                        print(f"   Subreddit Children Count: {len(children)}")
                        if children:
                            post = children[0].get("data", {})
                            print(f"   Reddit Post Title: {post.get('title')}")
                            print(f"   Reddit Post URL: https://reddit.com{post.get('permalink')}")
        except Exception as e:
            print(f"Feed [{name}]: Exception={e}")

    await client.aclose()

if __name__ == "__main__":
    asyncio.run(test_feeds())
