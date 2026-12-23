"""1. ADIM - Hazırlık: PDF'i oku, parçalara böl, embedding'e çevir, kaydet.

Bir kez çalışır. Dökümanı veya ayarları değiştirirsen yeniden çalıştır.
"""
import re
import sys
import unicodedata

from pypdf import PdfReader

import config
from vector_store import collection_exists, embed_texts, get_client

# Kılavuzun sayfa altlıkları: "380 | LibreOffice 7.2 ..." ve "Bölüm 10 ... | 381"
EVEN_FOOTER = re.compile(r"^\s*(\d+)\s*\|\s*LibreOffice.*$", re.M)
ODD_FOOTER = re.compile(r"^\s*Bölüm\s+\d+.*\|\s*(\d+)\s*$", re.M)

MIN_CHUNK_LENGTH = 40
BATCH_SIZE = 500


def read_pages():
    """Her sayfa için (pdf_page, printed_page, raw_text) döndürür."""
    pages = []
    for pdf_page, page in enumerate(PdfReader(config.PDF_PATH).pages, start=1):
        # PDF'te "ş" bazen "s + işaret" olarak durur; NFC bunları birleştirir.
        raw_text = unicodedata.normalize("NFC", page.extract_text() or "")
        match = EVEN_FOOTER.search(raw_text) or ODD_FOOTER.search(raw_text)
        printed_page = int(match.group(1)) if match else None
        pages.append((pdf_page, printed_page, raw_text))
    return pages


def select_chapter(pages):
    """Bölüm başlığının geçtiği sayfaların en uzun kesintisiz grubunu alır.

    Başlık içindekiler'de de geçer, ama orada tek başına kalır. Çift sayfalarda
    başlık yazmadığı için 2 sayfaya kadar boşluğa izin veriyoruz.
    """
    if config.CHAPTER_NUMBER is None:
        return pages
    title = re.escape(config.CHAPTER_TITLE).replace(r"\ ", r"\s+")
    pattern = re.compile(rf"Bölüm\s+{config.CHAPTER_NUMBER}\b[\s,]*{title}")
    matches = [i for i, (_, _, raw_text) in enumerate(pages) if pattern.search(raw_text)]
    if not matches:
        sys.exit("Bölüm bulunamadı. config.py içindeki CHAPTER_NUMBER ve CHAPTER_TITLE'a bak.")
    groups = [[matches[0]]]
    for i in matches[1:]:
        if i - groups[-1][-1] <= 3:
            groups[-1].append(i)
        else:
            groups.append([i])
    longest = max(groups, key=lambda group: group[-1] - group[0])
    return pages[longest[0]:longest[-1] + 1]


def clean_text(raw_text):
    text = ODD_FOOTER.sub("", EVEN_FOOTER.sub("", raw_text))
    return re.sub(r"\s+", " ", text).strip()


def split_into_chunks(text):
    """Metni cümle sonlarından, yaklaşık CHUNK_SIZE uzunluğunda böler."""
    chunks, current = [], ""
    for sentence in re.split(r"(?<=[.!?:])\s+", text):
        if current and len(current) + len(sentence) > config.CHUNK_SIZE:
            chunks.append(current)
            # Önceki parçanın sonunu taşı ki sınırda kalan anlam kaybolmasın.
            tail = current[-config.CHUNK_OVERLAP:] if config.CHUNK_OVERLAP else ""
            current = tail.partition(" ")[2]
        current = f"{current} {sentence}".strip()
    if current:
        chunks.append(current)
    return chunks


def save_chunks(chunks, embeddings, metadatas):
    client = get_client()
    if collection_exists(client):
        client.delete_collection(config.COLLECTION_NAME)  # Eski kayıtlarla karışmasın.
    collection = client.create_collection(
        config.COLLECTION_NAME, metadata={"hnsw:space": "cosine"})
    for start in range(0, len(chunks), BATCH_SIZE):
        end = min(start + BATCH_SIZE, len(chunks))
        collection.add(
            ids=[f"chunk-{i}" for i in range(start, end)],
            documents=chunks[start:end],
            embeddings=embeddings[start:end],
            metadatas=metadatas[start:end],
        )
    return collection.count()


def main():
    if not config.PDF_PATH.exists():
        sys.exit("Kılavuz bulunamadı. Önce şunu çalıştır: bash setup.sh")

    print("1) PDF okunuyor...")
    pages = select_chapter(read_pages())
    print(f"   {len(pages)} sayfa seçildi (PDF sırası {pages[0][0]}-{pages[-1][0]})")

    print("2) Parçalara bölünüyor...")
    chunks, metadatas = [], []
    for pdf_page, printed_page, raw_text in pages:
        for chunk in split_into_chunks(clean_text(raw_text)):
            if len(chunk) < MIN_CHUNK_LENGTH:  # Boş sayfa, tek başına başlık vb.
                continue
            chunks.append(chunk)
            # Basılı numara okunamadıysa 0 yazıyoruz; Chroma boş değer kabul etmez.
            metadatas.append({"page": printed_page or 0, "pdf_page": pdf_page})
    if not chunks:
        sys.exit("PDF'ten metin çıkarılamadı.")
    print(f"   {len(chunks)} parça oluştu")

    print("3) Embedding'e çevriliyor (ilk seferde model indirilir)...")
    embeddings = embed_texts(chunks, "passage")
    print(f"   Her parça {len(embeddings[0])} sayıyla temsil ediliyor")

    print("4) Chroma'ya kaydediliyor...")
    count = save_chunks(chunks, embeddings, metadatas)
    print(f"\nHazır: {count} parça kaydedildi.")
    print("\nÖrnek parça:\n" + chunks[len(chunks) // 2][:300] + "...")


if __name__ == "__main__":
    main()
