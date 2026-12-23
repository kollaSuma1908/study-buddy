import json

from mcp_server.server import fetch, entry_to_dict, NAMESPACE_ATOM_URL

# Step 1: raw request -> parsed XML
root = fetch({"search_query": "all:RAG", "start": 0, "max_results": 3})
print("ROOT TAG:", root.tag)  # shows the namespace in front of 'feed'

# Step 2: find the entriess
entries = root.findall("a:entry", NAMESPACE_ATOM_URL)
print("ENTRIES FOUND:", len(entries))

# Step 3: convert the first entry
print(json.dumps(entry_to_dict(entries[0]), indent=2))