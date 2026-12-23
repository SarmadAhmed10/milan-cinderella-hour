"""Export the conversation with Claude Code as Markdown, for the Generative AI Usage appendix.

    python export_conversation.py <conversation file of Claude Code (.jsonl)>

Kept: every message of mine, every answer of Claude, every question with my choice, and one line for each
action of Claude (what it did). Left out: the output of the actions, because it repeats files that are in
this repository or holds personal data; the notes that the app adds by itself; my e-mail and student number.
The app did not save all the short progress notes of Claude in its file. The missing ones were copied from the
conversation into ai-conversations/progress-notes.json and are put back before the action that followed them.
For the second round the file second-round-notes.json does the same, and says in words what each command did.
Also left out: the summaries that the app writes for itself when a conversation gets long (they repeat it, and hold
notes on my other work). The app writes some lines twice: each one is exported once.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "ai-conversations" / "2026-12-23-claude-code.md"
PARTS = [("find", "Find: ideas, open data, licences", ""), ("data", "Find: the data that Claude read", "Create the project folder and download"),
         ("clean", "Clean", "scripts/02_clean.py"), ("analyze", "Analyze: trip planner, definitions, checks", "scripts/router.py"),
         ("charts", "Visualize: the charts", "Get the free accessible typeface"), ("write", "Present: numbers, page with sound, exercises, report", "Compute every number of the report"),
         ("access", "Visualize: accessibility", "Count the merges, measure contrast"),
         ("check", "Second round: the draft against the rules, every number again", "complete it properly")]
IDENTITY = ROOT / "private" / "identity.json"              # only on my computer, not in the repository
NUMBER = json.loads(IDENTITY.read_text())["student_id"] if IDENTITY.exists() else ""
SKIP = {"ToolSearch", "Skill", "MarkChapter", "mcp__ccd_turn__update_plan", "mcp__ccd_turn__wrap_up", "mcp__claude-in-chrome__tabs_close_mcp", "ReadNotifications"}


def clean(text):
    text = re.sub(r"<system-reminder>.*?</system-reminder>", "", text, flags=re.S)
    text = re.sub(r"<pasted_content[^>]*>(.*?)</pasted_content[^>]*>", lambda m: "[Pasted by me:]\n" + m.group(1).strip() + "\n", text, flags=re.S)
    text = re.sub(r"/private/tmp/claude-\S+?/scratchpad\S*", "(temporary folder)", text)
    text = text.replace("/Users/sarmadahmed/projects/milan-cinderella-hour/", "").replace("/Users/sarmadahmed", "~")
    text = re.sub(r"[\w.]+@[\w.]+\.\w+", "(e-mail removed)", text)
    if NUMBER:
        text = text.replace(NUMBER, "(student number removed)")
    return text.strip()


def action(name, given):
    if name == "Bash":
        return "Command: " + given.get("description", "")
    if name in ("Write", "Edit"):
        return f"{'Wrote' if name == 'Write' else 'Edited'} the file `{clean(given['file_path'])}`"
    if name == "Read":
        return f"Looked at the file `{clean(given['file_path'])}`"
    if name == "WebSearch":
        return f"Searched the web: «{given['query']}»"
    if name.startswith("mcp__claude-in-chrome__"):
        inner = given.get("actions") or [{"name": name.split("__")[-1], "input": given}]
        sites = [a["input"]["url"].split("#")[0] for a in inner if a["name"] == "navigate"]
        steps = [a["input"]["action_summary"] for a in inner if a.get("input", {}).get("action_summary")]
        what = ([f"opened {s}" for s in dict.fromkeys(sites)]) + steps
        return "Browser: " + ("; ".join(what) if what else "looked at the page")
    return f"Used the tool {name.split('__')[-1]}"


results, rows = {}, [json.loads(line) for line in open(sys.argv[1], encoding="utf-8")]
for d in rows:
    if d.get("type") == "user" and isinstance((d.get("message") or {}).get("content"), list):
        for b in d["message"]["content"]:
            if b.get("type") == "tool_result":
                c = b.get("content")
                results[b["tool_use_id"]] = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c or [] if isinstance(x, dict))
out = ["# Conversation with Claude Code, 23 December 2026", "",
       "Tool: Claude Code (desktop app), by Anthropic. Model: Claude Opus 5.6. Exported with [`export_conversation.py`](../scripts/export_conversation.py).", "",
       "**What is here:** all my messages, all the answers of Claude, all the questions with my choices, and one line for each action of Claude. "
       "**What is left out:** the output of the actions (it repeats the files of this repository, or holds personal data), the automatic notes of the app, my e-mail and student number. "
       "The code that Claude wrote is in [`scripts`](../scripts).", "",
       "*Before this: on 21 December the same conversation was opened to help me with this course. It only listed the deadlines and the rules; nothing of the project was decided.*", ""]
todo, started, actions = list(PARTS), False, []
notes = json.loads((OUT.parent / "progress-notes.json").read_text(encoding="utf-8"))
later, seen = json.loads((OUT.parent / "second-round-notes.json").read_text(encoding="utf-8")), set()


def flush():
    if actions:
        out.extend([f"- {a}" for a in actions] + [""])
        actions.clear()


for d in rows:
    kind, message = d.get("type"), d.get("message") or {}
    if kind not in ("user", "assistant") or d.get("isMeta") or d.get("isSidechain") or d.get("isCompactSummary") or d.get("isVisibleInTranscriptOnly") or not isinstance(message, dict):
        continue
    if d.get("timestamp", "") < "2026-12-23T02:00":
        continue
    content = message.get("content")
    blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content or []
    for b in blocks:
        once = b.get("id") or (kind, message.get("id") or d.get("timestamp"), b.get("text"))
        if b.get("type") in ("text", "tool_use"):
            if once in seen:
                continue
            seen.add(once)
        if b.get("type") == "text":
            text = clean(b["text"])
            if not text or text == "Tool loaded.":
                continue
            flush()
            for k, (anchor, title, mark) in enumerate(todo):
                if kind == "user" and mark and mark in text:
                    out += [f'<a id="{anchor}"></a>', "", f"# {title}", ""]
                    del todo[k]
                    break
            if kind == "user" and not started:
                started = True
                out += [f'<a id="{todo[0][0]}"></a>', "", f"# {todo.pop(0)[1]}", ""]
            out += [f"## {'Sarmad' if kind == 'user' else 'Claude'} · {d['timestamp'][11:16]} UTC" if kind == "user" else "**Claude:**", "", text, ""]
        elif b.get("type") == "tool_use" and started and b["name"] not in SKIP:
            given = b.get("input") or {}
            if b["name"] == "AskUserQuestion":
                flush()
                answer = results.get(b["id"], "")
                for q in given["questions"]:
                    chosen = re.search(re.escape('"' + q["question"] + '"="') + r"(.*?)\"(?:,|\.|$)", answer, re.S)
                    out += [f"**Claude asks:** {q['question']}", ""] + [f"- {o['label']}: {o['description']}" for o in q["options"]] + ["", f"**I answer:** {chosen.group(1) if chosen else '(see below)'}", ""]
                continue
            extra = later.get(b["id"], {})
            line = clean(extra.get("did") or action(b["name"], given))
            if extra.get("said"):
                flush()
                out += ["**Claude:**", "", extra["said"], ""]
            for k, (anchor, title, mark) in enumerate(todo):
                if mark and mark in line:
                    flush()
                    out += [f'<a id="{anchor}"></a>', "", f"# {title}", ""]
                    del todo[k]
                    break
            for k, (mark, note) in enumerate(notes):
                if mark in line:
                    flush()
                    out += ["**Claude:**", "", note, ""]
                    del notes[k]
                    break
            actions.append(line)
flush()
out += ["*The conversation goes on after this export. A new export will be added with the final version.*", ""]
OUT.parent.mkdir(exist_ok=True)
OUT.write_text("\n".join(out), encoding="utf-8")
print("written", OUT.name, len("\n".join(out)), "characters; parts not found:", [t[0] for t in todo], "notes not placed:", [n[0] for n in notes])
