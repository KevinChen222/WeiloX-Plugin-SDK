"""Generate the original three-note, low-level PCM playback fixture."""
from math import pi, sin
from pathlib import Path
import struct
import wave

rate = 8000
with wave.open(str(Path(__file__).with_suffix(".wav")), "wb") as out:
    out.setparams((1, 2, rate, 0, "NONE", "not compressed"))
    for frequency in (330, 440, 550):
        for index in range(4 * rate):
            t = index / rate
            envelope = min(1, 40*t, 40*(4-t))
            sample = round(1600 * envelope * sin(2*pi*frequency*t))
            out.writeframesraw(struct.pack("<h", sample))
