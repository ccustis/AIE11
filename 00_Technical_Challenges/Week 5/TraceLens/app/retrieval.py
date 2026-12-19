"""
TraceLens — Dense Retrieval Baseline

Separate evidence and security knowledge collections.
Precomputed embeddings and scoped semantic retrieval.

No evaluation labels or ground-truth dependencies.
"""

import gzip
import hashlib
import json
import os
import uuid

from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from qdrant_client import QdrantClient, models

from app.evidence_views import CONDITIONS, load_view


ROOT = Path(__file__).resolve().parents[1]

EVIDENCE_COLLECTION = "case_evidence"
KNOWLEDGE_COLLECTION = "security_knowledge"

INDEX_VERSION = "1.0.0"
DIMENSIONS = 1536


# ============================================================
# 1. DOCUMENT PREPARATION
# ============================================================

def canonical_json(value):

    return json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )


def fingerprint(value):

    return hashlib.sha256(
        canonical_json(value).encode("utf-8")
    ).hexdigest()


def collect_documents(root=ROOT):

    rows = []

    # Only generated evidence representations are indexed.
    # Canonical cases and evaluation files are not indexed.

    for condition in CONDITIONS:

        folder = (
            root / "data" / "representations" / condition
        )

        for path in sorted(folder.glob("TL-*.json")):

            view = load_view(
                path.stem,
                condition,
                root=root,
            )

            for doc in view.documents:

                content = {
                    "record_id": doc.record_id,
                    "record_type": doc.record_type,
                    "payload": doc.payload,
                }

                # Include additional annotations only
                # when they belong to the evidence view.

                if doc.links:

                    content["links"] = [
                        link.model_dump(mode="json")
                        for link in doc.links
                    ]

                rows.append({
                    "collection": EVIDENCE_COLLECTION,
                    "case_id": view.case_id,
                    "condition": condition,
                    "document_id": doc.record_id,
                    "record_type": doc.record_type,
                    "content": content,
                    "text": canonical_json(content),
                })

    # Shared security knowledge corpus.

    knowledge_dir = root / "data" / "knowledge"

    raw = (
        knowledge_dir / "security_knowledge.json"
    ).read_bytes()

    manifest = json.loads(
        (knowledge_dir / "manifest.json").read_text()
    )

    actual_hash = hashlib.sha256(raw).hexdigest()

    if actual_hash != manifest["sha256"]:

        raise ValueError("Knowledge corpus fingerprint mismatch")

    knowledge = json.loads(raw)

    if len(knowledge) != manifest["document_count"]:

        raise ValueError("Knowledge document count mismatch")

    for doc in knowledge:

        text = "\n".join([
            doc["title"],
            doc["topic"],
            doc["text"],
            doc["tracelens_application"],
        ])

        rows.append({
            "collection": KNOWLEDGE_COLLECTION,
            "document_id": doc["document_id"],
            "record_type": "security_knowledge",
            "content": doc,
            "text": text,
        })

    return rows


# ============================================================
# 2. EMBEDDING CONFIGURATION
# ============================================================

def make_embeddings():

    load_dotenv(ROOT / ".env")

    return OpenAIEmbeddings(
        model=os.getenv(
            "OPENAI_EMBEDDING_MODEL",
            "text-embedding-3-small",
        ),
        dimensions=DIMENSIONS,
        chunk_size=64,
        request_timeout=30,
        max_retries=1,
    )


def index_path(root):

    return (
        root / "data" / "indexes"
        / "dense_embeddings.json.gz"
    )


# ============================================================
# 3. PRECOMPUTE AND SAVE EMBEDDINGS
# ============================================================

def build_embedding_index(root=ROOT, embeddings=None):

    if embeddings is None:

        embeddings = make_embeddings()

    rows = collect_documents(root)

    if not rows:

        raise ValueError("No indexable documents")

    # Identical text receives one embedding, even when
    # repeated across different cases or conditions.

    unique_texts = list(dict.fromkeys(
        row["text"] for row in rows
    ))

    print("Indexable documents:", len(rows))
    print("Unique embedding inputs:", len(unique_texts))

    vectors = {}

    batch_size = 64

    for start in range(0, len(unique_texts), batch_size):

        batch = unique_texts[
            start:start + batch_size
        ]

        result = embeddings.embed_documents(batch)

        if len(result) != len(batch):

            raise ValueError("Embedding count mismatch")

        for text, vector in zip(batch, result):

            if len(vector) != DIMENSIONS:

                raise ValueError("Embedding dimension mismatch")

            vectors[fingerprint(text)] = vector

        print(
            "Embedded:",
            min(start + len(batch), len(unique_texts)),
            "/",
            len(unique_texts),
        )

    artifact = {
        "index_version": INDEX_VERSION,
        "embedding_model": embeddings.model,
        "dimensions": DIMENSIONS,
        "document_fingerprint": fingerprint(rows),
        "document_count": len(rows),
        "unique_embedding_count": len(unique_texts),
        "vectors": vectors,
    }

    output = index_path(root)

    output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary = output.with_suffix(".tmp")

    with gzip.open(
        temporary,
        "wt",
        encoding="utf-8",
    ) as handle:

        json.dump(artifact, handle)

    temporary.replace(output)

    print("Embedding index saved:", output)

    return artifact


# ============================================================
# 4. RECONSTRUCT LOCAL QDRANT COLLECTIONS
# ============================================================

class DenseRetriever:

    def __init__(self, root=ROOT, embeddings=None):

        self.root = Path(root)

        self.embeddings = (
            embeddings if embeddings is not None
            else make_embeddings()
        )

        self.rows = collect_documents(self.root)

        with gzip.open(
            index_path(self.root),
            "rt",
            encoding="utf-8",
        ) as handle:

            artifact = json.load(handle)

        if artifact["index_version"] != INDEX_VERSION:

            raise ValueError("Index version mismatch")

        if artifact["embedding_model"] != self.embeddings.model:

            raise ValueError("Embedding model mismatch")

        if artifact["dimensions"] != DIMENSIONS:

            raise ValueError("Embedding dimension mismatch")

        if artifact["document_fingerprint"] != fingerprint(
            self.rows
        ):

            raise ValueError(
                "Stale index. Rebuild the embedding artifact."
            )

        self.client = QdrantClient(":memory:")

        for collection in [
            EVIDENCE_COLLECTION,
            KNOWLEDGE_COLLECTION,
        ]:

            self.client.create_collection(
                collection_name=collection,
                vectors_config=models.VectorParams(
                    size=DIMENSIONS,
                    distance=models.Distance.COSINE,
                ),
            )

            points = []

            for row in self.rows:

                if row["collection"] != collection:

                    continue

                identity = "|".join([
                    collection,
                    row.get("case_id", ""),
                    row.get("condition", ""),
                    row["document_id"],
                ])

                point_id = str(
                    uuid.uuid5(
                        uuid.NAMESPACE_URL,
                        identity,
                    )
                )

                vector = artifact["vectors"][
                    fingerprint(row["text"])
                ]

                points.append(
                    models.PointStruct(
                        id=point_id,
                        vector=vector,
                        payload={
                            key: value
                            for key, value in row.items()
                            if key != "collection"
                        },
                    )
                )

            if points:

                self.client.upsert(
                    collection_name=collection,
                    points=points,
                )

    def collection_counts(self):

        return {
            collection: self.client.count(
                collection_name=collection,
                exact=True,
            ).count
            for collection in [
                EVIDENCE_COLLECTION,
                KNOWLEDGE_COLLECTION,
            ]
        }

    # ========================================================
    # 5. COMMON SEARCH IMPLEMENTATION
    # ========================================================

    def _search(
        self,
        collection,
        query,
        k=5,
        query_filter=None,
    ):

        if not query.strip():

            raise ValueError("Empty retrieval query")

        if not 1 <= k <= 10:

            raise ValueError("Invalid retrieval limit")

        vector = self.embeddings.embed_query(query)

        response = self.client.query_points(
            collection_name=collection,
            query=vector,
            query_filter=query_filter,
            limit=k,
            with_payload=True,
            with_vectors=False,
        )

        output = []

        for point in response.points:

            payload = point.payload

            output.append({
                "document_id": payload["document_id"],
                "record_type": payload["record_type"],
                "content": payload["content"],
                "score": round(float(point.score), 6),
            })

        return output

    # ========================================================
    # 6. CASE-SCOPED EVIDENCE SEARCH
    # ========================================================

    def search_evidence(
        self,
        query,
        case_id,
        condition,
        k=5,
    ):

        # Validate the trusted investigation scope.

        load_view(
            case_id,
            condition,
            root=self.root,
        )

        scope_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="case_id",
                    match=models.MatchValue(
                        value=case_id
                    ),
                ),
                models.FieldCondition(
                    key="condition",
                    match=models.MatchValue(
                        value=condition
                    ),
                ),
            ]
        )

        return self._search(
            EVIDENCE_COLLECTION,
            query,
            k=k,
            query_filter=scope_filter,
        )

    # ========================================================
    # 7. SHARED SECURITY KNOWLEDGE SEARCH
    # ========================================================

    def search_knowledge(self, query, k=5):

        return self._search(
            KNOWLEDGE_COLLECTION,
            query,
            k=k,
        )

    # ========================================================
    # 8. EXACT EVIDENCE LOOKUP
    # ========================================================

    def get_evidence(
        self,
        record_id,
        case_id,
        condition,
    ):

        view = load_view(
            case_id,
            condition,
            root=self.root,
        )

        doc = view.get_document(record_id)

        if doc is None:

            return None

        return doc.model_dump(mode="json")

    def close(self):

        self.client.close()
