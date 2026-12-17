"""Speech loudness per video frame (for mouth flaps) -> data/vo_env.json"""
import subprocess, os, json, numpy as np
ROOT = os.path.join(os.path.dirname(__file__), '..')
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, 'assets', 'voice.mp3'), '-ac', '1', '-ar', '16000', '-f', 's16le', '-'])
a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
n = int(len(a) / 16000 * 30) + 2; hop = 16000 / 30
env = np.array([np.sqrt(np.mean(a[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-9) for i in range(n)]) if False else np.array([np.sqrt(np.mean(a[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-9) if int(i * hop) < len(a) else 0.0 for i in range(n)])
env = np.nan_to_num(np.convolve(env, [0.25, 0.5, 0.25], "same")); env = np.clip(env / (np.percentile(env, 95) + 1e-6), 0, 1.2)
json.dump([round(float(x), 3) for x in env], open(os.path.join(ROOT, 'data', 'vo_env.json'), 'w'))
print('env frames', n)
