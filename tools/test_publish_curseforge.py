import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import publish_curseforge as cf


class PublicationTest(unittest.TestCase):
    def test_ranges(self):
        self.assertTrue(cf.supports("1.21.1", ">=1.21 <1.21.2"))
        self.assertFalse(cf.supports("1.21.2", ">=1.21 <1.21.2"))
        self.assertTrue(cf.supports("1.20.1", "[1.20.1,1.21)"))

    def test_patch_versions(self):
        names = ["26.1", "26.1.1", "26.1.2", "Fabric", "Client", "Server"]
        types = [dict(id=i, slug=v) for i, v in enumerate(
            ["minecraft-26-1", "modloader", "environment"])]
        versions = [dict(id=i, name=n, gameVersionTypeID=t)
                    for i, (n, t) in enumerate(zip(names, [0, 0, 0, 1, 2, 2]))]
        self.assertEqual(cf.version_ids(names, types, versions), list(range(6)))

    @patch("builtins.print")
    @patch.object(cf, "report")
    @patch.object(cf, "fetch_json", return_value={"data": None})
    @patch.object(cf, "public_files", return_value=[])
    @patch.object(cf, "version_ids", return_value=[1])
    @patch.object(cf, "upload")
    def test_resume(self, upload, *_):
        payload = dict(gameVersionNames=[], relations={"projects": []})
        batch = [(cf.Asset(n), Path(n), n, payload) for n in ("a.jar", "b.jar")]
        with TemporaryDirectory() as folder:
            receipt = Path(folder) / "receipt.json"
            cf.publish(batch, "fake", 0, receipt, dry_run=True)
            upload.assert_not_called()
            upload.side_effect = [101, cf.UploadRejected(), 102]
            with self.assertRaises(cf.UploadRejected):
                cf.publish(batch, "fake", 0, receipt)
            cf.publish(batch, "fake", 0, receipt)
            self.assertEqual(upload.call_count, 3)
            self.assertEqual([x["id"] for x in json.loads(receipt.read_text()).values()], [101, 102])
            receipt.write_text("{}")
            upload.side_effect = TimeoutError()
            with self.assertRaises(TimeoutError):
                cf.publish(batch, "fake", 0, receipt)
            with self.assertRaisesRegex(ValueError, "unknown"):
                cf.publish(batch, "fake", 0, receipt)
            self.assertEqual(upload.call_count, 4)


if __name__ == "__main__":
    unittest.main()
