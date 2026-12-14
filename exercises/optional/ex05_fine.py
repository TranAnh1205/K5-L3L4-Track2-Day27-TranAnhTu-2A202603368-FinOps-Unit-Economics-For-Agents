import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ex05_semantic_cache_trap"))
import numpy as np
from google import genai
import trap
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
memo = {}
def emb(t):
    if t not in memo:
        memo[t] = np.array(client.models.embed_content(model="gemini-embedding-001", contents=t).embeddings[0].values)
    return memo[t]
pairs = trap.load_pairs()
sc = trap.score_pairs(pairs, embed_fn=emb)
near = sorted(s["similarity"] for s in sc if not s["same_answer"])
para = sorted(s["similarity"] for s in sc if s["same_answer"])
print("near-miss sorted:", [round(x,3) for x in near])
print("paraphrase sorted:", [round(x,3) for x in para])
print(f"{'th':>5} {'hits':>4} {'true':>4} {'false':>5} {'FHR':>5} | guard hits/false")
for th in (0.85,0.90,0.93,0.94,0.95,0.951,0.96,0.97):
    r = trap.evaluate_threshold(sc, th); g = trap.evaluate_threshold(sc, th, guard=trap.entity_guard)
    print(f"{th:>5} {r['hits']:>4} {r['true_hits']:>4} {r['false_hits']:>5} {r['false_hit_rate']:>5.0%} | {g['hits']}/{g['false_hits']}")
