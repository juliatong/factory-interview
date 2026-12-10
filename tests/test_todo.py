import json
import os
import subprocess
import sys
import tempfile
import unittest

import todo

TODO_PY = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "todo.py"
)


class TempDirTestCase(unittest.TestCase):
    def setUp(self):
        original_cwd = os.getcwd()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, original_cwd)
        self.tmpdir = os.path.realpath(tmp.name)
        os.chdir(self.tmpdir)

    def read_json(self):
        with open(os.path.join(self.tmpdir, "todo.json")) as f:
            return json.load(f)

    def write_json(self, data):
        with open(os.path.join(self.tmpdir, "todo.json"), "w") as f:
            json.dump(data, f)


class FunctionTests(TempDirTestCase):
    def test_list_items_missing_file_is_empty(self):
        self.assertEqual(todo.list_items(), [])
        self.assertFalse(os.path.exists("todo.json"))

    def test_add_returns_incrementing_ids(self):
        self.assertEqual(todo.add("Buy milk"), 1)
        self.assertEqual(todo.add("Walk the dog"), 2)

    def test_add_creates_todo_json(self):
        self.assertFalse(os.path.exists("todo.json"))
        todo.add("Buy milk")
        self.assertTrue(os.path.exists(os.path.join(self.tmpdir, "todo.json")))

    def test_stored_format_is_json_list_of_objects(self):
        todo.add("Buy milk")
        self.assertEqual(
            self.read_json(), [{"id": 1, "text": "Buy milk", "done": False}]
        )

    def test_list_items_returns_dicts_with_exact_keys(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        items = todo.list_items()
        self.assertEqual(
            items,
            [
                {"id": 1, "text": "Buy milk", "done": False},
                {"id": 2, "text": "Walk the dog", "done": False},
            ],
        )
        for item in items:
            self.assertEqual(set(item.keys()), {"id", "text", "done"})
            self.assertIs(type(item["done"]), bool)

    def test_list_items_in_id_order(self):
        self.write_json(
            [
                {"id": 3, "text": "c", "done": False},
                {"id": 1, "text": "a", "done": False},
                {"id": 2, "text": "b", "done": True},
            ]
        )
        self.assertEqual([i["id"] for i in todo.list_items()], [1, 2, 3])

    def test_new_id_is_highest_existing_plus_one(self):
        self.write_json(
            [
                {"id": 1, "text": "a", "done": False},
                {"id": 5, "text": "b", "done": False},
            ]
        )
        self.assertEqual(todo.add("c"), 6)

    def test_persistence_reads_from_file_on_every_call(self):
        todo.add("Buy milk")
        self.write_json(
            [
                {"id": 1, "text": "Buy milk", "done": False},
                {"id": 2, "text": "Edited externally", "done": True},
            ]
        )
        self.assertEqual(
            todo.list_items(),
            [
                {"id": 1, "text": "Buy milk", "done": False},
                {"id": 2, "text": "Edited externally", "done": True},
            ],
        )
        self.assertEqual(todo.add("Next"), 3)

    def test_changes_are_written_to_file(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        todo.done(2)
        self.assertEqual(
            self.read_json(),
            [
                {"id": 1, "text": "Buy milk", "done": False},
                {"id": 2, "text": "Walk the dog", "done": True},
            ],
        )

    def test_todo_json_resolved_against_cwd_at_call_time(self):
        todo.add("In first dir")
        other = tempfile.TemporaryDirectory()
        self.addCleanup(other.cleanup)
        os.chdir(other.name)
        self.assertEqual(todo.list_items(), [])
        self.assertEqual(todo.add("In second dir"), 1)
        os.chdir(self.tmpdir)
        self.assertEqual([i["text"] for i in todo.list_items()], ["In first dir"])

    def test_done_marks_item_done(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        self.assertIsNone(todo.done(1))
        items = todo.list_items()
        self.assertTrue(items[0]["done"])
        self.assertFalse(items[1]["done"])

    def test_done_on_already_done_item_is_noop(self):
        todo.add("Buy milk")
        todo.done(1)
        before = todo.list_items()
        self.assertIsNone(todo.done(1))
        self.assertEqual(todo.list_items(), before)
        self.assertTrue(before[0]["done"])

    def test_done_unknown_id_raises_key_error(self):
        todo.add("Buy milk")
        with self.assertRaises(KeyError):
            todo.done(5)

    def test_done_on_empty_list_raises_key_error(self):
        with self.assertRaises(KeyError):
            todo.done(1)

    def test_undone_marks_done_item_not_done(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        todo.done(1)
        todo.done(2)
        self.assertIsNone(todo.undone(1))
        self.assertEqual(
            todo.list_items(),
            [
                {"id": 1, "text": "Buy milk", "done": False},
                {"id": 2, "text": "Walk the dog", "done": True},
            ],
        )

    def test_undone_is_written_to_file(self):
        todo.add("Buy milk")
        todo.done(1)
        todo.undone(1)
        self.assertEqual(
            self.read_json(), [{"id": 1, "text": "Buy milk", "done": False}]
        )

    def test_undone_on_already_not_done_item_is_noop(self):
        todo.add("Buy milk")
        before = todo.list_items()
        self.assertIsNone(todo.undone(1))
        self.assertEqual(todo.list_items(), before)
        self.assertFalse(before[0]["done"])

    def test_undone_unknown_id_raises_key_error_and_changes_nothing(self):
        todo.add("Buy milk")
        todo.done(1)
        with self.assertRaises(KeyError):
            todo.undone(5)
        self.assertEqual(
            todo.list_items(), [{"id": 1, "text": "Buy milk", "done": True}]
        )

    def test_edit_replaces_text_and_keeps_others(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        self.assertIsNone(todo.edit(1, "Buy oat milk"))
        self.assertEqual(
            todo.list_items(),
            [
                {"id": 1, "text": "Buy oat milk", "done": False},
                {"id": 2, "text": "Walk the dog", "done": False},
            ],
        )

    def test_edit_trims_leading_and_trailing_spaces(self):
        todo.add("Buy milk")
        todo.edit(1, "   Buy oat milk  ")
        self.assertEqual(todo.list_items()[0]["text"], "Buy oat milk")
        self.assertEqual(self.read_json()[0]["text"], "Buy oat milk")

    def test_edit_trims_tabs_and_newlines_at_both_ends(self):
        todo.add("Buy milk")
        todo.edit(1, "\t\n Buy oat milk \n\t")
        self.assertEqual(todo.list_items()[0]["text"], "Buy oat milk")
        self.assertEqual(self.read_json()[0]["text"], "Buy oat milk")

    def test_edit_keeps_tabs_and_newlines_inside_the_text(self):
        todo.add("Buy milk")
        todo.edit(1, "\n Buy\toat\nmilk \t")
        self.assertEqual(todo.list_items()[0]["text"], "Buy\toat\nmilk")

    def test_edit_keeps_spaces_inside_the_text(self):
        todo.add("Buy milk")
        todo.edit(1, "  Buy   oat milk ")
        self.assertEqual(todo.list_items()[0]["text"], "Buy   oat milk")

    def test_edit_keeps_done_state(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        todo.done(1)
        todo.edit(1, "Buy oat milk")
        todo.edit(2, "Walk the cat")
        self.assertEqual(
            todo.list_items(),
            [
                {"id": 1, "text": "Buy oat milk", "done": True},
                {"id": 2, "text": "Walk the cat", "done": False},
            ],
        )

    def test_edit_is_written_to_file(self):
        todo.add("Buy milk")
        todo.edit(1, "Buy oat milk")
        self.assertEqual(
            self.read_json(), [{"id": 1, "text": "Buy oat milk", "done": False}]
        )

    def test_edit_unknown_id_raises_key_error_and_changes_nothing(self):
        todo.add("Buy milk")
        with self.assertRaises(KeyError):
            todo.edit(5, "Buy oat milk")
        self.assertEqual(
            todo.list_items(), [{"id": 1, "text": "Buy milk", "done": False}]
        )

    def test_edit_empty_or_whitespace_only_text_raises_value_error(self):
        todo.add("Buy milk")
        todo.done(1)
        before = self.read_json()
        for text in ["", "   ", "\t", "\n", " \t\n "]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    todo.edit(1, text)
                self.assertEqual(self.read_json(), before)
        self.assertEqual(
            todo.list_items(), [{"id": 1, "text": "Buy milk", "done": True}]
        )

    def test_undone_on_empty_list_raises_key_error(self):
        with self.assertRaises(KeyError):
            todo.undone(1)

    def test_edit_on_empty_list_raises_key_error(self):
        with self.assertRaises(KeyError):
            todo.edit(1, "Buy milk")
        self.assertFalse(os.path.exists("todo.json"))

    def test_delete_removes_item_and_keeps_others(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        todo.add("Write code")
        self.assertIsNone(todo.delete(2))
        self.assertEqual(
            todo.list_items(),
            [
                {"id": 1, "text": "Buy milk", "done": False},
                {"id": 3, "text": "Write code", "done": False},
            ],
        )

    def test_delete_removes_done_item(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        todo.done(1)
        todo.delete(1)
        self.assertEqual(
            todo.list_items(), [{"id": 2, "text": "Walk the dog", "done": False}]
        )

    def test_delete_is_written_to_file(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        todo.delete(1)
        self.assertEqual(
            self.read_json(), [{"id": 2, "text": "Walk the dog", "done": False}]
        )

    def test_delete_last_item_leaves_empty_list(self):
        todo.add("Buy milk")
        todo.delete(1)
        self.assertEqual(todo.list_items(), [])
        self.assertEqual(self.read_json(), [])

    def test_delete_unknown_id_raises_key_error_and_changes_nothing(self):
        todo.add("Buy milk")
        with self.assertRaises(KeyError):
            todo.delete(5)
        self.assertEqual(
            todo.list_items(), [{"id": 1, "text": "Buy milk", "done": False}]
        )

    def test_delete_on_empty_list_raises_key_error(self):
        with self.assertRaises(KeyError):
            todo.delete(1)

    def test_delete_twice_raises_key_error(self):
        todo.add("Buy milk")
        todo.delete(1)
        with self.assertRaises(KeyError):
            todo.delete(1)

    def test_new_id_after_deleting_highest_reuses_it(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        todo.delete(2)
        self.assertEqual(todo.add("Write code"), 2)

    def test_new_id_after_deleting_lower_id_is_highest_plus_one(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        todo.delete(1)
        self.assertEqual(todo.add("Write code"), 3)

    def test_clear_removes_done_items_and_returns_count(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        todo.add("Write report")
        todo.done(1)
        todo.done(3)
        self.assertEqual(todo.clear(), 2)
        self.assertEqual(
            todo.list_items(), [{"id": 2, "text": "Walk the dog", "done": False}]
        )

    def test_clear_writes_remaining_items_to_file(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        todo.done(1)
        todo.clear()
        self.assertEqual(
            self.read_json(), [{"id": 2, "text": "Walk the dog", "done": False}]
        )

    def test_clear_with_no_done_items_returns_zero_and_keeps_items(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        before = todo.list_items()
        self.assertEqual(todo.clear(), 0)
        self.assertEqual(todo.list_items(), before)

    def test_clear_missing_file_returns_zero_and_creates_no_file(self):
        self.assertEqual(todo.clear(), 0)
        self.assertFalse(os.path.exists("todo.json"))

    def test_clear_when_all_items_done_empties_the_list(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        todo.done(1)
        todo.done(2)
        self.assertEqual(todo.clear(), 2)
        self.assertEqual(todo.list_items(), [])

    def test_add_after_clear_uses_highest_remaining_id_plus_one(self):
        todo.add("Buy milk")
        todo.add("Walk the dog")
        todo.add("Write report")
        todo.done(3)
        todo.clear()
        self.assertEqual(todo.add("Call mum"), 3)


class CliTests(TempDirTestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, TODO_PY, *args],
            cwd=self.tmpdir,
            capture_output=True,
            text=True,
        )

    def test_add_prints_added_line(self):
        result = self.run_cli("add", "Buy milk")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "Added 1: Buy milk\n")
        self.assertTrue(os.path.exists(os.path.join(self.tmpdir, "todo.json")))

    def test_add_joins_unquoted_words_with_single_spaces(self):
        result = self.run_cli("add", "Buy", "some", "milk")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "Added 1: Buy some milk\n")
        self.assertEqual(todo.list_items()[0]["text"], "Buy some milk")

    def test_add_ids_increment(self):
        self.run_cli("add", "Buy milk")
        result = self.run_cli("add", "Walk the dog")
        self.assertEqual(result.stdout, "Added 2: Walk the dog\n")

    def test_list_with_no_items(self):
        result = self.run_cli("list")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "No items.\n")

    def test_list_shows_open_and_done_items(self):
        self.run_cli("add", "Buy milk")
        self.run_cli("add", "Walk the dog")
        self.run_cli("done", "2")
        result = self.run_cli("list")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout.splitlines(),
            ["1. [ ] Buy milk", "2. [x] Walk the dog"],
        )

    def test_done_prints_done_line(self):
        self.run_cli("add", "Buy milk")
        result = self.run_cli("done", "1")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "Done 1: Buy milk\n")
        self.assertTrue(todo.list_items()[0]["done"])

    def test_done_unknown_id_errors_on_stderr_with_exit_1(self):
        self.run_cli("add", "Buy milk")
        result = self.run_cli("done", "5")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr.strip(), "Error: no item with id 5")
        self.assertEqual(result.stdout, "")

    def test_undone_prints_undone_line_and_marks_item_not_done(self):
        self.run_cli("add", "Buy milk")
        self.run_cli("add", "Walk the dog")
        self.run_cli("done", "1")
        self.run_cli("done", "2")
        result = self.run_cli("undone", "1")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "Undone 1: Buy milk\n")
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            self.run_cli("list").stdout.splitlines(),
            ["1. [ ] Buy milk", "2. [x] Walk the dog"],
        )

    def test_undone_does_not_mark_item_done(self):
        self.run_cli("add", "Buy milk")
        result = self.run_cli("undone", "1")
        self.assertEqual(result.returncode, 0)
        self.assertFalse(todo.list_items()[0]["done"])

    def test_undone_on_already_not_done_item_prints_undone_line(self):
        self.run_cli("add", "Buy milk")
        result = self.run_cli("undone", "1")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "Undone 1: Buy milk\n")
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            todo.list_items(), [{"id": 1, "text": "Buy milk", "done": False}]
        )

    def test_undone_unknown_id_errors_on_stderr_with_exit_1(self):
        self.run_cli("add", "Buy milk")
        self.run_cli("done", "1")
        result = self.run_cli("undone", "5")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr.strip(), "Error: no item with id 5")
        self.assertEqual(result.stdout, "")
        self.assertEqual(
            todo.list_items(), [{"id": 1, "text": "Buy milk", "done": True}]
        )

    def test_edit_prints_edited_line_and_replaces_text(self):
        self.run_cli("add", "Buy milk")
        self.run_cli("add", "Walk the dog")
        result = self.run_cli("edit", "1", "Buy oat milk")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "Edited 1: Buy oat milk\n")
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            self.run_cli("list").stdout.splitlines(),
            ["1. [ ] Buy oat milk", "2. [ ] Walk the dog"],
        )

    def test_edit_joins_unquoted_words_with_single_spaces(self):
        self.run_cli("add", "Buy milk")
        result = self.run_cli("edit", "1", "Buy", "oat", "milk")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "Edited 1: Buy oat milk\n")
        self.assertEqual(todo.list_items()[0]["text"], "Buy oat milk")

    def test_edit_trims_leading_and_trailing_spaces_in_output_and_file(self):
        self.run_cli("add", "Buy milk")
        result = self.run_cli("edit", "1", "   Buy oat milk  ")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "Edited 1: Buy oat milk\n")
        self.assertEqual(self.read_json()[0]["text"], "Buy oat milk")

    def test_edit_trims_tabs_and_newlines_at_both_ends_in_output_and_file(self):
        self.run_cli("add", "Buy milk")
        result = self.run_cli("edit", "1", "\t\n Buy oat milk \n\t")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "Edited 1: Buy oat milk\n")
        self.assertEqual(self.read_json()[0]["text"], "Buy oat milk")

    def test_edit_keeps_tabs_and_newlines_inside_the_text(self):
        self.run_cli("add", "Buy milk")
        result = self.run_cli("edit", "1", "\n Buy\toat\nmilk \t")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "Edited 1: Buy\toat\nmilk\n")
        self.assertEqual(self.read_json()[0]["text"], "Buy\toat\nmilk")

    def test_edit_trims_spaces_around_unquoted_words(self):
        self.run_cli("add", "Buy milk")
        result = self.run_cli("edit", "1", " Buy", "oat", "milk ")
        self.assertEqual(result.stdout, "Edited 1: Buy oat milk\n")
        self.assertEqual(self.read_json()[0]["text"], "Buy oat milk")

    def test_edit_keeps_done_state_and_does_not_mark_items_done(self):
        self.run_cli("add", "Buy milk")
        self.run_cli("add", "Walk the dog")
        self.run_cli("done", "2")
        self.run_cli("edit", "1", "Buy oat milk")
        self.run_cli("edit", "2", "Walk the cat")
        self.assertEqual(
            self.run_cli("list").stdout.splitlines(),
            ["1. [ ] Buy oat milk", "2. [x] Walk the cat"],
        )

    def test_edit_unknown_id_errors_on_stderr_with_exit_1(self):
        self.run_cli("add", "Buy milk")
        result = self.run_cli("edit", "5", "Buy oat milk")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr.strip(), "Error: no item with id 5")
        self.assertEqual(result.stdout, "")
        self.assertEqual(
            todo.list_items(), [{"id": 1, "text": "Buy milk", "done": False}]
        )

    def test_delete_prints_deleted_line_and_removes_item(self):
        self.run_cli("add", "Buy milk")
        self.run_cli("add", "Walk the dog")
        result = self.run_cli("delete", "1")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "Deleted 1: Buy milk\n")
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            self.run_cli("list").stdout.splitlines(), ["2. [ ] Walk the dog"]
        )

    def test_delete_last_item_then_list_is_empty(self):
        self.run_cli("add", "Buy milk")
        self.run_cli("delete", "1")
        self.assertEqual(self.run_cli("list").stdout, "No items.\n")

    def test_delete_unknown_id_errors_on_stderr_with_exit_1(self):
        self.run_cli("add", "Buy milk")
        result = self.run_cli("delete", "5")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr.strip(), "Error: no item with id 5")
        self.assertEqual(result.stdout, "")
        self.assertEqual(
            todo.list_items(), [{"id": 1, "text": "Buy milk", "done": False}]
        )

    def test_delete_already_deleted_id_errors_with_exit_1(self):
        self.run_cli("add", "Buy milk")
        self.run_cli("delete", "1")
        result = self.run_cli("delete", "1")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr.strip(), "Error: no item with id 1")

    def test_clear_prints_cleared_count(self):
        self.run_cli("add", "Buy milk")
        self.run_cli("add", "Walk the dog")
        self.run_cli("add", "Write report")
        self.run_cli("done", "1")
        self.run_cli("done", "3")
        result = self.run_cli("clear")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "Cleared 2 item(s)\n")
        self.assertEqual(
            self.run_cli("list").stdout.splitlines(), ["2. [ ] Walk the dog"]
        )

    def test_clear_with_nothing_to_remove_prints_zero(self):
        result = self.run_cli("clear")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "Cleared 0 item(s)\n")

    def test_clear_prints_literal_item_s_for_a_single_removed_item(self):
        self.run_cli("add", "Buy milk")
        self.run_cli("done", "1")
        result = self.run_cli("clear")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "Cleared 1 item(s)\n")

    def assert_usage_error(self, *args):
        result = self.run_cli(*args)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertNotEqual(result.stderr.strip(), "")
        self.assertEqual(result.stdout, "")

    def test_no_command_is_usage_error(self):
        self.assert_usage_error()

    def test_unknown_command_is_usage_error(self):
        self.assert_usage_error("frobnicate")

    def test_add_without_text_is_usage_error(self):
        self.assert_usage_error("add")

    def test_done_without_id_is_usage_error(self):
        self.assert_usage_error("done")

    def test_done_with_non_integer_id_is_usage_error(self):
        self.assert_usage_error("done", "abc")

    def test_undone_without_id_is_usage_error(self):
        self.assert_usage_error("undone")

    def test_undone_with_non_integer_id_is_usage_error(self):
        self.assert_usage_error("undone", "abc")

    def test_edit_without_id_is_usage_error(self):
        self.assert_usage_error("edit")

    def test_edit_without_text_is_usage_error(self):
        self.run_cli("add", "Buy milk")
        self.assert_usage_error("edit", "1")
        self.assertEqual(
            todo.list_items(), [{"id": 1, "text": "Buy milk", "done": False}]
        )

    def test_edit_with_non_integer_id_is_usage_error(self):
        self.run_cli("add", "Buy milk")
        self.assert_usage_error("edit", "abc", "Buy oat milk")
        self.assertEqual(
            todo.list_items(), [{"id": 1, "text": "Buy milk", "done": False}]
        )

    def test_edit_with_empty_text_is_usage_error(self):
        self.run_cli("add", "Buy milk")
        self.assert_usage_error("edit", "1", "")
        self.assertEqual(
            todo.list_items(), [{"id": 1, "text": "Buy milk", "done": False}]
        )

    def test_edit_with_whitespace_only_text_is_usage_error(self):
        self.run_cli("add", "Buy milk")
        self.assert_usage_error("edit", "1", "   ")
        self.assert_usage_error("edit", "1", "\t\n")
        self.assert_usage_error("edit", "1", " ", "\t", "  ")
        self.assertEqual(
            todo.list_items(), [{"id": 1, "text": "Buy milk", "done": False}]
        )

    def test_edit_with_empty_text_shows_edit_usage_and_exits_2(self):
        self.run_cli("add", "Buy milk")
        result = self.run_cli("edit", "1", "  ")
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: todo.py edit", result.stderr)
        self.assertIn("text must not be empty", result.stderr)

    def test_edit_with_empty_text_for_unknown_id_is_usage_error(self):
        self.assert_usage_error("edit", "5", "  ")

    def test_delete_without_id_is_usage_error(self):
        self.assert_usage_error("delete")

    def test_delete_with_non_integer_id_is_usage_error(self):
        self.assert_usage_error("delete", "abc")

    def test_clear_with_extra_argument_is_usage_error(self):
        self.assert_usage_error("clear", "1")


if __name__ == "__main__":
    unittest.main()
