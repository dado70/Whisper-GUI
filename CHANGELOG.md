# Changelog

Tutte le modifiche significative a questo progetto sono documentate in questo file.

---

## [1.0.2] - 2026-04-13

### Fix

- Launcher `.deb`: al primo avvio apre automaticamente un terminale per l'installazione di openai-whisper e PyTorch CPU, risolvendo il problema di avvio silenzioso dal menu di Cinnamon

---

## [1.0.1] - 2026-04-13

### Fix

- `install_whispergui.sh`: `run.sh` ora usa `/usr/bin/python3` (python3 di sistema) invece del python3 del venv, risolvendo il `ModuleNotFoundError: No module named 'gi'` (PyGObject è un pacchetto di sistema, non installabile nel venv)

---

## [1.0.0] - 2025-02-20

### Prima versione pubblica

- Interfaccia grafica GTK3 per OpenAI Whisper
- Supporto file audio: mp3, wav, flac, m4a, ogg, opus, aac, wma
- Supporto file video: mp4, mkv, avi, mov, webm, flv, ts, m2ts, wmv, 3gp, mpeg, mpg
- Estrazione automatica audio da video tramite ffmpeg
- Scelta modello Whisper (tiny, base, small, medium, large)
- Selezione lingua o rilevamento automatico (11 lingue supportate)
- Formati di output: txt, srt, vtt, json, tsv
- Supporto trascrizione e traduzione in inglese
- Regolazione beam size
- Anteprima comando in tempo reale
- Log output con auto-scroll
- Rilevamento automatico del venv `.spaziowhisper`
- Script di installazione automatica (`install_whispergui.sh`)
- Modalità CPU (nessuna GPU richiesta)
- Testato su Linux Mint 22 Wilma
