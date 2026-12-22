import unittest

from deskflow.tools.rename import build_new_name, plan_renames


class RenameTests(unittest.TestCase):
    def test_replace_keeps_extension(self):
        self.assertEqual(
            build_new_name("draft-final.txt", find_text="draft", replace_text="notes"),
            "notes-final.txt",
        )

    def test_prefix_suffix_and_number(self):
        self.assertEqual(
            build_new_name("photo.jpg", prefix="trip_", suffix="_edited", number_start=1),
            "trip_photo_edited_01.jpg",
        )

    def test_plan_preserves_input_order(self):
        self.assertEqual(
            plan_renames(["a.txt", "b.txt"], prefix="new_"),
            [("a.txt", "new_a.txt"), ("b.txt", "new_b.txt")],
        )


if __name__ == "__main__":
    unittest.main()
