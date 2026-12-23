# RAG Assistant

LibreOffice kılavuzuna bakarak Türkçe soru cevaplayan, RAG öğrenmek için yazılmış küçük bir proje.
Python, Chroma, `multilingual-e5-small`, Gemini ve Streamlit kullanır.

## Çalıştırma

macOS'ta `start_app.command` dosyasına çift tıkla ya da:

```bash
bash start_app.command
```

İlk açılışta paketleri ve kılavuzu indirir, veritabanını hazırlar ve
[Gemini API anahtarını](https://aistudio.google.com) sorar. Anahtar `.env` dosyasında durur, git'e girmez.
Anahtarsız da açılır, o zaman yalnızca bulunan parçaları gösterir.

## Nasıl çalışır?

| Adım | Dosya | Ne yapar? |
|---|---|---|
| 1 | `ingest.py` | PDF'i parçalara böler, embedding'e çevirir, Chroma'ya kaydeder |
| 2 | `search.py` | Soruya anlamca en yakın parçaları bulur |
| 3 | `answer.py` | Parçaları Gemini'ye verip cevap yazdırır |
| 4 | `app.py` | Sohbet ekranı |

Ayarlar `config.py` dosyasındadır. Komut satırından denemek için:

```bash
source .venv/bin/activate
python search.py "Sadece seçtiğim metni nasıl yazdırırım?"
python search.py --test
python answer.py "PDF'i parolayla nasıl korurum?"
```

## Kaynak

LibreOffice Başlangıç Kılavuzu 7.2, © 2021 LibreOffice Belgelendirme Ekibi, CC BY 4.0
https://pardus.org.tr/kitaplar/LibreOffice-Balangc-Klavuzu-7.2.pdf
