# التشغيل: أمر واحد يجهّز ويشغّل الفاكتوري (شغّله بـ bash 06-loop/start.sh).
set -e
cd "$(dirname "$0")/.."
python3 06-loop/setup.py
python3 06-loop/loop.py --workers 2 --minutes "${1:-30}" --crash T3
