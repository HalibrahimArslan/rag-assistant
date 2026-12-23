#!/bin/bash
# Çift tıkla: eksikleri kurar, sohbet ekranını tarayıcıda açar.
cd "$(dirname "$0")" || exit 1
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin:$HOME/.homebrew/bin"
URL="http://localhost:8765"

bash setup.sh || exit 1
[ -d vector_db ] || .venv/bin/python ingest.py || exit 1

if ! grep -q '^GEMINI_API_KEY=.' .env 2>/dev/null; then
  echo
  echo "Gemini anahtarını yapıştırıp Enter'a bas (yazdıkların görünmez)."
  echo "Anahtarın yoksa boş bırak, yalnızca bulunan parçaları görürsün."
  read -rs API_KEY
  if [ -n "$API_KEY" ]; then
    (umask 077; printf 'GEMINI_API_KEY=%s\n' "$API_KEY" > .env)
    echo "Anahtar bu klasördeki .env dosyasına kaydedildi."
  fi
fi

echo; echo "Ekran açılıyor: $URL"
echo "Kapatmak için bu pencerede Ctrl+C'ye bas."
( for _ in $(seq 60); do
    curl -s -o /dev/null "$URL/_stcore/health" && { open "$URL"; break; }
    sleep 1
  done ) &
.venv/bin/python -m streamlit run app.py
