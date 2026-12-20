# Suara Beacon (GM-06), dibuat dari rumus (tanpa rekaman / lisensi luar): python beacon_sfx.py
#   BeaconCharge.wav = dengung batu yang bisa diulang; nadanya dinaikkan di game lewat PlaybackSpeed.
#   BeaconBurst.wav  = dentum rendah + embusan angin + kilau lembut. Nada tinggi diredam supaya tidak nyaring.
import numpy as np, wave, os
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 44100; rng = np.random.default_rng(7)
def band(n, lo, hi):      # derau berpita; mulus bila diulang karena dibuat di ranah frekuensi
    f = np.fft.rfftfreq(n, 1 / SR); s = np.exp(1j * rng.uniform(0, 2 * np.pi, len(f))) * (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4))
    x = np.fft.irfft(s, n); return x / np.abs(x).max()
def save(name, x, peak):
    x = x / np.abs(x).max() * peak
    with wave.open(f'{HERE}/{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    print(name, round(len(x) / SR, 2), 'dtk')
n = SR * 2; t = np.arange(n) / SR      # semua frekuensi kelipatan 0,5 Hz supaya sambungannya mulus
hum = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((55, 1), (82.5, .7), (110, .6), (165, .35), (220.5, .22), (330, .1)))
save('BeaconCharge', hum * (1 + .25 * np.sin(2 * np.pi * 3 * t)) + band(n, 60, 380) * .9, .6)
n = int(SR * 3.6); t = np.arange(n) / SR
boom = np.sin(2 * np.pi * (46 * t + 9 * (1 - np.exp(-t * 9)))) * np.exp(-t * 2.6)
wind = band(n, 120, 1100) * np.minimum(t / .12, 1) * np.exp(-t * 1.5)
glow = sum(a * np.sin(2 * np.pi * f * t + i) * np.minimum(t / (.05 + i * .06), 1) * np.exp(-t * (1.3 + i * .25)) for i, (f, a) in enumerate(((220, .5), (330, .4), (440, .3), (554.4, .2), (660, .14))))
save('BeaconBurst', (boom * 1.1 + wind * 1.2 + glow * .45) * np.minimum((t[-1] - t) / .5, 1), .85)
