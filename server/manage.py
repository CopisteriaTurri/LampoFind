#!/usr/bin/env python
"""Entry point per i comandi amministrativi di Django."""

import os
import sys


def main():
    # Il default è lo sviluppo: la produzione va scelta in modo esplicito.
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
