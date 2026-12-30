
import io, json, zipfile
from pathlib import Path
import streamlit as st
from PIL import Image

st.set_page_config(page_title="AI Anime Video Studio", page_icon="🎬", layout="wide")
st.title("🎬 AI Anime Video Studio")
st.caption("Build a scene-by-scene project for 1080p anime-style video rendering.")

if "scenes" not in st.session_state:
    st.session_state.scenes = []

with st.sidebar:
    st.header("Project settings")
    title = st.text_input("Project title", "My Anime Episode")
    fps = st.selectbox("Frame rate", [24, 25, 30], index=2)
    st.info("This builder prepares scenes. Render the exported ZIP in Google Colab.")
    if st.button("Add scene", type="primary", use_container_width=True):
        st.session_state.scenes.append({
            "id": len(st.session_state.scenes)+1,
            "duration": 8,
            "dialogue": "",
            "motion": "zoom_in",
            "image_bytes": None,
            "image_name": None,
            "voice_bytes": None,
            "voice_name": None,
        })

st.subheader("Scene timeline")
st.write("Add one scene per shot. Upload an image for each scene. Dialogue is optional.")
if not st.session_state.scenes:
    st.warning("No scenes yet. Click **Add scene** in the left sidebar.")
else:
    for idx, scene in enumerate(st.session_state.scenes):
        with st.expander(f"Scene {idx+1}", expanded=(idx == 0)):
            c1, c2 = st.columns([1, 2])
            with c1:
                image_file = st.file_uploader("Anime image", type=["png","jpg","jpeg","webp"],
                                              key=f"img_{idx}")
                if image_file:
                    scene["image_bytes"] = image_file.getvalue()
                    scene["image_name"] = image_file.name
                    st.image(Image.open(io.BytesIO(scene["image_bytes"])), use_container_width=True)
            with c2:
                scene["duration"] = st.number_input("Duration (seconds)", min_value=2, max_value=60,
                                                    value=int(scene["duration"]), key=f"dur_{idx}")
                scene["motion"] = st.selectbox("Camera motion",
                    ["zoom_in","zoom_out","pan_left","pan_right","static"],
                    index=["zoom_in","zoom_out","pan_left","pan_right","static"].index(scene["motion"]),
                    key=f"motion_{idx}")
                scene["dialogue"] = st.text_area("Hindi dialogue / narration (optional)",
                    value=scene["dialogue"], key=f"dlg_{idx}", height=100)
                voice_file = st.file_uploader("Recorded voice for this scene (optional)",
                    type=["mp3","wav","m4a"], key=f"voice_{idx}")
                if voice_file:
                    scene["voice_bytes"] = voice_file.getvalue()
                    scene["voice_name"] = voice_file.name
            if st.button("Remove this scene", key=f"remove_{idx}"):
                st.session_state.scenes.pop(idx)
                st.rerun()

st.divider()
music = st.file_uploader("Background music (optional; MP3/WAV)", type=["mp3","wav","m4a"])
if music:
    st.caption(f"Music selected: {music.name}")

total = sum(int(s["duration"]) for s in st.session_state.scenes)
st.metric("Total planned duration", f"{total//60} min {total%60} sec")
st.caption(f"Scenes: {len(st.session_state.scenes)} · Output target: 1920×1080")

def make_zip():
    mem = io.BytesIO()
    with zipfile.ZipFile(mem, "w", zipfile.ZIP_DEFLATED) as z:
        project = {"title": title, "fps": int(fps), "width": 1920, "height": 1080,
                   "scenes": [], "music": None}
        for i, s in enumerate(st.session_state.scenes, start=1):
            if not s["image_bytes"]:
                raise ValueError(f"Scene {i} is missing an image.")
            image_path = f"images/scene_{i:03d}{Path(s['image_name']).suffix.lower()}"
            z.writestr(image_path, s["image_bytes"])
            voice_path = None
            if s["voice_bytes"]:
                voice_path = f"voices/voice_{i:03d}{Path(s['voice_name']).suffix.lower()}"
                z.writestr(voice_path, s["voice_bytes"])
            project["scenes"].append({
                "id": i, "duration": int(s["duration"]), "image": image_path,
                "dialogue": s["dialogue"].strip(), "voice": voice_path,
                "motion": s["motion"]
            })
        if music:
            music_path = f"audio/music{Path(music.name).suffix.lower()}"
            z.writestr(music_path, music.getvalue())
            project["music"] = music_path
        z.writestr("project.json", json.dumps(project, ensure_ascii=False, indent=2))
        z.writestr("README.txt", "Render this project ZIP using the AI Anime Video Studio Colab notebook.")
    mem.seek(0)
    return mem.getvalue()

if st.button("📦 Export project ZIP", type="primary", disabled=(len(st.session_state.scenes)==0)):
    try:
        payload = make_zip()
        st.download_button("Download project ZIP", payload,
            file_name="anime_video_project.zip", mime="application/zip")
        st.success("Project ZIP is ready. Download it, then upload it to Google Drive.")
    except Exception as e:
        st.error(str(e))
