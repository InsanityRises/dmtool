import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch, mock_open

import notes


class TestNotesWindow(unittest.TestCase):

    def setUp(self):
        # Bypass __init__ so no actual Tkinter window is created.
        self.notes = notes.NotesWindow.__new__(notes.NotesWindow)

        self.notes.parent = MagicMock()
        self.notes.window = MagicMock()
        self.notes.text = MagicMock()
        self.notes.path = None

    # -------------------------
    # new_note
    # -------------------------

    def test_new_note_clears_text_and_resets_state(self):
        self.notes.confirm_discard = MagicMock(return_value=True)

        self.notes.new_note()

        self.notes.text.delete.assert_called_once_with("1.0", "end")
        self.assertIsNone(self.notes.path)
        self.notes.text.edit_modified.assert_called_once_with(False)
        self.notes.update_title = MagicMock()
        # update_title is called by new_note, so this is tested separately
        # in the title tests below.

    def test_new_note_cancelled(self):
        self.notes.confirm_discard = MagicMock(return_value=False)

        self.notes.new_note()

        self.notes.text.delete.assert_not_called()
        self.assertIsNone(self.notes.path)

    # -------------------------
    # open_note
    # -------------------------

    def test_open_note_successfully(self):
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            delete=False
        ) as file:
            file.write("My campaign notes")
            path = file.name

        try:
            self.notes.confirm_discard = MagicMock(return_value=True)

            with patch(
                "notes.filedialog.askopenfilename",
                return_value=path
            ):
                self.notes.open_note()

            self.notes.text.delete.assert_called_once_with("1.0", "end")
            self.notes.text.insert.assert_called_once_with(
                "1.0",
                "My campaign notes"
            )
            self.assertEqual(self.notes.path, path)
            self.notes.text.edit_modified.assert_called_once_with(False)
            self.notes.text.edit_reset.assert_called_once()
        finally:
            os.remove(path)

    def test_open_note_cancelled_by_user(self):
        self.notes.confirm_discard = MagicMock(return_value=True)

        with patch(
            "notes.filedialog.askopenfilename",
            return_value=""
        ):
            self.notes.open_note()

        self.notes.text.delete.assert_not_called()
        self.assertIsNone(self.notes.path)

    def test_open_note_cancelled_due_to_unsaved_changes(self):
        self.notes.confirm_discard = MagicMock(return_value=False)

        with patch("notes.filedialog.askopenfilename") as dialog:
            self.notes.open_note()

        dialog.assert_not_called()
        self.notes.text.delete.assert_not_called()

    def test_open_note_os_error(self):
        self.notes.confirm_discard = MagicMock(return_value=True)

        with patch("notes.filedialog.askopenfilename",
                return_value="missing.txt"), \
            patch("builtins.open", side_effect=OSError), \
            patch("notes.messagebox.showerror") as error_dialog:

            self.notes.open_note()

        error_dialog.assert_called_once_with(
            "Open Failed",
            "Could not read that file",
            parent=self.notes.window
        )

    def test_open_note_unicode_decode_error(self):
        self.notes.confirm_discard = MagicMock(return_value=True)

        error = UnicodeDecodeError(
            "utf-8",
            b"\xff",
            0,
            1,
            "invalid start byte"
        )

        with patch("notes.filedialog.askopenfilename",
                return_value="invalid.txt"), \
            patch("builtins.open", side_effect=error), \
            patch("notes.messagebox.showerror") as error_dialog:

            self.notes.open_note()

        error_dialog.assert_called_once()

    # -------------------------
    # save_note
    # -------------------------

    def test_save_note_without_existing_path_uses_save_as(self):
        self.notes.save_note_as = MagicMock()

        self.notes.save_note()

        self.notes.save_note_as.assert_called_once()

    def test_save_note_successfully(self):
        self.notes.path = "notes.txt"
        self.notes.write_file = MagicMock(return_value=True)

        self.notes.save_note()

        self.notes.write_file.assert_called_once_with("notes.txt")
        self.notes.text.edit_modified.assert_called_once_with(False)

    def test_save_note_failed_write(self):
        self.notes.path = "notes.txt"
        self.notes.write_file = MagicMock(return_value=False)

        self.notes.save_note()

        self.notes.text.edit_modified.assert_not_called()

    # -------------------------
    # save_note_as
    # -------------------------

    def test_save_note_as_successfully(self):
        self.notes.write_file = MagicMock(return_value=True)

        with patch(
            "notes.filedialog.asksaveasfilename",
            return_value="new_notes.md"
        ):
            self.notes.save_note_as()

        self.notes.write_file.assert_called_once_with("new_notes.md")
        self.assertEqual(self.notes.path, "new_notes.md")
        self.notes.text.edit_modified.assert_called_once_with(False)

    def test_save_note_as_cancelled(self):
        self.notes.write_file = MagicMock()

        with patch(
            "notes.filedialog.asksaveasfilename",
            return_value=""
        ):
            self.notes.save_note_as()

        self.notes.write_file.assert_not_called()
        self.assertIsNone(self.notes.path)

    def test_save_note_as_failed_write(self):
        self.notes.write_file = MagicMock(return_value=False)

        with patch(
            "notes.filedialog.asksaveasfilename",
            return_value="new_notes.txt"
        ):
            self.notes.save_note_as()

        self.assertIsNone(self.notes.path)
        self.notes.text.edit_modified.assert_not_called()

    # -------------------------
    # close
    # -------------------------

    def test_close_destroys_window(self):
        self.notes.confirm_discard = MagicMock(return_value=True)

        self.notes.close()

        self.notes.window.destroy.assert_called_once()
        self.assertIsNone(self.notes.parent.notes_window)

    def test_close_cancelled(self):
        self.notes.confirm_discard = MagicMock(return_value=False)

        self.notes.close()

        self.notes.window.destroy.assert_not_called()

    # -------------------------
    # confirm_discard
    # -------------------------

    def test_confirm_discard_when_no_changes(self):
        self.notes.text.edit_modified.return_value = False

        with patch("notes.messagebox.askyesnocancel") as dialog:
            result = self.notes.confirm_discard()

        self.assertTrue(result)
        dialog.assert_not_called()

    def test_confirm_discard_user_selects_cancel(self):
        self.notes.text.edit_modified.return_value = True

        with patch(
            "notes.messagebox.askyesnocancel",
            return_value=None
        ):
            result = self.notes.confirm_discard()

        self.assertFalse(result)

    def test_confirm_discard_user_selects_no(self):
        self.notes.text.edit_modified.return_value = True

        with patch(
            "notes.messagebox.askyesnocancel",
            return_value=False
        ):
            result = self.notes.confirm_discard()

        self.assertTrue(result)

    def test_confirm_discard_user_saves_changes(self):
        self.notes.text.edit_modified.side_effect = [True, False]
        self.notes.save_note = MagicMock()

        with patch(
            "notes.messagebox.askyesnocancel",
            return_value=True
        ):
            result = self.notes.confirm_discard()

        self.notes.save_note.assert_called_once()
        self.assertTrue(result)

    def test_confirm_discard_save_does_not_clear_modified_state(self):
        self.notes.text.edit_modified.side_effect = [True, True]
        self.notes.save_note = MagicMock()

        with patch(
            "notes.messagebox.askyesnocancel",
            return_value=True
        ):
            result = self.notes.confirm_discard()

        self.notes.save_note.assert_called_once()
        self.assertFalse(result)

    # -------------------------
    # update_title
    # -------------------------

    def test_update_title_without_path(self):
        self.notes.path = None

        self.notes.update_title()

        self.notes.window.title.assert_called_once_with("DM Notes")

    def test_update_title_with_path(self):
        self.notes.path = "/some/folder/campaign.md"

        self.notes.update_title()

        self.notes.window.title.assert_called_once_with(
            "DM Notes - campaign.md"
        )

    # -------------------------
    # write_file
    # -------------------------

    def test_write_file_successfully(self):
        self.notes.text.get.return_value = "Some notes"

        with tempfile.NamedTemporaryFile(delete=False) as file:
            path = file.name

        try:
            result = self.notes.write_file(path)

            self.assertTrue(result)

            with open(path, encoding="utf-8") as file:
                self.assertEqual(file.read(), "Some notes")
        finally:
            os.remove(path)

    def test_write_file_handles_os_error(self):
        self.notes.text.get.return_value = "Some notes"

        with patch("builtins.open", side_effect=OSError), \
            patch("notes.messagebox.showerror") as error_dialog:

            result = self.notes.write_file("notes.txt")

        self.assertFalse(result)
        error_dialog.assert_called_once_with(
            "Save Failed",
            "Could not write that file",
            parent=self.notes.window
        )

    # -------------------------
    # on_open
    # -------------------------

    def test_on_open_calls_open_note_and_returns_break(self):
        self.notes.open_note = MagicMock()

        result = self.notes.on_open()

        self.notes.open_note.assert_called_once()
        self.assertEqual(result, "break")


if __name__ == "__main__":
    unittest.main()
