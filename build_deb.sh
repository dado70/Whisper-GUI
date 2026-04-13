#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# build_deb.sh — Genera il pacchetto .deb di WhisperGUI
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

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VERSION=$(grep '^Version:' "$SCRIPT_DIR/packaging/DEBIAN/control" | awk '{print $2}')
PKG_NAME="whispergui_${VERSION}_all"
BUILD_DIR="/tmp/${PKG_NAME}"

echo ""
echo -e "${CYAN}${BOLD}╔══════════════════════════════════════════╗${NC}"
echo -e "${CYAN}${BOLD}║     WhisperGUI — Build .deb              ║${NC}"
echo -e "${CYAN}${BOLD}╚══════════════════════════════════════════╝${NC}"
echo ""
echo -e "  Versione : ${BOLD}${VERSION}${NC}"
echo -e "  Output   : ${BOLD}${SCRIPT_DIR}/${PKG_NAME}.deb${NC}"
echo ""

# ── Pulizia build precedente ───────────────────────────────────────────────
rm -rf "$BUILD_DIR"

# ── Copia struttura packaging ──────────────────────────────────────────────
echo -e "${YELLOW}[1/4]${NC} Copio struttura packaging..."
cp -r "$SCRIPT_DIR/packaging/" "$BUILD_DIR/"

# ── Copia whisper_gui.py ───────────────────────────────────────────────────
echo -e "${YELLOW}[2/4]${NC} Copio whisper_gui.py..."
cp "$SCRIPT_DIR/whisper_gui.py" "$BUILD_DIR/usr/share/whispergui/whisper_gui.py"

# ── Permessi ───────────────────────────────────────────────────────────────
echo -e "${YELLOW}[3/4]${NC} Imposto permessi..."
chmod 755 "$BUILD_DIR/DEBIAN/postinst"
chmod 755 "$BUILD_DIR/DEBIAN/prerm"
chmod 755 "$BUILD_DIR/usr/bin/whispergui"
chmod 644 "$BUILD_DIR/usr/share/whispergui/whisper_gui.py"
chmod 644 "$BUILD_DIR/usr/share/applications/whispergui.desktop"

# ── Build .deb ─────────────────────────────────────────────────────────────
echo -e "${YELLOW}[4/4]${NC} Costruisco il pacchetto .deb..."
dpkg-deb --build --root-owner-group "$BUILD_DIR" "$SCRIPT_DIR/${PKG_NAME}.deb"

# ── Risultato ──────────────────────────────────────────────────────────────
echo ""
echo -e "${GREEN}${BOLD}╔══════════════════════════════════════════╗${NC}"
echo -e "${GREEN}${BOLD}║  ✓ Pacchetto creato con successo!        ║${NC}"
echo -e "${GREEN}${BOLD}╚══════════════════════════════════════════╝${NC}"
echo ""
echo -e "  File: ${BOLD}${SCRIPT_DIR}/${PKG_NAME}.deb${NC}"
echo ""
echo -e "  Per installare:"
echo -e "  ${BOLD}sudo apt install ./${PKG_NAME}.deb${NC}"
echo ""
echo -e "  Per disinstallare:"
echo -e "  ${BOLD}sudo apt remove whispergui${NC}"
echo ""

# Pulizia directory temporanea
rm -rf "$BUILD_DIR"
