#!/usr/bin/env python3
"""Usage : python3 _memory_engine/bin/test_apostrophe.py — vérifie que `field` lit « Raison d'être » avec l'apostrophe droite ou typographique."""
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("sessions", Path(__file__).resolve().parent / "sessions.py")
sessions = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sessions)

failed = 0
for label, text in (("droite", "**Raison d'être** : tenir le cap"), ("typographique", "**Raison d’être** : tenir le cap"),
                    ("titre typographique", "### Raison d’être\n\ntenir le cap")):
    ok = sessions.field(text, "Raison d'être") == "tenir le cap"
    failed += not ok
    print(f"{'OK' if ok else 'KO'} — {label}")
sys.exit(1 if failed else 0)
