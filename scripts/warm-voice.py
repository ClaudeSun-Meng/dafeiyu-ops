#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""大肥鱼语音「哑」后处理标准链：highpass 70 → lowpass 9k → 压缩 → loudnorm → mp3
用法：
    python warm-voice.py <输入wav> <输出mp3>
"""
import subprocess
import sys
import os

FFMPEG = r'C:\Users\Hello\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe'
FILTER = "highpass=f=70,lowpass=f=9000,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,alimiter=limit=0.98,loudnorm=I=-16:TP=-1.5:LRA=11"


def warm(inp: str, out_mp3: str) -> bool:
    if not os.path.isfile(inp):
        print(f"[ERR] 输入不存在: {inp}")
        return False
    os.makedirs(os.path.dirname(os.path.abspath(out_mp3)) or '.', exist_ok=True)
    tmp = os.path.splitext(out_mp3)[0] + '_warm.wav'
    cmd = [FFMPEG, '-y', '-v', 'error', '-i', inp, '-af', FILTER, '-ar', '44100', tmp]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print('[ERR] 处理失败:', r.stderr[:300])
        return False
    cmd2 = [FFMPEG, '-y', '-v', 'error', '-i', tmp, '-codec:a', 'libmp3lame', '-qscale:a', '4', out_mp3]
    r2 = subprocess.run(cmd2, capture_output=True, text=True)
    try:
        os.remove(tmp)
    except Exception:
        pass
    if r2.returncode != 0:
        print('[ERR] 转码失败:', r2.stderr[:300])
        return False
    print(f'[OK] {out_mp3} {os.path.getsize(out_mp3)/1024:.0f}KB')
    return True


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    sys.exit(0 if warm(sys.argv[1], sys.argv[2]) else 1)
