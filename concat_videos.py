import json
from contextlib import ExitStack
from pathlib import Path

from moviepy import VideoFileClip, concatenate_videoclips, vfx


def load_config(path="video_config.json"):
    with open(path, encoding="utf-8") as stream:
        return json.load(stream)


def build_clip(source, segment):
    duration = segment.get("duration")
    clip = source if duration is None else source.subclipped(0, duration)
    effect = {
        "fadein": vfx.FadeIn,
        "fadeout": vfx.FadeOut,
        "crossfade": vfx.CrossFadeIn,
    }.get(segment.get("transition"))
    return clip.with_effects([effect(1)]) if effect else clip


def concat_videos(cfg):
    settings = cfg["global_settings"]
    output = Path(settings["output_file"])
    if not cfg["segments"]:
        raise ValueError("At least one segment is required")
    with ExitStack() as stack:
        clips = []
        for segment in cfg["segments"]:
            source = stack.enter_context(VideoFileClip(segment["file"]))
            clips.append(build_clip(source, segment))
        final = stack.enter_context(concatenate_videoclips(clips, method="compose"))
        output.parent.mkdir(parents=True, exist_ok=True)
        final.write_videofile(str(output), fps=settings["fps"])


if __name__ == "__main__":
    config = load_config()
    concat_videos(config)
    print("✅ Final video created:", config["global_settings"]["output_file"])
