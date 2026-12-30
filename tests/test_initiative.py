import unittest
from unittest.mock import MagicMock, patch
import dice
from initiative import InitiativeTracker


class TestInitiativeTracker(unittest.TestCase):

    def setUp(self):
        # Bypass Tkinter window creation.
        self.tracker = InitiativeTracker.__new__(InitiativeTracker)

        self.tracker.parent = MagicMock()
        self.tracker.window = MagicMock()

        self.tracker.participants = []
        self.tracker.current_turn = None
        self.tracker.round_number = 1

        self.tracker.name_entry = MagicMock()
        self.tracker.init_entry = MagicMock()
        self.tracker.round_label = MagicMock()

        self.tracker.start_button = MagicMock()
        self.tracker.next_button = MagicMock()
        self.tracker.end_button = MagicMock()

        self.tracker.tree = MagicMock()
        self.tracker.tree.get_children.return_value = []

    # --------------------------------------------------
    # add_participant
    # --------------------------------------------------

    @patch("initiative.messagebox.showerror")
    def test_add_participant_empty_name(self, error):
        self.tracker.name_entry.get.return_value = "   "
        self.tracker.init_entry.get.return_value = "15"

        self.tracker.add_participant()

        error.assert_called_once_with(
            "Invalid Input",
            "Name is required."
        )
        self.assertEqual(self.tracker.participants, [])

    @patch("initiative.messagebox.showerror")
    def test_add_participant_invalid_initiative(self, error):
        self.tracker.name_entry.get.return_value = "goblin"
        self.tracker.init_entry.get.return_value = "high"

        self.tracker.add_participant()

        error.assert_called_once_with(
            "Invalid Input",
            "Initiative must be a whole number."
        )
        self.assertEqual(self.tracker.participants, [])

    def test_add_participant_success(self):
        self.tracker.name_entry.get.return_value = "goblin"
        self.tracker.init_entry.get.return_value = "15"

        self.tracker.add_participant()

        self.assertEqual(
            self.tracker.participants,
            [{"name": "Goblin", "init": 15}]
        )
        self.tracker.name_entry.delete.assert_called_once_with(0, "end")
        self.tracker.init_entry.delete.assert_called_once_with(0, "end")
        self.tracker.name_entry.focus_set.assert_called_once()

    def test_add_participant_accepts_negative_initiative(self):
        self.tracker.name_entry.get.return_value = "goblin"
        self.tracker.init_entry.get.return_value = "-2"

        self.tracker.add_participant()

        self.assertEqual(
            self.tracker.participants,
            [{"name": "Goblin", "init": -2}]
        )

    def test_add_participant_during_combat_preserves_current_turn(self):
        active = {"name": "Goblin", "init": 10}
        self.tracker.participants = [
            active,
            {"name": "Orc", "init": 5}
        ]
        self.tracker.current_turn = 0

        self.tracker.name_entry.get.return_value = "Dragon"
        self.tracker.init_entry.get.return_value = "20"

        self.tracker.add_participant()

        self.assertEqual(
            [p["name"] for p in self.tracker.participants],
            ["Dragon", "Goblin", "Orc"]
        )
        self.assertIs(
            self.tracker.participants[self.tracker.current_turn],
            active
        )

    def test_add_participant_without_active_combat_does_not_sort(self):
        self.tracker.participants = [
            {"name": "Orc", "init": 5}
        ]
        self.tracker.name_entry.get.return_value = "Goblin"
        self.tracker.init_entry.get.return_value = "15"

        self.tracker.add_participant()

        self.assertEqual(
            [p["name"] for p in self.tracker.participants],
            ["Orc", "Goblin"]
        )

    # --------------------------------------------------
    # delete_participant
    # --------------------------------------------------

    @patch("initiative.messagebox.showinfo")
    def test_delete_participant_without_selection(self, info):
        self.tracker.tree.selection.return_value = ()

        self.tracker.delete_participant()

        info.assert_called_once_with(
            "Missing Selection",
            "Must select character to delete from combat."
        )
        self.assertEqual(self.tracker.participants, [])

    def test_delete_participant_success(self):
        self.tracker.participants = [
            {"name": "Goblin", "init": 15},
            {"name": "Orc", "init": 10}
        ]
        self.tracker.tree.selection.return_value = ("item1",)
        self.tracker.tree.index.return_value = 0

        self.tracker.delete_participant()

        self.assertEqual(
            self.tracker.participants,
            [{"name": "Orc", "init": 10}]
        )

    def test_delete_participant_before_current_turn(self):
        self.tracker.participants = [
            {"name": "Goblin", "init": 20},
            {"name": "Orc", "init": 15},
            {"name": "Dragon", "init": 10}
        ]
        self.tracker.current_turn = 2
        self.tracker.tree.selection.return_value = ("item1",)
        self.tracker.tree.index.return_value = 0

        self.tracker.delete_participant()

        self.assertEqual(self.tracker.current_turn, 1)
        self.assertEqual(self.tracker.round_number, 1)

    def test_delete_participant_current_turn(self):
        self.tracker.participants = [
            {"name": "Goblin", "init": 20},
            {"name": "Orc", "init": 15},
            {"name": "Dragon", "init": 10}
        ]
        self.tracker.current_turn = 1
        self.tracker.tree.selection.return_value = ("item2",)
        self.tracker.tree.index.return_value = 1

        self.tracker.delete_participant()

        self.assertEqual(self.tracker.current_turn, 1)
        self.assertEqual(self.tracker.round_number, 1)

    def test_delete_last_participant_wraps_to_next_round(self):
        self.tracker.participants = [
            {"name": "Goblin", "init": 20},
            {"name": "Orc", "init": 15}
        ]
        self.tracker.current_turn = 1
        self.tracker.tree.selection.return_value = ("item2",)
        self.tracker.tree.index.return_value = 1

        self.tracker.delete_participant()

        self.assertEqual(self.tracker.current_turn, 0)
        self.assertEqual(self.tracker.round_number, 2)

    def test_delete_last_combatant_ends_combat(self):
        self.tracker.participants = [
            {"name": "Goblin", "init": 20}
        ]
        self.tracker.current_turn = 0
        self.tracker.tree.selection.return_value = ("item1",)
        self.tracker.tree.index.return_value = 0
        self.tracker.end_combat = MagicMock()

        self.tracker.delete_participant()

        self.tracker.end_combat.assert_called_once()

    # --------------------------------------------------
    # update_roster
    # --------------------------------------------------

    def test_update_roster_clears_existing_rows(self):
        self.tracker.tree.get_children.return_value = ("item1", "item2")

        self.tracker.update_roster()

        self.tracker.tree.delete.assert_any_call("item1")
        self.tracker.tree.delete.assert_any_call("item2")

    def test_update_roster_inserts_participants(self):
        self.tracker.participants = [
            {"name": "Goblin", "init": 15},
            {"name": "Orc", "init": 10}
        ]

        self.tracker.update_roster()

        self.assertEqual(self.tracker.tree.insert.call_count, 2)
        self.tracker.tree.insert.assert_any_call(
            "", "end", values=("", 15, "Goblin")
        )
        self.tracker.tree.insert.assert_any_call(
            "", "end", values=("", 10, "Orc")
        )

    def test_update_roster_marks_current_turn(self):
        self.tracker.participants = [
            {"name": "Goblin", "init": 15},
            {"name": "Orc", "init": 10}
        ]
        self.tracker.current_turn = 1

        self.tracker.update_roster()

        self.tracker.tree.insert.assert_any_call(
            "", "end", values=("⚔", 10, "Orc")
        )

    def test_update_roster_updates_round_label(self):
        self.tracker.round_number = 3

        self.tracker.update_roster()

        self.tracker.round_label.config.assert_called_once_with(
            text="Round: 3"
        )

    # --------------------------------------------------
    # start_combat
    # --------------------------------------------------

    @patch("initiative.messagebox.showinfo")
    def test_start_combat_without_participants(self, info):
        self.tracker.start_combat()

        info.assert_called_once_with(
            "No Combatants",
            "Requires at least one combatant to start combat."
        )
        self.tracker.start_button.config.assert_not_called()

    def test_start_combat_sorts_and_starts(self):
        self.tracker.participants = [
            {"name": "Goblin", "init": 5},
            {"name": "Dragon", "init": 20},
            {"name": "Orc", "init": 10}
        ]

        self.tracker.start_combat()

        self.assertEqual(
            [p["name"] for p in self.tracker.participants],
            ["Dragon", "Orc", "Goblin"]
        )
        self.assertEqual(self.tracker.current_turn, 0)
        self.assertEqual(self.tracker.round_number, 1)

        self.tracker.next_button.config.assert_called_once_with(
            state="normal"
        )
        self.tracker.end_button.config.assert_called_once_with(
            state="normal"
        )
        self.tracker.start_button.config.assert_called_once_with(
            state="disabled"
        )

    # --------------------------------------------------
    # next_turn
    # --------------------------------------------------

    def test_next_turn_advances_to_next_participant(self):
        self.tracker.participants = [
            {"name": "Goblin", "init": 20},
            {"name": "Orc", "init": 10}
        ]
        self.tracker.current_turn = 0

        self.tracker.next_turn()

        self.assertEqual(self.tracker.current_turn, 1)
        self.assertEqual(self.tracker.round_number, 1)

    def test_next_turn_wraps_to_next_round(self):
        self.tracker.participants = [
            {"name": "Goblin", "init": 20},
            {"name": "Orc", "init": 10}
        ]
        self.tracker.current_turn = 1

        self.tracker.next_turn()

        self.assertEqual(self.tracker.current_turn, 0)
        self.assertEqual(self.tracker.round_number, 2)

    def test_next_turn_without_participants_does_nothing(self):
        self.tracker.current_turn = None
        self.tracker.next_turn()

        self.assertIsNone(self.tracker.current_turn)
        self.assertEqual(self.tracker.round_number, 1)
        self.tracker.tree.insert.assert_not_called()

    # --------------------------------------------------
    # end_combat
    # --------------------------------------------------

    def test_end_combat_resets_tracker(self):
        self.tracker.participants = [
            {"name": "Goblin", "init": 15}
        ]
        self.tracker.current_turn = 0
        self.tracker.round_number = 4

        self.tracker.end_combat()

        self.assertEqual(self.tracker.participants, [])
        self.assertIsNone(self.tracker.current_turn)
        self.assertEqual(self.tracker.round_number, 1)

        self.tracker.start_button.config.assert_called_once_with(
            state="normal"
        )
        self.tracker.next_button.config.assert_called_once_with(
            state="disabled"
        )
        self.tracker.end_button.config.assert_called_once_with(
            state="disabled"
        )

    # --------------------------------------------------
    # confirm_end_combat
    # --------------------------------------------------

    @patch("initiative.messagebox.askyesno", return_value=True)
    def test_confirm_end_combat_yes(self, confirm):
        self.tracker.end_combat = MagicMock()

        self.tracker.confirm_end_combat()

        confirm.assert_called_once_with(
            "End Combat",
            "End combat and clear the tracker?",
            parent=self.tracker.window
        )
        self.tracker.end_combat.assert_called_once()

    @patch("initiative.messagebox.askyesno", return_value=False)
    def test_confirm_end_combat_no(self, confirm):
        self.tracker.end_combat = MagicMock()

        self.tracker.confirm_end_combat()

        confirm.assert_called_once()
        self.tracker.end_combat.assert_not_called()

    # --------------------------------------------------
    # close
    # --------------------------------------------------

    @patch("initiative.messagebox.askyesno", return_value=False)
    def test_close_cancelled(self, confirm):
        self.tracker.participants = [
            {"name": "Goblin", "init": 15}
        ]

        self.tracker.close()

        confirm.assert_called_once_with(
            "Close Tracker",
            "Closing will discard the current combat. Close anyway?",
            parent=self.tracker.window
        )
        self.tracker.window.destroy.assert_not_called()

    @patch("initiative.messagebox.askyesno", return_value=True)
    def test_close_confirmed(self, confirm):
        self.tracker.participants = [
            {"name": "Goblin", "init": 15}
        ]

        self.tracker.close()

        self.tracker.window.destroy.assert_called_once()
        self.assertIsNone(self.tracker.parent.initiative_window)

    def test_close_without_participants(self):
        self.tracker.close()

        self.tracker.window.destroy.assert_called_once()
        self.assertIsNone(self.tracker.parent.initiative_window)

    # --------------------------------------------------
    # add_rosters
    # --------------------------------------------------

    @patch("initiative.dice.d20")
    def test_add_rosters_with_players_and_enemies(self, roll):
        players = {
            "player1": {
                "name": "Aragorn",
                "initiative_bonus": 3
            },
            "player2": {
                "name": "Legolas",
                "initiative_bonus": 4
            }
        }

        enemies = {
            "enemy1": {
                "name": "Goblin",
                "initiative_bonus": 2
            }
        }

        roll.side_effect = [[10], [15], [8]]

        self.tracker.add_rosters(players, enemies)

        self.assertEqual(
            self.tracker.participants,
            [
                {"name": "Aragorn", "init": 13},
                {"name": "Legolas", "init": 19},
                {"name": "Goblin", "init": 10}
            ]
        )
        self.assertEqual(roll.call_count, 3)

    @patch("initiative.dice.d20", return_value=[10])
    def test_add_rosters_with_players_only(self, roll):
        players = {
            "player1": {
                "name": "Aragorn",
                "initiative_bonus": 3
            }
        }

        self.tracker.add_rosters(players)

        self.assertEqual(
            self.tracker.participants,
            [{"name": "Aragorn", "init": 13}]
        )
        roll.assert_called_once()

    @patch("initiative.dice.d20", return_value=[10])
    def test_add_rosters_with_enemies_only(self, roll):
        enemies = {
            "enemy1": {
                "name": "Goblin",
                "initiative_bonus": 2
            }
        }

        self.tracker.add_rosters(enemy_roster=enemies)

        self.assertEqual(
            self.tracker.participants,
            [{"name": "Goblin", "init": 12}]
        )
        roll.assert_called_once()

    @patch("initiative.dice.d20")
    def test_add_rosters_with_no_rosters(self, roll):
        self.tracker.add_rosters()

        self.assertEqual(self.tracker.participants, [])
        roll.assert_not_called()

    @patch("initiative.dice.d20", return_value=[10])
    def test_add_rosters_does_not_mutate_original_rosters(self, roll):
        players = {
            "player1": {
                "name": "Aragorn",
                "initiative_bonus": 3
            }
        }

        original_players = {
            "player1": {
                "name": "Aragorn",
                "initiative_bonus": 3
            }
        }

        self.tracker.add_rosters(players)

        self.assertEqual(players, original_players)

    @patch("initiative.dice.d20")
    def test_add_rosters_does_not_sort_participants(self, roll):
        players = {
            "player1": {
                "name": "Goblin",
                "initiative_bonus": 0
            },
            "player2": {
                "name": "Dragon",
                "initiative_bonus": 0
            }
        }

        roll.side_effect = [[5], [20]]

        self.tracker.add_rosters(players)

        self.assertEqual(
            [p["name"] for p in self.tracker.participants],
            ["Goblin", "Dragon"]
        )


if __name__ == "__main__":
    unittest.main()
