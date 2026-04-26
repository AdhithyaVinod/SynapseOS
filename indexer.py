import os
import json

INDEX_FILE = "file_index.json"

SEARCH_PATHS = [
    os.path.expanduser("~/Desktop"),
    os.path.expanduser("~/Documents"),
    os.path.expanduser("~/Downloads"),
    "C:\\Program Files",
    "C:\\Program Files (x86)"
]

VALID_EXTENSIONS = [".exe", ".lnk"]  # only apps

def build_index():
    index = {}

    for base_path in SEARCH_PATHS:
        for root, dirs, files in os.walk(base_path):
            for file in files:
                if any(file.lower().endswith(ext) for ext in VALID_EXTENSIONS):
                    name = file.lower()
                    full_path = os.path.join(root, file)

                    if name not in index:
                        index[name] = full_path

    with open(INDEX_FILE, "w") as f:
        json.dump(index, f, indent=2)

    print("✅ Clean app index built!")

if __name__ == "__main__":
    build_index()