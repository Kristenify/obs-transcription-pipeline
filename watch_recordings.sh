#!/bin/zsh
# watch_recordings.sh — surveille ~/Movies/ et transcrit les nouveaux .mov

WATCH_DIR="$HOME/Movies"
INSTALL_DIR="$(dirname "$0")"
VENV_PYTHON="$INSTALL_DIR/.venv/bin/python3"
PROCESS_SCRIPT="$INSTALL_DIR/process_recording.py"
LOG="$HOME/Echanges/transcriptions/watcher.log"

mkdir -p "$HOME/Echanges/transcriptions"
echo "[$(date '+%Y-%m-%d %H:%M:%S')] Watcher démarré — surveillance de $WATCH_DIR" >> "$LOG"

fswatch -0 --event Created --latency 2 "$WATCH_DIR" | \
while IFS= read -r -d '' file; do
    if [[ "$file" == *.mov ]]; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Enregistrement démarré : $file" >> "$LOG"
        # Attendre que OBS ferme le fichier (fin d'enregistrement)
        while lsof "$file" > /dev/null 2>&1; do
            sleep 60
        done
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Enregistrement terminé, transcription en cours : $file" >> "$LOG"
        "$VENV_PYTHON" "$PROCESS_SCRIPT" "$file" >> "$LOG" 2>&1
    fi
done
