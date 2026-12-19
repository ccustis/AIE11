"""Deterministic relationship-aware evidence retrieval.

All input documents must originate from one authorized
evidence view. Never access canonical cases, other
conditions, or ground-truth files during expansion.
"""


def expand_related_records(
    documents,
    seed_record_ids,
    limit=3,
):
    """Return bounded one-hop relationship candidates."""

    if not isinstance(limit, int) or not 0 <= limit <= 10:
        raise ValueError("Invalid expansion limit")

    by_id = {}

    for document in documents:

        record_id = document["record_id"]

        if record_id in by_id:
            raise ValueError("Duplicate evidence record")

        by_id[record_id] = document

    seeds = set(seed_record_ids)

    if not seeds <= set(by_id):
        raise ValueError("Seed outside authorized evidence view")

    covered_types = {
        by_id[record_id]["record_type"]
        for record_id in seeds
    }

    candidates = {}

    # Traverse existing explicit links only.

    for source_id, document in by_id.items():

        for link in document.get("links", []):

            target_id = link["target_record_id"]
            relation = link["relation"]

            # Ignore dangling or out-of-scope links.

            if target_id not in by_id:
                continue

            if source_id in seeds and target_id not in seeds:

                candidate_id = target_id
                seed_id = source_id
                direction = "outgoing"

            elif target_id in seeds and source_id not in seeds:

                candidate_id = source_id
                seed_id = target_id
                direction = "incoming"

            else:

                continue

            candidates.setdefault(
                candidate_id, set()
            ).add((
                seed_id,
                source_id,
                target_id,
                relation,
                direction,
            ))

    selected = []

    while candidates and len(selected) < limit:

        # Prefer unexamined record types, then support
        # from multiple seeds, then stable record ID.

        candidate_id = min(
            candidates,
            key=lambda record_id: (
                by_id[record_id]["record_type"]
                in covered_types,

                -len({
                    edge[0]
                    for edge in candidates[record_id]
                }),

                record_id,
            ),
        )

        edges = sorted(
            candidates.pop(candidate_id)
        )

        record_type = by_id[candidate_id]["record_type"]

        selected.append({
            "record_id": candidate_id,
            "record_type": record_type,
            "new_record_type": (
                record_type not in covered_types
            ),
            "linked_seed_ids": sorted({
                edge[0] for edge in edges
            }),
            "link_provenance": [
                {
                    "seed_record_id": edge[0],
                    "source_record_id": edge[1],
                    "target_record_id": edge[2],
                    "relation": edge[3],
                    "direction": edge[4],
                }
                for edge in edges
            ],
        })

        covered_types.add(record_type)

    return selected



def select_budgeted_evidence(
    dense_hits,
    documents,
    budget=5,
    seed_count=3,
):
    """Combine dense ranking and explicit relationships.

    The number of returned records never exceeds budget.
    Documents must originate from one authorized view.
    No similarity score is invented for an unscored
    relationship candidate.
    """

    from copy import deepcopy

    if not 1 <= budget <= 10:
        raise ValueError("Invalid retrieval budget")

    if not 1 <= seed_count <= budget:
        raise ValueError("Invalid seed count")

    documents = list(documents)
    dense_hits = list(dense_hits)

    by_id = {
        doc["record_id"]: doc
        for doc in documents
    }

    if len(by_id) != len(documents):
        raise ValueError("Duplicate evidence documents")

    dense_ids = [
        hit["document_id"]
        for hit in dense_hits
    ]

    if len(dense_ids) != len(set(dense_ids)):
        raise ValueError("Duplicate dense retrieval hits")

    if not set(dense_ids) <= set(by_id):
        raise ValueError("Dense hit outside authorized view")

    target_count = min(budget, len(documents))

    if len(dense_hits) < target_count:
        raise ValueError("Incomplete dense ranking")

    if target_count == 0:
        return []

    dense_by_id = {
        hit["document_id"]: hit
        for hit in dense_hits
    }

    selected = []
    selected_ids = set()

    def add_record(
        record_id,
        method,
        relationship=None,
    ):

        if record_id in selected_ids:
            return

        document = by_id[record_id]

        selected.append({
            "document_id": record_id,
            "record_type": document["record_type"],
            "content": deepcopy(document),
            "score": dense_by_id.get(
                record_id, {}
            ).get("score"),
            "retrieval_method": method,
            "linked_seed_ids": (
                relationship["linked_seed_ids"]
                if relationship else []
            ),
            "link_provenance": (
                relationship["link_provenance"]
                if relationship else []
            ),
        })

        selected_ids.add(record_id)

    # Preserve the highest-ranked semantic seeds.

    seeds = dense_ids[
        :min(seed_count, target_count)
    ]

    for record_id in seeds:

        add_record(record_id, "dense_seed")

    # Expand only within the remaining budget.

    remaining = target_count - len(selected)

    if remaining:

        related = expand_related_records(
            documents,
            seeds,
            limit=remaining,
        )

        for candidate in related:

            add_record(
                candidate["record_id"],
                "relationship_expansion",
                relationship=candidate,
            )

    # Fill unused positions using the original
    # dense ranking.

    for record_id in dense_ids:

        if len(selected) == target_count:
            break

        add_record(
            record_id,
            "dense_fallback",
        )

    assert len(selected) == target_count

    return selected



def rank_lexical_evidence(
    query,
    documents,
    k=5,
    k1=1.2,
    b=0.75,
):
    """Rank authorized evidence using deterministic BM25.

    Explicit relationship annotations are excluded from
    lexical scoring to preserve D/E factual equivalence.
    """

    import json
    import math
    import re

    from collections import Counter

    if not query.strip():
        raise ValueError("Empty lexical query")

    if not 1 <= k <= 10:
        raise ValueError("Invalid lexical retrieval limit")

    if k1 <= 0 or not 0 <= b <= 1:
        raise ValueError("Invalid BM25 parameters")

    documents = list(documents)

    if not documents:
        return []

    by_id = {
        doc["record_id"]: doc
        for doc in documents
    }

    if len(by_id) != len(documents):
        raise ValueError("Duplicate lexical evidence records")

    def tokenize(text):

        return re.findall(
            r"[a-z0-9]+",
            text.casefold(),
        )

    query_terms = sorted(set(tokenize(query)))

    term_counts = {}

    for record_id, doc in by_id.items():

        # Do not include relationship annotations or
        # any evaluator-side data.

        text = json.dumps({
            "record_id": record_id,
            "record_type": doc["record_type"],
            "payload": doc["payload"],
        }, sort_keys=True)

        term_counts[record_id] = Counter(
            tokenize(text)
        )

    document_count = len(documents)

    lengths = {
        record_id: sum(counts.values())
        for record_id, counts in term_counts.items()
    }

    average_length = (
        sum(lengths.values()) / document_count
    )

    frequencies = {
        term: sum(
            term in counts
            for counts in term_counts.values()
        )
        for term in query_terms
    }

    results = []

    for record_id, counts in term_counts.items():

        score = 0.0

        for term in query_terms:

            frequency = counts.get(term, 0)

            if not frequency:
                continue

            df = frequencies[term]

            idf = math.log(
                1 + (
                    document_count - df + 0.5
                ) / (df + 0.5)
            )

            denominator = frequency + k1 * (
                1 - b
                + b * lengths[record_id] / average_length
            )

            score += (
                idf * frequency * (k1 + 1)
                / denominator
            )

        # Match full record identifiers, not fragments
        # of similar identifiers.

        exact_match = bool(re.search(
            r"(?<![a-zA-Z0-9_-])"
            + re.escape(record_id)
            + r"(?![a-zA-Z0-9_-])",
            query,
            flags=re.IGNORECASE,
        ))

        if score > 0 or exact_match:

            results.append({
                "document_id": record_id,
                "lexical_score": score,
                "exact_identifier_match": exact_match,
            })

    results.sort(
        key=lambda hit: (
            not hit["exact_identifier_match"],
            -hit["lexical_score"],
            hit["document_id"],
        )
    )

    return results[:k]


def fuse_semantic_lexical(
    query,
    dense_hits,
    documents,
    budget=5,
    rrf_constant=60,
):
    """Fuse semantic and lexical ranks under one budget."""

    from copy import deepcopy

    if not 1 <= budget <= 10:
        raise ValueError("Invalid hybrid retrieval budget")

    if rrf_constant <= 0:
        raise ValueError("Invalid RRF constant")

    documents = list(documents)
    dense_hits = list(dense_hits)

    by_id = {
        doc["record_id"]: doc
        for doc in documents
    }

    if len(by_id) != len(documents):
        raise ValueError("Duplicate evidence documents")

    dense_ids = [
        hit["document_id"]
        for hit in dense_hits
    ]

    if len(dense_ids) != len(set(dense_ids)):
        raise ValueError("Duplicate dense retrieval hits")

    if not set(dense_ids) <= set(by_id):
        raise ValueError("Dense result outside authorized view")

    target_count = min(budget, len(documents))

    if len(dense_hits) < target_count:
        raise ValueError("Incomplete dense ranking")

    if target_count == 0:
        return []

    lexical = rank_lexical_evidence(
        query,
        documents,
        k=budget,
    )

    dense_rank = {
        record_id: rank
        for rank, record_id in enumerate(
            dense_ids, start=1
        )
    }

    lexical_rank = {
        hit["document_id"]: rank
        for rank, hit in enumerate(
            lexical, start=1
        )
    }

    dense_by_id = {
        hit["document_id"]: hit
        for hit in dense_hits
    }

    lexical_by_id = {
        hit["document_id"]: hit
        for hit in lexical
    }

    candidates = set(dense_rank) | set(lexical_rank)

    results = []

    for record_id in candidates:

        semantic_position = dense_rank.get(record_id)
        lexical_position = lexical_rank.get(record_id)

        fusion_score = 0.0

        if semantic_position is not None:

            fusion_score += 1 / (
                rrf_constant + semantic_position
            )

        if lexical_position is not None:

            fusion_score += 1 / (
                rrf_constant + lexical_position
            )

        lexical_hit = lexical_by_id.get(
            record_id, {}
        )

        document = by_id[record_id]

        results.append({
            "document_id": record_id,
            "record_type": document["record_type"],
            "content": deepcopy(document),
            "score": dense_by_id.get(
                record_id, {}
            ).get("score"),
            "lexical_score": lexical_hit.get(
                "lexical_score"
            ),
            "rrf_score": fusion_score,
            "semantic_rank": semantic_position,
            "lexical_rank": lexical_position,
            "exact_identifier_match": lexical_hit.get(
                "exact_identifier_match", False
            ),
        })

    results.sort(
        key=lambda hit: (
            not hit["exact_identifier_match"],
            -hit["rrf_score"],
            hit["semantic_rank"] or float("inf"),
            hit["lexical_rank"] or float("inf"),
            hit["document_id"],
        )
    )

    return results[:target_count]
