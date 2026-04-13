#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# uninstall_whispergui.sh
# Script di disinstallazione per WhisperGUI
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

echo ""
echo -e "${CYAN}${BOLD}╔══════════════════════════════════════════╗${NC}"
echo -e "${CYAN}${BOLD}║     WhisperGUI Uninstaller               ║${NC}"
echo -e "${CYAN}${BOLD}║  Alessandro (dado70) Scapuzzi            ║${NC}"
echo -e "${CYAN}${BOLD}╚══════════════════════════════════════════╝${NC}"
echo ""

echo -e "${YELLOW}Verranno rimossi:${NC}"
echo -e "  • $INSTALL_DIR  (app + venv openai-whisper)"
echo -e "  • $BIN_DIR/whispergui"
echo -e "  • $DESKTOP_DIR/whispergui.desktop  (se presente)"
echo ""
read -rp "Confermi la disinstallazione? [s/N] " REPLY
if [[ ! "$REPLY" =~ ^[sS]$ ]]; then
    echo -e "${YELLOW}Disinstallazione annullata.${NC}"
    exit 0
fi

echo ""

# ── 1. Symlink ─────────────────────────────────────────────────────────────
if [ -L "$BIN_DIR/whispergui" ]; then
    rm "$BIN_DIR/whispergui"
    echo -e "  ${GREEN}✓ Rimosso: $BIN_DIR/whispergui${NC}"
else
    echo -e "  ${YELLOW}– Non trovato: $BIN_DIR/whispergui${NC}"
fi

# ── 2. File .desktop ───────────────────────────────────────────────────────
if [ -f "$DESKTOP_DIR/whispergui.desktop" ]; then
    rm "$DESKTOP_DIR/whispergui.desktop"
    update-desktop-database "$DESKTOP_DIR" 2>/dev/null || true
    echo -e "  ${GREEN}✓ Rimosso: $DESKTOP_DIR/whispergui.desktop${NC}"
else
    echo -e "  ${YELLOW}– Non trovato: $DESKTOP_DIR/whispergui.desktop${NC}"
fi

# ── 3. Cartella installazione (app + venv con openai-whisper) ──────────────
if [ -d "$INSTALL_DIR" ]; then
    rm -rf "$INSTALL_DIR"
    echo -e "  ${GREEN}✓ Rimosso: $INSTALL_DIR${NC}"
    echo -e "  ${GREEN}  (include il venv .spaziowhisper con openai-whisper e PyTorch)${NC}"
else
    echo -e "  ${YELLOW}– Non trovato: $INSTALL_DIR${NC}"
fi

# ── Riepilogo ──────────────────────────────────────────────────────────────
echo ""
echo -e "${GREEN}${BOLD}╔══════════════════════════════════════════╗${NC}"
echo -e "${GREEN}${BOLD}║  ✓ Disinstallazione completata!          ║${NC}"
echo -e "${GREEN}${BOLD}╚══════════════════════════════════════════╝${NC}"
echo ""
echo -e "${YELLOW}Nota:${NC} i pacchetti di sistema (python3-gi, ffmpeg) NON sono stati"
echo -e "rimossi perché potrebbero essere usati da altri programmi."
echo -e "Per rimuoverli manualmente:"
echo -e "  sudo apt remove ffmpeg python3-gi"
echo ""
