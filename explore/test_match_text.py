import sys
import json

sys.path.insert(0, "src")

from sentences import match_chunks

with open("data/raw/335982.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for kind, text in match_chunks(data):
    print(kind, "|", text)
    print()