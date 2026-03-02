"""Quick integration test for the Mythic GME2e engine."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mythic_engine.mythic_gme import MythicGME
from mythic_engine import meaning_tables

gme = MythicGME(session_name="test")

print("=== STATUS ===")
print(gme.status())
print()

print("=== FATE CHECK (likely) ===")
r = gme.fate_check("likely")
print(r)
print()

print("=== RANDOM EVENT ===")
e = gme.random_event()
print(e.formatted)
print()

print("=== DETAIL CHECK ===")
d = gme.detail_check()
print(d.formatted)
print()

print("=== MEANING (action) ===")
w = gme.roll_meaning("action")
print(meaning_tables.format_meaning(w, "action"))
print()

print("=== MEANING (description) ===")
w2 = gme.roll_meaning("description")
print(meaning_tables.format_meaning(w2, "description"))
print()

print("=== TABLE COUNT ===")
tables = gme.list_tables()
print(f"{len(tables)} tables loaded")
print()

print("=== NPC DESCRIPTORS ===")
nd = gme.npc_descriptors()
print(nd)
print()

print("=== NPC DISPOSITION ===")
disp = gme.npc_disposition(1)
print(disp)
print()

print("=== NPC ACTION ===")
act = gme.npc_action(0)
print(act)
print()

print("=== SCENE (chaos +1) ===")
s = gme.next_scene(1)
print(s)
print()

print("=== ADD LISTS ===")
print(gme.add_pc("Kael the Ranger"))
print(gme.add_npc("Gareth the Merchant"))
print(gme.add_thread("Find the lost artifact"))
print()
print(gme.status())
print()

print("=== ALL TESTS PASSED ===")
