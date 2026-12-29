import unittest
from unittest.mock import MagicMock, patch

from dialogs import open_add_names_dialog


class TestAddNamesDialog(unittest.TestCase):

    def open_dialog(self, entry_values=None, callback=None):
        """Build the dialog with mocked Tkinter widgets."""
        parent = MagicMock()
        popup = MagicMock()

        entries = [MagicMock() for _ in range(5)]
        labels = [MagicMock() for _ in range(6)]
        buttons = []

        if entry_values is None:
            entry_values = [""] * 5

        for entry, value in zip(entries, entry_values):
            entry.get.return_value = value

        def create_button(*args, **kwargs):
            buttons.append(kwargs.get("command"))
            return MagicMock()

        with patch("dialogs.tk.Toplevel", return_value=popup), \
             patch("dialogs.tk.Label", side_effect=labels), \
             patch("dialogs.tk.Entry", side_effect=entries), \
             patch("dialogs.tk.Frame", return_value=MagicMock()), \
             patch("dialogs.tk.Button", side_effect=create_button):

            open_add_names_dialog(parent, callback)

        # The first button is Save; the second is Cancel.
        return popup, entries, labels, buttons[0], buttons[1]

    @patch("dialogs.species_list", ["human"])
    @patch("dialogs.add_custom_names")
    def test_submit_existing_species(self, add_names):
        popup, entries, labels, save, cancel = self.open_dialog(
            ["human", "John", "", "", ""]
        )

        save()

        add_names.assert_called_once_with(
            species="human",
            given_name="John",
            last_name=None,
            prefix=None,
            suffix=None
        )
        popup.destroy.assert_called_once()

    @patch("dialogs.species_list", ["human"])
    @patch("dialogs.add_custom_names")
    def test_submit_requires_species(self, add_names):
        popup, entries, labels, save, cancel = self.open_dialog(
            ["", "John", "Smith", "", ""]
        )

        save()

        labels[5].config.assert_called_once_with(
            text="Species name is required!"
        )
        add_names.assert_not_called()
        popup.destroy.assert_not_called()

    @patch("dialogs.species_list", ["human"])
    @patch("dialogs.add_custom_names")
    def test_new_species_requires_given_name(self, add_names):
        popup, entries, labels, save, cancel = self.open_dialog(
            ["dragonborn", "", "Stormborn", "", ""]
        )

        save()

        labels[5].config.assert_called_once_with(
            text="New species requires a Given Name!"
        )
        add_names.assert_not_called()
        popup.destroy.assert_not_called()

    @patch("dialogs.species_list", ["human"])
    @patch("dialogs.add_custom_names")
    def test_new_species_requires_last_name_or_prefix_and_suffix(
        self, add_names
    ):
        popup, entries, labels, save, cancel = self.open_dialog(
            ["dragonborn", "Arjhan", "", "Storm", ""]
        )

        save()

        labels[5].config.assert_called_once_with(
            text="New species requires a \nLast Name OR Prefix & Suffix!"
        )
        add_names.assert_not_called()
        popup.destroy.assert_not_called()

    @patch("dialogs.species_list", ["human"])
    @patch("dialogs.add_custom_names")
    def test_new_species_with_last_name(self, add_names):
        popup, entries, labels, save, cancel = self.open_dialog(
            ["dragonborn", "Arjhan", "Stormborn", "", ""]
        )

        save()

        add_names.assert_called_once_with(
            species="dragonborn",
            given_name="Arjhan",
            last_name="Stormborn",
            prefix=None,
            suffix=None
        )
        popup.destroy.assert_called_once()

    @patch("dialogs.species_list", ["human"])
    @patch("dialogs.add_custom_names")
    def test_new_species_with_prefix_and_suffix(self, add_names):
        popup, entries, labels, save, cancel = self.open_dialog(
            ["dragonborn", "Arjhan", "", "Storm", "born"]
        )

        save()

        add_names.assert_called_once_with(
            species="dragonborn",
            given_name="Arjhan",
            last_name=None,
            prefix="Storm",
            suffix="born"
        )
        popup.destroy.assert_called_once()

    @patch("dialogs.species_list", ["human"])
    @patch("dialogs.add_custom_names")
    def test_submit_calls_success_callback(self, add_names):
        callback = MagicMock()

        popup, entries, labels, save, cancel = self.open_dialog(
            ["human", "John", "", "", ""],
            callback
        )

        save()

        callback.assert_called_once()
        popup.destroy.assert_called_once()

    def test_cancel_button_closes_dialog(self):
        popup, entries, labels, save, cancel = self.open_dialog()

        cancel()

        popup.destroy.assert_called_once()


if __name__ == "__main__":
    unittest.main()
