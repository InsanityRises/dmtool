import unittest
from unittest.mock import MagicMock, patch
from types import SimpleNamespace
import helper


class TestRollDice(unittest.TestCase):

    def test_empty_dice_pool(self):
        result = helper.roll_dice({"d6": 0, "d20": 0})

        self.assertEqual(result, "Dice pool is empty!")

    @patch.dict(helper.DICE_MAP, {"d6": lambda count: [3, 5]})
    def test_roll_dice(self):
        result = helper.roll_dice({"d6": 2})

        self.assertEqual(
            result,
            "Roll (2d6): [3, 5]\nTotal: 8"
        )

    @patch.dict(helper.DICE_MAP, {
        "d6": lambda count: [2, 4],
        "d20": lambda count: [15]
    })
    def test_roll_multiple_dice_types(self):
        result = helper.roll_dice({"d6": 2, "d20": 1})

        self.assertEqual(
            result,
            "Roll (2d6): [2, 4]\n"
            "Roll (1d20): [15]\n"
            "Total: 21"
        )

    @patch.dict(helper.DICE_MAP, {"d6": lambda count: [3, 5]})
    def test_roll_dice_ignores_zero_count(self):
        result = helper.roll_dice({"d6": 2, "d20": 0})

        self.assertEqual(
            result,
            "Roll (2d6): [3, 5]\nTotal: 8"
        )


class TestFormatDiePool(unittest.TestCase):

    def test_format_empty_pool(self):
        result = helper.format_die_pool({"d6": 0, "d20": 0})

        self.assertEqual(result, "Current Die Pool: Empty")

    def test_format_die_pool(self):
        result = helper.format_die_pool({"d6": 2, "d20": 1})

        self.assertEqual(result, "Current Die Pool: 2d6, 1d20")

    def test_format_die_pool_ignores_zero_count(self):
        result = helper.format_die_pool({"d6": 2, "d20": 0})

        self.assertEqual(result, "Current Die Pool: 2d6")


class TestCreateName(unittest.TestCase):

    @patch("helper.generate_name", return_value="Aragorn")
    def test_create_name(self, mock_generate):
        species_entry = MagicMock()
        species_entry.get.return_value = "  HUMAN  "

        result = helper.create_name(species_entry)

        self.assertEqual(result, "Aragorn")
        mock_generate.assert_called_once_with("human")


class TestGenerateStats(unittest.TestCase):

    @patch("helper.dice.roll_ability_scores")
    def test_generate_stats(self, mock_roll):
        mock_roll.return_value = {
            "strength": 15,
            "dexterity": 10,
            "constitution": 8
        }
        benchmark = MagicMock()
        benchmark.get.return_value = "30"

        result = helper.generate_stats(benchmark)

        self.assertEqual(
            result,
            "STRENGTH: 15 (+2)\n"
            "DEXTERITY: 10 (+0)\n"
            "CONSTITUTION: 8 (-1)"
        )
        mock_roll.assert_called_once_with(30)

    def test_generate_stats_invalid_benchmark(self):
        benchmark = MagicMock()
        benchmark.get.return_value = "invalid"

        result = helper.generate_stats(benchmark)

        self.assertTrue(result.startswith("Error:"))

    @patch("helper.dice.roll_ability_scores", side_effect=ValueError("Invalid benchmark"))
    def test_generate_stats_value_error(self, mock_roll):
        benchmark = MagicMock()
        benchmark.get.return_value = "30"

        result = helper.generate_stats(benchmark)

        self.assertEqual(result, "Error: Invalid benchmark")


class TestCreateBackstory(unittest.TestCase):

    def setUp(self):
        self.window = MagicMock()
        self.species_entry = MagicMock()
        self.species_result_text = MagicMock()
        self.backstory_result_text = MagicMock()

    def test_create_backstory_without_name(self):
        self.species_result_text.get.return_value = ""

        helper.create_backstory(
            self.window,
            self.species_entry,
            self.species_result_text,
            self.backstory_result_text
        )

        self.backstory_result_text.set.assert_called_once_with(
            "Please generate a name first!"
        )
        self.window.update.assert_not_called()

    def test_create_backstory_with_placeholder_name(self):
        self.species_result_text.get.return_value = "Name Shows here:"

        helper.create_backstory(
            self.window,
            self.species_entry,
            self.species_result_text,
            self.backstory_result_text
        )

        self.backstory_result_text.set.assert_called_once_with(
            "Please generate a name first!"
        )

    @patch("helper.generate_backstory", return_value="A brave adventurer.")
    def test_create_backstory_success(self, mock_generate):
        self.species_result_text.get.return_value = "Aragorn"
        self.species_entry.get.return_value = "Human"

        helper.create_backstory(
            self.window,
            self.species_entry,
            self.species_result_text,
            self.backstory_result_text
        )

        mock_generate.assert_called_once_with("Aragorn", "Human")
        self.window.update.assert_called_once()
        self.backstory_result_text.set.assert_called_with("A brave adventurer.")

    @patch("helper.generate_backstory", return_value="A brave adventurer.")
    def test_create_backstory_without_species(self, mock_generate):
        self.species_result_text.get.return_value = "Aragorn"
        self.species_entry.get.return_value = "  "

        helper.create_backstory(
            self.window,
            self.species_entry,
            self.species_result_text,
            self.backstory_result_text
        )

        mock_generate.assert_called_once_with("Aragorn", "character")

    def test_create_backstory_authentication_error(self):
        class TestAuthError(Exception):
            pass

        self.species_result_text.get.return_value = "Aragorn"
        self.species_entry.get.return_value = "Human"

        with patch("helper.AuthenticationError", TestAuthError):
            with patch("helper.generate_backstory", side_effect=TestAuthError):
                helper.create_backstory(
                    self.window,
                    self.species_entry,
                    self.species_result_text,
                    self.backstory_result_text
                )

        self.backstory_result_text.set.assert_called_with(
            "Error: Invalid API Key.\nPlease check your .env file."
        )

    @patch("helper.generate_backstory", side_effect=RuntimeError("Service unavailable"))
    def test_create_backstory_runtime_error(self, mock_generate):
        self.species_result_text.get.return_value = "Aragorn"
        self.species_entry.get.return_value = "Human"

        helper.create_backstory(
            self.window,
            self.species_entry,
            self.species_result_text,
            self.backstory_result_text
        )

        self.backstory_result_text.set.assert_called_with(
            "Error: Service unavailable"
        )

    @patch("helper.generate_backstory", side_effect=Exception("Unexpected failure"))
    def test_create_backstory_unexpected_error(self, mock_generate):
        self.species_result_text.get.return_value = "Aragorn"
        self.species_entry.get.return_value = "Human"

        helper.create_backstory(
            self.window,
            self.species_entry,
            self.species_result_text,
            self.backstory_result_text
        )

        self.backstory_result_text.set.assert_called_with(
            "Unexpected Error: Unexpected failure"
        )


class TestPlaceWindow(unittest.TestCase):

    def setUp(self):
        self.window = MagicMock()
        self.window.winfo_screenwidth.return_value = 1920
        self.window.winfo_screenheight.return_value = 1080

    def test_place_window_without_anchor(self):
        helper.place_window(self.window, 500, 400)

        self.window.geometry.assert_called_once_with("500x400+100+100")

    def test_place_window_with_anchor(self):
        anchor = MagicMock()
        anchor.winfo_rootx.return_value = 200
        anchor.winfo_rooty.return_value = 150
        anchor.winfo_width.return_value = 300

        helper.place_window(self.window, 500, 400, anchor)

        anchor.update_idletasks.assert_called_once()
        self.window.geometry.assert_called_once_with("500x400+510+150")

    def test_place_window_clamps_to_screen(self):
        anchor = MagicMock()
        anchor.winfo_rootx.return_value = 1800
        anchor.winfo_rooty.return_value = 1000
        anchor.winfo_width.return_value = 300

        helper.place_window(self.window, 500, 400, anchor)

        self.window.geometry.assert_called_once_with("500x400+1420+680")

    
class TestMakeScrollable(unittest.TestCase):

    def setUp(self):
        self.parent = MagicMock()
        self.canvas = MagicMock()
        self.vertical_scrollbar = MagicMock()
        self.horizontal_scrollbar = MagicMock()
        self.inner = MagicMock()

        self.canvas_patch = patch(
            "helper.tk.Canvas",
            return_value=self.canvas
        )
        self.scrollbar_patch = patch(
            "helper.ttk.Scrollbar",
            side_effect=[
                self.vertical_scrollbar,
                self.horizontal_scrollbar
            ]
        )
        self.frame_patch = patch(
            "helper.tk.Frame",
            return_value=self.inner
        )

        self.mock_canvas = self.canvas_patch.start()
        self.mock_scrollbar = self.scrollbar_patch.start()
        self.mock_frame = self.frame_patch.start()

    def tearDown(self):
        self.canvas_patch.stop()
        self.scrollbar_patch.stop()
        self.frame_patch.stop()

    def test_creates_widgets(self):
        helper.make_scrollable(self.parent)

        self.mock_canvas.assert_called_once_with(
            self.parent,
            highlightthickness=0,
            height=1
        )

        self.assertEqual(self.mock_scrollbar.call_count, 2)
        self.mock_frame.assert_called_once_with(self.canvas)

    def test_configures_scrollbars(self):
        helper.make_scrollable(self.parent)

        self.mock_scrollbar.assert_any_call(
            self.parent,
            orient="vertical",
            command=self.canvas.yview
        )

        self.mock_scrollbar.assert_any_call(
            self.parent,
            orient="horizontal",
            command=self.canvas.xview
        )

        self.canvas.configure.assert_called_once_with(
            yscrollcommand=self.vertical_scrollbar.set,
            xscrollcommand=self.horizontal_scrollbar.set
        )

    def test_creates_canvas_window(self):
        helper.make_scrollable(self.parent)

        self.canvas.create_window.assert_called_once_with(
            (0, 0),
            window=self.inner,
            anchor="nw"
        )

    def test_configures_parent_grid(self):
        helper.make_scrollable(self.parent)

        self.parent.grid_columnconfigure.assert_any_call(0, weight=1)
        self.parent.grid_columnconfigure.assert_any_call(1, weight=0)
        self.parent.grid_rowconfigure.assert_any_call(0, weight=1)
        self.parent.grid_rowconfigure.assert_any_call(1, weight=0)

    def test_places_widgets_in_grid(self):
        helper.make_scrollable(self.parent)

        self.canvas.grid.assert_called_once_with(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.vertical_scrollbar.grid.assert_called_once_with(
            row=0,
            column=1,
            sticky="ns"
        )

        self.horizontal_scrollbar.grid.assert_called_once_with(
            row=1,
            column=0,
            sticky="ew"
        )

    def test_inner_frame_configure_updates_scrollregion(self):
        helper.make_scrollable(self.parent)

        # Get the callback registered for the inner Frame.
        callback = self.inner.bind.call_args[0][1]

        self.canvas.bbox.return_value = (0, 0, 500, 300)

        callback(None)

        self.canvas.configure.assert_called_with(
            scrollregion=(0, 0, 500, 300)
        )

    def test_canvas_configure_updates_inner_width(self):
        helper.make_scrollable(self.parent)

        # Get the callback registered for the Canvas.
        callback = self.canvas.bind.call_args[0][1]

        # Canvas width is smaller than the default min_width.
        callback(SimpleNamespace(width=200))

        self.canvas.itemconfigure.assert_called_once_with(
            self.canvas.create_window.return_value,
            width=300
        )

    def test_canvas_width_can_exceed_minimum(self):
        helper.make_scrollable(self.parent)

        callback = self.canvas.bind.call_args[0][1]

        callback(SimpleNamespace(width=500))

        self.canvas.itemconfigure.assert_called_once_with(
            self.canvas.create_window.return_value,
            width=500
        )

    def test_custom_min_width(self):
        helper.make_scrollable(self.parent, min_width=400)

        callback = self.canvas.bind.call_args[0][1]

        callback(SimpleNamespace(width=200))

        self.canvas.itemconfigure.assert_called_once_with(
            self.canvas.create_window.return_value,
            width=400
        )

    def test_returns_inner_frame(self):
        result = helper.make_scrollable(self.parent)
        self.assertIs(result, self.inner)

if __name__ == "__main__":
    unittest.main()
