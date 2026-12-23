from pathlib import Path
import tomllib
import json

# Locate secrets.toml relative to this script
BASE_DIR = Path(__file__).resolve().parent
SECRETS_PATH = BASE_DIR / ".streamlit" / "secrets.toml"

secrets = {}

with SECRETS_PATH.open("rb") as f:
    secrets = tomllib.load(f)

#print(secrets)
split_file = secrets["tazeek"]["split"]

with open(f"split_A.json", "r", encoding="utf-8") as f:
    all_comments = json.load(f)

comment_test = all_comments[0]

parent_id = comment_test.get('parent_id', '')
parent_text = comment_test.get('parent_text', '')

if not parent_id:
    print("No parent ID!")

print(parent_id)
print(parent_text)

if ('parent_id' not in comment_test) or (not comment_test.get('parent_id')):
    print('[None]')

# Check: If parent_id exists but there is no parent_text
if (comment_test.get('parent_id')) and (not comment_test.get('parent_text')):
    print('[Deleted|Removed]')