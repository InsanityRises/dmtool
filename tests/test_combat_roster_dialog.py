import unittest
from unittest.mock import MagicMock, patch

from combat_roster_dialog import CombatRosterDialog


class TestCombatRosterDialog(unittest.TestCase):

    def setUp(self):
        self.parent = MagicMock()
        self.window = MagicMock()
        self.anchor = MagicMock()

        self.players_var = MagicMock()
        self.enemies_var = MagicMock()

        self.players_checkbox = MagicMock()
        self.enemies_checkbox = MagicMock()
        self.confirm_button = MagicMock()

        # Create patches
        self.mock_toplevel = patch(
            "combat_roster_dialog.tk.Toplevel",
            return_value=self.window
        )
        self.mock_boolean_var = patch(
            "combat_roster_dialog.tk.BooleanVar",
            side_effect=[self.players_var, self.enemies_var]
        )
        self.mock_checkbutton = patch(
            "combat_roster_dialog.tk.Checkbutton",
            side_effect=[
                self.players_checkbox,
                self.enemies_checkbox
            ]
        )
        self.mock_button = patch(
            "combat_roster_dialog.tk.Button",
            return_value=self.confirm_button
        )
        self.mock_place_window = patch(
            "combat_roster_dialog.place_window"
        )

        # Start patches and retain their mock objects
        self.mock_toplevel.start()
        self.boolean_var = self.mock_boolean_var.start()
        self.checkbutton = self.mock_checkbutton.start()
        self.button = self.mock_button.start()
        self.place_window = self.mock_place_window.start()

        # Clean up patches after each test
        self.addCleanup(self.mock_toplevel.stop)
        self.addCleanup(self.mock_boolean_var.stop)
        self.addCleanup(self.mock_checkbutton.stop)
        self.addCleanup(self.mock_button.stop)
        self.addCleanup(self.mock_place_window.stop)

        # Create dialog
        self.dialog = CombatRosterDialog(
            self.parent,
            self.anchor
        )

    def test_init_creates_window(self):
        self.window.title.assert_called_once_with(
            "Select Combat Rosters"
        )

    def test_init_positions_window(self):
        self.place_window.assert_called_once_with(
            self.window,
            width=300,
            height=150,
            anchor=self.anchor
        )

    def test_init_creates_checkbox_variables(self):
        self.assertEqual(self.boolean_var.call_count, 2)
        self.boolean_var.assert_any_call(value=False)

    def test_init_creates_checkboxes(self):
        self.checkbutton.assert_any_call(
            self.window,
            text="Include Players",
            variable=self.players_var
        )
        self.checkbutton.assert_any_call(
            self.window,
            text="Include Enemies",
            variable=self.enemies_var
        )

    def test_init_packs_checkboxes(self):
        self.players_checkbox.pack.assert_called_once_with(pady=5)
        self.enemies_checkbox.pack.assert_called_once_with(pady=5)

    def test_init_creates_confirm_button(self):
        self.button.assert_called_once_with(
            self.window,
            text="Confirm",
            command=self.dialog.confirm_selection
        )

    def test_init_packs_confirm_button(self):
        self.confirm_button.pack.assert_called_once_with(pady=5)

    def test_confirm_selection_stores_choices(self):
        self.players_var.get.return_value = True
        self.enemies_var.get.return_value = False

        self.dialog.confirm_selection()

        self.assertEqual(
            self.dialog.selections,
            (True, False)
        )

    def test_confirm_selection_closes_window(self):
        self.dialog.confirm_selection()

        self.window.destroy.assert_called_once()


if __name__ == "__main__":
    unittest.main()