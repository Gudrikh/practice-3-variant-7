#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
python_cmd="${PYTHON:-python3}"
case "${1:-}" in
    assemble)
        shift
        exec "$python_cmd" -m src.assembler "$@"
        ;;
    test)
        shift
        exec "$python_cmd" -m unittest discover -s tests -v "$@"
        ;;
    *)
        printf '%s\n' 'Использование: ./run.sh {assemble|test} [аргументы]' >&2
        exit 2
        ;;
esac
