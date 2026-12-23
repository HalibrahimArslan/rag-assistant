#!/bin/bash
# Çift tıkla: kurulumu yapar, hazırlık ve arama testini çalıştırır, çıktıyı output.txt'ye yazar.
cd "$(dirname "$0")" || exit 1
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin:$HOME/.homebrew/bin"
export PYTHONUNBUFFERED=1

run_all() {
  set -e
  bash setup.sh
  echo; echo "=== 1. ADIM: HAZIRLIK ==="
  .venv/bin/python ingest.py
  echo; echo "=== 2. ADIM: ARAMA TESTİ ==="
  .venv/bin/python search.py --test
}

( run_all ) 2>&1 | tee output.txt
if [ "${PIPESTATUS[0]}" -eq 0 ]; then RESULT="BİTTİ: hepsi çalıştı."; else RESULT="HATA: bir adım tamamlanamadı."; fi
echo; echo "$RESULT" | tee -a output.txt
echo "Bu pencereyi kapatabilirsin."
