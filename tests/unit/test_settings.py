import tempfile
import unittest
from pathlib import Path

from linux_tv import settings
from linux_tv.settings import SettingsError, parse


def service(**changes):
    return {"service": [{"name": "Netflix", "url": "https://www.netflix.com/", **changes}]}


class SettingsTest(unittest.TestCase):
    def test_the_default_file_is_valid(self):
        loaded = settings.load(settings.DEFAULT)
        self.assertEqual(len(loaded.services), 8)
        self.assertEqual([s.name for s in loaded.services if s.keeps_playing], ["Spotify"])

    def test_hidden_services_are_left_out(self):
        self.assertEqual(parse(service(hidden=True)).services, ())

    def test_names_become_distinct_ids(self):
        ids = [parse(service(name=n)).services[0].id for n in ("Disney", "Disney+", "日本", "中国", "../../etc")]
        self.assertEqual(ids[:2], ["disney", "disney-plus"])
        self.assertEqual(len(set(ids)), 5)
        for i in ids:
            self.assertRegex(i, r"^[a-z0-9-]+$")

    def test_mistakes_are_explained(self):
        for data, words in (
            (service(url="netflix.com"), "https://"),
            (service(url="javascript:alert(1)"), "https://"),
            (service(url=""), "either a url or a command"),
            (service(command=["mpv"]), "either a url or a command"),
            (service(color="red"), "#1db954"),
            (service(color='#fff000;}'), "#1db954"),
            (service(icon="nope"), "built-in icon"),
            (service(icon="../home"), "built-in icon"),
            (service(icon="/no/such.png"), "/no/such.png"),
            (service(on_home="stop"), "pause"),
            (service(hidden="yes"), "true or false"),
            (service(colour="#ffffff"), "colour"),
            ({"service": service()["service"] * 2}, "two services"),
            ({"service": [{"url": "https://a.b"}]}, "no name"),
            ({"service": "Netflix"}, "[[service]]"),
            ({"home_keys": []}, "at least one"),
            ({"home_keys": ["F1 exec rm"]}, "key name"),
            ({"home_keys": ["F1\nexec rm"]}, "key name"),
            ({"home_keys": "F1"}, "list"),
            ({"text_size": 9}, "0.5 to 2"),
            ({"text_size": True}, "number"),
            ({"scale": "big"}, "number"),
            ({"browser": 5}, "quotes"),
        ):
            with self.subTest(data=data), self.assertRaises(SettingsError) as caught:
                parse(data)
            self.assertIn(words, str(caught.exception))

    def test_broken_files_are_explained(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "settings.toml"
            with self.assertRaises(SettingsError):
                settings.load(path)
            for content in (b"text_size = ", b"\xff\xfe"):
                path.write_bytes(content)
                with self.assertRaises(SettingsError):
                    settings.load(path)


if __name__ == "__main__":
    unittest.main()
