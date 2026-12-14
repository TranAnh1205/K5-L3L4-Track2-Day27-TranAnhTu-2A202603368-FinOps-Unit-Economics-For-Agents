import csv, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ex05_semantic_cache_trap"))
import numpy as np
from google import genai
import trap

offline_only = sys.argv[1:] == ["--offline-only"]
if sys.argv[1:] and not offline_only:
    sys.exit("Cách chạy: python optional/ex05_real.py [--offline-only]")
client = None
memo = {}
def real_embed(text):
    global client
    if client is None:
        client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    if text not in memo:
        for attempt in range(5):
            try:
                r = client.models.embed_content(model="gemini-embedding-001", contents=text)
                memo[text] = np.array(r.embeddings[0].values); break
            except Exception as e:
                print("retry", attempt, type(e).__name__); time.sleep(2 * (attempt + 1))
        else:
            raise RuntimeError("embed failed")
    return memo[text]

pairs = trap.load_pairs()
raw_rows = []
backends = [("offline-trigram", trap.embed)]
if not offline_only:
    backends.append(("gemini-embedding-001", real_embed))
for name, fn in backends:
    scored = trap.score_pairs(pairs, embed_fn=fn)
    for index, pair in enumerate(scored, 1):
        raw_rows.append({
            "backend": name,
            "pair_id": index,
            "same_answer": pair["same_answer"],
            "similarity": f"{pair['similarity']:.9f}",
            "entity_guard": trap.entity_guard(pair["cached"], pair["incoming"]),
            "cached": pair["cached"],
            "incoming": pair["incoming"],
        })
    near = [s["similarity"] for s in scored if not s["same_answer"]]
    para = [s["similarity"] for s in scored if s["same_answer"]]
    print(f"\n== {name} ==")
    print(f"near-miss : min {min(near):.3f} max {max(near):.3f} mean {np.mean(near):.3f}")
    print(f"paraphrase: min {min(para):.3f} max {max(para):.3f} mean {np.mean(para):.3f}")
    for th in (0.80, 0.85, 0.90, 0.95):
        r = trap.evaluate_threshold(scored, th); g = trap.evaluate_threshold(scored, th, guard=trap.entity_guard)
        print(f"th {th:.2f}: hits {r['hits']:>2} (true {r['true_hits']}, false {r['false_hits']}) false-hit {r['false_hit_rate']:.0%} | guard: {g['hits']} hits, {g['false_hits']} false")

output = Path(__file__).with_name("embedding_results.csv")
with output.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=list(raw_rows[0]))
    writer.writeheader()
    writer.writerows(raw_rows)
print(f"Số liệu từng cặp: {output}")
