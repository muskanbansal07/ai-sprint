"""Semantic search over the 50 sentences."""

from google import genai

from chatbot import load_config
from embed import build_index, embed_texts, load_sentences
from similarity import top_k

TOP_K = 5

QUERIES = [
    "how do I make my savings grow over time",   # paraphrase: few shared words with the answer
    "who won the match",                          # vague, but clearly one topic
    "my login code never arrives",                # should find two-factor auth
    "why is the red planet red",                  # easy: shares words
    "recipes that are spicy",                     # TRAP: negation
    "what does error E-1044 mean",                # TRAP: an error code that does NOT exist
    "best smartphone to buy",                     # TRAP: nothing relevant in the data at all
]


def search_many(client, queries: list[str], sentences: list[str], index, k: int = TOP_K):
    """Return one result list per query: [[(sentence, score), ...], ...]"""
    query_vectors = embed_texts(client, queries, "RETRIEVAL_QUERY")

    results = []
    for query_vector in query_vectors:
        hits = top_k(query_vector, index, k)
        results.append([(sentences[row_index], score) for row_index, score in hits])
    return results


def main() -> None:
    api_key, _ = load_config()
    client = genai.Client(api_key=api_key)
    sentences = load_sentences()
    index = build_index(client, sentences)          # cached: no API call

    all_results = search_many(client, QUERIES, sentences, index)

    for query, results in zip(QUERIES, all_results):
        print(f"Query: {query}")
        for rank, (text, score) in enumerate(results, start=1):
            print(f" {rank}. {score:.3f} {text}")
        print()


if __name__ == "__main__":
    main()
