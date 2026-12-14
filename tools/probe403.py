"""Temporary: check watch.fetch() now gets through on a GitHub runner."""
import sys; sys.path.insert(0, "tools")
import watch
for d in watch.json.load(open("watch/districts.json"))["districts"]:
    if not isinstance(d, dict) or d.get("name") not in ("Hanover", "Michigan City", "LaPorte"):
        continue
    for pg in d["pages"]:
        try:
            b, note = watch.fetch(pg["url"])
            ex = watch.excerpt(watch.page_text(b))
            print(f"OK   {d['name']:14} {len(b):6} chars, excerpt {len(ex):5}, note={note!r}  {pg['url']}")
        except Exception as e:
            print(f"FAIL {d['name']:14} {watch.short_error(e)}  {pg['url']}")
