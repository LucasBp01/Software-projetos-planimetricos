import base64
import io
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from model import Project, sample
from documents import plan

class SheetSettingsTests(unittest.TestCase):
    def test_legacy_project(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"old.json"
            p=sample()
            p.save(path)
            data=json.loads(path.read_text(encoding="utf-8"))
            for key in ("aerial_image","show_hatch","show_dimensions","plan_scale"):
                data.pop(key)
            path.write_text(json.dumps(data),encoding="utf-8")
            loaded=Project.load(path)
            self.assertTrue(loaded.show_hatch)
            self.assertEqual(loaded.plan_scale,0)

    def test_image_and_settings(self):
        with tempfile.TemporaryDirectory() as folder:
            buf=io.BytesIO()
            Image.new("RGB",(300,150),"green").save(buf,format="PNG")
            p=sample()
            p.aerial_image=base64.b64encode(buf.getvalue()).decode("ascii")
            p.show_hatch=False
            p.show_dimensions=False
            p.plan_scale=1000
            path=Path(folder)/"plan.pdf"
            plan(p,path)
            self.assertTrue(path.read_bytes().startswith(b"%PDF"))
            p.plan_scale=1
            with self.assertRaises(ValueError):
                plan(p,path)
