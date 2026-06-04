#!/usr/bin/env python
"""Утилита командной строки Django."""

import os
import sys
from pathlib import Path


def main():
    base_dir = Path(__file__).resolve().parent
    src_dir = base_dir / "src"
    sys.path.insert(0, str(src_dir))
    sys.path.insert(0, str(base_dir))

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Не удалось импортировать Django. Установите зависимости и активируйте venv."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
