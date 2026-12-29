import unittest
import json
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch
from combatants import CombatantManager

class TestCombatantManager(unittest.TestCase):

    def setUp(self):
        self.manager = CombatantManager.__new__(CombatantManager)
        self.manager.roster = {}
        self.manager.roster_path = None
        self.manager.modified = False
        self.manager.window = MagicMock()
        self.manager.name_entry = MagicMock()
        self.manager.init_entry = MagicMock()
        self.manager.tree = MagicMock()

        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_generate_id(self):
        combatant_id = self.manager.generate_id()
        self.assertIsInstance(combatant_id, str)
        self.assertEqual(len(combatant_id), 32)

    def test_generate_id_unique(self):
        first_id = self.manager.generate_id()
        second_id = self.manager.generate_id()
        self.assertNotEqual(first_id, second_id)

    def test_add_combatant(self):
        self.manager.name_entry.get.return_value = "Aragorn"
        self.manager.init_entry.get.return_value = "3"
        self.manager.add_combatant()
        self.assertEqual(len(self.manager.roster), 1)
        combatant = list(self.manager.roster.values())[0]
        self.assertEqual(combatant["name"], "Aragorn")
        self.assertEqual(combatant["initiative_bonus"], 3)
        self.manager.name_entry.delete.assert_called_once_with(0, "end")
        self.manager.init_entry.delete.assert_called_once_with(0, "end")
        self.manager.name_entry.focus_set.assert_called_once()

    @patch("combatants.messagebox.showerror")
    def test_add_combatant_empty_name(self, mock_error):
        self.manager.name_entry.get.return_value = ""
        self.manager.init_entry.get.return_value = "3"
        self.manager.add_combatant()
        self.assertEqual(len(self.manager.roster), 0)
        mock_error.assert_called_once()

    @patch("combatants.messagebox.showerror")
    def test_add_combatant_invalid_init(self, mock_error):
        self.manager.name_entry.get.return_value = "Aragorn"
        self.manager.init_entry.get.return_value = "three"
        self.manager.add_combatant()
        self.assertEqual(len(self.manager.roster), 0)
        mock_error.assert_called_once()

    def test_edit_combatant(self):
        self.manager.roster["test-id"] = {"name": "Aragorn", "initiative_bonus": 3}
        self.manager.tree.selection.return_value = ("test-id",)
        self.manager.name_entry.get.return_value = "Legolas"
        self.manager.init_entry.get.return_value = "5"
        self.manager.edit_combatant()
        self.assertEqual(self.manager.roster["test-id"]["name"], "Legolas")
        self.assertEqual(self.manager.roster["test-id"]["initiative_bonus"], 5)
        self.assertTrue(self.manager.modified)

    @patch("combatants.messagebox.showinfo")
    def test_edit_combatant_no_selection(self, mock_info):
        self.manager.tree.selection.return_value = ()
        self.manager.edit_combatant()
        self.assertEqual(len(self.manager.roster), 0)
        mock_info.assert_called_once()

    @patch("combatants.messagebox.showerror")
    def test_edit_combatant_missing_id(self, mock_error):
        self.manager.tree.selection.return_value = ("missing-id",)
        self.manager.edit_combatant()
        mock_error.assert_called_once()

    @patch("combatants.messagebox.showerror")
    def test_edit_combatant_empty_name(self, mock_error):
        self.manager.roster["test-id"] = {"name": "Aragorn", "initiative_bonus": 3}
        self.manager.tree.selection.return_value = ("test-id",)
        self.manager.name_entry.get.return_value = ""
        self.manager.init_entry.get.return_value = "5"
        self.manager.edit_combatant()
        self.assertEqual(self.manager.roster["test-id"]["name"], "Aragorn")
        mock_error.assert_called_once()

    @patch("combatants.messagebox.showerror")
    def test_edit_combatant_invalid_initiative(self, mock_error):
        self.manager.roster["test-id"] = {"name": "Aragorn", "initiative_bonus": 3}
        self.manager.tree.selection.return_value = ("test-id",)
        self.manager.name_entry.get.return_value = "Legolas"
        self.manager.init_entry.get.return_value = "invalid"
        self.manager.edit_combatant()
        self.assertEqual(self.manager.roster["test-id"]["name"], "Aragorn")
        mock_error.assert_called_once()

    @patch("combatants.messagebox.askyesno", return_value=True)
    def test_delete_combatant(self, mock_confirm):
        self.manager.roster["test-id"] = {"name": "Aragorn", "initiative_bonus": 3}
        self.manager.tree.selection.return_value = ("test-id",)
        self.manager.delete_combatant()
        self.assertNotIn("test-id", self.manager.roster)
        self.assertTrue(self.manager.modified)
        mock_confirm.assert_called_once()

    @patch("combatants.messagebox.askyesno", return_value=False)
    def test_delete_combatant_cancelled(self, mock_confirm):
        self.manager.roster["test-id"] = {"name": "Aragorn", "initiative_bonus": 3}
        self.manager.tree.selection.return_value = ("test-id",)
        self.manager.delete_combatant()
        self.assertIn("test-id", self.manager.roster)
        self.assertFalse(self.manager.modified)

    @patch("combatants.messagebox.showinfo")
    def test_delete_combatant_no_selection(self, mock_info):
        self.manager.tree.selection.return_value = ()
        self.manager.delete_combatant()
        mock_info.assert_called_once()

    @patch("combatants.messagebox.showerror")
    def test_delete_combatant_missing_id(self, mock_error):
        self.manager.tree.selection.return_value = ("missing-id",)
        self.manager.delete_combatant()
        mock_error.assert_called_once()

    def test_refresh_roster(self):
        self.manager.roster = {"id-1": {"name": "Aragorn", "initiative_bonus": 3}, "id-2": {"name": "Legolas", "initiative_bonus": 5}}
        self.manager.tree.get_children.return_value = ("old-item",)
        self.manager.refresh_roster()
        self.manager.tree.delete.assert_called_once_with("old-item")
        self.assertEqual(self.manager.tree.insert.call_count, 2)

    def create_roster_file(self, data):
        path = Path(self.temp_dir.name) / "roster.json"
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file)
        return str(path)

    @patch("combatants.messagebox.showerror")
    @patch("combatants.filedialog.askopenfilename")
    def test_load_roster_invalid_combatants(self, mock_dialog, mock_error):
        invalid_entries = [{"id": "not-a-dictionary"}, {"id": {"name": "", "initiative_bonus": 3}}, {"id": {"name": "Aragorn", "initiative_bonus": "three"}}, {"id": {"name": "Aragorn", "initiative_bonus": True}}]
        for data in invalid_entries:
            with self.subTest(data=data):
                path = self.create_roster_file(data)
                mock_dialog.return_value = path
                self.manager.roster.clear()
                mock_error.reset_mock()
                self.manager.load_roster()
                mock_error.assert_called_once()
                self.assertEqual(self.manager.roster, {})
    
    def test_new_roster(self):
        self.manager.roster = {"test-id": {"name": "Aragorn", "initiative_bonus": 3} }
        self.manager.roster_path = "old-roster.json"
        self.manager.modified = True
        self.manager.confirm_discard = MagicMock(return_value=True)
        self.manager.new_roster()
        self.assertEqual(self.manager.roster, {})
        self.assertIsNone(self.manager.roster_path)
        self.assertFalse(self.manager.modified)

    def test_new_roster_cancelled(self):
        self.manager.roster = {"test-id": {"name": "Aragorn", "initiative_bonus": 3}}
        self.manager.confirm_discard = MagicMock(return_value=False)
        self.manager.new_roster()
        self.assertEqual(len(self.manager.roster), 1)

    def test_unload_roster(self):
        self.manager.roster = {"test-id": {"name": "Aragorn", "initiative_bonus": 3}}
        self.manager.confirm_discard = MagicMock(return_value=True)
        self.manager.unload_roster()
        self.assertEqual(self.manager.roster, {})

    def test_write_roster(self):
        self.manager.roster = {"test-id": {"name": "Aragorn", "initiative_bonus": 3}}
        path = Path(self.temp_dir.name) / "saved.json"
        result = self.manager.write_roster(path)
        self.assertTrue(result)
        self.assertFalse(self.manager.modified)
        with open(path, encoding="utf-8") as file:
            saved_data = json.load(file)
        self.assertEqual(saved_data, self.manager.roster)

    @patch("combatants.messagebox.showerror")
    @patch("builtins.open", side_effect=OSError("Disk error"))
    def test_write_roster_error(self, mock_open, mock_error):
        result = self.manager.write_roster("invalid.json")
        self.assertFalse(result)
        mock_error.assert_called_once()

    @patch("combatants.filedialog.asksaveasfilename")
    def test_save_roster_as(self, mock_dialog):
        path = str(Path(self.temp_dir.name) / "saved.json")
        mock_dialog.return_value = path
        self.manager.roster = {"test-id": {"name": "Aragorn", "initiative_bonus": 3}}
        self.manager.save_roster_as()
        self.assertEqual(self.manager.roster_path, path)
        self.assertFalse(self.manager.modified)

    def test_save_roster_without_path(self):
        self.manager.save_roster_as = MagicMock()
        self.manager.save_roster()
        self.manager.save_roster_as.assert_called_once()

    def test_save_roster_existing_path(self):
        path = str(Path(self.temp_dir.name) / "saved.json")
        self.manager.roster_path = path
        self.manager.write_roster = MagicMock(return_value=True)
        self.manager.modified = True
        self.manager.save_roster()
        self.manager.write_roster.assert_called_once_with(path)
        self.assertFalse(self.manager.modified)

    def test_confirm_discard_no_changes(self):
        self.manager.modified = False
        result = self.manager.confirm_discard()
        self.assertTrue(result)

    @patch("combatants.messagebox.askyesnocancel", return_value=None)
    def test_confirm_discard_cancel(self, mock_dialog):
        self.manager.modified = True
        result = self.manager.confirm_discard()
        self.assertFalse(result)

    @patch("combatants.messagebox.askyesnocancel", return_value=False)
    def test_confirm_discard_without_saving(self, mock_dialog):
        self.manager.modified = True
        result = self.manager.confirm_discard()
        self.assertTrue(result)

    @patch("combatants.messagebox.askyesnocancel", return_value=True)
    def test_confirm_discard_with_saving(self, mock_dialog):
        self.manager.modified = True
        self.manager.save_roster = MagicMock()
        self.manager.save_roster.side_effect = lambda: setattr(self.manager, "modified", False)
        result = self.manager.confirm_discard()
        self.manager.save_roster.assert_called_once()
        self.assertTrue(result)