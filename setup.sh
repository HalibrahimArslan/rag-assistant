#!/bin/bash
# Sanal ortamı kurar, paketleri yükler, kılavuzu indirir. Tekrar çalıştırmak güvenlidir.
set -euo pipefail
cd "$(dirname "$0")"

find_python() {
  local candidate
  for candidate in python3.13 python3.12 python3.11 python3.10 python3; do
    if command -v "$candidate" >/dev/null 2>&1 &&
       "$candidate" -c 'import sys; sys.exit(not (3,10) <= sys.version_info[:2] <= (3,13))' 2>/dev/null; then
      echo "$candidate"; return
    fi
  done
}

# Uygun Python yoksa uv aracıyla yalnızca bu klasöre (.tools) indirir.
create_venv_with_uv() {
  local target
  case "$(uname -s)-$(uname -m)" in
    Darwin-arm64)  target="aarch64-apple-darwin" ;;
    Darwin-x86_64) target="x86_64-apple-darwin" ;;
    Linux-x86_64)  target="x86_64-unknown-linux-gnu" ;;
    *) echo "Bu işlemci desteklenmiyor. Python 3.13'ü elle kur."; exit 1 ;;
  esac
  mkdir -p .tools
  if [ ! -x .tools/uv ]; then
    curl -fL --progress-bar -o .tools/uv.tar.gz \
      "https://github.com/astral-sh/uv/releases/latest/download/uv-$target.tar.gz"
    tar -xzf .tools/uv.tar.gz -C .tools --strip-components 1
  fi
  export UV_PYTHON_INSTALL_DIR="$PWD/.tools/python" UV_CACHE_DIR="$PWD/.tools/cache"
  .tools/uv python install --no-bin 3.13
  .tools/uv venv --quiet --clear --seed --managed-python --python 3.13 .venv
}

# Klasör taşınırsa sanal ortam bozulur; çalışmıyorsa yeniden kuruyoruz.
if .venv/bin/python -c "" 2>/dev/null; then
  echo "1/3 Sanal ortam zaten var"
else
  PYTHON="$(find_python)"
  if [ -n "$PYTHON" ]; then
    echo "1/3 Sanal ortam ($("$PYTHON" --version))"
    "$PYTHON" -m venv --clear .venv
  else
    echo "1/3 Uygun Python yok, proje klasörüne Python 3.13 indiriliyor"
    create_venv_with_uv
  fi
fi

echo "2/3 Paketler yükleniyor (birkaç dakika sürebilir)"
.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet -r requirements.txt

PDF_PATH="data/libreoffice-getting-started-7.2-tr.pdf"
mkdir -p data
if [ ! -f "$PDF_PATH" ]; then
  echo "3/3 Kılavuz indiriliyor"
  curl -fL --progress-bar -o "$PDF_PATH.part" \
    "https://pardus.org.tr/kitaplar/LibreOffice-Balangc-Klavuzu-7.2.pdf"
  if [ "$(head -c 4 "$PDF_PATH.part")" != "%PDF" ]; then
    echo "İnen dosya PDF değil. Kılavuzu tarayıcıdan indirip $PDF_PATH olarak kaydet."
    exit 1
  fi
  mv "$PDF_PATH.part" "$PDF_PATH"
else
  echo "3/3 Kılavuz zaten var"
fi

echo "Kurulum tamam."
