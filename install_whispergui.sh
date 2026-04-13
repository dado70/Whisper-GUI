#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# install_whispergui.sh
# Script di installazione per WhisperGUI su Linux Mint / Ubuntu
# Autore : Alessandro (dado70) Scapuzzi
# Licenza: GNU GPL v3.0
# ─────────────────────────────────────────────────────────────────────────────

set -e

CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BOLD='\033[1m'
NC='\033[0m'

INSTALL_DIR="$HOME/.local/share/whispergui"
BIN_DIR="$HOME/.local/bin"
DESKTOP_DIR="$HOME/.local/share/applications"
VENV_DIR="$INSTALL_DIR/.spaziowhisper"

echo ""
echo -e "${CYAN}${BOLD}╔══════════════════════════════════════════╗${NC}"
echo -e "${CYAN}${BOLD}║       WhisperGUI Installer               ║${NC}"
echo -e "${CYAN}${BOLD}║  Alessandro (dado70) Scapuzzi            ║${NC}"
echo -e "${CYAN}${BOLD}╚══════════════════════════════════════════╝${NC}"
echo ""

# ── 1. Dipendenze di sistema ───────────────────────────────────────────────
echo -e "${YELLOW}[1/6]${NC} Controllo dipendenze di sistema..."

MISSING_PKGS=()
check_pkg() { dpkg -s "$1" &>/dev/null || MISSING_PKGS+=("$1"); }

check_pkg python3
check_pkg python3-pip
check_pkg python3-venv
check_pkg python3-gi
check_pkg gir1.2-gtk-3.0
check_pkg ffmpeg

if [ ${#MISSING_PKGS[@]} -gt 0 ]; then
    echo -e "  Installando: ${MISSING_PKGS[*]}"
    sudo apt-get update -qq
    sudo apt-get install -y "${MISSING_PKGS[@]}"
fi
echo -e "  ${GREEN}✓ Dipendenze OK${NC}"

# ── 2. Struttura cartelle ──────────────────────────────────────────────────
echo -e "${YELLOW}[2/6]${NC} Creazione cartelle..."
mkdir -p "$INSTALL_DIR" "$BIN_DIR" "$DESKTOP_DIR"
echo -e "  ${GREEN}✓ Cartelle create${NC}"

# ── 3. Copia whisper_gui.py ────────────────────────────────────────────────
echo -e "${YELLOW}[3/6]${NC} Installazione applicazione..."

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ ! -f "$SCRIPT_DIR/whisper_gui.py" ]; then
    echo -e "  ${RED}✗ whisper_gui.py non trovato in $SCRIPT_DIR${NC}"
    exit 1
fi

cp "$SCRIPT_DIR/whisper_gui.py" "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/whisper_gui.py"
echo -e "  ${GREEN}✓ whisper_gui.py installato${NC}"

# ── 4. Venv e pacchetti Python ─────────────────────────────────────────────
echo -e "${YELLOW}[4/6]${NC} Creazione venv .spaziowhisper..."
echo -e "  ${YELLOW}(può richiedere alcuni minuti...)${NC}"

if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
fi

"$VENV_DIR/bin/pip" install --upgrade pip --quiet

echo -e "  → PyTorch CPU..."
"$VENV_DIR/bin/pip" install torch torchvision torchaudio \
    --index-url https://download.pytorch.org/whl/cpu --quiet

echo -e "  → openai-whisper..."
"$VENV_DIR/bin/pip" install openai-whisper --quiet

echo -e "  ${GREEN}✓ Whisper installato in $VENV_DIR${NC}"

# ── 5. Script wrapper run.sh ───────────────────────────────────────────────
echo -e "${YELLOW}[5/6]${NC} Creazione script launcher..."

cat > "$INSTALL_DIR/run.sh" << RUNEOF
#!/bin/bash
# WhisperGUI launcher — Alessandro (dado70) Scapuzzi — GPL v3.0

# Assicura DISPLAY (necessario quando lanciato dal menu senza terminale)
export DISPLAY="\${DISPLAY:-:0}"

# Aggiunge il venv al PATH
export PATH="$VENV_DIR/bin:\$PATH"
export VIRTUAL_ENV="$VENV_DIR"

# Stabilizza il backend GTK e disabilita buffering output
export GDK_BACKEND=x11
export PYTHONUNBUFFERED=1

# Usa il python3 di sistema (necessario per PyGObject/GTK)
# Il venv è nel PATH solo per il binario whisper
exec /usr/bin/python3 "$INSTALL_DIR/whisper_gui.py" "\$@"
RUNEOF

chmod +x "$INSTALL_DIR/run.sh"
ln -sf "$INSTALL_DIR/run.sh" "$BIN_DIR/whispergui"
echo -e "  ${GREEN}✓ run.sh creato${NC}"

# ── 6. File .desktop ───────────────────────────────────────────────────────
## echo -e "${YELLOW}[6/6]${NC} Creazione voce menu applicazioni..."

# Usa Exec=/bin/bash esplicito: evita problemi con sh vs bash e PATH ridotto
## cat > "$DESKTOP_DIR/whispergui.desktop" << DESKEOF
## [Desktop Entry]
## Version=1.0
## Type=Application
## Name=WhisperGUI
## GenericName=Trascrittore Audio/Video
## Comment=Trascrivi file audio e video in testo con OpenAI Whisper
## Exec=/bin/bash $INSTALL_DIR/run.sh
## Icon=audio-input-microphone
## Terminal=false
## Categories=AudioVideo;Audio;Utility;
## Keywords=whisper;trascrizione;audio;video;testo;speech;sottotitoli;
## StartupNotify=true
## StartupWMClass=whisper_gui
## DESKEOF

## chmod +x "$DESKTOP_DIR/whispergui.desktop"
## update-desktop-database "$DESKTOP_DIR" 2>/dev/null || true

## echo -e "  ${GREEN}✓ Voce menu creata${NC}"

# ── Test ───────────────────────────────────────────────────────────────────
echo ""
echo -e "${YELLOW}Verifica installazione:${NC}"

bash -n "$INSTALL_DIR/run.sh" \
    && echo -e "  ${GREEN}✓ run.sh valido${NC}" \
    || echo -e "  ${RED}✗ Errore in run.sh${NC}"

python3 -m py_compile "$INSTALL_DIR/whisper_gui.py" \
    && echo -e "  ${GREEN}✓ whisper_gui.py valido${NC}" \
    || echo -e "  ${RED}✗ Errore Python in whisper_gui.py${NC}"

[ -f "$VENV_DIR/bin/whisper" ] \
    && echo -e "  ${GREEN}✓ whisper trovato: $VENV_DIR/bin/whisper${NC}" \
    || echo -e "  ${RED}✗ whisper non trovato nel venv${NC}"

[ -x "$DESKTOP_DIR/whispergui.desktop" ] \
    && echo -e "  ${GREEN}✓ .desktop eseguibile${NC}" \
    || echo -e "  ${RED}✗ .desktop non eseguibile${NC}"

# ── PATH ───────────────────────────────────────────────────────────────────
if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
    echo ""
    echo -e "${YELLOW}⚠  Per usare 'whispergui' da terminale:${NC}"
    echo -e "   echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.bashrc && source ~/.bashrc"
fi

# ── Riepilogo ──────────────────────────────────────────────────────────────
echo ""
echo -e "${GREEN}${BOLD}╔══════════════════════════════════════════╗${NC}"
echo -e "${GREEN}${BOLD}║  ✓ Installazione completata!             ║${NC}"
echo -e "${GREEN}${BOLD}╚══════════════════════════════════════════╝${NC}"
echo ""
echo -e "  ${BOLD}Da terminale:${NC}   whispergui"
## echo -e "  ${BOLD}Dal menu:${NC}       cerca 'WhisperGUI' o 'Trascrittore'"
echo -e "  ${BOLD}Installato in:${NC}  $INSTALL_DIR"
echo ""
## echo -e "  ${YELLOW}Se la voce menu non compare subito:${NC}"
## echo -e "  update-desktop-database ~/.local/share/applications"
## echo -e "  ${YELLOW}oppure fai logout e login${NC}"
echo ""
