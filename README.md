# OBS Transcription Pipeline

Pipeline local de transcription automatique des enregistrements OBS.

**Fonctionnement :**
1. OBS sauvegarde un `.mov` dans `~/Movies/`
2. Le service détecte la fin de l'enregistrement
3. La transcription est générée dans `~/Echanges/transcriptions/`

**Stack :** `ffmpeg` · `faster-whisper` · `fswatch` · launchd — 100% local, aucune API requise.

## Installation

```bash
git clone https://github.com/<username>/obs-transcription-pipeline
cd obs-transcription-pipeline
./install.sh
```

## Utilisation manuelle

```bash
./.venv/bin/python3 process_recording.py /chemin/vers/enregistrement.mov
```

## Logs

```bash
tail -f ~/Echanges/transcriptions/watcher.log
```

## Désinstallation

```bash
launchctl unload ~/Library/LaunchAgents/com.$(whoami).obs-recorder.plist
rm ~/Library/LaunchAgents/com.$(whoami).obs-recorder.plist
```
