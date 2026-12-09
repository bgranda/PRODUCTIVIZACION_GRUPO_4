#!/usr/bin/env bash
# Madrid Airbnb Price Helper - arranque local en un solo paso / one-step local start.
# Funciona en macOS, Linux y Windows (Git Bash). Requiere Python 3.12 y Git.
# Works on macOS, Linux and Windows (Git Bash). Requires Python 3.12 and Git.
#
# Uso / Usage:   bash run_local.sh
# La primera vez crea el entorno e instala dependencias; las siguientes solo arranca.
# The first run creates the environment and installs dependencies; later runs just start the API.
set -euo pipefail

REPO_URL="https://github.com/bgranda/PRODUCTIVIZACION_GRUPO_4.git"
REPO_DIR="PRODUCTIVIZACION_GRUPO_4"

# 1. Localizar el repositorio: si el script está dentro, se usa; si no, se clona.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
if [ -f "$SCRIPT_DIR/API/app.py" ]; then
  ROOT="$SCRIPT_DIR"
elif [ -f "./API/app.py" ]; then
  ROOT="$(pwd)"
else
  if [ ! -d "$REPO_DIR" ]; then
    echo ">> Clonando el repositorio..."
    git clone "$REPO_URL"
  fi
  ROOT="$(pwd)/$REPO_DIR"
fi
cd "$ROOT/API"
echo ">> Carpeta de trabajo: $(pwd)"

# 2. Buscar Python 3.12.
PY=""
for candidate in "py -3.12" "python3.12" "python3" "python"; do
  if $candidate -c 'import sys; sys.exit(0 if sys.version_info[:2] == (3, 12) else 1)' >/dev/null 2>&1; then
    PY="$candidate"
    break
  fi
done
if [ -z "$PY" ]; then
  echo "ERROR: se necesita Python 3.12 (con otras versiones el modelo no carga)." >&2
  echo "ERROR: Python 3.12 is required (the model does not load on other versions)." >&2
  exit 1
fi
echo ">> Usando: $PY"

# 3. Crear el entorno virtual si no existe.
if [ ! -d .venv ]; then
  echo ">> Creando entorno virtual .venv..."
  $PY -m venv .venv
fi

# 4. Activarlo (Windows: Scripts/, macOS/Linux: bin/).
if [ -f .venv/Scripts/activate ]; then
  # shellcheck disable=SC1091
  source .venv/Scripts/activate
else
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

# 5. Instalar dependencias solo la primera vez (o si cambia requirements.txt).
STAMP=".venv/.requirements.sha"
CURRENT="$(python -c 'import hashlib,sys; print(hashlib.sha256(open("requirements.txt","rb").read()).hexdigest())')"
if [ ! -f "$STAMP" ] || [ "$(cat "$STAMP")" != "$CURRENT" ]; then
  echo ">> Instalando dependencias..."
  python -m pip install --upgrade pip
  python -m pip install -r requirements.txt
  echo "$CURRENT" > "$STAMP"
else
  echo ">> Dependencias ya instaladas."
fi

# 6. Arrancar la API.
echo ">> API en http://127.0.0.1:5000  (Ctrl+C para parar / to stop)"
exec python app.py
