# البناء: تأكد إن الملفات بتتفسر وتتحمّل.
set -e
python3 -m compileall -q calc.py ops > /dev/null
python3 -c "import calc"
echo "BUILD OK"
