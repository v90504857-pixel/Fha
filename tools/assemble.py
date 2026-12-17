"""Join the rendered segments, burn the captions, add the audio mix -> out/bell_story.mp4
usage: assemble.py <segments_dir> [out.mp4] [--partial]"""
import sys, os, glob, json, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
seg_dir = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else os.path.join(ROOT, 'out', 'bell_story.mp4')
partial = '--partial' in sys.argv
TL = json.load(open(os.path.join(ROOT, 'data', 'timeline.json'))); segs = sorted(glob.glob(os.path.join(seg_dir, '**', '*.mp4'), recursive=True), key=lambda p: os.path.basename(p))
print('segments:', len(segs))
if not partial:
    need = sum(max(1, 1) for _ in []) 
os.makedirs(os.path.dirname(out), exist_ok=True); os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)
lst = os.path.join(ROOT, 'build', 'concat.txt'); open(lst, 'w').write(''.join("file '%s'\n" % os.path.abspath(p) for p in segs))
raw = os.path.join(ROOT, 'build', 'video_noaudio.mp4')
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', raw])
n = int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', raw]).decode().strip())
print('video frames:', n, 'expected:', TL['frames'])
if n != TL['frames'] and not partial: print('WARNING: frame count differs from the audio length; the video will be padded/trimmed to the audio')
ass = os.path.join(ROOT, 'build', 'captions.ass').replace('\\', '/').replace(':', '\\:'); fd = ''
for d in ('/usr/share/fonts/truetype/dejavu', '/usr/share/fonts/dejavu', 'C:/Windows/Fonts'):
    if os.path.isdir(d): fd = ':fontsdir=' + d.replace(':', '\\:'); break
mix = os.path.join(ROOT, 'build', 'mix.wav'); dur = TL['duration']
cmd = ['ffmpeg', '-v', 'error', '-y', '-i', raw, '-i', mix, '-vf', "tpad=stop_mode=clone:stop_duration=2,ass='%s'%s" % (ass, fd), '-map', '0:v', '-map', '1:a',
       '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', '%.3f' % (dur if not partial else min(dur, n / 30.0)), '-movflags', '+faststart', out]
subprocess.check_call(cmd); print('wrote', out)
