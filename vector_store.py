"""Hazırlık ve arama adımlarının ortak kullandığı iki şey: embedding ve veritabanı."""
from functools import lru_cache

import chromadb
from chromadb.config import Settings

import config


@lru_cache(maxsize=1)
def _load_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(config.EMBEDDING_MODEL)


def embed_texts(texts, kind):
    """Metinleri sayı dizilerine çevirir.

    Bu model, metnin döküman parçası mı ("passage") yoksa soru mu ("query")
    olduğunu başına yazmamızı ister.
    """
    prefixed = [f"{kind}: {text}" for text in texts]
    return _load_model().encode(prefixed, normalize_embeddings=True).tolist()


def get_client():
    return chromadb.PersistentClient(
        path=str(config.DB_PATH),
        settings=Settings(anonymized_telemetry=False),
    )


def collection_exists(client):
    return config.COLLECTION_NAME in [c.name for c in client.list_collections()]
