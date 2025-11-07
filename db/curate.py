#normalize and prevent duplication of articles/data

import json, hashlib, datetime, re
from pathlib import Path

IN = Path(__file__).parent.parent / "articles_summaries.json"
OUT = Path("db/curated.ndjson")

def norm(s: str | None) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip()

def minute_ts(ts: str | None) -> str:
    """Return YYYY-MM-DDTHH:MM if possible; else empty string."""
    if not ts: 
        return ""
    return ts[:16] #in format of YYYY-MM-DDTHH:MM 

#in format of YYYY-MM-DDTHH:MM 


def build_dedup_key(title, source, published_at):
    sig = f"{norm(title).lower()}|{norm(source)}|{minute_ts(published_at)}"
    return hashlib.md5(sig.encode("utf-8")).hexdigest()


def main():
    data = json.loads(IN.read_text(encoding="utf-8"))
    seen = set()
    n_kept = 0
    with OUT.open("w", encoding="utf-8") as f:
        for a in data:
            title = a.get("title")
            source = a.get("source")
            published_at = a.get("published_at")

            dk = build_dedup_key(title, source, published_at)
            if dk in seen:        
                continue
            seen.add(dk)

            row = {
                "id": a.get("id") or dk,
                "dedup_key": dk,
                "url": a.get("url"),
                "title": norm(title),
                "source": source or "",
                "author": a.get("author") or "",
                "published_at": a.get("published_at"),  
                "topic": a.get("topic") or "",
                "body": a.get("body") or "",
                "full_text": a.get("full_text") or "",
                "summary_short": a.get("summary_short") or "",
                "summary_confidence": a.get("summary_confidence") or "unknown",
                # Partition column
                "ingest_date": a.get("ingest_date") or datetime.date.today().isoformat(),
            }
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            n_kept += 1

    print(f"Curated {n_kept} unique rows → {OUT}")

if __name__ == "__main__":
    main()