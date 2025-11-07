# Main file for the News Fetcher. 
# Tastefully written by Harry Kim
# Date Last Updated: November 5th, 2025


#TODO: Later, probably want to upgrade from NewsAPI or write a Web crawler myself for more control/reliability.
# ... although the legal aspects of web crawling are gonna be a nightmare
# Maybe try www.finlight.me ?

#python -m dbt.cli.main deps when running dbt

# Using NewsAPI, Free version to find URLS and metadata of articles
# However, since a ton of them are blocked by paywalls, we use Trafilatura to extract the full text. (If possible)
# 1000 Requests per hour (I think?) It could be 100 per day. 

import requests, json, datetime
from newsapi import NewsApiClient
import trafilatura
import hashlib
import os
from dotenv import load_dotenv

load_dotenv() 
API_KEY = os.environ["NEWSAPI_KEY"] #Make sure to have it in an .env file (git ignored for obcvious reasons) 
print(API_KEY)

TOPICS = ["Technology", "Finance"] #Change as go
seen = set() #url cache kinda

def extract_fulltext(url: str) -> str | None:
    try: 
        downloaded = trafilatura.fetch_url(url, no_ssl = True) #timeout=10
        #TODO: Might want to put a timeout... it takes a ridiculously long time sometimes. 

        if not downloaded:
            return None
        
        text = trafilatura.extract(downloaded, include_comments=False, include_tables=False)
        print(f"Extracted full text from {url}!") #for testing 
        return text
    
    except Exception:
        return None
    

def fetchArticles():
    newsapi = NewsApiClient(api_key=API_KEY)
    all_articles = []
    for topic in TOPICS:
        res = newsapi.get_everything(
            q=topic,
            language="en",
            sort_by="publishedAt",
            page_size=20 #Increase for more results per topic 
        )

        for a in res.get("articles", []): #add more if needed? TODO: Cache the URLs? 
            url = a.get("url")
            if url in seen: continue

            seen.add(url)
            full_text = extract_fulltext(url) if url else None

            all_articles.append({
                "id": hashlib.sha256(url.encode("utf-8")).hexdigest(),
                "url": url,
                "title": a["title"],
                "source": a["source"]["name"],
                "author": a["author"],
                "published_at": a["publishedAt"],
                "body": a["content"],
                "full_text": full_text,
                "topic": topic,
                "ingest_date": datetime.date.today().isoformat()
            })

    with open("articles.json", "w", encoding="utf-8") as f:
        json.dump(all_articles, f, indent=2, ensure_ascii=False)

    print(f"Fetched {len(all_articles)} articles. (With full text from trafilatura where possible)")
    return all_articles

if __name__ == "__main__":
    fetchArticles()