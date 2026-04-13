#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║                        WhisperGUI                               ║
║         Interfaccia grafica per OpenAI Whisper su Linux         ║
╠══════════════════════════════════════════════════════════════════╣
║  Autore   : Alessandro (dado70) Scapuzzi                        ║
║  Creato con l'assistenza di Claude AI (Anthropic)               ║
║             https://claude.ai                                    ║
║                                                                  ║
║  Licenza  : GNU General Public License v3.0 (GPL-3.0)           ║
║             https://www.gnu.org/licenses/gpl-3.0.html           ║
║                                                                  ║
║  Questo programma è software libero: puoi redistribuirlo e/o    ║
║  modificarlo secondo i termini della GNU General Public         ║
║  License come pubblicata dalla Free Software Foundation,        ║
║  versione 3 della licenza o (a tua scelta) qualsiasi versione   ║
║  successiva.                                                     ║
║                                                                  ║
║  Questo programma è distribuito nella speranza che sia utile,   ║
║  ma SENZA ALCUNA GARANZIA; senza nemmeno la garanzia implicita  ║
║  di COMMERCIABILITÀ o IDONEITÀ PER UN PARTICOLARE SCOPO.        ║
║  Vedere la GNU General Public License per maggiori dettagli.    ║
╠══════════════════════════════════════════════════════════════════╣
║  Dipendenze:                                                     ║
║    • openai-whisper  — trascrizione audio/testo                 ║
║    • ffmpeg          — estrazione audio da file video           ║
║    • PyGObject/GTK3  — interfaccia grafica                      ║
╚══════════════════════════════════════════════════════════════════╝
"""

# SPDX-License-Identifier: GPL-3.0-or-later
# Copyleft (C) 2025  Alessandro (dado70) Scapuzzi
# Creato con l'assistenza di Claude AI (Anthropic) — https://claude.ai
# Testato su Linux Mint 22 Wilma 


import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Gdk, Pango
import os
import sys
import subprocess
import threading
import shutil
from pathlib import Path

# ─── Percorso installazione e venv ────────────────────────────────────────────
INSTALL_DIR = Path(__file__).resolve().parent
DEFAULT_VENV = INSTALL_DIR / ".spaziowhisper"

def find_whisper_bin(venv_path: str = "") -> str:
    """
    Cerca il binario whisper in questo ordine:
    1. Nel venv esplicitamente indicato dall'utente
    2. Nel venv di default accanto allo script (.spaziowhisper)
    3. Nel PATH di sistema (se venv attivo da terminale)
    Restituisce il percorso completo o stringa vuota se non trovato.
    """
    candidates = []

    # 1. Venv indicato dall'utente
    if venv_path.strip():
        candidates.append(Path(venv_path.strip()) / "bin" / "whisper")

    # 2. Venv di default accanto allo script
    candidates.append(DEFAULT_VENV / "bin" / "whisper")

    # 3. PATH di sistema
    sys_whisper = shutil.which("whisper")
    if sys_whisper:
        candidates.append(Path(sys_whisper))

    for c in candidates:
        if Path(c).is_file() and os.access(c, os.X_OK):
            return str(c)
    return ""

def find_default_venv_path() -> str:
    """Suggerisce il percorso venv da mostrare nel campo UI."""
    if DEFAULT_VENV.is_dir():
        return str(DEFAULT_VENV)
    # Cerca .spaziowhisper nella home
    home_venv = Path.home() / ".spaziowhisper"
    if home_venv.is_dir():
        return str(home_venv)
    return str(DEFAULT_VENV)

# ─── Estensioni file ──────────────────────────────────────────────────────────
AUDIO_EXTS = {".mp3", ".wav", ".flac", ".m4a", ".ogg", ".opus", ".aac", ".wma"}
VIDEO_EXTS = {".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv", ".ts",
              ".m2ts", ".wmv", ".3gp", ".mpeg", ".mpg"}

def is_video_file(path: str) -> bool:
    return Path(path).suffix.lower() in VIDEO_EXTS

def find_ffmpeg() -> str:
    """Restituisce il percorso di ffmpeg o stringa vuota."""
    return shutil.which("ffmpeg") or ""


# ─── Palette colori ────────────────────────────────────────────────────────────
# GTK3 CSS: no text-transform, no letter-spacing, no opacity on pseudo-classes
CSS = b"""
* { font-family: 'Cantarell', 'Ubuntu', sans-serif; }

window {
    background-color: #0f1117;
}

.main-box {
    background-color: #0f1117;
    padding: 24px;
}

.title-label {
    color: #f8f8f2;
    font-size: 26px;
    font-weight: 800;
}

.subtitle-label {
    color: #6272a4;
    font-size: 12px;
    font-style: italic;
}

.section-label {
    color: #8be9fd;
    font-size: 11px;
    font-weight: 700;
}

.card {
    background-color: #1a1d2e;
    border-radius: 12px;
    padding: 16px;
    border: 1px solid #2a2d3e;
}

.file-entry {
    background-color: #0f1117;
    color: #f8f8f2;
    border: 1px solid #44475a;
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 13px;
}

.file-entry:focus {
    border-color: #bd93f9;
}

.browse-button {
    background-color: #44475a;
    color: #f8f8f2;
    border: none;
    border-radius: 8px;
    padding: 8px 16px;
    font-size: 12px;
    font-weight: 600;
}

.browse-button:hover {
    background-color: #6272a4;
}

.param-combo {
    background-color: #0f1117;
    color: #f8f8f2;
    border: 1px solid #44475a;
    border-radius: 8px;
}

.param-label {
    color: #a0a0b0;
    font-size: 12px;
}

.value-label {
    color: #50fa7b;
    font-size: 11px;
    font-weight: 700;
}

.start-button {
    background-color: #bd93f9;
    color: #0f1117;
    border: none;
    border-radius: 10px;
    padding: 12px 32px;
    font-size: 14px;
    font-weight: 800;
}

.start-button:hover {
    background-color: #cfa8ff;
}

.start-button:disabled {
    background-color: #44475a;
    color: #666880;
}

.stop-button {
    background-color: #ff5555;
    color: #f8f8f2;
    border: none;
    border-radius: 10px;
    padding: 12px 32px;
    font-size: 14px;
    font-weight: 700;
}

.stop-button:hover {
    background-color: #ff6e6e;
}

.stop-button:disabled {
    background-color: #44475a;
    color: #666880;
}

.progress-bar trough {
    background-color: #2a2d3e;
    border-radius: 6px;
    min-height: 10px;
}

.progress-bar progress {
    background-color: #bd93f9;
    border-radius: 6px;
}

.log-view {
    background-color: #0a0c12;
    color: #50fa7b;
    font-family: 'Ubuntu Mono', 'Fira Mono', monospace;
    font-size: 11px;
    border-radius: 8px;
    padding: 8px;
}

.status-label {
    color: #6272a4;
    font-size: 12px;
    font-style: italic;
}

.status-running {
    color: #f1fa8c;
    font-weight: 700;
}

.status-done {
    color: #50fa7b;
    font-weight: 700;
}

.status-error {
    color: #ff5555;
    font-weight: 700;
}

.separator-line {
    background-color: #2a2d3e;
    min-height: 1px;
}

.info-chip {
    background-color: #2a2d3e;
    color: #6272a4;
    border-radius: 20px;
    padding: 3px 10px;
    font-size: 10px;
}

.warn-chip {
    background-color: #3a2a0e;
    color: #f1fa8c;
    border-radius: 20px;
    padding: 3px 10px;
    font-size: 10px;
}
"""

MODELS = {
    "tiny   (~75MB)  – Velocissimo, qualità base": "tiny",
    "base   (~145MB) – Rapido, qualità discreta": "base",
    "small  (~465MB) – ⭐ Miglior compromesso": "small",
    "medium (~1.5GB) – Alta qualità, lento": "medium",
    "large  (~3.1GB) – Massima qualità, molto lento": "large",
}

LANGUAGES = {
    "Italiano (it)": "it",
    "Inglese (en)": "en",
    "Francese (fr)": "fr",
    "Tedesco (de)": "de",
    "Spagnolo (es)": "es",
    "Portoghese (pt)": "pt",
    "Russo (ru)": "ru",
    "Arabo (ar)": "ar",
    "Cinese (zh)": "zh",
    "Giapponese (ja)": "ja",
    "Rilevazione automatica": "auto",
}

OUTPUT_FORMATS = {
    "txt  – Solo testo": "txt",
    "srt  – Sottotitoli con timestamp": "srt",
    "vtt  – Sottotitoli WebVTT": "vtt",
    "json – Dati strutturati completi": "json",
    "tsv  – Tabulare con timestamp": "tsv",
}

TASKS = {
    "Trascrivi (mantieni lingua originale)": "transcribe",
    "Traduci in inglese": "translate",
}

BEAM_SIZES = {
    "1 – Più veloce (consigliato CPU)": "1",
    "3 – Bilanciato": "3",
    "5 – Più preciso, più lento": "5",
}


class WhisperGUI(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="WhisperGUI")
        self.process = None
        self.is_running = False
        self._setup_css()
        self._build_ui()
        self.set_default_size(780, 780)
        self.set_resizable(True)
        self.set_position(Gtk.WindowPosition.CENTER)

    def _setup_css(self):
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def _build_ui(self):
        # Scrollable main container
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.add(scroll)

        main = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        main.get_style_context().add_class("main-box")
        scroll.add(main)

        # ── Header ──────────────────────────────────────────────────────
        header_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        
        title_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        
        icon_label = Gtk.Label(label="🎙")
        icon_label.set_markup('<span size="28000">🎙</span>')
        title_row.pack_start(icon_label, False, False, 0)
        
        title_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        title = Gtk.Label(label="WhisperGUI")
        title.get_style_context().add_class("title-label")
        title.set_halign(Gtk.Align.START)
        
        subtitle = Gtk.Label(label="Trascrizione audio powered by OpenAI Whisper")
        subtitle.get_style_context().add_class("subtitle-label")
        subtitle.set_halign(Gtk.Align.START)
        
        title_col.pack_start(title, False, False, 0)
        title_col.pack_start(subtitle, False, False, 0)
        title_row.pack_start(title_col, True, True, 0)
        
        # CPU info chip
        cpu_chip = Gtk.Label(label="⚙ CPU Mode (no GPU)")
        cpu_chip.get_style_context().add_class("warn-chip")
        cpu_chip.set_valign(Gtk.Align.CENTER)
        title_row.pack_end(cpu_chip, False, False, 0)
        
        header_box.pack_start(title_row, False, False, 0)
        main.pack_start(header_box, False, False, 0)

        # Separator
        sep = Gtk.Separator()
        sep.get_style_context().add_class("separator-line")
        main.pack_start(sep, False, False, 4)

        # ── File Input ──────────────────────────────────────────────────
        in_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        in_card.get_style_context().add_class("card")

        in_sec_label = Gtk.Label(label="FILE AUDIO O VIDEO IN INPUT")
        in_sec_label.get_style_context().add_class("section-label")
        in_sec_label.set_halign(Gtk.Align.START)
        in_card.pack_start(in_sec_label, False, False, 0)

        in_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.input_entry = Gtk.Entry()
        self.input_entry.set_placeholder_text(
            "Seleziona un file audio (mp3, wav, flac…) o video (mp4, mkv, avi…)")
        self.input_entry.get_style_context().add_class("file-entry")
        self.input_entry.set_hexpand(True)

        in_btn = Gtk.Button(label="📂  Sfoglia")
        in_btn.get_style_context().add_class("browse-button")
        in_btn.connect("clicked", self._on_select_input)

        in_row.pack_start(self.input_entry, True, True, 0)
        in_row.pack_start(in_btn, False, False, 0)
        in_card.pack_start(in_row, False, False, 0)

        # Badge tipo file (nascosto finché non si sceglie un file)
        self.file_type_label = Gtk.Label(label="")
        self.file_type_label.set_halign(Gtk.Align.START)
        in_card.pack_start(self.file_type_label, False, False, 0)

        self.input_entry.connect("changed", self._on_input_changed)
        main.pack_start(in_card, False, False, 0)

        # ── Output ──────────────────────────────────────────────────────
        out_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        out_card.get_style_context().add_class("card")
        
        out_sec_label = Gtk.Label(label="CARTELLA DI OUTPUT")
        out_sec_label.get_style_context().add_class("section-label")
        out_sec_label.set_halign(Gtk.Align.START)
        out_card.pack_start(out_sec_label, False, False, 0)
        
        out_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.output_entry = Gtk.Entry()
        self.output_entry.set_placeholder_text("Cartella dove salvare il file trascritto")
        self.output_entry.get_style_context().add_class("file-entry")
        self.output_entry.set_hexpand(True)
        self.output_entry.set_text(str(Path.home()))
        
        out_btn = Gtk.Button(label="📁  Scegli")
        out_btn.get_style_context().add_class("browse-button")
        out_btn.connect("clicked", self._on_select_output)
        
        out_row.pack_start(self.output_entry, True, True, 0)
        out_row.pack_start(out_btn, False, False, 0)
        out_card.pack_start(out_row, False, False, 0)
        main.pack_start(out_card, False, False, 0)

        # ── Percorso venv ────────────────────────────────────────────────
        venv_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        venv_card.get_style_context().add_class("card")

        venv_sec_label = Gtk.Label(label="AMBIENTE VIRTUALE PYTHON (venv)")
        venv_sec_label.get_style_context().add_class("section-label")
        venv_sec_label.set_halign(Gtk.Align.START)
        venv_card.pack_start(venv_sec_label, False, False, 0)

        venv_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.venv_entry = Gtk.Entry()
        self.venv_entry.set_placeholder_text("Percorso cartella venv (es. /home/utente/.spaziowhisper)")
        self.venv_entry.get_style_context().add_class("file-entry")
        self.venv_entry.set_hexpand(True)
        self.venv_entry.set_text(find_default_venv_path())

        venv_btn = Gtk.Button(label="📂  Sfoglia")
        venv_btn.get_style_context().add_class("browse-button")
        venv_btn.connect("clicked", self._on_select_venv)

        venv_row.pack_start(self.venv_entry, True, True, 0)
        venv_row.pack_start(venv_btn, False, False, 0)
        venv_card.pack_start(venv_row, False, False, 0)

        # Stato rilevamento whisper
        self.venv_status_label = Gtk.Label(label="")
        self.venv_status_label.get_style_context().add_class("param-label")
        self.venv_status_label.set_halign(Gtk.Align.START)
        venv_card.pack_start(self.venv_status_label, False, False, 0)

        self.venv_entry.connect("changed", self._update_venv_status)
        main.pack_start(venv_card, False, False, 0)

        # ── Parametri ───────────────────────────────────────────────────
        params_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        params_card.get_style_context().add_class("card")
        
        params_sec_label = Gtk.Label(label="PARAMETRI DI CONFIGURAZIONE")
        params_sec_label.get_style_context().add_class("section-label")
        params_sec_label.set_halign(Gtk.Align.START)
        params_card.pack_start(params_sec_label, False, False, 0)

        grid = Gtk.Grid()
        grid.set_column_spacing(16)
        grid.set_row_spacing(12)
        params_card.pack_start(grid, False, True, 0)

        # Modello
        grid.attach(self._make_param_label("Modello Whisper"), 0, 0, 1, 1)
        self.model_combo = self._make_combo(list(MODELS.keys()), 2)
        grid.attach(self.model_combo, 1, 0, 1, 1)
        
        model_hint = Gtk.Label(label="⭐ small = miglior bilanciamento per CPU Intel")
        model_hint.get_style_context().add_class("value-label")
        model_hint.set_halign(Gtk.Align.START)
        grid.attach(model_hint, 2, 0, 1, 1)

        # Lingua
        grid.attach(self._make_param_label("Lingua audio"), 0, 1, 1, 1)
        self.lang_combo = self._make_combo(list(LANGUAGES.keys()), 0)
        grid.attach(self.lang_combo, 1, 1, 1, 1)
        
        lang_hint = Gtk.Label(label="Specifica la lingua per velocizzare (evita auto-detect)")
        lang_hint.get_style_context().add_class("info-chip")
        lang_hint.set_halign(Gtk.Align.START)
        grid.attach(lang_hint, 2, 1, 1, 1)

        # Formato output
        grid.attach(self._make_param_label("Formato output"), 0, 2, 1, 1)
        self.fmt_combo = self._make_combo(list(OUTPUT_FORMATS.keys()), 0)
        grid.attach(self.fmt_combo, 1, 2, 1, 1)

        # Task
        grid.attach(self._make_param_label("Operazione"), 0, 3, 1, 1)
        self.task_combo = self._make_combo(list(TASKS.keys()), 0)
        grid.attach(self.task_combo, 1, 3, 1, 1)

        # Beam size
        grid.attach(self._make_param_label("Beam size"), 0, 4, 1, 1)
        self.beam_combo = self._make_combo(list(BEAM_SIZES.keys()), 0)
        grid.attach(self.beam_combo, 1, 4, 1, 1)
        
        beam_hint = Gtk.Label(label="Beam=1 raddoppia la velocità su CPU con poca perdita")
        beam_hint.get_style_context().add_class("info-chip")
        beam_hint.set_halign(Gtk.Align.START)
        grid.attach(beam_hint, 2, 4, 1, 1)

        # Checkboxes row
        checks_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=24)
        
        self.condition_check = Gtk.CheckButton(label="Condiziona sul testo precedente")
        self.condition_check.set_active(True)
        self.condition_check.get_style_context().add_class("param-label")
        checks_row.pack_start(self.condition_check, False, False, 0)
        
        self.verbose_check = Gtk.CheckButton(label="Output verboso nel log")
        self.verbose_check.set_active(True)
        self.verbose_check.get_style_context().add_class("param-label")
        checks_row.pack_start(self.verbose_check, False, False, 0)
        
        params_card.pack_start(checks_row, False, False, 0)
        
        # Comando preview
        cmd_label = Gtk.Label(label="ANTEPRIMA COMANDO")
        cmd_label.get_style_context().add_class("section-label")
        cmd_label.set_halign(Gtk.Align.START)
        params_card.pack_start(cmd_label, False, False, 0)
        
        self.cmd_preview = Gtk.Label(label="")
        self.cmd_preview.set_line_wrap(True)
        self.cmd_preview.set_line_wrap_mode(Pango.WrapMode.CHAR)
        self.cmd_preview.get_style_context().add_class("log-view")
        self.cmd_preview.set_halign(Gtk.Align.FILL)
        self.cmd_preview.set_selectable(True)
        self.cmd_preview.set_xalign(0)
        self.cmd_preview.set_margin_top(4)
        self.cmd_preview.set_margin_bottom(4)
        self.cmd_preview.set_margin_start(8)
        self.cmd_preview.set_margin_end(8)
        params_card.pack_start(self.cmd_preview, False, False, 0)
        
        main.pack_start(params_card, False, False, 0)

        # Collega aggiornamento preview
        for combo in [self.model_combo, self.lang_combo, self.fmt_combo, 
                      self.task_combo, self.beam_combo]:
            combo.connect("changed", self._update_cmd_preview)
        self.input_entry.connect("changed", self._update_cmd_preview)
        self.output_entry.connect("changed", self._update_cmd_preview)
        self.condition_check.connect("toggled", self._update_cmd_preview)
        self.verbose_check.connect("toggled", self._update_cmd_preview)

        # ── Controlli avvio ─────────────────────────────────────────────
        ctrl_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        ctrl_card.get_style_context().add_class("card")

        buttons_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        buttons_row.set_halign(Gtk.Align.CENTER)

        self.start_btn = Gtk.Button(label="▶  Avvia Trascrizione")
        self.start_btn.get_style_context().add_class("start-button")
        self.start_btn.connect("clicked", self._on_start)
        self.start_btn.set_size_request(220, 44)
        
        self.stop_btn = Gtk.Button(label="⏹  Interrompi")
        self.stop_btn.get_style_context().add_class("stop-button")
        self.stop_btn.connect("clicked", self._on_stop)
        self.stop_btn.set_sensitive(False)
        self.stop_btn.set_size_request(160, 44)
        
        buttons_row.pack_start(self.start_btn, False, False, 0)
        buttons_row.pack_start(self.stop_btn, False, False, 0)
        ctrl_card.pack_start(buttons_row, False, False, 0)

        # Progress
        progress_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        
        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.get_style_context().add_class("progress-bar")
        self.progress_bar.set_show_text(False)
        self.progress_bar.set_fraction(0.0)
        progress_box.pack_start(self.progress_bar, False, False, 0)
        
        self.status_label = Gtk.Label(label="In attesa di un file audio...")
        self.status_label.get_style_context().add_class("status-label")
        self.status_label.set_halign(Gtk.Align.CENTER)
        progress_box.pack_start(self.status_label, False, False, 0)
        
        ctrl_card.pack_start(progress_box, False, False, 0)
        main.pack_start(ctrl_card, False, False, 0)

        # ── Log ─────────────────────────────────────────────────────────
        log_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        log_card.get_style_context().add_class("card")
        
        log_header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        log_sec_label = Gtk.Label(label="LOG OUTPUT")
        log_sec_label.get_style_context().add_class("section-label")
        log_sec_label.set_halign(Gtk.Align.START)
        log_header.pack_start(log_sec_label, True, True, 0)
        
        clear_btn = Gtk.Button(label="🗑  Pulisci")
        clear_btn.get_style_context().add_class("browse-button")
        clear_btn.connect("clicked", self._clear_log)
        log_header.pack_end(clear_btn, False, False, 0)
        log_card.pack_start(log_header, False, False, 0)
        
        scroll_log = Gtk.ScrolledWindow()
        scroll_log.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.ALWAYS)
        scroll_log.set_size_request(-1, 180)
        
        self.log_buffer = Gtk.TextBuffer()
        self.log_view = Gtk.TextView(buffer=self.log_buffer)
        self.log_view.get_style_context().add_class("log-view")
        self.log_view.set_editable(False)
        self.log_view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.log_view.set_monospace(True)
        
        scroll_log.add(self.log_view)
        log_card.pack_start(scroll_log, True, True, 0)
        main.pack_start(log_card, True, True, 0)

        # Footer padding
        footer = Gtk.Label(label="")
        footer.set_size_request(-1, 8)
        main.pack_start(footer, False, False, 0)

        self._update_cmd_preview()
        self._update_venv_status()  # ora tutti i widget esistono
        self._append_log("WhisperGUI avviato. Seleziona un file audio per iniziare.\n")

    def _make_param_label(self, text):
        label = Gtk.Label(label=text)
        label.get_style_context().add_class("param-label")
        label.set_halign(Gtk.Align.END)
        label.set_valign(Gtk.Align.CENTER)
        label.set_margin_end(4)
        return label

    def _make_combo(self, items, active_idx):
        combo = Gtk.ComboBoxText()
        for item in items:
            combo.append_text(item)
        combo.set_active(active_idx)
        return combo

    def _get_model(self):
        return list(MODELS.values())[self.model_combo.get_active()]

    def _get_lang(self):
        return list(LANGUAGES.values())[self.lang_combo.get_active()]

    def _get_fmt(self):
        return list(OUTPUT_FORMATS.values())[self.fmt_combo.get_active()]

    def _get_task(self):
        return list(TASKS.values())[self.task_combo.get_active()]

    def _get_beam(self):
        return list(BEAM_SIZES.values())[self.beam_combo.get_active()]

    def _get_whisper_bin(self) -> str:
        """Restituisce il percorso del binario whisper dal venv configurato."""
        venv_path = self.venv_entry.get_text().strip() if hasattr(self, 'venv_entry') else ""
        return find_whisper_bin(venv_path)

    def _build_command(self, audio_file: str = ""):
        """Costruisce il comando whisper. audio_file sovrascrive input_entry (usato dopo estrazione video)."""
        input_file = audio_file or self.input_entry.get_text().strip() or "audio.mp3"
        output_dir = self.output_entry.get_text().strip()
        lang = self._get_lang()

        whisper_bin = self._get_whisper_bin() or "whisper"  # fallback per preview

        cmd = [whisper_bin, input_file,
               "--model", self._get_model(),
               "--device", "cpu",
               "--fp16", "False",
               "--output_format", self._get_fmt(),
               "--output_dir", output_dir or str(Path.home()),
               "--task", self._get_task(),
               "--beam_size", self._get_beam()]

        if lang != "auto":
            cmd += ["--language", lang]

        if self.condition_check.get_active():
            cmd += ["--condition_on_previous_text", "True"]

        if self.verbose_check.get_active():
            cmd += ["--verbose", "True"]

        return cmd

    def _update_cmd_preview(self, *args):
        cmd = self._build_command()
        self.cmd_preview.set_text("$ " + " ".join(cmd))

    def _append_log(self, text):
        end_iter = self.log_buffer.get_end_iter()
        self.log_buffer.insert(end_iter, text)
        # Auto-scroll
        mark = self.log_buffer.get_mark("insert")
        if mark:
            self.log_view.scroll_mark_onscreen(mark)

    def _clear_log(self, *args):
        self.log_buffer.set_text("")

    def _set_status(self, text, style="normal"):
        self.status_label.set_text(text)
        ctx = self.status_label.get_style_context()
        for c in ["status-label", "status-running", "status-done", "status-error"]:
            ctx.remove_class(c)
        if style == "running":
            ctx.add_class("status-running")
        elif style == "done":
            ctx.add_class("status-done")
        elif style == "error":
            ctx.add_class("status-error")
        else:
            ctx.add_class("status-label")

    def _on_select_input(self, *args):
        dialog = Gtk.FileChooserDialog(
            title="Seleziona file audio o video",
            parent=self,
            action=Gtk.FileChooserAction.OPEN
        )
        dialog.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
                           Gtk.STOCK_OPEN, Gtk.ResponseType.OK)

        # Filtro: tutti i file supportati
        f_all = Gtk.FileFilter()
        f_all.set_name("Audio e Video supportati")
        for ext in sorted(AUDIO_EXTS | VIDEO_EXTS):
            f_all.add_pattern(f"*{ext}")
            f_all.add_pattern(f"*{ext.upper()}")
        dialog.add_filter(f_all)

        # Filtro solo audio
        f_audio = Gtk.FileFilter()
        f_audio.set_name("Solo file audio")
        for ext in sorted(AUDIO_EXTS):
            f_audio.add_pattern(f"*{ext}")
            f_audio.add_pattern(f"*{ext.upper()}")
        dialog.add_filter(f_audio)

        # Filtro solo video
        f_video = Gtk.FileFilter()
        f_video.set_name("Solo file video")
        for ext in sorted(VIDEO_EXTS):
            f_video.add_pattern(f"*{ext}")
            f_video.add_pattern(f"*{ext.upper()}")
        dialog.add_filter(f_video)

        # Tutti i file
        f_any = Gtk.FileFilter()
        f_any.set_name("Tutti i file")
        f_any.add_pattern("*")
        dialog.add_filter(f_any)

        if dialog.run() == Gtk.ResponseType.OK:
            path = dialog.get_filename()
            self.input_entry.set_text(path)
            if not self.output_entry.get_text().strip() or \
               self.output_entry.get_text().strip() == str(Path.home()):
                self.output_entry.set_text(str(Path(path).parent))
        dialog.destroy()

    def _on_input_changed(self, *args):
        """Aggiorna il badge tipo file quando cambia il percorso input."""
        path = self.input_entry.get_text().strip()
        if not path:
            self.file_type_label.set_text("")
            return
        if is_video_file(path):
            ffmpeg = find_ffmpeg()
            if ffmpeg:
                self.file_type_label.set_markup(
                    '🎬  <span foreground="#f1fa8c">File VIDEO rilevato — '
                    'l\'audio verrà estratto automaticamente con ffmpeg prima della trascrizione</span>'
                )
            else:
                self.file_type_label.set_markup(
                    '🎬  <span foreground="#ff5555">File VIDEO rilevato — '
                    'ma ffmpeg non è installato! (sudo apt install ffmpeg)</span>'
                )
        elif Path(path).suffix.lower() in AUDIO_EXTS:
            self.file_type_label.set_markup(
                '🎵  <span foreground="#50fa7b">File AUDIO rilevato — pronto per la trascrizione</span>'
            )
        else:
            self.file_type_label.set_markup(
                '❓  <span foreground="#6272a4">Formato non riconosciuto — '
                'whisper proverà comunque a elaborarlo</span>'
            )
        self._update_cmd_preview()

    def _on_select_output(self, *args):
        dialog = Gtk.FileChooserDialog(
            title="Seleziona cartella di output",
            parent=self,
            action=Gtk.FileChooserAction.SELECT_FOLDER
        )
        dialog.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
                           Gtk.STOCK_OPEN, Gtk.ResponseType.OK)
        
        if dialog.run() == Gtk.ResponseType.OK:
            self.output_entry.set_text(dialog.get_filename())
        dialog.destroy()

    def _on_select_venv(self, *args):
        dialog = Gtk.FileChooserDialog(
            title="Seleziona cartella venv (.spaziowhisper)",
            parent=self,
            action=Gtk.FileChooserAction.SELECT_FOLDER
        )
        dialog.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
                           Gtk.STOCK_OPEN, Gtk.ResponseType.OK)
        # Parti dalla directory corrente del venv se esiste
        current = self.venv_entry.get_text().strip()
        if current and Path(current).parent.exists():
            dialog.set_current_folder(str(Path(current).parent))
        if dialog.run() == Gtk.ResponseType.OK:
            self.venv_entry.set_text(dialog.get_filename())
        dialog.destroy()

    def _update_venv_status(self, *args):
        """Aggiorna l'etichetta di stato mostrando se whisper è trovato nel venv."""
        if not hasattr(self, 'venv_entry') or not hasattr(self, 'venv_status_label'):
            return
        venv_path = self.venv_entry.get_text().strip()
        whisper_bin = find_whisper_bin(venv_path)
        if whisper_bin:
            self.venv_status_label.set_markup(
                f'<span foreground="#50fa7b">✓  whisper trovato: {whisper_bin}</span>'
            )
        else:
            self.venv_status_label.set_markup(
                '<span foreground="#ff5555">✗  whisper non trovato nel percorso indicato</span>'
            )
        # Aggiorna preview solo se i combo sono già stati creati
        if hasattr(self, 'lang_combo'):
            self._update_cmd_preview()

    def _on_start(self, *args):
        input_file = self.input_entry.get_text().strip()
        output_dir = self.output_entry.get_text().strip()

        if not input_file:
            self._show_error("Nessun file selezionato!")
            return
        if not os.path.isfile(input_file):
            self._show_error(f"File non trovato:\n{input_file}")
            return
        if not output_dir:
            self._show_error("Seleziona una cartella di output!")
            return

        whisper_bin = self._get_whisper_bin()
        if not whisper_bin:
            venv_path = self.venv_entry.get_text().strip()
            self._show_error(
                "Binario 'whisper' non trovato!\n\n"
                f"Percorso venv cercato:\n  {venv_path}\n\n"
                "Soluzioni:\n"
                "1. Verifica che il campo 'Ambiente virtuale' punti alla cartella corretta\n"
                "   (deve contenere bin/whisper)\n\n"
                "2. Oppure installa whisper nel venv da terminale:\n"
                f"   cd {Path(venv_path).parent if venv_path else '~'}\n"
                "   python3 -m venv .spaziowhisper\n"
                "   source .spaziowhisper/bin/activate\n"
                "   pip install openai-whisper"
            )
            return

        # Controlla ffmpeg se il file è un video
        if is_video_file(input_file) and not find_ffmpeg():
            self._show_error(
                "Il file selezionato è un video ma ffmpeg non è installato.\n\n"
                "Installa ffmpeg con:\n"
                "  sudo apt install ffmpeg"
            )
            return

        self.is_running = True
        self.start_btn.set_sensitive(False)
        self.stop_btn.set_sensitive(True)
        self.progress_bar.set_fraction(0.0)

        # Avvia il thread: estrazione (se video) + trascrizione
        thread = threading.Thread(
            target=self._run_pipeline,
            args=(input_file, output_dir),
            daemon=True
        )
        thread.start()
        GLib.timeout_add(200, self._pulse_progress)

    def _run_pipeline(self, input_file: str, output_dir: str):
        """Pipeline completa: eventuale estrazione audio + trascrizione whisper."""
        import tempfile

        audio_file = input_file
        tmp_audio_path = None  # file temporaneo da cancellare alla fine

        try:
            # ── Step 1: estrazione audio da video ────────────────────────
            if is_video_file(input_file):
                GLib.idle_add(self._set_status, "🎬  Estrazione audio dal video...", "running")
                GLib.idle_add(self._append_log,
                    f"\n{'='*60}\n"
                    f"STEP 1/2 — Estrazione audio dal video\n"
                    f"Sorgente: {input_file}\n"
                    f"{'='*60}\n\n"
                )

                # File temporaneo nella stessa cartella di output
                stem = Path(input_file).stem
                tmp_audio_path = os.path.join(output_dir, f"_tmp_{stem}_audio.mp3")

                cmd_ffmpeg = [
                    find_ffmpeg(),
                    "-y",               # sovrascrivi senza chiedere
                    "-i", input_file,
                    "-vn",              # no video
                    "-acodec", "libmp3lame",
                    "-q:a", "2",        # qualità VBR alta
                    "-ar", "16000",     # 16kHz ottimale per whisper
                    "-ac", "1",         # mono
                    tmp_audio_path
                ]

                GLib.idle_add(self._append_log, f"$ {' '.join(cmd_ffmpeg)}\n\n")

                self.process = subprocess.Popen(
                    cmd_ffmpeg,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )
                for line in self.process.stdout:
                    GLib.idle_add(self._append_log, line)

                self.process.wait()
                if self.process.returncode != 0:
                    GLib.idle_add(self._on_error,
                        "Estrazione audio fallita (ffmpeg ha restituito errore).\n"
                        "Controlla il log per i dettagli.")
                    return

                if not self.is_running:   # utente ha premuto Stop
                    return

                audio_file = tmp_audio_path
                GLib.idle_add(self._append_log,
                    f"\n✓ Audio estratto: {tmp_audio_path}\n")

            # ── Step 2: trascrizione Whisper ─────────────────────────────
            step_label = "STEP 2/2" if is_video_file(input_file) else "STEP 1/1"
            GLib.idle_add(self._set_status, "⟳  Trascrizione in corso...", "running")
            GLib.idle_add(self._append_log,
                f"\n{'='*60}\n"
                f"{step_label} — Trascrizione Whisper\n"
                f"{'='*60}\n\n"
            )

            cmd_whisper = self._build_command(audio_file=audio_file)
            GLib.idle_add(self._append_log, f"$ {' '.join(cmd_whisper)}\n\n")

            self.process = subprocess.Popen(
                cmd_whisper,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            for line in self.process.stdout:
                GLib.idle_add(self._append_log, line)
                if "%" in line:
                    try:
                        pct_str = [t for t in line.split() if "%" in t][0]
                        pct = float(pct_str.replace("%", "").replace("|", ""))
                        GLib.idle_add(self.progress_bar.set_fraction, pct / 100.0)
                    except Exception:
                        pass

            self.process.wait()
            rc = self.process.returncode

            if rc == 0:
                GLib.idle_add(self._on_success)
            elif self.is_running:
                GLib.idle_add(self._on_error,
                    f"Whisper terminato con errore (codice {rc}).\n"
                    "Controlla il log per i dettagli.")

        except Exception as e:
            GLib.idle_add(self._on_error, str(e))

        finally:
            # Cancella file audio temporaneo
            if tmp_audio_path and os.path.isfile(tmp_audio_path):
                try:
                    os.remove(tmp_audio_path)
                    GLib.idle_add(self._append_log,
                        f"\n🗑  File audio temporaneo eliminato: {tmp_audio_path}\n")
                except OSError:
                    pass



    def _pulse_progress(self):
        if self.is_running and self.progress_bar.get_fraction() < 0.05:
            self.progress_bar.pulse()
            return True
        return False

    def _on_success(self):
        self.is_running = False
        self.progress_bar.set_fraction(1.0)
        self._set_status("✓  Trascrizione completata con successo!", "done")
        self.start_btn.set_sensitive(True)
        self.stop_btn.set_sensitive(False)
        self._append_log("\n✓ COMPLETATO! File salvato in: " + self.output_entry.get_text() + "\n")
        
        dialog = Gtk.MessageDialog(
            transient_for=self,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text="Trascrizione completata!"
        )
        dialog.format_secondary_text(
            f"Il file è stato salvato in:\n{self.output_entry.get_text()}"
        )
        dialog.run()
        dialog.destroy()

    def _on_error(self, msg):
        self.is_running = False
        self._set_status("✗  Errore durante la trascrizione", "error")
        self.start_btn.set_sensitive(True)
        self.stop_btn.set_sensitive(False)
        self._append_log(f"\n✗ ERRORE: {msg}\n")

    def _on_stop(self, *args):
        if self.process and self.is_running:
            self.is_running = False
            self.process.terminate()
            try:
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.kill()

            self.start_btn.set_sensitive(True)
            self.stop_btn.set_sensitive(False)
            self.progress_bar.set_fraction(0.0)
            self._set_status("⏹  Elaborazione interrotta dall'utente", "error")
            self._append_log("\n⏹ Processo interrotto dall'utente.\n")

    def _show_error(self, msg):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            message_type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.OK,
            text="Errore"
        )
        dialog.format_secondary_text(msg)
        dialog.run()
        dialog.destroy()


class WhisperApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="com.whispergui.app")

    def do_activate(self):
        win = WhisperGUI(self)
        win.show_all()


def main():
    app = WhisperApp()
    app.run(sys.argv)


if __name__ == "__main__":
    main()
