"""Configurable TraceLENS retrieval strategies.

The original dense retriever remains unchanged.
Advanced selection operates only on the assigned,
authorized evidence representation.
"""

from app.advanced_retrieval import (
    fuse_semantic_lexical,
    select_budgeted_evidence,
)


RETRIEVAL_STRATEGY_VERSION = "1.0.0"

AVAILABLE_STRATEGIES = frozenset({
    "dense",
    "dense_relationship",
    "hybrid",
    "hybrid_relationship",
})


class StrategyRetriever:

    def __init__(
        self,
        dense_retriever,
        strategy="dense",
    ):

        if strategy not in AVAILABLE_STRATEGIES:

            raise ValueError(
                f"Unknown retrieval strategy: {strategy}"
            )

        self.dense_retriever = dense_retriever
        self.root = dense_retriever.root
        self.strategy = strategy

    def search_evidence(
        self,
        query,
        case_id,
        condition,
        k=5,
    ):

        dense_hits = self.dense_retriever.search_evidence(
            query=query,
            case_id=case_id,
            condition=condition,
            k=k,
        )

        # Preserve the original behavior in control mode.

        if self.strategy == "dense":

            return dense_hits

        from app.retrieval import load_view

        view = load_view(
            case_id,
            condition,
            root=self.root,
        )

        if (
            view.case_id != case_id
            or view.condition != condition
        ):

            raise ValueError("Evidence scope mismatch")

        documents = []

        for doc in view.documents:

            raw = doc.model_dump(mode="json")

            content = {
                "record_id": raw["record_id"],
                "record_type": raw["record_type"],
                "payload": raw["payload"],
            }

            if raw.get("links"):

                content["links"] = raw["links"]

            documents.append(content)

        if self.strategy == "dense_relationship":

            return select_budgeted_evidence(
                dense_hits=dense_hits,
                documents=documents,
                budget=k,
                seed_count=min(3, k),
            )

        hybrid = fuse_semantic_lexical(
            query=query,
            dense_hits=dense_hits,
            documents=documents,
            budget=k,
        )

        if self.strategy == "hybrid":

            return hybrid

        selected = select_budgeted_evidence(
            dense_hits=hybrid,
            documents=documents,
            budget=k,
            seed_count=min(3, k),
        )

        hybrid_by_id = {
            hit["document_id"]: hit
            for hit in hybrid
        }

        for hit in selected:

            if hit["retrieval_method"] == "dense_seed":

                hit["retrieval_method"] = "hybrid_seed"

            elif hit["retrieval_method"] == "dense_fallback":

                hit["retrieval_method"] = "hybrid_fallback"

            ranking = hybrid_by_id.get(
                hit["document_id"], {}
            )

            for field in [
                "lexical_score",
                "rrf_score",
                "semantic_rank",
                "lexical_rank",
                "exact_identifier_match",
            ]:

                if field in ranking:

                    hit[field] = ranking[field]

        return selected

    def get_evidence(
        self,
        record_id,
        case_id,
        condition,
    ):

        return self.dense_retriever.get_evidence(
            record_id=record_id,
            case_id=case_id,
            condition=condition,
        )

    def search_knowledge(self, query, k=5):

        return self.dense_retriever.search_knowledge(
            query=query,
            k=k,
        )

    def collection_counts(self):

        return self.dense_retriever.collection_counts()

    def close(self):

        self.dense_retriever.close()
