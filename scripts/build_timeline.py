#!/usr/bin/env python3
"""Corta os trechos dos takes brutos e gera src/timeline.json para o Remotion.

Uso: python3 scripts/build_timeline.py <pasta_takes> <reel_editado.mov> <pasta_musicas>

- <pasta_takes>: takes brutos nomeados pelo numero (ex.: 4280.mov)
- <reel_editado.mov>: video da pasta EDITADOS (fonte "R": inicio da cerimonia)
- <pasta_musicas>: mp3 das trilhas (ver MUSIC abaixo)
"""
import json, os, subprocess, sys

FPS = 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, "public")
TAKES, REEL, MUSICDIR = sys.argv[1], sys.argv[2], sys.argv[3]

# trilha por secao: (arquivo preferido, arquivo reserva)
MUSIC = {
    "cartorio": ("cartorio.mp3", "587.mp3"),
    "recepcao": ("recepcao.mp3", "797.mp3"),
    "casal": ("thousand_years.mp3", "493.mp3"),
}

X = {"x": 1}  # duracao exata (nao ajusta ao compasso)


def S(src, start, dur, **kw):
    return dict(src=str(src), start=start, dur=dur, **kw)


# vol = volume do som ambiente do take; vo = fala sincronizada com a imagem
CARTORIO = [
    S("R", 0.10, 3.1, **X),                      # noiva com o buque
    S("R", 5.97, 2.0, **X),                      # noiva e a mae
    S("R", 3.43, 2.3, **X),                      # noivo
    S(4287, 1.0, 2.2, crop="1920:1080:653:713"),  # reliquario na lapela
    S("R", 8.20, 2.4, **X),                      # noivo esperando
    S(4310, 0.1, 1.7),                           # menino com a plaquinha
    S(4311, 5.0, 1.9),
    S("R", 10.80, 2.1, **X),                     # entrada da noiva
    S("R", 13.13, 2.1, **X),                     # juntos na mesa
    S(4288, 0.2, 2.2),                           # juiza de paz
    S(4286, 0.5, 2.0),
    S(4280, 0.0, 6.5, vo=1, **X),                # votos: "Meu amor, hoje..."
    S(4280, 51.5, 7.3, vo=1, xf=8, **X),         # "...a mulher para a minha vida"
    S(4281, 1.0, 3.0),                           # vovo traz as aliancas
    S("R", 15.47, 2.2, **X),                     # aliancas
    S(4284, 0.0, 4.6, vo=1, **X),                # "Andrisa, eu lhe recebo..."
    S(4284, 18.0, 3.5),
    S(4285, 14.5, 2.2),
    S(4285, 24.5, 2.4),
    S("R", 17.90, 1.9, **X),                     # assinaturas
    S("R", 20.03, 2.25, **X),
    S(4289, 0.0, 3.5, vol=0.45),                 # beijo
    S(4282, 3.5, 2.5),
    S(4304, 0.2, 2.3),                           # bencao da familia
    S(4303, 0.1, 1.3),
    S(4305, 0.1, 1.3),
    S(4309, 0.3, 1.7),
    S(4292, 0.1, 1.9),                           # certidao
    S(4294, 1.0, 2.4),
    S(4295, 0.2, 2.4),
    S(4297, 0.5, 2.0),                           # brinde
    S(4299, 1.2, 3.0),                           # lanternas
    S(4321, 12.6, 3.0),                          # familia no painel verde
    S(4343, 0.8, 2.4),
    S(4325, 0.1, 1.9),
    S(4347, 2.9, 2.8),                           # ensaio: painel verde
    S(4350, 3.4, 2.4),                           # flores
    S(4356, 0.9, 2.8),
    S(4363, 0.2, 2.2),                           # piano
    S(4369, 0.2, 2.0),
    S(4387, 0.3, 2.2),                           # escadas
    S(4392, 5.0, 3.0),
    S(4381, 1.6, 3.2),
]

RECEPCAO = [
    S(4399, 1.2, 2.4),                           # decoracao
    S(4407, 0.5, 1.8),
    S(4402, 0.2, 1.3),
    S(4415, 0.3, 1.6),
    S(4418, 0.3, 2.0),
    S(4423, 0.2, 1.3),
    S(4412, 0.3, 1.4),
    S(4431, 2.0, 2.6),                           # convidados
    S(4426, 0.2, 1.5),
    S(4430, 0.3, 1.5),
    S(4436, 2.4, 2.8),
    S(4438, 0.2, 1.6),                           # noivos
    S(4437, 1.5, 2.6, bvo=(4439, 0.84, 10.06), **X),  # pastor (fala segue nos proximos)
    S(4440, 60.0, 2.8, **X),
    S(4439, 6.24, 4.66, **X),
    S(4442, 50.0, 2.2),
    S(4441, 12.5, 2.4),
    S(4443, 20.0, 2.6),
    S(4445, 3.3, 7.7, vo=1, **X),                # "...pode beijar a sua esposa"
    S(4446, 0.3, 2.2, vol=0.45),
    S(4447, 140.7, 5.8, vo=1, **X),              # votos dele
    S(4447, 204.6, 3.8, vo=1, xf=8, **X),
    S(4448, 0.0, 1.6),
    S(4449, 270.9, 4.9, vo=1, **X),              # votos dela
    S(4449, 290.6, 7.0, vo=1, xf=8, **X),
    S(4449, 300.6, 2.6, vol=0.35),
    S(4451, 1.0, 2.0),                           # ensaio
    S(4454, 0.3, 1.8),
    S(4461, 2.6, 2.6),
    S(4468, 3.6, 2.4),
    S(4470, 0.8, 2.2),
    S(4471, 0.8, 2.2),
    S(4474, 1.3, 2.6),
    S(4476, 0.8, 3.2),
    S(4482, 0.3, 2.0),
    S(4467, 0.0, 4.8, vol=0.5, **X),             # brinde na camera
]

CASAL = [
    S(4345, 0.2, 2.8),
    S(4346, 0.2, 2.4),
    S(4347, 2.4, 3.4),
    S(4349, 0.8, 2.6),
    S(4352, 0.5, 3.0),
    S(4355, 0.5, 3.2),
    S(4356, 0.6, 3.6),
    S(4360, 1.8, 3.0),
    S(4363, 0.2, 3.0),
    S(4365, 0.2, 2.2),
    S(4367, 2.6, 3.6),
    S(4374, 3.2, 3.2),
    S(4376, 0.5, 3.2),
    S(4382, 0.2, 2.6),
    S(4380, 1.5, 3.0),
    S(4381, 1.6, 3.6),
    S(4387, 0.3, 3.0),
    S(4390, 1.0, 3.4),
    S(4392, 4.8, 3.4),
    S(4395, 3.0, 3.2),
    S(4397, 0.5, 2.6),
    S(4462, 2.6, 3.0),
    S(4469, 1.0, 3.4),
    S(4471, 0.6, 2.6),
    S(4474, 1.2, 3.4),
    S(4472, 2.6, 3.0),
    S(4482, 0.3, 2.4),
    S(4473, 3.0, 9.0, **X),                      # beijo e giro
]

VOICE_AF = "highpass=f=90,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=3:makeup=4,loudnorm=I=-15:TP=-1.5"


def run(cmd):
    subprocess.run(cmd, check=True)


def srcpath(src):
    return REEL if src == "R" else os.path.join(TAKES, f"{src}.mov")


def probe_dur(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))


def beats(path):
    import librosa
    y, sr = librosa.load(path, sr=22050, mono=True)
    _, b = librosa.beat.beat_track(y=y, sr=sr, units="time")
    return [float(t) for t in b]


def build(name, shots):
    os.makedirs(os.path.join(PUB, "clips"), exist_ok=True)
    os.makedirs(os.path.join(PUB, "audio"), exist_ok=True)
    pref, fallback = MUSIC[name]
    msrc = os.path.join(MUSICDIR, pref)
    if not os.path.exists(msrc):
        msrc = os.path.join(MUSICDIR, fallback)
    mfile = f"audio/music_{name}.mp3"
    run(["ffmpeg", "-v", "error", "-y", "-i", msrc, "-af", "loudnorm=I=-16:TP=-1.5",
         "-ar", "48000", "-b:a", "256k", os.path.join(PUB, mfile)])
    bt = beats(msrc)

    out, vos, frame = [], [], 0
    for i, s in enumerate(shots):
        path = srcpath(s["src"])
        dur = s["dur"]
        if not s.get("x") and bt:
            end = frame / FPS + dur
            near = min(bt, key=lambda b: abs(b - end))
            if abs(near - end) <= 0.35 and near - frame / FPS >= 1.1:
                dur = near - frame / FPS
        dur = min(dur, probe_dur(path) - s["start"] - 0.05)
        n = round(dur * FPS)
        cf = f"clips/{name}_{i:02d}.mp4"
        vf = "scale=1920:1080:flags=lanczos,fps=30,format=yuv420p"
        if s.get("crop"):
            vf = f"crop={s['crop']}," + vf
        cmd = ["ffmpeg", "-v", "error", "-y"]
        if s["src"] == "R":
            cmd += ["-display_rotation", "0"]
        cmd += ["-ss", f"{s['start']:.3f}", "-i", path, "-frames:v", str(n), "-vf", vf,
                "-metadata:s:v", "rotate=0", "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                "-g", "15", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-t", f"{n / FPS:.3f}",
                os.path.join(PUB, cf)]
        run(cmd)
        vol = s.get("vol", 0)
        if s["src"] == "R" or s.get("vo"):
            vol = 0
        out.append(dict(file=cf, **{"from": frame}, dur=n, vol=vol, xf=s.get("xf", 0)))
        voice = None
        if s.get("vo"):
            voice = (s["src"], s["start"], n / FPS)
        elif s.get("bvo"):
            voice = s["bvo"]
        if voice:
            af = f"audio/{name}_vo{i:02d}.m4a"
            d = voice[2]
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{voice[1]:.3f}", "-t", f"{d:.3f}",
                 "-i", srcpath(voice[0]), "-vn", "-ac", "2",
                 "-af", f"{VOICE_AF},afade=t=in:d=0.08,afade=t=out:st={d - 0.15:.3f}:d=0.15",
                 "-c:a", "aac", "-b:a", "192k", "-ar", "48000", os.path.join(PUB, af)])
            vos.append(dict(file=af, **{"from": frame}, dur=round(d * FPS)))
        frame += n
    return dict(shots=out, vos=vos, music=mfile, dur=frame)


if __name__ == "__main__":
    only = sys.argv[4:] or ["cartorio", "recepcao", "casal"]
    tl_path = os.path.join(ROOT, "src", "timeline.json")
    tl = json.load(open(tl_path)) if os.path.exists(tl_path) else {}
    for name, shots in (("cartorio", CARTORIO), ("recepcao", RECEPCAO), ("casal", CASAL)):
        if name in only:
            tl[name] = build(name, shots)
            print(name, f"{tl[name]['dur'] / FPS:.1f}s", len(shots), "takes")
    json.dump(tl, open(tl_path, "w"), indent=1)
