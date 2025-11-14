import streamlit as st
import tempfile
import os
from beat_detector import detect_beats
from video_editor import create_synced_edit

st.set_page_config(page_title="BeatSync Online", layout="wide")
st.title("🎵 BeatSync Online - Sync Your Video to Music")

# --- UPLOAD FILES ---
st.header("Step 1: Upload your files")
uploaded_audio = st.file_uploader("Upload audio (mp3/wav/m4a)", type=["mp3", "wav", "m4a"])
uploaded_video = st.file_uploader("Upload video (mp4)", type=["mp4"])

if uploaded_audio and uploaded_video:
    with st.spinner("Processing..."):

        # --- TEMPORARY FILES ---
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_audio:
            tmp_audio.write(uploaded_audio.getvalue())
            audio_path = tmp_audio.name

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp_video:
            tmp_video.write(uploaded_video.getvalue())
            video_path = tmp_video.name

        with tempfile.NamedTemporaryFile(delete=False, suffix=".npy") as tmp_beats:
            beats_path = tmp_beats.name

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp_output:
            output_path = tmp_output.name

        # --- DETECT BEATS ---
        beats = detect_beats(audio_path, beats_path=beats_path, min_interval=0.8)
        st.success(f"Detected {len(beats)} beats")

        # --- CREATE SYNCED VIDEO ---
        try:
            create_synced_edit(video_path, audio_path, beats_path, output_path)
            st.success("✅ Video synced successfully!")

            # --- PROVIDE DOWNLOAD LINK ---
            with open(output_path, "rb") as f:
                st.download_button(
                    label="Download synced video",
                    data=f,
                    file_name="synced_video.mp4",
                    mime="video/mp4"
                )

        except Exception as e:
            st.error(f"Error creating synced video: {e}")

        finally:
            # --- CLEANUP TEMP FILES ---
            for f in [audio_path, video_path, beats_path, output_path]:
                if os.path.exists(f):
                    os.remove(f)
