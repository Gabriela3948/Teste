# Trilha do video "Cercas virtuais" gerada por codigo (numpy puro, sem samples nem servicos externos).
# 120 BPM (15 quadros por tempo a 30 fps): as trocas de cena caem em cima dos tempos ou meios tempos.
# Uso: python3 scripts/trilha_cercas.py <saida.wav> [<buzz.wav>]
import sys
import wave

import numpy as np

SR = 44100
BPM = 120.0
BEAT = 60.0 / BPM
TOTAL_BEATS = 58  # 29 s
N = int((TOTAL_BEATS * BEAT + 0.5) * SR)
rng = np.random.default_rng(11)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def bus():
    return np.zeros((2, N))


def put(b, beat, sig, gl=1.0, gr=1.0):
    """Soma um sinal mono (ou estereo) no barramento, comecando no tempo dado (em tempos)."""
    i = int(round(beat * BEAT * SR))
    if i >= N or i < 0:
        return
    if sig.ndim == 1:
        n = min(len(sig), N - i)
        b[0, i:i + n] += sig[:n] * gl
        b[1, i:i + n] += sig[:n] * gr
    else:
        n = min(sig.shape[1], N - i)
        b[0, i:i + n] += sig[0, :n] * gl
        b[1, i:i + n] += sig[1, :n] * gr


def fft_eq(x, curve):
    """Filtro de fase zero: curve(freqs) devolve o ganho por frequencia."""
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(x.shape[-1], 1.0 / SR)
    return np.fft.irfft(X * curve(fr), x.shape[-1])


def lowpass(fc, order=2):
    return lambda fr: 1.0 / np.sqrt(1.0 + (fr / fc) ** (2 * order))


def highpass(fc, order=2):
    return lambda fr: 1.0 / np.sqrt(1.0 + (fc / np.maximum(fr, 1e-6)) ** (2 * order))


# ---------- instrumentos ----------
def pluck(f, dur=0.5, bright=1.0, vel=1.0):
    """Sintetizador de ataque curto: serra aditiva em que os harmonicos altos morrem primeiro."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    kmax = int(min(22, (SR * 0.42) // f))
    for k in range(1, kmax + 1):
        out += (1.0 / k) * np.exp(-t * (5.0 + (k - 1) * 3.0 / bright)) * np.sin(2 * np.pi * k * f * t)
    env = np.minimum(1.0, t / 0.004) * np.minimum(1.0, (dur - t) / 0.03)
    return out * env * vel


def pad_chord(notes, beats, fc=850.0):
    """Acorde sustentado, quente e largo no estereo (serras filtradas, levemente desafinadas)."""
    dur = beats * BEAT + 0.5
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros((2, n))
    for m in notes:
        f0 = hz(m)
        for det, gl, gr in ((-0.08, 1.0, 0.35), (0.08, 0.35, 1.0), (0.0, 0.6, 0.6)):
            f = f0 * 2 ** (det / 12.0)
            sig = np.zeros(n)
            kmax = int(min(18, (SR * 0.42) // f))
            ph = rng.uniform(0, 2 * np.pi, kmax + 1)
            for k in range(1, kmax + 1):
                sig += (1.0 / k) / (1.0 + (k * f / fc) ** 2) * np.sin(2 * np.pi * k * f * t + ph[k])
            out[0] += sig * gl
            out[1] += sig * gr
    env = np.minimum(1.0, t / 0.35) * np.minimum(1.0, np.maximum(0.0, (dur - t) / 0.5))
    return out * env / max(1, len(notes))


def bass_note(f, dur=0.24, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    sig = (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4)
           + 0.38 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 6) + 0.2 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 10))
    env = np.minimum(1.0, t / 0.006) * np.exp(-t * 3.6) * np.minimum(1.0, (dur - t) / 0.025)
    return np.tanh(1.5 * sig * env) * vel


def kick(vel=1.0, long=False):
    dur = 0.75 if long else 0.42
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 50.0 + 125.0 * np.exp(-t / 0.034)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (0.3 if long else 0.14))
    click = rng.standard_normal(n) * np.exp(-t / 0.0022) * 0.22
    env = np.minimum(1.0, t / 0.0015) * np.minimum(1.0, (dur - t) / 0.04)
    return np.tanh(1.7 * (body + click) * env) * vel


def hat(open_=False, vel=1.0):
    dur = 0.32 if open_ else 0.07
    n = int(dur * SR)
    t = np.arange(n) / SR
    nz = np.diff(rng.standard_normal(n + 1))  # ruido com enfase nos agudos
    env = np.exp(-t / (0.085 if open_ else 0.016)) * np.minimum(1.0, t / 0.001)
    return nz * env * vel * 0.5


def clap(vel=1.0):
    dur = 0.4
    n = int(dur * SR)
    t = np.arange(n) / SR
    nz = fft_eq(rng.standard_normal(n), lambda fr: np.exp(-(np.log2(np.maximum(fr, 1.0) / 1700.0) ** 2) / (2 * 0.6 ** 2)))
    env = np.zeros(n)
    for d in (0.0, 0.011, 0.023):
        i = int(d * SR)
        env[i:] += np.exp(-t[:n - i] / 0.011) * 0.7
    i = int(0.03 * SR)
    env[i:] += np.exp(-t[:n - i] / 0.085)
    nz = nz / (np.max(np.abs(nz)) + 1e-9)
    return nz * env * vel * 0.9


def bell(f, dur=1.4, vel=1.0):
    """Sino digital (FM simples) para o motivo principal."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    idx = 1.9 * np.exp(-t / 0.22)
    sig = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * 2.0 * f * t)) * np.exp(-t / 0.5)
    sig += 0.25 * np.sin(2 * np.pi * 3.0 * f * t) * np.exp(-t / 0.12)
    env = np.minimum(1.0, t / 0.003) * np.minimum(1.0, (dur - t) / 0.06)
    return sig * env * vel


def riser(beats):
    """Subida de ruido filtrado antes de uma virada."""
    n = int(beats * BEAT * SR)
    t = np.arange(n) / SR
    p = t / t[-1]
    nz = rng.standard_normal(n)
    dark = fft_eq(nz, lowpass(900.0))
    bright = fft_eq(nz, highpass(2500.0))
    sig = dark * (1 - p) * 1.6 + bright * p ** 2 * 0.7
    sweep = np.sin(2 * np.pi * np.cumsum(220.0 * 2 ** (p * 3.2)) / SR) * 0.12 * p
    return (sig + sweep) * p ** 2.2


def impact():
    dur = 2.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(38.0 + 40.0 * np.exp(-t / 0.05)) / SR) * np.exp(-t / 0.5)
    crash = np.diff(rng.standard_normal(n + 1)) * np.exp(-t / 0.55) * 0.1
    return np.tanh(1.4 * boom) * 0.9 + crash


def reverb(x, t60=1.5, pre=0.018, lo=300.0, hi=6500.0, seed=3):
    """Reverb por convolucao com resposta sintetica (ruido que decai), diferente em cada canal."""
    r = np.random.default_rng(seed)
    n = int((t60 + 0.3) * SR)
    t = np.arange(n) / SR
    out = np.zeros_like(x)
    size = 1 << int(np.ceil(np.log2(x.shape[1] + n)))
    for ch in range(2):
        ir = r.standard_normal(n) * np.exp(-t * 6.91 / t60)
        ir = fft_eq(ir, lambda fr: lowpass(hi)(fr) * highpass(lo)(fr))
        ir = np.concatenate([np.zeros(int(pre * SR)), ir])
        ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
        y = np.fft.irfft(np.fft.rfft(x[ch], size) * np.fft.rfft(ir, size), size)[:x.shape[1]]
        out[ch] = y
    return out


def pingpong(x, beats=0.75, fb=0.36, taps=5):
    d = int(beats * BEAT * SR)
    out = np.zeros_like(x)
    mono = x.mean(axis=0)
    g = 1.0
    for k in range(1, taps + 1):
        g *= fb if k > 1 else 0.5
        i = d * k
        if i >= N:
            break
        out[k % 2, i:] += mono[:N - i] * g
        out[(k + 1) % 2, i:] += mono[:N - i] * g * 0.25
    return out


# ---------- harmonia: F#m - D - A - E (compassos comecam nos tempos 2, 6, 10, ...) ----------
ARP = {'F#m': [66, 69, 73, 76, 78], 'D': [66, 69, 73, 74, 78], 'A': [64, 69, 71, 73, 76], 'E': [64, 68, 71, 76, 78]}
PAD = {'F#m': [54, 57, 61, 64], 'D': [50, 57, 61, 66], 'A': [57, 59, 61, 64], 'E': [52, 56, 59, 64]}
ROOT = {'F#m': 42, 'D': 38, 'A': 45, 'E': 40}
BARS = ['F#m', 'F#m', 'D', 'A', 'E', 'F#m', 'D', 'A', 'E', 'F#m', 'D', 'A']  # compasso k comeca no tempo 2 + 4k
STEPS = [0, 2, 1, 2, 3, 2, 1, 4, 0, 2, 1, 2, 3, 2, 4, 2]
ACC = [1.0, .55, .7, .55, .9, .55, .7, .6, .95, .55, .7, .55, .9, .55, .8, .6]
CUTS = [9.5, 17.5, 26.0, 31.5, 40.5]  # trocas de cena, em tempos (seguem a narracao)
CROSS = CUTS[1] + 26 / 15.0  # o veiculo cruza a cerca
END = 46.0  # entra o encerramento: a bateria para e fica o acorde final


def section(beat):
    if beat < CUTS[0]: return 'intro'
    if beat < CUTS[1]: return 'a'
    if beat < CUTS[3]: return 'b'
    if beat < CUTS[4]: return 'calmo'
    if beat < END: return 'b'
    return 'fim'


b_kick, b_bass, b_pluck, b_pad, b_hat, b_clap, b_lead, b_fx = (bus() for _ in range(8))
kicks = []

# base (pad) desde o tempo 0
put(b_pad, 0.0, pad_chord(PAD['F#m'], 2.0, fc=900.0) * 0.8)
for k, ch in enumerate(BARS):
    start = 2 + 4 * k
    beats = 4.0 if k < len(BARS) - 1 else 13.0
    put(b_pad, start, pad_chord(PAD[ch] + ([69, 76] if k == len(BARS) - 1 else []), beats, fc=1250.0 if section(start) != 'intro' else 900.0))

# arpejo
for s in range(int(TOTAL_BEATS * 4)):
    beat = s / 4.0
    sec = section(beat)
    k = int((beat - 2) // 4) if beat >= 2 else 0
    ch = BARS[min(k, len(BARS) - 1)]
    st = int(round((beat - 2) * 4)) % 16
    note = ARP[ch][STEPS[st]]
    if sec == 'intro':
        if s % 2 or beat < 0.5: continue
        put(b_pluck, beat, pluck(hz(note), 0.6, bright=0.45, vel=0.5 * ACC[st]), 0.9, 0.9)
    elif sec == 'fim':
        fade = max(0.0, 1.0 - (beat - END) / 7.0)
        if s % 2 or fade <= 0: continue
        put(b_pluck, beat, pluck(hz(note), 0.7, bright=0.6, vel=0.6 * fade * ACC[st]))
    else:
        br = {'a': 1.1, 'b': 1.6, 'calmo': 0.7}[sec]
        if sec == 'calmo' and s % 2: continue
        pan = 0.25 * np.sin(s * 1.7)
        put(b_pluck, beat, pluck(hz(note), 0.42, bright=br, vel=ACC[st] * (0.8 if sec == 'calmo' else 1.0)), 1 - max(0, pan), 1 + min(0, pan))

# bateria e baixo
for q in range(int(TOTAL_BEATS * 4)):
    beat = q / 4.0
    sec = section(beat)
    k = int((beat - 2) // 4) if beat >= 2 else 0
    ch = BARS[min(k, len(BARS) - 1)]
    inbar = (beat - 2) % 4
    pausa = CUTS[1] - 0.5 <= beat < CUTS[1] or CUTS[4] - 0.5 <= beat < CUTS[4]  # respiro antes das viradas
    if sec in ('a', 'b') and not pausa:
        if q % 4 == 0:
            put(b_kick, beat, kick())
            kicks.append(beat)
        if q % 4 == 2:
            put(b_bass, beat, bass_note(hz(ROOT[ch]), 0.25))
            put(b_hat, beat, hat(open_=(sec == 'b'), vel=0.9 if sec == 'b' else 0.6), 0.8, 1.0)
        if q % 4 == 3 and inbar > 3:
            put(b_bass, beat, bass_note(hz(ROOT[ch] + 12), 0.12, 0.7))
        if sec == 'b':
            if q % 4 in (1, 3):
                put(b_hat, beat, hat(vel=0.45), 1.0, 0.75)
            if q % 4 == 0 and int(round(inbar)) in (1, 3):
                put(b_clap, beat, clap())
    if sec == 'calmo':
        if abs(inbar) < 0.01:  # um bumbo so no comeco de cada compasso
            put(b_kick, beat, kick(0.85))
            kicks.append(beat)
        if q % 8 == 2:
            put(b_hat, beat, hat(vel=0.4), 0.8, 1.0)
        if abs(inbar) < 0.01 or abs(inbar - 2.5) < 0.01:
            put(b_bass, beat, bass_note(hz(ROOT[ch]), 0.6, 0.85))

# motivo de sino (um por compasso, subindo)
MOTIVO = {'A': (73, 76), 'E': (71, 76), 'F#m': (69, 73), 'D': (66, 69)}
for k, ch in enumerate(BARS):
    start = 2 + 4 * k
    if section(start) != 'b' or start >= END - 1: continue
    a, b2 = MOTIVO[ch]
    put(b_lead, start, bell(hz(a + 12), 1.2, 0.8), 1.0, 0.8)
    put(b_lead, start + 1.5, bell(hz(b2 + 12), 1.6, 0.9), 0.8, 1.0)

# viradas e final
put(b_fx, CUTS[1] - 1.5, riser(1.5) * 0.5)
put(b_fx, CUTS[4] - 1.5, riser(1.5) * 0.5)
put(b_fx, CUTS[1], impact() * 0.55)
put(b_fx, CROSS, impact() * 0.3)
put(b_fx, CUTS[4], impact() * 0.4)
put(b_fx, END, impact() * 0.6)
put(b_kick, END, kick(1.0, long=True))
kicks.append(END)
put(b_lead, END + 1.0, bell(hz(88), 2.2, 0.8))
put(b_lead, END + 3.0, bell(hz(85), 2.6, 0.7), 0.8, 1.0)
put(b_lead, END + 5.0, bell(hz(81), 3.0, 0.6), 1.0, 0.8)

# compressao lateral (o bumbo abre espaco)
duck = np.ones(N)
seg_n = int(0.45 * SR)
seg = 1.0 - 0.62 * np.exp(-np.arange(seg_n) / SR / 0.15)
for kb in kicks:
    i = int(round(kb * BEAT * SR))
    n = min(seg_n, N - i)
    duck[i:i + n] = np.minimum(duck[i:i + n], seg[:n])

b_hat = np.stack([fft_eq(b_hat[c], highpass(4200.0, 2)) for c in range(2)])
b_pluck = np.stack([fft_eq(b_pluck[c], highpass(180.0)) for c in range(2)])
b_pad = np.stack([fft_eq(b_pad[c], highpass(230.0)) for c in range(2)])
b_bass = np.stack([fft_eq(b_bass[c], lambda fr: lowpass(900.0)(fr) * highpass(35.0)(fr)) for c in range(2)])

pluck_wet = pingpong(b_pluck) * 0.55
lead_wet = pingpong(b_lead, beats=1.0, fb=0.4) * 0.5
send = b_pluck * 0.5 + pluck_wet * 0.5 + b_lead * 0.8 + lead_wet * 0.5 + b_clap * 0.55 + b_pad * 0.35 + b_fx * 0.5
mix = (b_kick * 0.82 + b_bass * 0.5 * duck + (b_pluck + pluck_wet) * 0.5 * (0.55 + 0.45 * duck) + b_pad * 0.78 * (0.35 + 0.65 * duck)
       + b_hat * 0.3 + b_clap * 0.36 + (b_lead + lead_wet) * 0.28 + b_fx * 0.5 + reverb(send) * 0.24)

# fade final e masterizacao simples
t = np.arange(N) / SR
fade_out = np.clip((TOTAL_BEATS * BEAT - 0.35 - t) / 3.0, 0.0, 1.0) ** 1.3
mix *= np.minimum(1.0, t / 0.05) * fade_out
# equalizacao final: tira um pouco de grave-medio embolado e abre os agudos
master_eq = lambda fr: highpass(32.0, 3)(fr) * (1.0 - 0.2 * np.exp(-(np.log2(np.maximum(fr, 1.0) / 260.0) ** 2) / 0.6)) * (1.0 + 0.45 / (1.0 + (3200.0 / np.maximum(fr, 1.0)) ** 2))
mix = np.stack([fft_eq(mix[c], master_eq) for c in range(2)])
mix /= np.percentile(np.abs(mix), 99.7) + 1e-9
mix = np.tanh(1.05 * mix) / np.tanh(1.05)
mix *= 0.89 / np.max(np.abs(mix))


def save(path, x):
    pcm = (np.clip(x.T, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(x.shape[0])
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


save(sys.argv[1], mix)

# vibracao de celular (efeito da cena de abertura)
if len(sys.argv) > 2:
    n = int(0.72 * SR)
    t = np.arange(n) / SR
    g = ((t < 0.28) | ((t > 0.4) & (t < 0.68))).astype(float)
    g = np.convolve(g, np.ones(220) / 220, mode='same')
    body = np.tanh(2.6 * np.sin(2 * np.pi * 172 * t)) * (0.7 + 0.3 * np.sin(2 * np.pi * 29 * t))
    body = fft_eq(body, lambda fr: lowpass(1400.0)(fr) * highpass(110.0)(fr))
    rattle = fft_eq(rng.standard_normal(n), lambda fr: np.exp(-(np.log2(np.maximum(fr, 1.0) / 2600.0) ** 2) / 0.5)) * 0.06 * (0.5 + 0.5 * np.sin(2 * np.pi * 172 * t))
    sig = (body * 0.5 + rattle) * g
    sig *= 0.8 / np.max(np.abs(sig))
    save(sys.argv[2], np.stack([sig, sig]))
print('ok', round(N / SR, 2), 's')
