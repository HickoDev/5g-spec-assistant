# 5G Specification Assistant

Search 3GPP specifications and ask questions about 5G architecture, registration,
NAS messages, timers and cause codes. The Streamlit app shows the passages behind
each answer, including the specification number, version and clause. You can also
search from the terminal without a model or an API key.

**Example** · “What is the default value of timer T3510?”
With the core collection and BM25, the first result is **TS 24.501 §10.2,
Timers of 5GS mobility management**. Open that clause to check the timer table.

## Quick start on Windows

Use Git, Python 3.12 and PowerShell. The first run downloads the specifications
from 3GPP. Keyword search runs on the CPU.

```powershell
git clone https://github.com/HickoDev/5g-spec-assistant.git
cd 5g-spec-assistant
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\rag5g.exe ingest
.\.venv\Scripts\rag5g.exe index core
.\.venv\Scripts\rag5g.exe search "What is the default value of timer T3510?" --mode bm25 --reranker none -k 3 --show 200
```

The `core` index contains 4,832 passages from the two Release 18 documents.
Each passage stays within one clause. The router uses terms in the question
to prioritize relevant specifications.

### Chat in the browser

**Local Qwen2.5 1.5B** is the default for both the browser and `rag5g ask`.
Complete the [GPU setup](#local-generation-with-qwen) before using it. For
CPU-only use, the `search` command above works without a model. You can also
[choose a different backend](#other-answer-models) in the sidebar.

```powershell
.\run-demo.ps1
```

Open [127.0.0.1:8501](http://127.0.0.1:8501) and select **Timer T3510** or
type a question in English or French. Answers are in English. Expand the source
passages to verify each claim. A valid clause number alone cannot establish
that the passage supports an answer.

You can also ask from the terminal.

```powershell
.\.venv\Scripts\rag5g.exe ask "What does cause #9 mean in 5GMM?"
```

The app caches responses in `data/cache/llm/`. If local generation is unavailable,
the app reports the issue. It never switches to an online model automatically.

## Coverage

| Collection | Documents | Use it for |
| --- | --- | --- |
| `core` | TS 23.501 V18.12.0 and TS 24.501 V18.14.0 | 5G system architecture, NAS messages and timers |
| `core+23502` | Core plus TS 23.502 V18.14.0 | Procedures across network functions |
| `multirel` | Core plus TS 23.501 V17.15.0 and TS 24.501 V17.18.1 | Comparing Releases 17 and 18 |

[corpus.yaml](corpus.yaml) lists the source archives. The collection covers 5G
specifications, including 5G session management (5GSM). It has no separate
2G GSM specification collection.

Build the optional indexes after ingestion, then choose a collection in the sidebar
or pass `--collection` on the command line.

```powershell
.\.venv\Scripts\rag5g.exe index core+23502 multirel
.\.venv\Scripts\rag5g.exe search "Registration procedure" --collection multirel --release 17 --mode bm25 --reranker none
```

## Local generation with Qwen

This configuration uses Qwen2.5 1.5B, BGE-base embeddings and a BGE cross-encoder
reranker. The GPU setup was tested on an RTX 4060 with 8 GB VRAM, PyTorch 2.5.1,
CUDA 12.1 and FP16. Run these commands after the quick start, with the app stopped.

```powershell
.\.venv\Scripts\python.exe -m pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cu121
.\.venv\Scripts\python.exe -m pip install -r requirements-gpu.txt
.\.venv\Scripts\python.exe scripts/download_gpu_models.py BAAI/bge-base-en-v1.5 BAAI/bge-reranker-v2-m3 Qwen/Qwen2.5-1.5B-Instruct
$env:HF_HOME = "$PWD/data/cache/huggingface"
$env:RAG5G_DTYPE = "float16"
.\.venv\Scripts\rag5g.exe index core --embedder bge-base --batch-size 16
.\run-demo.ps1
```

The app opens with **Qwen2.5 1.5B (local CUDA)** selected. The sidebar offers dense
and hybrid retrieval when embeddings exist for every document in the collection.
Hybrid search combines BM25 and dense rankings. The optional reranker scores
the candidate passages again before generation.

For the same local pipeline in a terminal, use the following command.

```powershell
.\.venv\Scripts\rag5g.exe ask "What does cause #9 mean in 5GMM?" --mode dense --embedder bge-base --reranker bge-reranker
```

The downloader pins model revisions and verifies the weights against their LFS
SHA-256 hashes. It can resume partial downloads. The launcher sets
`RAG5G_MAX_NEW_TOKENS` to 1024 for local generation.

## Other answer models

To opt in to Codex, install the Codex CLI, sign in with `codex login` and
choose **Codex (headless CLI)** in the sidebar. In the terminal, specify
`--llm codex` for that request. Codex receives the question and the retrieved
passages over the network.

```powershell
.\.venv\Scripts\rag5g.exe ask "What does cause #9 mean in 5GMM?" --llm codex
```

Other answer backends include `claude:<model>` with a signed-in Claude CLI,
`ollama:<model>` with Ollama and `openai:<model>` with an OpenAI-compatible
endpoint configured through `OPENAI_BASE_URL` and `OPENAI_API_KEY`.

## Tests and evaluation

Run the unit tests without downloading model weights.

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest -q
```

For the full GPU comparison, complete the Qwen setup, download the remaining
model snapshots and build embeddings for all three collections.

```powershell
.\.venv\Scripts\python.exe scripts/download_gpu_models.py
$env:HF_HOME = "$PWD/data/cache/huggingface"
$env:RAG5G_DTYPE = "float16"
.\.venv\Scripts\rag5g.exe index core core+23502 multirel --embedder bge-base --embedder e5-base --embedder bge-m3 --batch-size 16
.\.venv\Scripts\python.exe scripts/run_gpu_evaluations.py
.\.venv\Scripts\python.exe scripts/run_local_generation.py
```

The **GPU experiments** page reads the retrieval results from `results/` and
compares recall@5, recall@10, MRR@10 and latency. The generation runner compares
routed BM25 against reranked dense retrieval on [33 questions](eval/testset.yaml).
It measures citations and refusals with `--judge none`. Correctness and
faithfulness still need independent evaluation. A [separate set](eval/multirelease.yaml)
contains six questions for comparing releases.

## Project and credits

Maintained by [Ali Dridi (@HickoDev)](https://github.com/HickoDev).
Developed by Ali Dridi, Aymen Chahed, Ghaith Gtari and Rayenne Abid for the
Future Mobile Networks course at INSAT (RT5).

This edition adds an optional Codex CLI backend to the team's
[GPU implementation](https://github.com/Nova-VI/projet-future-gpu), which builds
on [GGh41th/projet-rag](https://github.com/GGh41th/projet-rag).

The [Python package](src/rag5g) handles ingestion, indexing, retrieval and
generation. The [Streamlit interface](app), [evaluation scripts](scripts) and
[tests](tests) live alongside it. Documents, indexes, model weights, response
caches and generated results stay in the local `data/` and `results/` directories.
