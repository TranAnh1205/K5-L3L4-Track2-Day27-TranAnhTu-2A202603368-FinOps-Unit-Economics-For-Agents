import json, subprocess, sys, time, urllib.request
from pathlib import Path
if len(sys.argv) != 3:
    sys.exit("Cách chạy: python optional/llama_diag.py <llama-server> <model.gguf>")
SERVER, MODEL = (str(Path(arg).expanduser().resolve()) for arg in sys.argv[1:3])
PORT, LOG = 8090, Path(__file__).with_suffix(".log")
lf = open(LOG, "w", encoding="utf-8", errors="replace")
proc = subprocess.Popen([SERVER, "-m", MODEL, "--port", str(PORT), "-c", "4096", "-np", "1", "-t", "8", "--no-webui"], stdout=lf, stderr=lf)
def post(body):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/completion", json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=600).read())
try:
    for _ in range(120):
        try: urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2); break
        except Exception: time.sleep(1)
    base = ("Bạn là agent chăm sóc khách hàng. " * 40 + "Chính sách đổi trả, hoàn tiền. " * 60 + "Định nghĩa tool: lookup_order, refund. " * 40)
    def prompt(oid): return base + f"\nMã đơn: {oid}\nCâu hỏi: đơn giao chưa?\nTrả lời:"
    post({"prompt": "warmup " * 20, "n_predict": 1, "cache_prompt": False})
    # 3 lượt, mỗi lượt 5 order ID MỚI (không lặp); reset giữa các lượt
    for rnd in range(3):
        post({"prompt": f"reset{rnd} " * 60, "n_predict": 1, "cache_prompt": False})
        print(f"-- lượt {rnd+1}")
        for k in range(5):
            oid = f"R{rnd}{k}{k*7}"
            t0 = time.time(); r = post({"prompt": prompt(oid), "n_predict": 1, "cache_prompt": True, "temperature": 0}); w = (time.time()-t0)*1000
            tm = r["timings"]
            print(f"req{k+1}: đánh giá {tm['prompt_n']:>4} tok mới | {tm['prompt_ms']:>7.0f} ms | {tm['prompt_per_second']:>6.1f} tok/s | wall {w:>6.0f} ms")
finally:
    proc.terminate()
    try: proc.wait(timeout=15)
    except Exception: proc.kill()
    lf.close()
