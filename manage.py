#!/usr/bin/env python
"""ConnectAds management utility."""

import os
import sys


def main():
    # Console do Windows (cp1252) não imprime emoji: força UTF-8 na saída.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "connectads.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Não foi possível importar o Django. "
            "Verifique se o ambiente virtual está ativo."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
