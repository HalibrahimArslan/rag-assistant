"""2. ADIM - Arama: soruya anlamca en yakın parçaları bul.

Tek soru:   python search.py "Sadece seçtiğim metni nasıl yazdırırım?"
Test:       python search.py --test
"""
import json
import sys

import config
from vector_store import collection_exists, embed_texts, get_client


def search(question, top_k=config.TOP_K):
    client = get_client()
    if not collection_exists(client):
        sys.exit("Veritabanı boş. Önce şunu çalıştır: python ingest.py")
    result = client.get_collection(config.COLLECTION_NAME).query(
        query_embeddings=embed_texts([question], "query"), n_results=top_k)
    return [
        # Chroma uzaklık verir (küçük = yakın); 1 - uzaklık ile puana çeviriyoruz.
        {"text": text, "score": 1 - distance, **metadata}
        for text, distance, metadata in zip(
            result["documents"][0], result["distances"][0], result["metadatas"][0])
    ]


def page_label(chunk):
    return f"s. {chunk['page']}" if chunk["page"] else f"PDF s. {chunk['pdf_page']}"


def run_tests():
    cases = json.loads((config.BASE_DIR / "test_questions.json").read_text("utf-8"))
    passed = total = 0
    for case in cases:
        chunks = search(case["question"])
        found = ", ".join(f"{page_label(c)} ({c['score']:.2f})" for c in chunks)
        if case["page"] is None:
            status, expected = "--", "dökümanda yok"
        else:
            total += 1
            # Cevap yan sayfaya taşabilir, 1 sayfa fark kabul.
            is_match = any(abs(c["page"] - case["page"]) <= 1 for c in chunks)
            passed += is_match
            status, expected = ("OK" if is_match else "XX"), f"s. {case['page']}"
        print(f"[{status}] {case['question']}\n     beklenen: {expected} | bulunan: {found}")
    print(f"\nSonuç: {total} sorudan {passed} tanesinde doğru sayfa bulundu.")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--test":
        return run_tests()
    for i, chunk in enumerate(search(" ".join(sys.argv[1:])), start=1):
        print(f"\n--- {i}. parça | {page_label(chunk)} | puan {chunk['score']:.3f} ---")
        print(chunk["text"])


if __name__ == "__main__":
    main()
