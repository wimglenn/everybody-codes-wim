import ast
import json
import urllib.request
from pathlib import Path
from ecd._impl import get_keys, decrypt


here = Path(__file__).parent.resolve()


human_url = "https://everybody.codes/event/{e}/quests/{q}"
api_url = "https://everybody.codes/assets/{e}/{q}/description.json"

# these event titles don't update often so just hardcode them
# extracting them from the minified .js bundle is a PITA
titles = {
  "events": {
    "2026": "Lord of the Wings",
    "2025": "The Song of Ducks and Dragons",
    "2024": "The Kingdom of Algorithmia",
  },
  "stories": {
    "4": "The Digital Atelier",
    "3": "Melody Made of Code",
    "2": "The Entertainment Hub",
    "1": "Echoes of Enigmatus",
  }
}


def get_module_docstring(path):
    """get a .py file docstring, without actually executing the file"""
    with open(path) as f:
        return ast.get_docstring(ast.parse(f.read()))


def set_module_docstring(path, text):
    """update docstring of file at path with text, cautiously"""
    prev = get_module_docstring(path)
    if prev == text:
        # nothing to do
        return
    if prev is not None:
        print(repr(text))
        print(repr(prev))
        raise Exception(f"refusing to clobber existing docstring on {path}")
    content = Path(path).read_text()
    Path(path).write_text(f'"""\n{text}\n"""\n{content}')


def get_event_title(event):
    k = "stories" if event < 2000 else "events"
    return titles[k][str(event)]


def get_quest_title(quest, event):
    keys = get_keys(quest, event)
    link = api_url.format(e=event, q=quest)
    headers = {"User-Agent": "https://github.com/wimglenn/everybody-codes-wim"}
    req = urllib.request.Request(link, headers=headers)
    with urllib.request.urlopen(req) as resp:
        assert resp.status == 200
        raw_data = resp.read()
    data = json.loads(raw_data)
    title = decrypt(data["title"], keys["key1"])
    if not title:
        raise Exception(f"no title for {quest=} {event=}")
    return title


doc_template = """\
{event_title} [ {pre}{e} ]
Quest {q}: {quest_title}
{human_url}"""


def set_docstrings():
    """puts name and link into puzzle source files"""
    for path in here.glob("ec*/q*.py"):
        quest = int(path.name[1:-3])
        event = int(path.parent.name[2:])
        doc = get_module_docstring(path)
        if doc is None:
            quest_title = get_quest_title(quest, event)
            event_title = get_event_title(event)
            doc = doc_template.format(
                event_title=event_title,
                pre="No. " if event < 2000 else "",
                e=event,
                q=quest,
                quest_title=quest_title,
                human_url=human_url.format(e=event, q=quest),
            )
            set_module_docstring(path, doc)
            print(f"wrote {path}")


if __name__ == "__main__":
    set_docstrings()
