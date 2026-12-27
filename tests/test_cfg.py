import unittest

import tomlkit

from pipupdater.cfg import deep_update


class ConfigImportTests(unittest.TestCase):
    def merge(self, defaults, existing):
        source = tomlkit.loads(defaults)
        merged = deep_update(source, tomlkit.loads(existing))
        saved = merged.as_string()
        self.assertEqual(tomlkit.loads(saved).unwrap(), merged.unwrap())
        self.assertEqual(deep_update(source, tomlkit.loads(saved)).as_string(), saved)
        return saved

    def test_new_boolean_in_existing_table(self):
        merged = self.merge(
            "[logger]\ndebug = false # default\n"
            "# Keep pip output\n# in a file\npipoutput = false    # --save-pip\n",
            "[logger.extra]\ncustom = 1\n[logger]\ndebug = true # my choice",
        )
        self.assertEqual(tomlkit.loads(merged)["logger"]["extra"]["custom"], 1)
        self.assertIn("debug = true # my choice", merged)
        self.assertIn("# Keep pip output\n# in a file\npipoutput = false    # --save-pip", merged)
        self.assertNotIn("# default", merged)

    def test_new_table_and_file_comments(self):
        merged = self.merge(
            '# Settings\n\nprefixes = ["new"]\n\n# Log settings\n'
            '[logger]\ndebug = false # --debug\n',
            'prefixes = [\n    "custom",\n]\n',
        )
        self.assertTrue(merged.startswith("# Settings\n\n"))
        self.assertIn("# Log settings\n[logger]\ndebug = false # --debug", merged)
        self.assertEqual(tomlkit.loads(merged)["prefixes"], ["custom", "new"])

    def test_header_after_existing_table(self):
        merged = self.merge(
            "[first]\nx = 1\n\n# Next section\n[second]\ny = 2\n",
            "[first]\nx = 3",
        )
        self.assertIn("# Next section\n[second]", merged)
