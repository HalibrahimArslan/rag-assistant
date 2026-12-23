"""4. ADIM - Ekran: tarayıcıda sohbet. Başlatmak için start_app.command'a çift tıkla."""
import streamlit as st

from answer import AnswerError, generate_answer, read_api_key
from search import page_label, search

EXAMPLE_QUESTIONS = [
    "Sadece seçtiğim metni nasıl yazdırırım?",
    "PDF'i parolayla nasıl korurum?",
    "Kargom ne zaman gelir?",
]

st.set_page_config(page_title="Kılavuz asistanı", page_icon=":material/menu_book:")
st.title("Kılavuz asistanı")
st.caption("LibreOffice kılavuzunun yazdırma, PDF, e-posta ve imzalama bölümüne "
           "bakarak cevap verir. Her soru ayrı değerlendirilir.")

has_api_key = bool(read_api_key())
if not has_api_key:
    st.info("Gemini anahtarı eklenmemiş. Şimdilik cevap yerine bulunan parçalar gösteriliyor.")


def render_message(message):
    with st.chat_message(message["role"]):
        if message.get("error"):
            st.error(message["error"])
        elif message["text"]:
            st.markdown(message["text"])
        if message.get("chunks"):
            with st.expander("Bulunan parçalar", expanded=not message["text"]):
                for i, chunk in enumerate(message["chunks"], 1):
                    st.markdown(f"**[{i}] {page_label(chunk)}** · yakınlık {chunk['score']:.2f}")
                    st.text(chunk["text"])


messages = st.session_state.setdefault("messages", [])
for message in messages:
    render_message(message)

question = st.chat_input("Kılavuza bir soru sor")
if not messages and not question:
    # Düğmeye basınca örnek soru, yazılmış gibi gönderilir.
    question = st.pills("Örnek sorular", EXAMPLE_QUESTIONS)

if question:
    user_message = {"role": "user", "text": question}
    render_message(user_message)
    reply = {"role": "assistant", "text": "", "chunks": []}
    with st.spinner("Kılavuza bakılıyor..."):
        reply["chunks"] = search(question)
        if has_api_key:
            try:
                reply["text"] = generate_answer(question, reply["chunks"])
            except AnswerError as error:
                reply["error"] = str(error)
    messages += [user_message, reply]
    st.rerun()
