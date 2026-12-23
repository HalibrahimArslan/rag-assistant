"""Projenin bütün ayarları. Denemek istediğin değerleri burada değiştir."""
from pathlib import Path

BASE_DIR = Path(__file__).parent
PDF_PATH = BASE_DIR / "data" / "libreoffice-getting-started-7.2-tr.pdf"
DB_PATH = BASE_DIR / "vector_db"
COLLECTION_NAME = "manual"

# Önce tek bölümle başlıyoruz. Bütün kılavuz için CHAPTER_NUMBER = None yap.
CHAPTER_NUMBER = 10
CHAPTER_TITLE = "Belgeleri Yazdırma"

# Metni kaç karakterlik parçalara böleceğiz?
CHUNK_SIZE = 800
# Art arda gelen parçalar ne kadar ortak metin taşısın?
CHUNK_OVERLAP = 150

# Metni sayılara çeviren model. Bilgisayarında çalışır, Türkçe bilir.
EMBEDDING_MODEL = "intfloat/multilingual-e5-small"

# Her soruda kaç parça getirilsin?
TOP_K = 3

# Cevabı yazan model. Kotası yetmezse veya kaldırılırsa burayı değiştir.
GEMINI_MODEL = "gemini-3.5-flash-lite"
# Anahtar bu dosyada durur, koda yazılmaz ve git'e girmez.
ENV_PATH = BASE_DIR / ".env"
