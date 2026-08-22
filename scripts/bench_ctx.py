import json, time, sys, urllib.request
URL = "http://127.0.0.1:8083/v1/chat/completions"
MODEL = sys.argv[1] if len(sys.argv) > 1 else "models--ornith-ai--Ornith-1.5-9B-MLX-4bit"

def bench(name, prompt, n=100):
    body = json.dumps({"model": MODEL, "messages": [{"role":"user","content":prompt}],
                       "max_tokens": n, "temperature": 0,
                       "chat_template_kwargs": {"thinking": False, "enable_thinking": False}}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type":"application/json"})
    t0 = time.time()
    r = json.load(urllib.request.urlopen(req, timeout=1800))
    dt = time.time() - t0
    u = r["usage"]
    pt = u.get("prompt_tokens", 0)
    print(f"{name}: prompt={pt} tok, {u['completion_tokens']} tok out / {dt:.1f}s (prefill {pt/max(dt-u['completion_tokens']/21.2,0.001):.0f} tok/s est)", flush=True)

# context ladder: prompt tokens climb, small completion each time
for k in (30000, 63000, 98000, 126000):
    bench(f"ctx-{k//1000}k", "word " * k + "\nSummarize in one sentence.", 100)
print("DONE")
