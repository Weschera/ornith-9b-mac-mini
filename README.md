# Ornith-1.5-9B on a 24GB Mac mini — 21 tok/s at 128K Context

Complete recipe for serving **Ornith-1.5-9B** (ornith-ai/Ornith-1.5-9B) on an **Apple M4 Pro Mac mini with 24GB unified memory**, benchmarked end-to-end with real numbers. No cloud, no GPU cluster — just a $1,599 box that fits under a monitor.

## Results (real, measured 2026-08-22)

| Metric | Value |
|---|---|
| Decode speed (prose) | **21.2 tok/s** |
| Decode speed (code) | **21.3 tok/s** |
| Context length | **128K tested, all passed** (30K/64K/100K/128K) |
| Prefill speed | ~270 tok/s |
| Weights (4-bit MLX) | 4.7 GB |
| Total memory in use | < 8 GB (enormous headroom) |

Every context test completed with `finish_reason=stop`. No memory aborts, no crashes.

## Why this works when a 27B can't

Ornith-1.5-9B is built on the **Qwen3.5 architecture**, which is a hybrid: only 8 of 32 layers use full attention; the rest use **Gated DeltaNet linear attention**. The KV cache for full-attention layers is tiny, so context barely costs memory. A dense 27B (Qwen3.8-27B) needs ~16GB just for weights, leaving no room for a 64K KV cache on 24GB. The 9B hybrid needs 4.7GB — everything fits with room to spare.

For comparison on the same machine (see `../qwen38-27b-spark-recipes`):
- Qwen3.8-27B oQ4e + MTP (oMLX): 13-15 tok/s but only ~18K usable context
- Qwen3.8-27B IQ2_S 2-bit (llama.cpp): 7.4 tok/s at 64K, degraded quality
- **Ornith-1.5-9B (this recipe): 21 tok/s at 128K** ← the winner for local agents

## Hardware / Software

- Mac mini M4 Pro, 24GB unified memory (macOS 26.4.1)
- [oMLX](https://github.com/jundot/omlx) 0.6.3rc2 (`brew install jundot/omlx/omlx`)
- Model: `ornith-ai/Ornith-1.5-9B-MLX-4bit` (~5GB download)

## Steps

### 1. Install oMLX

```bash
brew tap jundot/omlx
brew install omlx
```

### 2. Download the model

```bash
export HF_TOKEN=hf_xxx
mkdir -p ~/.cache/huggingface/hub/models--ornith-ai--Ornith-1.5-9B-MLX-4bit
cd ~/.cache/huggingface/hub/models--ornith-ai--Ornith-1.5-9B-MLX-4bit
for f in model.safetensors model.safetensors.index.json config.json \
         chat_template.jinja tokenizer.json tokenizer_config.json; do
  curl -sL "https://huggingface.co/ornith-ai/Ornith-1.5-9B-MLX-4bit/resolve/main/$f" \
       -H "Authorization: Bearer $HF_TOKEN" -o $f
done
```

(Or `huggingface-cli download ornith-ai/Ornith-1.5-9B-MLX-4bit --local-dir ...`)

### 3. Serve

```bash
nohup omlx serve --host 0.0.0.0 --port 8083 \
  --memory-guard aggressive --memory-guard-gb 22 \
  > /tmp/omlx.log 2>&1 &
```

The memory guard is not strictly needed at 5GB weights, but it costs nothing and protects against runaway requests.

### 4. Test

```bash
curl -s http://localhost:8083/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "models--ornith-ai--Ornith-1.5-9B-MLX-4bit",
    "messages": [{"role":"user","content":"What is 17*23?"}],
    "max_tokens": 100,
    "chat_template_kwargs": {"thinking": false}
  }'
```

Thinking mode is on by default. Disable per-request with `chat_template_kwargs.thinking=false`, or leave it on for hard problems — the model is a strong reasoner (self-reported SWE-bench Verified 70.6).

### 5. Benchmark scripts

`scripts/bench.py` (speed) and `scripts/bench_ctx.py` (context ladder) are included. Run:

```bash
python3 scripts/bench_ctx.py   # tests 30K → 128K prompts
```

## Caveats (honest notes)

- Ornith-1.5-9B is a **self-improved derivative** of Qwen3.5/Gemma4, trained by ornith-ai's RL self-improvement loop. Benchmark numbers on the card are self-reported; independently verify before betting production on them.
- 9B class: great agentic/coding numbers for its size, but not a 27B on raw knowledge.
- Vision tokens are present in the model (Qwen3.5 VL arch) but not tested here.
- The Mac mini gets warm under sustained full-speed decode; it throttles gracefully (~10-15% dip in long runs).

## License

Ornith-1.5-9B is MIT licensed. This recipe is provided as-is.
