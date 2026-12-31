import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from scipy.io.wavfile import write

from engine.eleven import prepare


class ElevenTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.script = self.root/"show.txt"
        self.config = self.root/"audio.json"
        self.script.write_text("Robot: Hi\nRobot: Hi\n@sound chime\nStar: OK\n@sound chime\n@pause 1")
        self.settings = dict(voices={"Robot":"voice1","Star":"voice2"},
                             effects={"chime":{"prompt":"soft bell","seconds":1}})
        buf = io.BytesIO()
        write(buf,24000,(np.sin(np.arange(4800)*.1)*8000).astype("int16"))
        self.audio = buf.getvalue()
        self.output = self.root/"out/show/eleven"
        network = patch("engine.voice.HTTPSConnection")
        self.connection = network.start()
        self.addCleanup(network.stop)
        self.http = self.connection.return_value
        response = self.http.getresponse.return_value
        response.status = 200
        response.read.return_value = self.audio
        response.getheader.side_effect = {"character-cost":"3","request-id":"req"}.get
        auth = patch("engine.voice.key",return_value="mock-only")
        auth.start()
        self.addCleanup(auth.stop)

    def execute(self, **opts):
        self.config.write_text(json.dumps(self.settings))
        with contextlib.redirect_stdout(io.StringIO()):
            return prepare(self.script,self.config,**opts)

    def test_estimate_and_limit_never_send(self):
        self.assertEqual(self.execute()["estimated_new_credits"],44)
        for opts in [dict(generate=True),dict(generate=True,limit=43),dict(mix_only=True)]:
            with self.assertRaises(ValueError):
                self.execute(**opts)
        self.connection.assert_not_called()

    def test_requests_cache_and_one_changed_line(self):
        report = self.execute(generate=True,limit=55)
        self.assertEqual(report["actual_credits"],9)
        calls = self.http.request.call_args_list
        self.assertEqual(len(calls),3)
        self.assertEqual(calls[0].args[1],"/v1/text-to-speech/voice1?output_format=mp3_44100_128")
        self.assertIn("/v1/sound-generation?",calls[2].args[1])
        self.assertEqual(json.loads(calls[2].kwargs["body"])["duration_seconds"],1.)
        self.assertNotIn("mock-only",json.dumps(report))
        self.assertEqual(self.execute()["estimated_new_credits"],0)
        self.script.write_text(self.script.read_text().replace("OK","Ready!"))
        self.assertEqual(self.execute(generate=True,limit=6)["estimated_new_credits"],6)
        self.assertEqual(len(calls),4)
        self.assertEqual(len(list((self.output/"receipts").glob("*.json"))),2)

    def test_failed_request_blocks_automatic_retry(self):
        self.http.request.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            self.execute(generate=True,limit=50)
        with self.assertRaisesRegex(ValueError,"prior request"):
            self.execute(generate=True,limit=50)
        self.assertEqual(self.http.request.call_count,1)

    def test_unknown_cost_and_provider_overage(self):
        self.http.getresponse.return_value.getheader.side_effect = lambda key: None
        self.assertIsNone(self.execute(generate=True,limit=44)["actual_credits"])
        self.script.write_text("Robot: Yo\nStar: Bye")
        self.http.getresponse.return_value.getheader.side_effect = {"character-cost":"8"}.get
        with self.assertRaisesRegex(ValueError,"budget"):
            self.execute(generate=True,limit=5)
        self.assertEqual(self.http.request.call_count,4)

    def test_local_clips_and_mixer(self):
        self.script.write_text("Robot <hi.wav>: Hi\n@sound chime\n@pause 1")
        self.settings["effects"]["chime"]["file"] = "bell.wav"
        for name in ("hi.wav","bell.wav"):
            (self.root/name).write_bytes(self.audio)
        report = self.execute(clips=self.root, mix_only=True)
        self.assertEqual(report["actual_credits"],0)
        self.assertTrue((self.output/"mix.wav").exists())
        data = json.loads((self.output/"timeline.json").read_text())
        self.assertEqual(data["beats"][0]["frames"],6)
        self.settings["effects"]["chime"]["file"] = "../bell.wav"
        with self.assertRaises(ValueError):
            self.execute(clips=self.root,generate=True,limit=100)
        self.connection.assert_not_called()
