# video_editor.py
import numpy as np
from moviepy import VideoFileClip, AudioFileClip, concatenate_videoclips
import os

def create_synced_edit(video_path, audio_path, beats_path, output_path="synced_edit.mp4"):
    print("Loading video...")
    clip = VideoFileClip(video_path)
    audio = AudioFileClip(audio_path)

    # Load beats
    beat_times = np.load(beats_path)

    # Remove beats that exceed video duration
    beat_times = beat_times[beat_times < clip.duration]
    print(f"{len(beat_times)} beats after trimming to video length")

    # Create short clips around each beat
    subclips = []
    clip_duration = 0.7  # seconds per segment
    for i, t in enumerate(beat_times):
        start = max(0, t - clip_duration / 2)
        end = min(clip.duration, start + clip_duration)
        subclips.append(clip.subclipped(start, end))
        print(f"Processed beat {i+1}/{len(beat_times)} at {t:.2f}s")

    # Concatenate subclips and attach audio
    final = concatenate_videoclips(subclips, method="compose")
    final = final.with_audio(audio.with_duration(final.duration))

    # Write output
    final.write_videofile(output_path, codec="libx264", audio_codec="aac")
    print("✅ Video exported successfully!")

    return output_path
