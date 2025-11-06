import json, re

from pathlib import Path
from transformers import pipeline

IN_PATH = Path("articles.json")
OUT_PATH = Path("summarized.json")

def clean(s): 
    return re.sub(r"\s+", " ", s or "").strip()


def main():
    data = json.loads(IN_PATH.read_text(encoding="utf-8"))
    summarizer = pipeline("summarization", model = "t5-small", tokenizer = "t5-small")

    out = []

    for a in data:
        title = clean(a.get("title"))
        text = clean(a.get("full_text") or a.get("body") or "")

        #edge case from my leetcode riddled brain
        if not text:
            continue

        if len(text) < 200: #Adjust as you go
            a["summary_short"] = f"(Low-confidence due to short article length or unable to retrieve full text, most likely due to paywall) {title}".strip()
            a["summary_confidence"] = "low"
            out.append(a)
            continue

        prompt = f"Summarize: {title} \n\n{text}"
        summary = summarizer(prompt, max_length=150, min_length=40, do_sample=False)[0]["summary_text"] #Adjust as you go
        a["summary_short"] = summary
        a["summary_confidence"] = "high"
        out.append(a)

    OUT_PATH.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Summarized {len(out)} articles and saved to {OUT_PATH}.")


if __name__ == "__main__":
    main()