# The Bell in the Grave - 2D stickmen in a 3D world (Blender + GitHub Actions)

Renders the whole 53-second short from your voice-over: 18 shots, every shot cut on the exact word it belongs to,
word-by-word captions, mouth flaps driven by the voice, sound effects and background music.

## Render it on GitHub (no setup on your PC)
1. Create a new GitHub repository and upload everything in this folder (keep the folder structure, including `.github/`).
2. Open the **Actions** tab -> **render-bell-story** -> **Run workflow**.
3. Pick a quality, press the green button, wait. When it finishes, download the artifact **bell-story-video** (`bell_story.mp4`).

| preset | size | use it for | rough render cost (GitHub runner time) |
|---|---|---|---|
| `draft` | 540x960, half the frames duplicated | checking timing, framing, lighting | about 1 hour in total, ~20 min on the clock (parallel) |
| `standard` | 720x1280 | review cut | about 4-6 hours total |
| `final` | 1080x1920 | the upload | about 10-25 hours total (public repos are free; private repos have a monthly minute limit) |

Run `draft` first, fix anything you want changed, then run `final`. For `final` a PC with a GPU is much faster: `./run_local.sh final`.

## How the sync works
* `data/words.json` holds the start/end time of every spoken word (220 words). The workflow can refine it with Whisper
  (`align` option); if Whisper cannot be installed it quietly keeps the included timings.
* `tools/plan.py` cuts the 18 shots on fixed *word indices* (`ANCHORS`) so shots move with the voice if timings change.
* Inside a shot, every action is anchored to a word, for example `ctx.W('signed')` is the moment "signed" is spoken
  (stamp lands, focus pulls to the paper). Captions, mouth flaps (`data/vo_env.json`) and sound effects use the same word times.
* The video length is the voice length: 1592 frames at 30 fps.

## Audio
* Voice = `assets/voice.mp3` (your file, untouched).
* Sound effects and a built-in dark-Victorian background score are synthesised in `tools/make_audio.py`.
  Background music is mixed at **35%** of the voice level (`BGM_LEVEL`), sound effects stay quiet (`SFX_LEVEL`).
  Change them in that file or set the env vars in the workflow.
* **Better music:** put a royalty-free track in `assets/music/` (mp3/wav/ogg). It replaces the built-in score, is looped/trimmed to length, faded in/out and ducked a little under speech.
* The bell pattern "three short, one long" is in `blender/shots.py` (`RINGS`) and `tools/make_audio.py`; both use the same times.

## Captions
Bold white word-by-word captions with a black outline and a simple slide-fade (no slam animation), burned in by ffmpeg from `build/captions.ass`
(`tools/make_captions.py`: font size, position).

## Files
```
assets/voice.mp3            the voice-over
data/words.json             word timings        data/transcript.txt  your transcript
shared/spec.py              which sprite poses/expressions exist (add a line to add a pose)
tools/                      sprites, cards, alignment, timeline, audio, captions, assembling
blender/lib/                helpers: materials, props (graveyard, houses, bells...), sets (rooms, street), 2D sprite actors, cameras
blender/shots.py, shots2.py the 18 shots (one function each)
.github/workflows/render.yml  the render pipeline (prep -> parallel render jobs -> assemble)
run_local.sh                same pipeline on your own machine
```

## Changing things
* **A shot looks wrong:** open `blender/shots.py` / `shots2.py`, find the function (`s6` = the street argument), change camera keys (`cam.key(time, position, look_at, lens)`), props or lighting, run `draft` again.
* **Quick preview of one frame locally:** `blender -b -P blender/render.py -- --shot 6 --preset look --still 534 --out out`
* **New character pose:** add `('pose','expression')` to `shared/spec.py`, then use `actor.set(time, 'pose', 'expression')`.
* **Another video:** replace `assets/voice.mp3`, `data/transcript.txt`, run `tools/align.py` + `tools/plan.py`, then adapt the shots.

## If something fails
* A render job fails with an OpenGL / EGL message: re-run the failed job (runner hiccup). Rendering uses Eevee in software mode on the GitHub runner.
* Whisper step fails: harmless, the included word timings are used. Set `align` to false to skip it.
* Frame count warning in the assemble step: the video is padded/trimmed to the exact voice length.

## Honest limits
Everything (models, sky, props, characters) is built from code, so it is a stylised look, not a hand-modelled asset-pack look.
Characters are flat 2D cut-outs with stepped "hand-drawn" wobble, expression swaps and voice-driven mouths; they do not walk with limb animation.
Test stills of every shot were checked at small size only; run `draft` first.
