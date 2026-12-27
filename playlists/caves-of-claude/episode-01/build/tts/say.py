import sys, json, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[1] + '/kokoro-v1.0.onnx', sys.argv[1] + '/voices-v1.0.bin')
for key, text in json.load(open(sys.argv[2])).items():
    s, sr = k.create(text, voice=sys.argv[4], speed=float(sys.argv[5]), lang='en-us')
    sf.write(f'{sys.argv[3]}/{key}.wav', s, sr); print(key, round(len(s) / sr, 2), flush=True)
