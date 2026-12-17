#!/usr/bin/env python3
"""Tape une consigne dans la fenetre Claude Code de cli-02 (table AZERTY)."""
import sys

sys.path.insert(0, "/home/yannos/ai-for-it-ops-demos/production")
from vncdotool import api  # noqa: E402

from vm_capture import type_text  # noqa: E402

PROMPT = ("Interroge l'autorite de certification du lab via le serveur MCP windows : "
          "donne son nom et son type, son certificat, la liste des modeles, puis les "
          "certificats deja delivres. Ne modifie rien.")

c = api.connect("192.168.10.246::5900")
type_text(c, PROMPT, layout="azerty", delay=0.04)
c.keyPress("enter")
c.disconnect()
print("consigne tapee :", len(PROMPT), "caracteres")
