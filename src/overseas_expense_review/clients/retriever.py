from typing import Any, Literal


RetrievalKind = Literal["rank", "allowance", "transport"]


def retrieve(kind: RetrievalKind, query: str) -> list[dict[str, Any]]:
    """Placeholder retrieval adapter.

    The original Dify DSL references internal dataset IDs. This function keeps
    the graph contract stable until a real vector store or Dify API adapter is
    connected.
    """
    if not query:
        return []
    return [
        {
            "kind": kind,
            "query": query,
            "content": "",
            "metadata": {"placeholder": True},
        }
    ]

