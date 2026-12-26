import os
import tempfile
import unittest
from pathlib import Path

from moviepy import ColorClip, VideoFileClip

from concat_videos import concat_videos


class TestExport(unittest.TestCase):
    def test_export(self):
        with tempfile.TemporaryDirectory() as directory:
            previous = Path.cwd()
            try:
                os.chdir(directory)
                with ColorClip((32, 32), color=(255, 0, 0), duration=2) as source:
                    source.write_videofile("in.mp4", fps=8, audio=False, logger=None)
                segments = [
                    {"file": "in.mp4", "duration": 1, "transition": "fadein"},
                    {"file": "in.mp4", "transition": "crossfade"},
                    {"file": "in.mp4", "duration": 1, "transition": "fadeout"},
                ]
                for path in ("out.mp4", "nested/out.mp4"):
                    concat_videos({
                        "global_settings": {"output_file": path, "fps": 8},
                        "segments": segments,
                    })
                    with VideoFileClip(path) as video:
                        self.assertAlmostEqual(video.duration, 4, delta=0.125)
                        self.assertLess(video.get_frame(0)[0, 0, 0], 30)
                        self.assertGreater(video.get_frame(2.5)[0, 0, 0], 200)
                        self.assertLess(video.get_frame(3.875)[0, 0, 0], 65)
            finally:
                os.chdir(previous)
