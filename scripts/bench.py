import json, time, sys, urllib.request
URL = "http://127.0.0.1:8083/v1/chat/completions"
MODEL = sys.argv[1] if len(sys.argv) > 1 else "models--ornith-ai--Ornith-1.5-9B-MLX-4bit"

def bench(name, prompt, n=320):
    body = json.dumps({"model": MODEL, "messages": [{"role":"user","content":prompt}],
                       "max_tokens": n, "temperature": 0,
                       "chat_template_kwargs": {"thinking": False, "enable_thinking": False}}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type":"application/json"})
    t0 = time.time()
    r = json.load(urllib.request.urlopen(req, timeout=900))
    dt = time.time() - t0
    u = r["usage"]
    print(f"{name}: {u['completion_tokens']} tok / {dt:.1f}s = {u['completion_tokens']/dt:.1f} tok/s", flush=True)

bench("warmup", "Say hi.", 20)
bench("prose", "Write a clear, detailed essay about how a thunderstorm forms, from warm moist air rising through anvil clouds to lightning and rain. Keep going until complete.")
bench("code", "Write a Python function that finds the longest palindromic substring using expand-around-center, with edge cases and tests.")
bench("prose2", "Write a detailed essay about the history of Roman aqueducts.")
