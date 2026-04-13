# WhisperGUI

**Interfaccia grafica per OpenAI Whisper su Linux**

WhisperGUI è un'applicazione desktop che permette di trascrivere file audio e video in testo utilizzando [OpenAI Whisper](https://github.com/openai/whisper), senza dover usare il terminale.

Creato da **Alessandro (dado70) Scapuzzi** con l'assistenza di [Claude AI](https://claude.ai) (Anthropic).

---

## Funzionalità

- Trascrizione di file **audio** (mp3, wav, flac, m4a, ogg, opus, aac, wma)
- Trascrizione di file **video** (mp4, mkv, avi, mov, webm, flv, ts, ecc.) con estrazione automatica dell'audio via ffmpeg
- Scelta del **modello** Whisper (tiny → large)
- Selezione della **lingua** audio o rilevamento automatico
- Formati di output: **txt, srt, vtt, json, tsv**
- Supporto **traduzione** in inglese
- Regolazione del **beam size** per bilanciare velocità e qualità
- Anteprima del comando generato
- Log in tempo reale dell'elaborazione
- Funziona interamente in **modalità CPU** (nessuna GPU richiesta)

---

## Requisiti di sistema

- Linux (testato su Linux Mint 22 Wilma / Ubuntu)
- Python 3.8+
- GTK 3 (PyGObject)
- ffmpeg
- openai-whisper (installato automaticamente nel venv)

---

## Installazione

```bash
git clone https://github.com/dado70/Whisper-GUI.git
cd Whisper-GUI
chmod +x install_whispergui.sh
./install_whispergui.sh
```

Lo script si occupa di:
1. Verificare le dipendenze di sistema (e installarle se mancanti)
2. Copiare `whisper_gui.py` in `~/.local/share/whispergui/`
3. Creare un ambiente virtuale Python in `~/.local/share/whispergui/.spaziowhisper`
4. Installare PyTorch (CPU) e openai-whisper nel venv
5. Creare lo script launcher `whispergui` in `~/.local/bin/`

### Aggiunta al PATH (se necessario)

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc
```

---

## Avvio

```bash
whispergui
```

Oppure direttamente:

```bash
~/.local/share/whispergui/run.sh
```

---

## Screenshot

![WhisperGUI](screenshots/gui.jpg)

---

## Disinstallazione

```bash
cd Whisper-GUI
./uninstall_whispergui.sh
```

Lo script rimuove:
- `~/.local/share/whispergui/` — applicazione + venv con openai-whisper e PyTorch
- `~/.local/bin/whispergui` — il launcher

I pacchetti di sistema (`ffmpeg`, `python3-gi`) **non** vengono rimossi perché potrebbero essere usati da altri programmi. Per rimuoverli manualmente:

```bash
sudo apt remove ffmpeg python3-gi
```

---

## Struttura del progetto

```
Whisper-GUI/
├── whisper_gui.py            # Applicazione principale (GTK3 + Whisper)
├── install_whispergui.sh     # Script di installazione automatica
├── uninstall_whispergui.sh   # Script di disinstallazione
├── screenshots/
│   └── gui.jpg               # Screenshot interfaccia
├── CHANGELOG.md              # Cronologia delle versioni
└── README.md                 # Questo file
```

---

## Licenza

Questo progetto è distribuito sotto licenza **GNU General Public License v3.0**.
Vedi il file [LICENSE](LICENSE) per i dettagli completi.

```
WhisperGUI — Interfaccia grafica per OpenAI Whisper su Linux
Copyright (C) 2025  Alessandro (dado70) Scapuzzi

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
```
