
import argparse, json, os, shutil, subprocess, sys, zipfile
from pathlib import Path
from gtts import gTTS

def run(cmd):
    print("RUN:", " ".join(map(str, cmd)), flush=True)
    subprocess.run(cmd, check=True)

def has_ffmpeg():
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("FFmpeg not found. Install FFmpeg before rendering.")

def make_silence(path, duration):
    run(["ffmpeg","-y","-f","lavfi","-i","anullsrc=r=44100:cl=stereo",
         "-t",str(duration),"-q:a","9","-acodec","libmp3lame",str(path)])

def fit_filter(width, height, fps, duration, motion):
    frames = max(1, int(duration * fps))
    base = f"scale={width*2}:{height*2}:force_original_aspect_ratio=increase,crop={width*2}:{height*2},"
    if motion == "zoom_out":
        zp = f"zoompan=z='if(eq(on,1),1.08,max(1.0,zoom-0.0008))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={fps}"
    elif motion == "pan_left":
        zp = f"zoompan=z='1.08':x='(iw-iw/zoom)*(1-on/{frames})':y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={fps}"
    elif motion == "pan_right":
        zp = f"zoompan=z='1.08':x='(iw-iw/zoom)*(on/{frames})':y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={fps}"
    elif motion == "static":
        zp = f"zoompan=z='1.0':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={fps}"
    else:
        zp = f"zoompan=z='min(1.08,1+on*0.0008)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={fps}"
    return base + zp + ",format=yuv420p"

def render(project_zip, output, workdir):
    has_ffmpeg()
    work = Path(workdir)
    # Keep the work directory so completed scene clips can be reused on reruns.
    work.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(project_zip) as z:
        z.extractall(work)
    config = json.loads((work/"project.json").read_text(encoding="utf-8"))
    width, height, fps = int(config.get("width",1920)), int(config.get("height",1080)), int(config.get("fps",30))
    clips_dir = work/"rendered_clips"
    clips_dir.mkdir(exist_ok=True)
    concat_file = clips_dir/"concat.txt"
    clip_paths = []
    for n, scene in enumerate(config["scenes"], start=1):
        image = work/scene["image"]
        duration = float(scene.get("duration",8))
        motion = scene.get("motion","zoom_in")
        audio = None
        voice = scene.get("voice")
        if voice and (work/voice).exists():
            audio = work/voice
        elif scene.get("dialogue","").strip():
            audio = clips_dir/f"tts_{n:04d}.mp3"
            if not audio.exists():
                gTTS(text=scene["dialogue"], lang="hi").save(str(audio))
        else:
            audio = clips_dir/f"silence_{n:04d}.mp3"
            if not audio.exists():
                make_silence(audio, duration)
        clip = clips_dir/f"scene_{n:04d}.mp4"
        if clip.exists():
            clip_paths.append(clip)
            print(f"Skipping existing clip {clip.name}")
            continue
        vf = fit_filter(width,height,fps,duration,motion)
        run(["ffmpeg","-y","-loop","1","-i",str(image),"-i",str(audio),
             "-vf",vf,"-t",str(duration),"-r",str(fps),
             "-af",f"apad,atrim=0:{duration},volume=1.0",
             "-c:v","libx264","-preset","veryfast","-crf","20",
             "-pix_fmt","yuv420p","-c:a","aac","-b:a","160k",
             "-shortest",str(clip)])
        clip_paths.append(clip)
    with concat_file.open("w",encoding="utf-8") as f:
        for p in clip_paths:
            f.write(f"file '{p.as_posix()}'\n")
    silent_or_voiced = clips_dir/"joined.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat_file),
         "-c","copy",str(silent_or_voiced)])
    music = config.get("music")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    if music and (work/music).exists():
        run(["ffmpeg","-y","-i",str(silent_or_voiced),"-stream_loop","-1","-i",str(work/music),
             "-filter_complex","[1:a]volume=0.16[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[a]",
             "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k",
             "-shortest",str(output)])
    else:
        shutil.copy2(silent_or_voiced, output)
    print(f"DONE: {output}")

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--project",required=True)
    p.add_argument("--output",default="final_video.mp4")
    p.add_argument("--workdir",default="anime_work")
    a=p.parse_args()
    render(a.project,a.output,a.workdir)
