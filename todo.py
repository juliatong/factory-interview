"""A tiny to-do list: functions plus a command-line interface."""

from __future__ import annotations

import argparse
import json
import os
import sys

FILENAME = "todo.json"


def _path() -> str:
    return os.path.join(os.getcwd(), FILENAME)


def _load() -> list[dict]:
    try:
        with open(_path(), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def _save(items: list[dict]) -> None:
    with open(_path(), "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)


def add(text: str) -> int:
    """Add an item and return its new id (highest existing id + 1, starting at 1)."""
    items = _load()
    new_id = max((item["id"] for item in items), default=0) + 1
    items.append({"id": new_id, "text": text, "done": False})
    _save(items)
    return new_id


def list_items() -> list[dict]:
    """Return all items in id order as {"id", "text", "done"} dicts."""
    items = sorted(_load(), key=lambda item: item["id"])
    return [
        {"id": item["id"], "text": item["text"], "done": bool(item["done"])}
        for item in items
    ]


def search(text: str) -> list[dict]:
    """Return the items whose text contains `text`, ignoring case, in id order."""
    needle = text.casefold()
    return [item for item in list_items() if needle in item["text"].casefold()]


def done(item_id: int) -> None:
    """Mark an item done. Raise KeyError if no item has this id."""
    items = _load()
    for item in items:
        if item["id"] == item_id:
            item["done"] = True
            _save(items)
            return
    raise KeyError(item_id)


def undone(item_id: int) -> None:
    """Mark an item not done. Raise KeyError if no item has this id."""
    items = _load()
    for item in items:
        if item["id"] == item_id:
            item["done"] = False
            _save(items)
            return
    raise KeyError(item_id)


def delete(item_id: int) -> None:
    """Remove an item. Raise KeyError if no item has this id."""
    items = _load()
    remaining = [item for item in items if item["id"] != item_id]
    if len(remaining) == len(items):
        raise KeyError(item_id)
    _save(remaining)


def clear() -> int:
    """Remove all done items and return how many were removed."""
    items = _load()
    kept = [item for item in items if not item["done"]]
    removed = len(items) - len(kept)
    if removed:
        _save(kept)
    return removed


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="todo.py")
    commands = parser.add_subparsers(dest="command", required=True)
    add_parser = commands.add_parser("add", help="add an item")
    add_parser.add_argument("text", nargs="+")
    commands.add_parser("list", help="list all items")
    done_parser = commands.add_parser("done", help="mark an item done")
    done_parser.add_argument("id", type=int)
    undone_parser = commands.add_parser("undone", help="mark an item not done")
    undone_parser.add_argument("id", type=int)
    delete_parser = commands.add_parser("delete", help="delete an item")
    delete_parser.add_argument("id", type=int)
    commands.add_parser("clear", help="remove all done items")
    search_parser = commands.add_parser("search", help="find items by text")
    search_parser.add_argument("text", nargs="+")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.command == "add":
        text = " ".join(args.text)
        print(f"Added {add(text)}: {text}")
    elif args.command == "list":
        items = list_items()
        if not items:
            print("No items.")
        for item in items:
            mark = "x" if item["done"] else " "
            print(f"{item['id']}. [{mark}] {item['text']}")
    elif args.command == "undone":
        try:
            undone(args.id)
        except KeyError:
            print(f"Error: no item with id {args.id}", file=sys.stderr)
            return 1
        text = next(i["text"] for i in list_items() if i["id"] == args.id)
        print(f"Undone {args.id}: {text}")
    elif args.command == "search":
        matches = search(" ".join(args.text))
        if not matches:
            print("No matching items.")
        for item in matches:
            mark = "x" if item["done"] else " "
            print(f"{item['id']}. [{mark}] {item['text']}")
    elif args.command == "delete":
        text = next((i["text"] for i in list_items() if i["id"] == args.id), None)
        try:
            delete(args.id)
        except KeyError:
            print(f"Error: no item with id {args.id}", file=sys.stderr)
            return 1
        print(f"Deleted {args.id}: {text}")
    elif args.command == "clear":
        print(f"Cleared {clear()} item(s)")
    else:
        try:
            done(args.id)
        except KeyError:
            print(f"Error: no item with id {args.id}", file=sys.stderr)
            return 1
        text = next(i["text"] for i in list_items() if i["id"] == args.id)
        print(f"Done {args.id}: {text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
