import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

DUR = 0.25
SR = 44100
TAU = 2 * np.pi
N_SAMPLES = int(round(DUR * SR))


def span(d):
    return np.arange(int(round(d * SR))) / SR


def filt(x, fc, btype='low'):
    wn = fc / (0.5 * SR) if np.isscalar(fc) else np.asarray(fc) / (0.5 * SR)
    return lfilter(*butter(2, wn, btype=btype), x)


rng = np.random.default_rng(7)
mix = np.zeros((2, N_SAMPLES), dtype=np.float64)


def put(x, t0, g=1, pan=0.5):
    i = max(0, int(round(t0 * SR)))
    n = max(0, min(len(x), N_SAMPLES - i))
    if n:
        mix[0, i:i + n] += x[:n] * g * (1 - pan)
        mix[1, i:i + n] += x[:n] * g * pan


t = span(DUR)
room = filt(rng.standard_normal(N_SAMPLES), 260, 'low') * 0.02
mix[0] += room
mix[1] += room

n_roll = int(round(0.24 * SR))
roll = filt(rng.standard_normal(n_roll), (1200, 3600), 'bandpass') * filt(rng.standard_normal(n_roll), 700, 'low')
env = np.exp(-4.0 * np.linspace(0, 1, n_roll))
put(roll * env * 0.10, 0.0, 1.0, 0.42)

thud = np.zeros(int(round(0.12 * SR)))
tt = span(0.12)
thud += (np.sin(TAU * 320 * tt) * np.exp(-38 * tt) * 0.5)
thud += (rng.standard_normal(len(tt)) * np.exp(-90 * tt) * 0.35)
put(thud, 0.215, 0.55, 0.58)

peak = float(np.max(np.abs(mix)))
assert np.isfinite(peak) and peak > 1e-3 and mix.shape == (2, N_SAMPLES)
wavfile.write('build/audio.wav', SR, (mix.T / max(peak, 1.0) * 0.88 * 32767).astype(np.int16))
print('audio: %d samples, peak %.4f' % (N_SAMPLES, peak))
