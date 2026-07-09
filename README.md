# saihm-rag

**SAIHM retrieval for LlamaIndex — RAG over a knowledge base you own. Portable, encrypted, provably erasable.**

> ⭐ **[Star SAIHM on GitHub](https://github.com/SAIHM-Admin/saihm-mcp)** and share it — help every agent get portable, provable memory. [Share on X](https://x.com/intent/tweet?text=RAG%20over%20a%20knowledge%20base%20you%20own%20-%20portable%2C%20encrypted%2C%20provably%20erasable%20-%20via%20SAIHM.&url=https%3A%2F%2Fgithub.com%2Fcitw2%2Fsaihm-rag).

A runnable demo of [SAIHM](https://saihm.coti.global) as a [LlamaIndex](https://docs.llamaindex.ai) `BaseRetriever` — the retrieval half of a RAG pipeline. `SaihmRetriever` seals your document chunks into an encrypted corpus you own and retrieves them for a query, so the knowledge base grounding your model is portable across models *and* frameworks, non-custodial, and **provably erasable** (GDPR Art. 17). The same store opens from the core client and from the [LangChain](https://github.com/citw2/saihm-langchain), [CrewAI](https://github.com/citw2/saihm-crewai), [AutoGen](https://github.com/citw2/saihm-autogen), and [LangGraph](https://github.com/citw2/saihm-langgraph) adapters — one store you own, not five silos.

> This is **retrieval** over an owned corpus (the RAG knowledge base). For LlamaIndex *chat* memory (`BaseMemory`), and for classic LangChain, see [saihm-langchain](https://github.com/citw2/saihm-langchain).

**No Python cryptography.** All sealing happens in a small bundled **Node sidecar** (`server.mjs`, built on the same sealing client [`@saihm/mcp-server-pro`](https://www.npmjs.com/package/@saihm/mcp-server-pro) as [demo-claude-code](https://github.com/citw2/demo-claude-code)). Python drives it over [MCP](https://modelcontextprotocol.io) stdio and never holds a key — one audited crypto implementation, not a second one ported to Python.

## Run it

```
git clone https://github.com/citw2/saihm-rag
cd saihm-rag

npm install                                  # the Node sidecar (does the sealing)

python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

python demo.py                               # offline blind sandbox; no account, no LLM key
```

You'll see a small corpus sealed chunk-by-chunk into SAIHM, a `retrieve()` call that ranks the relevant chunks first (the RAG retrieval step), and a source document whose wrapped key is destroyed so it can no longer be retrieved — erasure by key-destruction, not just de-indexing.

## Use it in your code

`SaihmRetriever` is a drop-in `llama_index.core.retrievers.BaseRetriever`. Run from inside the cloned repo (the package locates its bundled Node sidecar relative to itself), or add the repo to your `PYTHONPATH`.

```python
from llama_index.core.schema import TextNode
from saihm_memory import SaihmRetriever

r = SaihmRetriever(similarity_top_k=3)         # local blind sandbox by default; SAIHM_* env to go live
r.add_nodes([                                  # seal your document chunks into the owned corpus
    TextNode(text="Dana Okafor is allergic to penicillin.", metadata={"src": "chart"}),
    TextNode(text="Dana is building Lumen, a Rust path tracer."),
])

nodes = r.retrieve("what is the patient allergic to?")   # the RAG retrieval step
for nws in nodes:
    print(nws.score, nws.node.get_content())
```

Wire it into a full RAG query loop — answer synthesis with **your own LLM**:

```python
from llama_index.core.query_engine import RetrieverQueryEngine

engine = RetrieverQueryEngine.from_args(r, llm=your_llm)   # bring any LlamaIndex LLM
print(engine.query("what is the patient allergic to?"))
```

Erase a source document — irreversibly:

```python
node_id = nodes[0].node.node_id   # a node id from a retrieve() result (TextNode.node_id, not a cell id)
r.forget(node_id)                 # crypto-shred that chunk by its node id (GDPR Art. 17)
r.clear()                         # crypto-shred every chunk this retriever wrote
```

### A note on ranking (SAIHM is a *blind* store)

SAIHM's endpoint holds ciphertext only, so it cannot run a server-side vector index. Ranking therefore happens **client-side**, after the chunks are decrypted locally. Offline (the default) that is a transparent, stopword-filtered **content-word overlap** score — good enough to demonstrate the loop with no model and no network. Give the query *and* every candidate chunk a same-dimension embedding (e.g. attach a LlamaIndex embed model so `QueryBundle.embedding` is populated and your nodes carry `.embedding`) and `SaihmRetriever` ranks the whole result set by **cosine** instead. The two scales are never mixed: if any candidate lacks a matching embedding, the query ranks lexically. Results are filtered to positively-relevant chunks (a fixed `similarity_cutoff` of 0), so a query unrelated to your corpus returns fewer than `similarity_top_k` — possibly none — rather than padding the answer with irrelevant context. Either way, the endpoint never sees your plaintext — that client-side boundary is the privacy guarantee.

## Why this matters

A per-vendor or per-framework "knowledge base" locks your retrieval corpus in one place. SAIHM gives you a corpus that is:

1. **Yours / portable.** One live store grounds every model (Claude, GPT, DeepSeek, Qwen, Kimi, GLM, your own agent) **and** every framework adapter — no per-tool export, no lossy import.
2. **Non-custodial.** Every chunk is sealed client-side by the Node sidecar; the endpoint only ever holds ciphertext and never sees your keys. Python does no crypto.
3. **Provably erasable.** `forget` crypto-shreds the chunk — its wrapped key is destroyed, so the stored bytes become unrecoverable noise and no copy survives. The chunk stops being retrievable because it is *gone*, not hidden. This is what GDPR Art. 17 actually asks for — and for a RAG corpus of real documents, that matters.

## Go live against the real SAIHM service

The local sandbox is a throwaway stand-in so you can try the protocol offline — it is **not** the SAIHM service and stores nothing beyond the current process. To run against the real, hosted, blind endpoint:

1. **Start free — no card.** Run `npx -y @saihm/mcp-server-pro free-join` once to activate a **free tier** (a one-time, lifetime allowance) on an identity you hold. For production, **[Join SAIHM](https://saihm.coti.global/join)** for a paid Pro membership and onboard to obtain a JWT.
2. Set the environment before running, and the same code goes live:

   ```
   export SAIHM_ENDPOINT_URL=https://saihm.coti.global/mcp
   export SAIHM_MASTER_SECRET_HEX=<at least 64 hex chars, generated and held only by you>
   export SAIHM_TIER=FREE                      # free tier (after the free-join above)
   # …or a paid Pro membership instead:
   # export SAIHM_AUTH_HEADER="Bearer <your-onboard-JWT>"
   python demo.py
   ```

Your master secret never leaves your machine; the endpoint only ever receives ciphertext.

## How it works

- The bundled **Node sidecar** (`server.mjs`) exposes four MCP tools — `saihm_remember`, `saihm_recall`, `saihm_forget`, `saihm_status` — and seals every cell with [`@saihm/client-pro`](https://www.npmjs.com/package/@saihm/client-pro): an **ML-DSA-65** identity signs it, a per-cell **AES-256-GCM** key encrypts it, and that key is wrapped under a key-encryption key derived from *your* master secret. Sharing uses **ML-KEM-768**.
- [`SaihmMemoryClient`](./saihm_memory/client.py) spawns that sidecar once and keeps a single long-lived MCP session, exposing blocking `remember` / `recall` / `forget` / `status`. [`SaihmRetriever`](./saihm_memory/rag_memory.py) seals each chunk as one cell, implements `BaseRetriever._retrieve` (sync **and** async), and crypto-shreds chunks on `forget` / `clear`.
- Only opaque ciphertext leaves the sidecar. [`sandbox.mjs`](./sandbox.mjs) is a complete, readable *blind operator* for offline use: it stores and returns ciphertext and **never holds a key**.

## Built on / see also

- **[saihm-langchain](https://github.com/citw2/saihm-langchain)** — classic LangChain (`BaseChatMessageHistory`) + LlamaIndex chat memory (`BaseMemory`).
- **[saihm-crewai](https://github.com/citw2/saihm-crewai)** — the same store as a CrewAI `StorageBackend`.
- **[saihm-autogen](https://github.com/citw2/saihm-autogen)** — the same store as an AutoGen `Memory`.
- **[saihm-langgraph](https://github.com/citw2/saihm-langgraph)** — the same store as a LangGraph `BaseStore`.
- **[demo-cross-model-memory](https://github.com/citw2/demo-cross-model-memory)** — one memory across Claude, DeepSeek, Qwen, Kimi, GLM, and GPT.
- **[demo-claude-code](https://github.com/citw2/demo-claude-code)** — the same sidecar as an MCP server for Claude Code, Cursor, and any MCP host.
- **[All demos + landing page](https://citw2.github.io/saihm-demos/)**.
- **Join the protocol:** [saihm.coti.global/join](https://saihm.coti.global/join).

## License

Apache-2.0 © SAIHM
