# To-do CLI

A tiny to-do list command-line app. It is written in Python 3 and uses only the standard library, so there is nothing to install.

## Requirements

- Python 3

## Usage

Run commands from the directory where you want the list to live:

```
$ python3 todo.py add "Buy milk"
Added 1: Buy milk
$ python3 todo.py add Walk the dog
Added 2: Walk the dog
$ python3 todo.py list
1. [ ] Buy milk
2. [ ] Walk the dog
$ python3 todo.py done 1
Done 1: Buy milk
$ python3 todo.py list
1. [x] Buy milk
2. [ ] Walk the dog
$ python3 todo.py delete 1
Deleted 1: Buy milk
$ python3 todo.py list
2. [ ] Walk the dog
$ python3 todo.py done 2
Done 2: Walk the dog
$ python3 todo.py clear
Cleared 1 item(s)
$ python3 todo.py list
No items.
$ python3 todo.py add Buy oat milk
Added 1: Buy oat milk
$ python3 todo.py add Walk the dog
Added 2: Walk the dog
$ python3 todo.py search MILK
1. [ ] Buy oat milk
$ python3 todo.py search cat
No matching items.
```

- `add` takes the item text. Several unquoted words are joined with single spaces.
- `list` prints one line per item, in id order. With no items it prints `No items.`
- `done` marks an item done. Marking an item that is already done changes nothing.
- `undone` marks an item not done and prints `Undone <id>: <text>`. Marking an item that is already not done changes nothing.
- `delete` removes an item, whether or not it is done, and prints `Deleted <id>: <text>`.
- `clear` removes all done items and prints `Cleared N item(s)`. The text `item(s)` is literal, so it is the same for 0, 1, or more. Items that are not done stay, and keep their ids.
- `search` takes the text to look for and prints the items whose text contains it, ignoring case. Several unquoted words are joined with single spaces. Matches use the same format as `list`, in id order. With no matches it prints `No matching items.` Searching never changes any item.

Ids start at 1. A new item gets the highest existing id plus 1. Deleting the item with the highest id frees that id, so the next new item gets it again.

## Where data is stored

Items are saved in `todo.json` in the current directory. The file is created the first time you add an item. A missing file is treated as an empty list.

## Errors

- Unknown id (for example `python3 todo.py done 5`, `python3 todo.py undone 5`, or `python3 todo.py delete 5`): prints `Error: no item with id 5` to stderr and exits with status 1.
- Missing or unknown command, missing text, or an id that is not an integer: prints a usage message to stderr and exits with status 2.

## Use from Python

`todo.py` can also be imported:

- `add(text)` returns the new id.
- `list_items()` returns a list of `{"id": int, "text": str, "done": bool}` dicts.
- `done(item_id)` returns `None` and raises `KeyError` if the id is not found.
- `undone(item_id)` returns `None` and raises `KeyError` if the id is not found.
- `delete(item_id)` removes the item, returns `None`, and raises `KeyError` if the id is not found.
- `clear()` removes all done items and returns how many were removed.
- `search(text)` returns the items whose text contains `text`, ignoring case, as a list of dicts in the same shape and order as `list_items()`.

## Tests

From the repository root:

```
python3 -m unittest discover -s tests
```
