import csv, json, subprocess, sys, time, urllib.request, statistics as st
from pathlib import Path
if len(sys.argv) != 3:
    sys.exit("Cách chạy: python optional/llama_exp.py <llama-server> <model.gguf>")
SERVER, MODEL = (str(Path(arg).expanduser().resolve()) for arg in sys.argv[1:3])
PORT = 8089
proc = subprocess.Popen([SERVER, "-m", MODEL, "--port", str(PORT), "-c", "4096", "-np", "1",
                         "-t", "8", "--no-webui"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def post(path, body):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=600).read())
try:
    for _ in range(120):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2); break
        except Exception: time.sleep(1)
    else: sys.exit("server không lên")
    system = "Bạn là agent chăm sóc khách hàng của một cửa hàng online. " * 40
    policy = "Chính sách đổi trả, vận chuyển và hoàn tiền: hàng lỗi đổi mới trong 7 ngày. " * 40
    tools = "Định nghĩa tool: lookup_order(order_id), refund(order_id, amount). " * 30
    q = "\nCâu hỏi của khách: đơn của tôi giao chưa?\nTrả lời:"
    orders = ["A101","B202","C303","A101","B202","D404","E505","F606","G707","H808"]
    def prompt(oid, stable_first):
        o = f"\nMã đơn: {oid}\n"
        return (system + policy + tools + o + q) if stable_first else (o + system + policy + tools + q)
    # khởi động nóng, rồi xoá trạng thái bằng prompt khác hẳn
    post("/completion", {"prompt": "warmup " * 20, "n_predict": 1, "cache_prompt": False})
    results = {}
    for name, sf in (("stable_first", True), ("order_first", False)):
        post("/completion", {"prompt": "reset " * 50 + name, "n_predict": 1, "cache_prompt": False})
        rows = []
        for request_index, oid in enumerate(orders, 1):
            t0 = time.time()
            r = post("/completion", {"prompt": prompt(oid, sf), "n_predict": 1, "cache_prompt": True, "temperature": 0})
            wall = (time.time() - t0) * 1000
            tm = r["timings"]; total = r["tokens_evaluated"]; cached = r.get("tokens_cached", None)
            rows.append({"layout": name, "request_index": request_index, "order": oid,
                         "prompt_tokens": total, "reused": total - tm["prompt_n"],
                         "prompt_eval_ms": tm["prompt_ms"], "wall_ms": wall})
        results[name] = rows
        print(f"\n== {name} ==")
        for x in rows: print(f"{x['order']}: prompt {x['prompt_tokens']} tok | tái dùng {x['reused']} ({x['reused']/x['prompt_tokens']:.0%}) | prompt eval {x['prompt_eval_ms']:.0f} ms | TTFT~wall {x['wall_ms']:.0f} ms")
        later = rows[1:]
        print(f"TB (bỏ request đầu): hit-token {st.mean(x['reused']/x['prompt_tokens'] for x in later):.0%}, TTFT {st.mean(x['wall_ms'] for x in later):.0f} ms, p50 {st.median(x['wall_ms'] for x in later):.0f} ms")
    output = Path(__file__).with_name("llama_results.csv")
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(results["stable_first"][0]))
        writer.writeheader()
        writer.writerows(row for rows in results.values() for row in rows)
    print(f"Số liệu từng request: {output}")
finally:
    proc.terminate()
    try: proc.wait(timeout=15)
    except Exception: proc.kill()
