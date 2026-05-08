#!/bin/bash

# MANHWA PRODUCTION BACKGROUND RUNNER
# This script ensures the studio manager continues running even if the editor/terminal is closed.

BASE_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
LOG_FILE="$BASE_DIR/studio_background.log"

echo "🚀 Starting Manhwa Production Studio in the background..."
echo "📄 Logs will be written to: $LOG_FILE"

# Run with nohup to prevent SIGHUP when the terminal closes
# Directing both stdout and stderr to the log file
nohup python3 "$BASE_DIR/story_manager.py" > "$LOG_FILE" 2>&1 &

echo "✅ Studio started with PID: $!"
echo "💡 You can safely close your editor now."
echo "💡 To stop it later, use: pkill -f story_manager.py"
echo "💡 To check progress, use: tail -f studio_background.log"
