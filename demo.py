#!/usr/bin/env python3
"""SAIHM retrieval for LlamaIndex — RAG over a corpus you own, with erasure you can prove.

    npm install                 # the Node sidecar that does the client-side sealing
    python3 -m venv .venv && . .venv/bin/activate
    pip install -r requirements.txt
    python demo.py              # runs offline against a local blind sandbox; no account, no LLM key

Go live — start free (no card) or with a paid Pro membership — by pointing it at the hosted, blind endpoint:
    export SAIHM_ENDPOINT_URL=https://saihm.coti.global/mcp
    export SAIHM_MASTER_SECRET_HEX=<at least 64 hex chars, generated and held only by you>
    export SAIHM_TIER=FREE                              # free tier: run `npx -y @saihm/mcp-server-pro free-join` once first
    # …or a paid Pro membership instead:  export SAIHM_AUTH_HEADER="Bearer <your-onboard-JWT>"
Your master secret never leaves your machine; the endpoint only ever sees ciphertext.
"""
import os

from llama_index.core.schema import TextNode

from saihm_memory import SaihmRetriever

# A tiny knowledge base. In a real RAG app these are chunks of your documents.
CORPUS = [
    TextNode(
        text="Patient Dana Okafor has a documented allergy to penicillin; avoid beta-lactam "
        "antibiotics and related medications.",
        metadata={"src": "chart", "doc": "intake"},
    ),
    TextNode(
        text="Dana Okafor is building Lumen, a path-tracing renderer written in Rust.",
        metadata={"src": "notes", "doc": "project"},
    ),
    TextNode(
        text="The clinic cafeteria serves grilled vegetables and soup on Fridays.",
        metadata={"src": "bulletin", "doc": "menu"},
    ),
    TextNode(
        text="Clinical policy: always confirm a patient's drug allergy history before prescribing any antibiotic.",
        metadata={"src": "policy", "doc": "policy"},
    ),
]


def rule():
    print("-" * 72)


def show(nodes):
    for nws in nodes:
        print(f"  [{nws.score:.3f}] ({nws.node.metadata.get('doc')}) {nws.node.get_content()}")


def main():
    live = bool(os.environ.get("SAIHM_ENDPOINT_URL"))
    r = SaihmRetriever(similarity_top_k=2)  # owns its client; reads SAIHM_* env for live mode
    try:
        rule(); print("SAIHM retrieval for LlamaIndex — RAG over a corpus you own"); rule()
        print("endpoint :", "hosted SAIHM (LIVE)" if live else "local blind sandbox")
        print("status   :", r.client.status())
        print("custody  : non-custodial (the endpoint stores ciphertext only; it holds no key)")
        print("note     : Python holds no keys — the Node sidecar seals every chunk client-side.\n")

        # 1) Ingest a small corpus — each chunk sealed into the owned, encrypted store.
        rule(); print("(1) ingest corpus -> SAIHM (each chunk = one sealed cell):"); rule()
        ids = r.add_nodes(CORPUS)
        print(f"sealed {len(ids)} document chunks into the owned corpus")
        print()

        # 2) Retrieve — the RAG step. Ranking is client-side (blind store); offline = lexical overlap.
        q = "What is the patient's allergy and which medications should they avoid?"
        rule(); print("(2) retrieve(query) — the RAG retrieval step:"); rule()
        print("query:", q)
        hits = r.retrieve(q)
        print(f"top {len(hits)} chunks (most relevant first):")
        show(hits)
        assert hits and "penicillin" in hits[0].node.get_content(), "expected the penicillin chunk first"
        print()
        print("(plug these chunks into RetrieverQueryEngine.from_args(r, llm=your_llm) for the")
        print(" full answer-synthesis loop — that step needs your own LLM key; see the README.)")
        print()

        # 3) Right to erasure — forget a source document; its wrapped key is destroyed, not hidden.
        rule(); print("(3) erase a source document (GDPR Art. 17):"); rule()
        allergy_id = next(n.node_id for n in CORPUS if "penicillin" in n.get_content())
        r.forget(allergy_id)
        again = r.retrieve(q)
        still = " ".join(h.node.get_content() for h in again)
        gone = "penicillin" not in still
        print("re-run retrieval after erasure ->",
              "NOTHING about penicillin (wrapped key destroyed — crypto-shred)" if gone else "STILL RETRIEVABLE (unexpected)")
        assert gone, "erasure failed"
        print("chunks remaining in the corpus:", len(r._all()))
        print()

        rule()
        print("RAG over a knowledge base you own — portable across models, erasure you can prove.")
        print("Try it live free: npx -y @saihm/mcp-server-pro free-join, then SAIHM_ENDPOINT_URL + SAIHM_TIER=FREE (see README) — or go Pro: https://saihm.coti.global/join")
        rule()
    finally:
        r.close()


if __name__ == "__main__":
    main()
