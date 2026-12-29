import unittest
from unittest.mock import MagicMock, patch
from tooltip import ToolTip


class TestToolTip(unittest.TestCase):

    def setUp(self):
        self.widget = MagicMock()
        self.tooltip = ToolTip.__new__(ToolTip)

        self.tooltip.widget = self.widget
        self.tooltip.text = "Test tooltip"
        self.tooltip.delay = 500
        self.tooltip.wraplength = 250
        self.tooltip.tip_label = None
        self.tooltip.schedule_id = None

    # --------------------------------------------------
    # Initialization
    # --------------------------------------------------

    def test_init_binds_events(self):
        widget = MagicMock()

        tooltip = ToolTip(widget, "Test tooltip")

        self.assertEqual(tooltip.widget, widget)
        self.assertEqual(tooltip.text, "Test tooltip")
        self.assertEqual(tooltip.delay, 500)
        self.assertEqual(tooltip.wraplength, 250)

        self.assertEqual(widget.bind.call_count, 3)
        widget.bind.assert_any_call("<Enter>", tooltip.on_enter)
        widget.bind.assert_any_call("<Leave>", tooltip.on_leave)
        widget.bind.assert_any_call("<ButtonPress>", tooltip.on_leave)

    def test_init_accepts_custom_settings(self):
        tooltip = ToolTip(
            self.widget,
            "Custom tooltip",
            delay=1000,
            wraplength=400
        )

        self.assertEqual(tooltip.delay, 1000)
        self.assertEqual(tooltip.wraplength, 400)

    # --------------------------------------------------
    # on_enter
    # --------------------------------------------------

    def test_on_enter_schedules_tooltip(self):
        self.widget.after.return_value = "after#1"

        self.tooltip.on_enter()

        self.widget.after.assert_called_once_with(
            500,
            self.tooltip.show_tip
        )
        self.assertEqual(self.tooltip.schedule_id, "after#1")

    def test_on_enter_cancels_previous_timer(self):
        self.tooltip.schedule_id = "after#0"
        self.widget.after.return_value = "after#1"

        self.tooltip.on_enter()

        self.widget.after_cancel.assert_called_once_with("after#0")
        self.assertEqual(self.tooltip.schedule_id, "after#1")

    # --------------------------------------------------
    # cancel_timer
    # --------------------------------------------------

    def test_cancel_timer(self):
        self.tooltip.schedule_id = "after#1"

        self.tooltip.cancel_timer()

        self.widget.after_cancel.assert_called_once_with("after#1")
        self.assertIsNone(self.tooltip.schedule_id)

    def test_cancel_timer_without_scheduled_timer(self):
        self.tooltip.cancel_timer()

        self.widget.after_cancel.assert_not_called()
        self.assertIsNone(self.tooltip.schedule_id)

    # --------------------------------------------------
    # on_leave
    # --------------------------------------------------

    def test_on_leave_cancels_timer_and_destroys_tooltip(self):
        self.tooltip.schedule_id = "after#1"
        self.tooltip.tip_label = MagicMock()

        tip_label = self.tooltip.tip_label

        self.tooltip.on_leave()

        self.widget.after_cancel.assert_called_once_with("after#1")
        tip_label.destroy.assert_called_once()
        self.assertIsNone(self.tooltip.schedule_id)
        self.assertIsNone(self.tooltip.tip_label)

    def test_on_leave_without_visible_tooltip(self):
        self.tooltip.on_leave()

        self.assertIsNone(self.tooltip.tip_label)
        self.assertIsNone(self.tooltip.schedule_id)

    # --------------------------------------------------
    # show_tip
    # --------------------------------------------------

    @patch("tooltip.tk.Label")
    def test_show_tip_creates_and_positions_label(self, mock_label):
        root = MagicMock()
        tip_label = MagicMock()
        mock_label.return_value = tip_label

        self.widget.winfo_toplevel.return_value = root

        self.widget.winfo_rootx.return_value = 150
        self.widget.winfo_rooty.return_value = 250
        self.widget.winfo_height.return_value = 30

        root.winfo_rootx.return_value = 100
        root.winfo_rooty.return_value = 200

        self.tooltip.show_tip()

        mock_label.assert_called_once_with(
            root,
            text="Test tooltip",
            padx=6,
            pady=4,
            relief="solid",
            borderwidth=1,
            bg="#ffffe0",
            fg="#000000",
            justify="left",
            wraplength=250
        )

        # Relative position: (150 - 100 + 20, 250 - 200 + 30 + 5)
        tip_label.place.assert_called_once_with(x=70, y=85)
        tip_label.lift.assert_called_once()
        self.assertIs(self.tooltip.tip_label, tip_label)

    @patch("tooltip.tk.Label")
    def test_show_tip_does_not_create_duplicate(self, mock_label):
        self.tooltip.tip_label = MagicMock()

        self.tooltip.show_tip()

        mock_label.assert_not_called()

    @patch("tooltip.tk.Label")
    def test_show_tip_does_nothing_with_empty_text(self, mock_label):
        self.tooltip.text = ""

        self.tooltip.show_tip()

        mock_label.assert_not_called()
        self.assertIsNone(self.tooltip.tip_label)


if __name__ == "__main__":
    unittest.main()
