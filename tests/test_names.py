import copy
import json
import os
import tempfile
import unittest
from unittest.mock import patch

import names


class TestGenerateName(unittest.TestCase):

    @patch("names.random.randint", return_value=1)
    @patch("names.random.choice", side_effect=["aragorn", "smith"])
    def test_generate_human_name(self, mock_choice, mock_randint):
        result = names.generate_name("human")

        self.assertEqual(result, "Aragorn\nSmith")

    @patch("names.random.randint", return_value=1)
    @patch("names.random.choice", side_effect=["thoradin", "iron", "beard"])
    def test_generate_dwarf_name(self, mock_choice, mock_randint):
        result = names.generate_name("dwarf")

        self.assertEqual(result, "Thoradin\nIronbeard")

    @patch("names.random.randint", return_value=1)
    @patch("names.random.choice", side_effect=["aelar", "bal", "aer"])
    def test_generate_elf_name(self, mock_choice, mock_randint):
        result = names.generate_name("elf")

        self.assertEqual(result, "Aelar\nBalaer")

    @patch("names.random.randint", return_value=1)
    @patch("names.random.choice", side_effect=["baa", "mud", "snout"])
    def test_generate_goblin_name(self, mock_choice, mock_randint):
        result = names.generate_name("goblin")

        self.assertEqual(result, "Baa\nMuds​nout".replace("\u200b", ""))

    @patch("names.random.randint", return_value=1)
    @patch("names.random.choice", side_effect=["aragorn", "smith"])
    def test_unknown_species_defaults_to_human(self, mock_choice, mock_randint):
        result = names.generate_name("unknown species")

        self.assertEqual(result, "Aragorn\nSmith")

    @patch("names.random.randint", side_effect=[99, 0])
    @patch("names.random.choice", side_effect=["aragorn", "parent", "fitz"])
    def test_generate_special_prefix_name(self, mock_choice, mock_randint):
        result = names.generate_name("human")

        self.assertEqual(result, "Aragorn\nFitzParent")

    @patch("names.random.randint", side_effect=[99, 1])
    @patch("names.random.choice", side_effect=["aragorn", "parent", "son"])
    def test_generate_special_suffix_name(self, mock_choice, mock_randint):
        result = names.generate_name("human")

        self.assertEqual(result, "Aragorn\nParentson")


class TestAddIfUnique(unittest.TestCase):

    def test_add_name(self):
        target = []

        names.add_if_unique(" Aragorn ", target)

        self.assertEqual(target, ["aragorn"])

    def test_add_duplicate_name(self):
        target = ["aragorn"]

        names.add_if_unique(" ARAGORN ", target)

        self.assertEqual(target, ["aragorn"])

    def test_ignore_empty_names(self):
        target = []

        names.add_if_unique("", target)
        names.add_if_unique(None, target)
        names.add_if_unique("   ", target)

        self.assertEqual(target, [])


class TestAddCustomNames(unittest.TestCase):

    def setUp(self):
        self.original_data = copy.deepcopy(names.data)
        self.original_species_list = names.species_list[:]

        self.data_patcher = patch.object(
            names,
            "data",
            {
                "species": {
                    "human": {
                        "given_names": ["adam"],
                        "last_names": ["smith"],
                        "prefixes": [],
                        "suffixes": []
                    },
                    "special": {
                        "prefixes": ["fitz"],
                        "suffixes": ["son"]
                    }
                }
            }
        )
        self.species_patcher = patch.object(names, "species_list", ["human"])

        self.data_patcher.start()
        self.species_patcher.start()

        self.write_patcher = patch("names.write_wrapped_json")
        self.mock_write = self.write_patcher.start()

    def tearDown(self):
        self.data_patcher.stop()
        self.species_patcher.stop()
        self.write_patcher.stop()

    def test_add_custom_names(self):
        names.add_custom_names(
            "human",
            given_name=" Aragorn ",
            last_name="Ranger"
        )

        self.assertIn("aragorn", names.data["species"]["human"]["given_names"])
        self.assertIn("ranger", names.data["species"]["human"]["last_names"])
        self.assertEqual(
            names.data["species"]["human"]["given_names"],
            sorted(names.data["species"]["human"]["given_names"])
        )
        self.mock_write.assert_called_once_with(names.data, "names.json")

    def test_add_custom_names_creates_species(self):
        names.add_custom_names("gnome", given_name="Gimble")

        self.assertIn("gnome", names.data["species"])
        self.assertIn("gimble", names.data["species"]["gnome"]["given_names"])
        self.assertIn("gnome", names.species_list)

    def test_add_custom_names_updates_species_list(self):
        names.add_custom_names("elf", given_name="Aelar")

        self.assertEqual(names.species_list, ["elf", "human"])


class TestWriteWrappedJson(unittest.TestCase):

    def test_write_wrapped_json(self):
        test_data = {
            "species": {
                "human": {
                    "given_names": ["adam", "aragorn"],
                    "last_names": ["smith"]
                }
            }
        }

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            delete=False
        ) as file:
            path = file.name

        try:
            names.write_wrapped_json(test_data, path)

            with open(path, encoding="utf-8") as file:
                loaded_data = json.load(file)

            self.assertEqual(loaded_data, test_data)
        finally:
            os.remove(path)

    def test_write_wrapped_json_empty_list(self):
        test_data = {"names": []}

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            delete=False
        ) as file:
            path = file.name

        try:
            names.write_wrapped_json(test_data, path)

            with open(path, encoding="utf-8") as file:
                content = file.read()

            self.assertIn('"names": []', content)
        finally:
            os.remove(path)

    def test_write_wrapped_json_long_list(self):
        test_data = {"names": ["a" * 30, "b" * 30, "c" * 30]}

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            delete=False
        ) as file:
            path = file.name

        try:
            names.write_wrapped_json(test_data, path, max_width=80)

            with open(path, encoding="utf-8") as file:
                content = file.read()

            self.assertIn("[\n", content)
            self.assertTrue(content.endswith("}"))
            self.assertEqual(json.loads(content), test_data)
        finally:
            os.remove(path)


if __name__ == "__main__":
    unittest.main()
