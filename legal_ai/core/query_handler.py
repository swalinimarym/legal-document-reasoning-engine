from core.classifier import classify_query
from core.comparison_engine import compare_documents
from core.retrieval_engine import retrieve_clause, version_exists
from core.semantic_search import semantic_clause_search
from core.llm_engine import generate_answer


def split_query_into_parts(query: str):
    separators = [" also ", ","]
    parts = [query]

    for sep in separators:
        temp = []
        for p in parts:
            temp.extend(p.split(sep))
        parts = temp

    return [p.strip() for p in parts if p.strip()]


def handle_query(user_query: str, chat_history: list = []):
    all_results = []
    sub_queries = split_query_into_parts(user_query)

    last_known_group = None  # ← track group across sub-queries

    
    for sub_query in sub_queries:
        classification = classify_query(sub_query)
        intent = classification.get("intent")
        group = classification.get("group")
        versions = classification.get("versions", [])
        clause_type = classification.get("clause_type")

        # inherit group from previous sub-query if not detected
        if not group and last_known_group:
            group = last_known_group

         # update last known group if detected
        if group:
            last_known_group = group

        if intent == "comparison" and len(versions) >= 2:
            result = compare_documents(
                group_name=group,
                version_a=versions[0],
                version_b=versions[1],
                clause_type=clause_type
            )
            all_results.append({
                "intent": "comparison",
                "query": sub_query,
                "data": result
            })

        elif intent == "clause_retrieval" and versions:
            if not version_exists(group, versions[0]):
                all_results.append({
                    "intent": "clarification",
                    "query": sub_query,
                    "message": f"Version '{versions[0]}' not found in '{group}'."
                })
                continue

            result = retrieve_clause(group, versions[0], clause_type)
            if not result:
                all_results.append({
                    "intent": "clarification",
                    "query": sub_query,
                    "message": f"No '{clause_type}' clause found in {group} {versions[0]}."
                })
            else:
                all_results.append({
                    "intent": "clause_retrieval",
                    "query": sub_query,
                    "data": result
                })

        elif intent == "semantic_search":
            result = semantic_clause_search(sub_query)
            answer = generate_answer(sub_query, result, chat_history)
            all_results.append({
                "intent": "semantic_search",
                "query": sub_query,
                "answer": answer,
                "data": result
            })

        else:
            all_results.append({
                "intent": "clarification",
                "query": sub_query,
                "message": classification.get("message", "Need more details.")
            })

    return {
        "intent": "multi",
        "results": all_results
    }