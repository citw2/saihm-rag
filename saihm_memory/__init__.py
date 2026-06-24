"""SAIHM memory for Python — LlamaIndex retriever for RAG over a corpus you own.

A retrieval-augmented-generation knowledge base that is yours: every chunk is sealed by a
bundled Node sidecar (Python holds no key), portable across models and frameworks, and
provably erasable (GDPR Art. 17).

    from saihm_memory import SaihmRetriever       # llama_index BaseRetriever, SAIHM-backed
    from saihm_memory import SaihmMemoryClient     # the core client (any Python app)
"""
from .client import Memory, SaihmMemoryClient, SaihmTimeout

__all__ = ["SaihmMemoryClient", "Memory", "SaihmTimeout", "SaihmRetriever"]


def __getattr__(name: str):
    # Import the adapter lazily so the core client works without llama-index installed.
    if name == "SaihmRetriever":
        from .rag_memory import SaihmRetriever

        return SaihmRetriever
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
