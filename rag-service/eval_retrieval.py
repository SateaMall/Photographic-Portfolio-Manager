"""Retrieval evaluation: does the search find the right document for each golden question?

It runs inside the rag container, so it uses the app's own search() on the real pgvector index.
From the repository root:
    docker compose run --rm --build rag python eval_retrieval.py
(on your PC, add: --no-deps -e OLLAMA_URL=http://host.docker.internal:18434)
Only the embedding model is used: the chat model is never called.
Quality gate: with EVAL_MIN_HIT_RATE=0.90 (set by the deploy script), it exits with an error
when fewer than 90% of the questions find their answer in the top 4, which stops the deploy.
"""
import asyncio
import os
import sys

from app.kb import KB_DIR, load_chunks
from app.main import MIN_SCORE, TOP_K, search

GOLDEN_FILE = KB_DIR / "_eval" / "golden-questions.md"
MIN_HIT_RATE = float(os.getenv("EVAL_MIN_HIT_RATE", "0"))  # 0 = only report, never fail
APP_K = TOP_K              # the app sends its top k chunks to the chat model
K_VALUES = (1, 2, 4, 6, 8)  # the hit rates we report
OFF_TOPIC = {"43", "46", "203", "204", "205", "206", "207"}  # questions unrelated to the site: MIN_SCORE must block them
QUESTIONS_ONLY = "Questions this answers"  # section that lists questions but holds no answer


def read_golden_questions():
    """Read the two Markdown tables: questions to answer, and questions to refuse."""
    to_answer, to_refuse = [], []
    current = to_answer
    for line in GOLDEN_FILE.read_text(encoding="utf-8").splitlines():
        if line.startswith("## ") and "refuse" in line.lower():
            current = to_refuse
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[0].isdigit():  # skips the header and |---| rows
            current.append(cells)
    return to_answer, to_refuse


def first_useful_hit(results, expected_ids):
    """Rank (1 = best) and score of the first chunk from an expected doc that holds an answer."""
    for rank, (doc, score) in enumerate(results, start=1):
        if doc.metadata.get("doc_id") in expected_ids and doc.metadata.get("section") != QUESTIONS_ONLY:
            return rank, score
    return None, None


async def main():
    known_ids = {chunk.metadata["id"] for chunk in load_chunks()}  # ids of the published docs

    to_answer, to_refuse = read_golden_questions()
    ranks, correct_scores, misses = [], [], []
    wasted_places = 0

    print(f"\n{len(to_answer)} questions to answer. Rank = position of the first useful chunk (- = not in top {max(K_VALUES)})")
    print(f"{'#':>3}  {'rank':>4}  {'score':>5}  {'question':<50}  best chunk found")
    for number, question, expected, _must_mention in to_answer:
        expected_ids = {doc_id.strip() for doc_id in expected.split("/")}
        for doc_id in sorted(expected_ids - known_ids):
            print(f"     WARNING #{number}: '{doc_id}' is not the id of any published doc")

        results = await search(question, k=max(K_VALUES))
        rank, score = first_useful_hit(results, expected_ids)
        ranks.append(rank)
        top_chunks = results[:APP_K]
        wasted_places += sum(doc.metadata.get("section") == QUESTIONS_ONLY for doc, _ in top_chunks)
        if rank is not None and rank <= APP_K:
            correct_scores.append((score, number, question))
        else:
            misses.append((number, question, expected, top_chunks))

        best_doc, best_score = results[0]
        print(f"{number:>3}  {rank or '-':>4}  {best_score:.3f}  {question[:50]:<50}  {best_doc.metadata.get('doc_id')}")

    print("\nHIT RATE (a chunk with the answer, from the expected doc, is in the top k)")
    for k in K_VALUES:
        hits = sum(1 for rank in ranks if rank is not None and rank <= k)
        note = "   <- what the app uses" if k == APP_K else ""
        print(f"  top {k}: {hits}/{len(ranks)} = {hits / len(ranks):.0%}{note}")
    print(f"  '{QUESTIONS_ONLY}' chunks took {wasted_places} of the {len(ranks) * APP_K} top-{APP_K} places")
    app_hit_rate = sum(1 for rank in ranks if rank is not None and rank <= APP_K) / len(ranks)

    if misses:
        print(f"\nMISSES: the top {APP_K} chunks found instead")
        for number, question, expected, top_chunks in misses:
            found = ", ".join(f"{doc.metadata.get('doc_id')} [{doc.metadata.get('section')}] {score:.2f}"
                              for doc, score in top_chunks)
            print(f"  #{number} {question}\n      expected: {expected}\n      found:    {found}")

    print("\nQUESTIONS TO REFUSE (top score = similarity of the closest chunk)")
    off_topic_scores = []
    for number, question, _behaviour in to_refuse:
        best_doc, best_score = (await search(question, k=1))[0]
        if number in OFF_TOPIC:
            off_topic_scores.append((best_score, number, question))
            kind = "off-topic: MIN_SCORE must block it"
        else:
            kind = "on-topic: the prompt must refuse it"
        print(f"  #{number} {best_score:.3f}  {question[:50]:<50}  ({kind})")

    print(f"\nMIN_SCORE (currently {MIN_SCORE})")
    if not correct_scores or not off_topic_scores:
        print("  Not enough data to suggest a value.")
        return app_hit_rate
    low_score, low_number, low_question = min(correct_scores)
    high_score, high_number, high_question = max(off_topic_scores)
    print(f"  lowest score of a correct chunk:         {low_score:.3f}  (#{low_number} {low_question})")
    print(f"  highest score of an off-topic question:  {high_score:.3f}  (#{high_number} {high_question})")
    if high_score < low_score:
        print(f"  -> any MIN_SCORE between {high_score:.3f} and {low_score:.3f} keeps every correct chunk "
              f"and blocks off-topic questions. Middle: {(high_score + low_score) / 2:.2f}")
    else:
        print("  -> no single MIN_SCORE separates them: some off-topic question scores higher than a correct chunk.")
    dropped = sum(score < MIN_SCORE for score, _, _ in correct_scores)
    print(f"  with the current MIN_SCORE, {dropped} correct chunk(s) would be dropped before reaching the model")
    return app_hit_rate


if __name__ == "__main__":
    hit_rate = asyncio.run(main())
    if hit_rate < MIN_HIT_RATE:
        sys.exit(f"\nQUALITY GATE FAILED: top-{APP_K} hit rate {hit_rate:.0%} is below {MIN_HIT_RATE:.0%}")
    if MIN_HIT_RATE:
        print(f"\nQuality gate passed: top-{APP_K} hit rate {hit_rate:.0%} (minimum {MIN_HIT_RATE:.0%})")
