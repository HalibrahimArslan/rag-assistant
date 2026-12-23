"""3. ADIM - Cevap: bulunan parçaları Gemini'ye ver, cevabı yazdır.

python answer.py "Sadece seçtiğim metni nasıl yazdırırım?"
"""
import os
import sys

import config
from search import page_label, search

SYSTEM_PROMPT = """Sen LibreOffice kullanım kılavuzuna bakarak soru cevaplayan bir asistansın.
- Yalnızca verilen parçalara dayan, kendi bilgini ekleme.
- Cevap parçalarda yoksa sadece şunu yaz: Bu bilgi dökümanda yok.
- Kısa ve anlaşılır Türkçe yaz. Yapılacak işleri numaralı adımlarla anlat.
- Kullandığın parçaları cümle sonunda [1] gibi numarayla göster."""

ERROR_MESSAGES = {
    400: "İstek kabul edilmedi, büyük olasılıkla anahtar hatalı.",
    401: "Anahtar geçersiz.",
    403: "Bu anahtarın izni yok.",
    404: "Model bulunamadı. config.py içindeki GEMINI_MODEL'e bak.",
    429: "Ücretsiz kota doldu. Biraz bekleyip tekrar dene.",
}


class AnswerError(Exception):
    """Kullanıcıya gösterilecek, anlaşılır hata."""


def read_api_key():
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"]
    if config.ENV_PATH.exists():
        for line in config.ENV_PATH.read_text("utf-8").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "GEMINI_API_KEY":
                return value.strip().strip("\"'")
    return ""


def build_prompt(question, chunks):
    """RAG'in kalbi: bulunan metinler sorunun yanına ekleniyor."""
    sources = "\n\n".join(
        f"[{i}] ({page_label(c)})\n{c['text']}" for i, c in enumerate(chunks, 1))
    return f"PARÇALAR:\n{sources}\n\nSORU: {question}"


def generate_answer(question, chunks):
    from google import genai
    from google.genai import errors, types

    api_key = read_api_key()
    if not api_key:
        raise AnswerError("Gemini anahtarı yok.")
    try:
        # "with", bağlantıyı cevap gelene kadar açık tutar, sonra kapatır.
        with genai.Client(api_key=api_key) as client:
            response = client.models.generate_content(
                model=config.GEMINI_MODEL,
                contents=build_prompt(question, chunks),
                config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
            )
    except errors.APIError as error:
        message = ERROR_MESSAGES.get(error.code, "Gemini şu an cevap veremedi, tekrar dene.")
        raise AnswerError(f"{message} (kod {error.code})") from error
    except Exception as error:
        raise AnswerError(f"Gemini'ye ulaşılamadı: {type(error).__name__}") from error
    return response.text or "Model boş cevap döndürdü, soruyu başka türlü sormayı dene."


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    question = " ".join(sys.argv[1:])
    chunks = search(question)
    try:
        print("\n" + generate_answer(question, chunks))
    except AnswerError as error:
        sys.exit(str(error))
    print("\nBakılan yerler: " + ", ".join(page_label(c) for c in chunks))


if __name__ == "__main__":
    main()
