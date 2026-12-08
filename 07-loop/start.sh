# Run: one command sets everything up and starts the factory (run it as: bash 07-loop/start.sh).
set -e
cd "$(dirname "$0")/.."
python3 07-loop/setup.py
python3 07-loop/loop.py --workers 2 --minutes "${1:-30}" --crash T3
