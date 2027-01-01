import json
import unittest
import wave

import numpy as np

from check import RATE, check_cue, verify_streams
from prepare import DURATION, FPS, OUT, TOTAL, stamp


class WasherTests(unittest.TestCase):
    def test_clock(self):
        self.assertEqual(stamp(3.855), '00:00:03,855')
        self.assertEqual(stamp(59.9999), '00:01:00,000')

    def test_signal_lock(self):
        ref = np.random.default_rng(2).normal(size=3*RATE)
        result = check_cue(ref, np.roll(ref, 120), .4, 2.3)
        self.assertEqual(result['offset_ms'], 5)
        with self.assertRaises(ValueError):
            check_cue(ref, np.roll(ref, 1800), .4, 2.3)

    def test_stream_contract(self):
        a=dict(codec_type='audio',codec_name='aac',duration=DURATION,start_time=0)
        v=dict(a,codec_type='video',codec_name='h264',width=540,height=960,
               avg_frame_rate='24/1',nb_frames=TOTAL)
        verify_streams([a,v])
        for pair in [[v],[a,dict(v,width=432)],[a,dict(v,nb_frames=536)],
                     [a,dict(v,start_time=.1)],[dict(a,duration=30),v]]:
            with self.assertRaises(ValueError):
                verify_streams(pair)

    def test_layers(self):
        plan=json.loads((OUT/'audio/mix.json').read_text())
        cues=[c for c in plan['layers'] if c['bus']=='sfx']
        self.assertEqual(len(cues),13)
        end=0
        for cue in cues:
            self.assertAlmostEqual(cue['at'],end,places=5)
            with wave.open(str(OUT/cue['file'])) as wav:
                end+=wav.getnframes()/wav.getframerate()
        self.assertAlmostEqual(end,TOTAL/FPS,places=5)

    def test_source(self):
        root=OUT/'assets/studio3d/films/washer'
        timings=json.loads((root/'timing.json').read_text())
        self.assertEqual([c['text'] for c in timings],(root/'lines.txt').read_text().splitlines())
        self.assertGreaterEqual(DURATION-timings[-1]['t1'],2)
        anchors=json.loads((root/'anchors.json').read_text())
        self.assertTrue(all(str(n) in anchors for n in range(1072)))
        self.assertEqual(len(list((OUT/'assets/frames').glob('*.jpg'))),536)
