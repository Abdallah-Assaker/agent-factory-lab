# Build: make sure the files compile and import.
set -e
python3 -m compileall -q calc.py ops > /dev/null
python3 -c "import calc"
echo "BUILD OK"
