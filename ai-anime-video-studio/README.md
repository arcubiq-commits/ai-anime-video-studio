
# AI Anime Video Studio (Free Edition)

A starter project for creating long-form 1080p anime-style videos from still images.
It adds slow camera motion (Ken Burns/zoom-pan), Hindi dialogue narration (optional
gTTS), optional per-scene voice files, background music, and MP4 assembly with FFmpeg.

## What this version does
- Build a scene list in a Streamlit web app.
- Upload one image per scene and optionally enter Hindi dialogue.
- Export a portable project ZIP containing `project.json` and images.
- Render the ZIP in Google Colab or on a computer with FFmpeg.
- Render 1920x1080, 30 fps H.264 MP4.
- Resume-friendly: completed scene clips are retained in the render folder.

## Important free-tier limits
GitHub stores code; it is not an unlimited video-rendering server. Google Colab's free
compute/GPU availability and session duration vary, and sessions can end. Store project
ZIPs and final renders in Google Drive and render in batches. A 30-minute 1080p file can
be several GB depending on bitrate. This project uses still-image motion, not generative
image-to-video footage.

## 1. Create the GitHub repository
1. Sign in at https://github.com
2. Create a repository named `ai-anime-video-studio`.
3. Choose Public (simplest for free Streamlit Community Cloud) or Private.
4. Upload the contents of this folder, keeping the folder structure.

## 2. Deploy the scene-builder web app
1. Open https://share.streamlit.io and sign in with GitHub.
2. Click **Create app**.
3. Select your repository, branch `main`, and main file path `studio/app.py`.
4. Deploy. The app lets you add scenes, upload images, set durations, enter dialogue,
   and download a project ZIP.
5. Keep large media in Drive; Streamlit app storage is not your permanent asset store.

## 3. Render in Google Colab
1. Open `notebooks/Render_in_Colab.ipynb` in GitHub.
2. In GitHub, open the notebook and choose **Open in Colab** (or upload it to Colab).
3. Run cells in order. Mount Google Drive when prompted.
4. Upload your exported project ZIP to `/content/drive/MyDrive/AnimeStudio/projects/`.
5. Set `PROJECT_ZIP` in the notebook cell to that ZIP path.
6. Run the render cell. Output is saved to `MyDrive/AnimeStudio/renders/`.

## 4. Local rendering (optional)
Install Python 3.10+ and FFmpeg, then:
```bash
pip install -r requirements.txt
python render.py --project /path/to/project.zip --output final_video.mp4
```

## Project ZIP format
```json
{
  "title": "Episode 1",
  "fps": 30,
  "width": 1920,
  "height": 1080,
  "scenes": [
    {
      "id": 1,
      "duration": 8,
      "image": "images/scene_001.png",
      "dialogue": "नमस्ते दुनिया",
      "voice": null,
      "motion": "zoom_in"
    }
  ],
  "music": null
}
```

Motion values: `zoom_in`, `zoom_out`, `pan_left`, `pan_right`, `static`.
The builder currently exports `zoom_in` by default. Edit `project.json` if needed.

## Hindi voice
The renderer uses gTTS only when a scene has dialogue and no uploaded voice file.
gTTS requires an internet connection and is an unofficial dependency on Google's
Translate TTS service; availability/voice behavior can change. For dependable
production, record or upload your own licensed narration audio per scene.

## Tips for 30+ minute episodes
- Start with 8–10 second scenes. 30 minutes = about 180–225 scenes.
- Render a 1-minute test first to check image framing, dialogue timing and audio levels.
- Use consistent character reference images and naming in your image-generation workflow.
- Render in batches of 20–40 scenes if Colab disconnects. A Colab runtime reset may erase its local `/content` work folder, so keep the source ZIP in Drive and rerun if the temporary clips are lost.
- Use only images, voices, music and sound effects you have rights to use.
