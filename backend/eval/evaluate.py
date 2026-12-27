"""Run: python -m eval.evaluate (from backend/). Add --llm to score generated answers too."""
import json
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

from app.rag import Retriever, answer

load_dotenv()
rows = json.loads((Path(__file__).parent / "questions.json").read_text(encoding="utf-8"))
r = Retriever()
known = [x for x in rows if x["source"]]
hit = rr = precision = 0
for x in known:
    found = r.search(x["question"])
    good = [c["source"] == x["source"] and all(m.lower() in c["text"].lower() for m in x["must_include"]) for c in found]
    hit += any(good)
    rr += 1 / (good.index(True) + 1) if any(good) else 0
    precision += sum(c["source"] == x["source"] for c in found) / max(len(found), 1)
    if not any(good):
        print("MISS:", x["question"])
n = len(known)
print(f"mode={r.mode} questions={n} hit@5={hit/n:.2f} MRR={rr/n:.2f} source_precision@5={precision/n:.2f}")
if "--llm" in sys.argv:
    correct = cited = refused = 0
    for x in rows:
        result = answer(r, x["question"], [])
        time.sleep(5)
        if x["source"]:
            ok = all(m.lower() in result["answer"].lower() for m in x["must_include"])
            right_source = any(s["source"] == x["source"] for s in result["sources"])
            correct += ok
            cited += right_source
        else:
            ok = right_source = not result["grounded"]
            refused += ok
        if not (ok and right_source):
            print("FAIL:", x["question"], "->", result["answer"][:300])
    print(f"keyword_correct={correct}/{n} citation_source={cited}/{n} refusals={refused}/{len(rows)-n}")