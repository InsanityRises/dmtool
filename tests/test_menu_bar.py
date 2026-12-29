import unittest
from unittest.mock import MagicMock, patch
from menu_bar import create_menu, open_controls_popup

class TestMenuBar(unittest.TestCase):

    @patch("menu_bar.tk.Menu")
    def test_create_menu(self, mock_menu):
        window = MagicMock()
        menu_bar = MagicMock()
        help_menu = MagicMock()

        mock_menu.side_effect = [menu_bar, help_menu]

        create_menu(window)

        # Main menu is created and attached to the window.
        window.config.assert_called_once_with(menu=menu_bar)

        # Help submenu is attached to the menu bar.
        menu_bar.add_cascade.assert_called_once_with(
            label="Help",
            menu=help_menu
        )

        # Help submenu contains the commands option.
        help_menu.add_command.assert_called_once()
        args, kwargs = help_menu.add_command.call_args
        self.assertEqual(kwargs["label"], "Commands and Shortcuts")
        self.assertTrue(callable(kwargs["command"]))

    @patch("menu_bar.tk.Toplevel")
    @patch("menu_bar.scrolledtext.ScrolledText")
    def test_open_controls_popup(self, mock_text, mock_toplevel):
        window = MagicMock()
        popup = MagicMock()
        text_area = MagicMock()

        mock_toplevel.return_value = popup
        mock_text.return_value = text_area

        open_controls_popup(window)

        # Popup is created and configured.
        mock_toplevel.assert_called_once_with(window)
        popup.title.assert_called_once_with("Commands and Shortcuts")
        popup.geometry.assert_called_once()
        popup.resizable.assert_called_once_with(False, False)
        popup.grab_set.assert_called_once()

        # Shortcut text is displayed and made read-only.
        mock_text.assert_called_once()
        text_area.pack.assert_called_once()
        text_area.insert.assert_called_once()
        text_area.config.assert_called_once_with(state="disabled")

    @patch("menu_bar.tk.Toplevel")
    @patch("menu_bar.scrolledtext.ScrolledText")
    def test_open_controls_popup_centers_on_parent(
        self, mock_text, mock_toplevel
    ):
        window = MagicMock()
        window.winfo_rootx.return_value = 100
        window.winfo_rooty.return_value = 200
        window.winfo_width.return_value = 800
        window.winfo_height.return_value = 600

        popup = MagicMock()
        mock_toplevel.return_value = popup

        open_controls_popup(window)

        # Expected position:
        # x = 100 + (800 // 2) - (480 // 2) = 260
        # y = 200 + (600 // 2) - (360 // 2) = 320
        popup.geometry.assert_called_once_with("480x360+260+320")


if __name__ == "__main__":
    unittest.main()
