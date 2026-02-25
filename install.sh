#!/bin/zsh
# install.sh — installe le pipeline de transcription OBS
set -e

INSTALL_DIR="$(cd "$(dirname "$0")" && pwd)"
PLIST_LABEL="com.$(whoami).obs-recorder"
PLIST_DEST="$HOME/Library/LaunchAgents/$PLIST_LABEL.plist"

echo "==> Vérification des dépendances système..."
if ! command -v brew &>/dev/null; then
    echo "Homebrew requis. Installe-le sur https://brew.sh"
    exit 1
fi
brew list ffmpeg &>/dev/null || brew install ffmpeg
brew list fswatch &>/dev/null || brew install fswatch

echo "==> Création de l'environnement Python..."
python3 -m venv "$INSTALL_DIR/.venv"
"$INSTALL_DIR/.venv/bin/pip" install -q --upgrade pip
"$INSTALL_DIR/.venv/bin/pip" install -q -r "$INSTALL_DIR/requirements.txt"

echo "==> Rendre les scripts exécutables..."
chmod +x "$INSTALL_DIR/process_recording.py"
chmod +x "$INSTALL_DIR/watch_recordings.sh"

echo "==> Installation du service launchd..."
sed \
    -e "s|__INSTALL_DIR__|$INSTALL_DIR|g" \
    -e "s|__PLIST_LABEL__|$PLIST_LABEL|g" \
    -e "s|__HOME__|$HOME|g" \
    "$INSTALL_DIR/com.obs-recorder.plist.template" > "$PLIST_DEST"

launchctl unload "$PLIST_DEST" 2>/dev/null || true
launchctl load "$PLIST_DEST"

echo ""
echo "Installation terminée."
echo "  Surveillance : $HOME/Movies/"
echo "  Transcriptions : $HOME/Echanges/transcriptions/"
echo "  Logs : $HOME/Echanges/transcriptions/watcher.log"
