import unittest
from unittest.mock import mock_open, patch

from savecharacter import save_character


class TestSaveCharacter(unittest.TestCase):

    @patch("savecharacter.filedialog.asksaveasfilename", return_value="character.txt")
    def test_save_character_without_stats(self, mock_dialog):
        mock_file = mock_open()

        with patch("builtins.open", mock_file):
            with patch("savecharacter.messagebox.showinfo") as mock_info:
                save_character("Aragorn", "Human", "A wandering ranger.")

        mock_file.assert_called_once_with("character.txt", "w", encoding="utf-8")
        mock_file().write.assert_called_once_with(
            "NAME: Aragorn\n\n"
            "SPECIES: Human\n\n"
            "BACKSTORY:\nA wandering ranger."
        )
        mock_info.assert_called_once()

    @patch("savecharacter.filedialog.asksaveasfilename", return_value="character.txt")
    def test_save_character_with_stats(self, mock_dialog):
        mock_file = mock_open()
        stats = "STR: 15, DEX: 14, CON: 13"

        with patch("builtins.open", mock_file):
            with patch("savecharacter.messagebox.showinfo") as mock_info:
                save_character("Aragorn", "Human", "A wandering ranger.", stats)

        mock_file().write.assert_called_once_with(
            "NAME: Aragorn\n\n"
            "SPECIES: Human\n\n"
            f"STATS:\n{stats}\n\n"
            "BACKSTORY:\nA wandering ranger."
        )
        mock_info.assert_called_once()

    @patch("savecharacter.filedialog.asksaveasfilename", return_value="character.md")
    def test_save_character_markdown(self, mock_dialog):
        mock_file = mock_open()
        stats = "STR: 15, DEX: 14, CON: 13"

        with patch("builtins.open", mock_file):
            with patch("savecharacter.messagebox.showinfo") as mock_info:
                save_character("Aragorn", "Human", "A wandering ranger.", stats)

        mock_file().write.assert_called_once_with(
            "# Aragorn\n\n"
            "**Species:** Human\n\n"
            f"## Ability Scores\n{stats}\n\n"
            "## Backstory\nA wandering ranger."
        )
        mock_info.assert_called_once()

    @patch("savecharacter.filedialog.asksaveasfilename", return_value="character.MD")
    def test_markdown_extension_is_case_insensitive(self, mock_dialog):
        mock_file = mock_open()

        with patch("builtins.open", mock_file):
            with patch("savecharacter.messagebox.showinfo"):
                save_character("Aragorn", "Human", "A wandering ranger.")

        written_content = mock_file().write.call_args[0][0]
        self.assertTrue(written_content.startswith("# Aragorn"))

    @patch("savecharacter.filedialog.asksaveasfilename", return_value="")
    def test_cancel_save(self, mock_dialog):
        with patch("builtins.open") as mock_file:
            with patch("savecharacter.messagebox.showinfo") as mock_info:
                with patch("savecharacter.messagebox.showerror") as mock_error:
                    save_character("Aragorn", "Human", "A wandering ranger.")

        mock_file.assert_not_called()
        mock_info.assert_not_called()
        mock_error.assert_not_called()

    @patch("savecharacter.filedialog.asksaveasfilename", return_value="character.txt")
    def test_save_character_os_error(self, mock_dialog):
        with patch("builtins.open", side_effect=OSError("Disk full")):
            with patch("savecharacter.messagebox.showerror") as mock_error:
                with patch("savecharacter.messagebox.showinfo") as mock_info:
                    save_character("Aragorn", "Human", "A wandering ranger.")

        mock_error.assert_called_once()
        self.assertIn("Disk full", mock_error.call_args[0][1])
        mock_info.assert_not_called()

    @patch("savecharacter.filedialog.asksaveasfilename", return_value="character.txt")
    def test_save_character_without_stats_or_backstory(self, mock_dialog):
        mock_file = mock_open()
        with patch("builtins.open", mock_file):
            with patch("savecharacter.messagebox.showinfo") as mock_info:
                save_character("Aragorn", "Human")
        mock_file().write.assert_called_once_with(
            "NAME: Aragorn\n\n"
            "SPECIES: Human"
        )
        mock_info.assert_called_once()

    @patch("savecharacter.filedialog.asksaveasfilename", return_value="character.txt")
    def test_save_character_with_stats_without_backstory(self, mock_dialog):
        mock_file = mock_open()
        stats = "STR: 15, DEX: 14, CON: 13"

        with patch("builtins.open", mock_file):
            with patch("savecharacter.messagebox.showinfo") as mock_info:
                save_character("Aragorn", "Human", stats=stats)

        mock_file().write.assert_called_once_with(
            "NAME: Aragorn\n\n"
            "SPECIES: Human\n\n"
            f"STATS:\n{stats}"
        )
        mock_info.assert_called_once()


if __name__ == "__main__":
    unittest.main()