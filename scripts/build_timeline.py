#!/usr/bin/env python3
"""Corta os trechos dos takes brutos e gera src/timeline.json para o Remotion.

Uso: python3 scripts/build_timeline.py <pasta_takes> <reel_editado.mov> <pasta_musicas>

- <pasta_takes>: takes brutos nomeados pelo numero (ex.: 4280.mov)
- <reel_editado.mov>: video da pasta EDITADOS (fonte "R": inicio da cerimonia)
- <pasta_musicas>: mp3 das trilhas (ver MUSIC abaixo)

A cerimonia usa a 1a musica; no take marcado com m2 entra a musica da recepcao,
que segue sem interrupcao na secao da recepcao.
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
    "cartorio2": ("photograph.mp3", "587.mp3"),   # versao so do cartorio
    "recepcao2": ("im_yours.mp3", "797.mp3"),     # versao so da recepcao
}

X = {"x": 1}  # duracao exata (nao ajusta ao compasso)


def S(src, start, dur, **kw):
    return dict(src=str(src), start=start, dur=dur, **kw)


# vol = volume do som ambiente do take; vo = fala sincronizada com a imagem
CARTORIO = [
    S(4223, 0.8, 4.4),                           # noiva com o buque: olha e sorri para a camera
    S(4224, 1.5, 4.2),                           # cheira o buque e sorri
    S(4225, 0.5, 1.5),                           # reliquario no buque
    S(4226, 0.5, 1.2),                           # buque
    S(4235, 0.4, 1.7),                           # noivo
    S(4236, 0.5, 1.6),                           # reliquario na lapela
    S(4228, 1.5, 1.6),
    S(4237, 2.6, 2.0),                           # noiva e a mae
    S(4238, 0.5, 1.7),                           # noivo esperando
    S(4311, 7.4, 2.0),                           # menino com a plaquinha, andando
    S(4311, 12.8, 3.0),                          # chega no noivo e da o beijo
    S(4239, 5.2, 4.0),                           # entrada da noiva: passa pela porta
    S(4240, 6.1, 2.4),                           # a mae entrega a noiva
    S(4245, 0.3, 1.3),                           # convidados
    S(4248, 0.2, 1.2),
    S(4241, 0.5, 1.7),                           # juntos na mesa
    S(4242, 0.5, 1.6),                           # juiza de paz
    S(4251, 13.5, 2.0),
    S(4264, 0.8, 1.7),                           # assinaturas: rosto dela
    S(4265, 1.0, 1.4),                           # mao dela
    S(4273, 0.1, 1.7),                           # rosto dele
    S(4271, 0.4, 1.4),                           # mao dele
    S(4279, 1.75, 6.5, vo=1, **X),                # votos dela: "Meu amor, eu sonhei..."
    S(4280, 0.0, 6.5, vo=1, xf=8, **X),          # votos dele: "Meu amor, hoje..."
    S(4257, 0.5, 2.4),                           # aliancas nas maos da vovo
    S(4281, 1.0, 2.0),                           # vovo traz as aliancas
    S(4282, 3.5, 2.0),                           # abraco na vovo
    S(4284, 0.0, 5.0, vo=1, **X),                # "eu lhe recebo como minha esposa"
    S(4284, 20.4, 3.4),                          # alianca e beijo na mao
    S(4285, 0.55, 2.27, vo=1, **X),              # "eu lhe recebo como meu esposo"
    S(4285, 23.0, 3.2),                          # alianca e beijo na mao
    S(4289, 0.0, 3.2, vol=0.45, m2=1),           # beijo (entra a 2a musica)
    S(4304, 0.2, 2.0),                           # bencao da familia
    S(4303, 0.1, 1.2),
    S(4309, 0.3, 1.5),
    S(4290, 0.3, 1.8),                           # certidao
    S(4294, 1.0, 1.7),
    S(4295, 0.2, 1.9),
    S(4297, 0.0, 1.2),                           # olhar e beijo curto
    S(4299, 0.9, 5.7, vol=0.5, aend=2.1, **X),                  # lanternas dos celulares
    S(4321, 12.6, 2.6),                          # familia no painel verde
    S(4343, 2.3, 2.2),                           # beijos dos pais
    S(4325, 0.1, 2.0),
    S(4347, 2.4, 2.0),                           # ensaio: painel verde, ate o beijo
    S(4350, 2.9, 2.0),                           # flores, ate o beijo
    S(4360, 0.9, 2.4),                           # ele deita a noiva
    S(4363, 1.0, 2.0),                           # piano
    S(4369, 0.2, 1.8),
    S(4392, 2.2, 2.8),                           # o olhar dela
    S(4381, 1.5, 3.4, **X),                      # Cartorio Silva: ela levanta o buque
]

RECEPCAO = [
    S(4399, 1.2, 2.4),                           # decoracao: a mesa inteira
    S(4425, 4.0, 2.2),
    S(4409, 0.5, 2.4),                           # bolo, de cima para baixo
    S(4412, 0.3, 1.4),                           # velas
    S(4402, 0.3, 1.5),                           # doces
    S(4434, 2.5, 2.2),                           # flores e velas
    S(4411, 0.3, 1.4),
    S(4418, 0.3, 2.0),                           # painel
    S(4422, 0.3, 1.4),                           # lembrancinhas
    S(4423, 0.3, 1.4),
    S(4431, 2.0, 2.6),                           # convidados
    S(4426, 0.2, 1.5),
    S(4430, 0.3, 1.5),
    S(4436, 2.4, 2.8),                           # abracos
    S(4468, 4.2, 2.6),                           # abraco no amigo
    S(4437, 1.5, 2.6, bvo=(4440, 24.0, 11.0), **X),  # pastor (fala segue nos proximos)
    S(4433, 0.2, 2.2, **X),
    S(4440, 28.8, 6.2, **X),                     # pastor, sincronizado com a fala
    S(4445, 3.1, 7.9, vo=1, **X),                # "...pode beijar a sua esposa"
    S(4446, 0.3, 2.2, vol=0.45),
    S(4447, 140.45, 6.05, vo=1, **X),              # votos dele
    S(4447, 204.6, 3.8, vo=1, xf=8, **X),
    S(4449, 270.9, 4.9, vo=1, **X),              # votos dela
    S(4449, 290.6, 6.85, vo=1, xf=8, **X),
    S(4449, 300.6, 3.0, vol=0.35),
    S(4461, 3.0, 1.7),                           # o pai beija a mao dela
    S(4471, 0.1, 3.3),
    S(4474, 1.3, 3.2),
    S(4476, 1.38, 4.6, slow=0.65, **X),
    S(4467, 0.0, 5.5, **X),                      # brinde na camera (sem audio)
]

CASAL = [
    S(4376, 0.9, 2.6),                           # de perto: fim do beijo e sorriso
    S(4347, 2.6, 2.6),                           # olhar e comeco do beijo
    S(4355, 1.5, 2.6),                           # corredor de flores: caminham e se olham
    S(4350, 3.6, 2.6),                           # olhar e beijo
    S(4360, 0.9, 2.6),                           # ele deita a noiva (ultimo take)
    S(4362, 1.0, 2.6),                           # piano: sorrisos
    S(4363, 1.0, 2.6),                           # nariz com nariz
    S(4367, 4.8, 2.6),                           # beijo na mao
    S(4374, 3.2, 2.6),                           # arco branco: olhar e beijo curto
    S(4375, 0.6, 1.3),                           # detalhe do buque
    S(4377, 0.0, 1.3),                           # deitada, sem a volta
    S(4381, 1.5, 2.6),                           # Cartorio Silva: camera chega e ela levanta o buque
    S(4386, 1.2, 2.6),                           # subindo a escada
    S(4389, 0.8, 1.95, **X),                     # ela toca o rosto dele
    S(4393, 0.0, 1.95, **X),                     # carinho no rosto, antes de baixar o braco
    S(4390, 1.5, 2.6),                           # na parede: o olhar dela
    S(4392, 2.5, 2.6),                           # de perto: o olhar dela
    S(4395, 6.9, 2.6),                           # soltam o beijo e sorriem
    S(4469, 1.0, 2.6),                           # valsa
    S(4470, 1.8, 2.6),                           # valsa: o rosto dela
    S(4472, 2.0, 2.6),                           # valsa aberta
    S(4473, 2.2, 2.6),                           # beijo na valsa
    S(4471, 0.1, 2.6),                           # riso e beijo
    S(4474, 0.0, 3.9),                           # soltam o beijo e ele gira ela
    S(4476, 1.85, 3.9, slow=0.65, **X),                           # giro com o vestido
    S(4462, 0.0, 2.6),                           # tacas
    S(4467, 0.3, 3.4, vol=0.0, **X),             # brinde na camera
]

# Versoes separadas (Cartorio / Recepcao): mesma estrutura do after movie,
# com parte dos takes trocada e trilha propria.
CARTORIO2 = [
    S(4223, 0.8, 4.4),                           # noiva com o buque: olha e sorri
    S(4224, 1.5, 3.4),                           # cheira o buque
    S(4226, 0.5, 1.2), S(4225, 0.5, 1.5),        # buque; reliquario
    S(4227, 0.6, 1.9),                           # noivo sorrindo no arco
    S(4235, 0.4, 1.7), S(4236, 0.5, 1.6),
    S(4237, 2.6, 2.0), S(4238, 0.5, 1.7),
    S(4311, 7.4, 2.0), S(4311, 12.8, 3.0),       # menino anda e beija o noivo
    S(4239, 5.2, 4.0),                           # entrada
    S(4240, 6.1, 2.4),                           # beijo da mae
    S(4246, 0.3, 1.4), S(4249, 0.4, 1.4),        # convidados
    S(4243, 0.5, 1.9),                           # os dois de perto, ouvindo
    S(4255, 0.5, 2.0),                           # juiza lendo
    S(4241, 0.5, 1.7),
    S(4264, 0.8, 1.7), S(4265, 1.0, 1.4), S(4273, 0.1, 1.7, **X), S(4271, 0.4, 1.4),
    S(4279, 1.75, 6.5, vo=1, **X), S(4280, 0.0, 6.5, vo=1, xf=8, **X),
    S(4258, 1.0, 2.3),                           # vovo sentada com as aliancas
    S(4281, 1.0, 2.0), S(4282, 3.5, 2.0),
    S(4284, 0.0, 5.0, vo=1, **X), S(4284, 20.4, 3.4),
    S(4285, 0.55, 2.27, vo=1, **X), S(4285, 23.0, 3.2),
    S(4289, 0.0, 3.2, vol=0.45),
    S(4304, 0.2, 2.0), S(4306, 0.2, 1.4), S(4308, 0.2, 1.4),   # bencao
    S(4290, 0.3, 1.8), S(4293, 0.5, 1.6), S(4295, 0.2, 1.9),   # certidao
    S(4291, 2.2, 1.9),                           # beijo no rosto com a certidao
    S(4298, 1.6, 1.9),                           # brinde no cartorio
    S(4299, 0.9, 5.7, vol=0.5, aend=2.1, **X),   # lanternas
    S(4314, 1.5, 2.2),                           # noiva com o menino
    S(4312, 0.1, 1.7),                           # abraco do pai
    S(4321, 12.6, 2.6), S(4344, 0.2, 2.2), S(4325, 0.1, 2.0),
    S(4351, 1.25, 1.9),                           # painel de flores: se olham
    S(4360, 0.9, 2.4),
    S(4364, 0.5, 2.2),                           # piano: ele encosta no ombro dela
    S(4368, 0.0, 1.4),                           # beijo na mao
    S(4392, 2.2, 2.8),
    S(4381, 1.5, 3.4, **X),
]

RECEPCAO2 = [
    S(4400, 1.0, 3.2, **X), S(4414, 0.5, 2.2), S(4409, 0.5, 2.4), S(4406, 1.0, 1.6), S(4401, 0.3, 1.5),
    S(4434, 2.5, 2.2), S(4410, 0.3, 1.5), S(4424, 1.5, 2.2), S(4422, 0.3, 1.4), S(4423, 0.3, 1.4),
    S(4427, 0.3, 2.2), S(4428, 0.3, 1.6), S(4430, 0.3, 1.5), S(4436, 2.4, 2.8), S(4468, 4.2, 2.6),
    S(4437, 1.5, 2.6, bvo=(4440, 24.0, 11.0), **X), S(4429, 0.1, 2.2, **X), S(4440, 28.8, 6.2, **X),
    S(4445, 3.1, 7.9, vo=1, **X), S(4446, 0.3, 2.2, vol=0.45),
    S(4447, 140.45, 6.05, vo=1, **X), S(4447, 204.6, 3.8, vo=1, xf=8, **X),
    S(4449, 270.9, 4.9, vo=1, **X), S(4449, 290.6, 6.85, vo=1, xf=8, **X), S(4449, 300.6, 3.0, vol=0.35),
    S(4457, 0.3, 2.3),                           # noiva sorrindo na decoracao
    S(4460, 1.6, 2.4),                           # pai beija a cabeca da noiva
    S(4471, 0.1, 3.3), S(4474, 1.3, 3.2),
    S(4476, 1.38, 4.6, slow=0.65, **X),
    S(4464, 0.2, 1.6),                           # tacas brindando de perto
    S(4467, 0.0, 5.5, **X),
]

VOICE_AF = "highpass=f=90,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=3:makeup=4,loudnorm=I=-15:TP=-1.5"


def run(cmd):
    subprocess.run(cmd, check=True)


def srcpath(src):
    return REEL if src == "R" else os.path.join(TAKES, f"{src}.mov")


def probe_dur(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))


BAR = {"cartorio": 0, "recepcao": 3, "casal": 3, "cartorio2": 2, "recepcao2": 4}  # tempos por compasso (0 = usa todo tempo)
_cache = {}


def beats(path, k=0):
    """(tempos, tempos fortes) da musica, em segundos"""
    key = (path, k)
    if key in _cache:
        return _cache[key]
    import librosa
    import numpy as np
    y, sr = librosa.load(path, sr=22050, mono=True)
    _, b = librosa.beat.beat_track(y=y, sr=sr)
    strong = b
    if k == 3 and np.median(np.diff(librosa.frames_to_time(b, sr=sr))) > 0.55:
        k = 2  # o detector marcou meio compasso: 2 marcas = 1 compasso
    if k:
        low = np.abs(librosa.stft(y))[:12].sum(0)
        flux = np.maximum(0, np.diff(low, prepend=low[0]))
        score = [np.mean([flux[max(0, f - 2):f + 3].max() for f in b[p::k]]) for p in range(k)]
        strong = b[int(np.argmax(score))::k]
    res = tuple([float(t) for t in librosa.frames_to_time(x, sr=sr)] for x in (b, strong))
    _cache[key] = res
    return res


def snap(t0, dur, bt, st, tol=0.5):
    """fim do take no tempo forte mais proximo (ou, se longe, no tempo mais proximo)"""
    end = t0 + dur
    for grid, tol in ((st, tol), (bt, 9)):
        ok = [b for b in grid if b - t0 >= 1.1 and abs(b - end) <= tol]
        if ok:
            return min(ok, key=lambda b: abs(b - end)) - t0
    return dur


def norm(name):
    """trilha normalizada em WAV (corte exato por amostra)"""
    pref, fallback = MUSIC[name]
    msrc = os.path.join(MUSICDIR, pref)
    if not os.path.exists(msrc):
        msrc = os.path.join(MUSICDIR, fallback)
    dst = os.path.join(PUB, "audio", f"norm_{name}.wav")
    if not os.path.exists(dst):
        run(["ffmpeg", "-v", "error", "-y", "-i", msrc, "-af", "loudnorm=I=-16:TP=-1.5",
             "-ar", "48000", "-ac", "2", dst])
    return dst


LEAD = 0.4     # a 2a musica entra um pouco antes do corte
OVERLAP = 1.0  # sobreposicao cartorio/recepcao no after movie (30 quadros)


def build(name, shots, offset=0.0):
    os.makedirs(os.path.join(PUB, "clips"), exist_ok=True)
    os.makedirs(os.path.join(PUB, "audio"), exist_ok=True)
    m1 = norm(name)
    bt, st = ([b - offset for b in g if b >= offset] for g in beats(m1, BAR[name]))
    mfile = f"audio/music_{name}.wav"
    join = None

    out, vos, frame = [], [], 0
    for i, s in enumerate(shots):
        path = srcpath(s["src"])
        dur = s["dur"]
        if s.get("m2"):
            join = frame / FPS
            bt, st = ([b + join - LEAD for b in g] for g in beats(norm("recepcao"), BAR["recepcao"]))
        if not s.get("x") and bt:
            dur = snap(frame / FPS, dur, bt, st, 0.7 if name == "casal" else 0.5)
        dur = min(dur, (probe_dur(path) - s["start"] - 0.05) / s.get("slow", 1))
        n = round(dur * FPS)
        cf = f"clips/{name}_{i:02d}.mp4"
        vf = "scale=1920:1080:flags=lanczos,fps=30,format=yuv420p"
        if s.get("crop"):
            vf = f"crop={s['crop']}," + vf
        cmd = ["ffmpeg", "-v", "error", "-y"]
        if s["src"] == "R":
            cmd += ["-display_rotation", "0"]
        if s.get("slow"):  # camera lenta com interpolacao de quadros
            vf = (f"scale=1920:1080:flags=lanczos,setpts=PTS/{s['slow']},"
                  "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=none,format=yuv420p")
        cmd += ["-ss", f"{s['start']:.3f}", "-i", path, "-frames:v", str(n), "-vf", vf,
                "-metadata:s:v", "rotate=0", "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                "-g", "15", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-t", f"{n / FPS:.3f}"]
        if s.get("slow"):
            cmd += ["-af", "volume=0"]
        elif s.get("aend"):  # som ambiente so ate este ponto do clipe
            cmd += ["-af", f"afade=t=out:st={s['aend'] - 0.3:.3f}:d=0.3"]
        cmd += [os.path.join(PUB, cf)]
        run(cmd)
        vol = s.get("vol", 0)
        if s["src"] == "R" or s.get("vo"):
            vol = 0
        out.append(dict(file=cf, **{"from": frame}, dur=n, vol=vol, xf=s.get("xf", 0),
                        src=s["src"], ss=s["start"]))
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
    total = frame / FPS + 6
    dst = os.path.join(PUB, mfile)
    if join is None:
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{offset:.4f}", "-t", f"{total:.3f}", "-i", m1,
             "-c:a", "pcm_s16le", dst])
    else:
        t2 = join - LEAD
        run(["ffmpeg", "-v", "error", "-y", "-t", f"{join + 4:.3f}", "-i", m1,
             "-t", f"{total - t2:.3f}", "-i", norm("recepcao"), "-filter_complex",
             f"[0:a]afade=t=out:st={join + 0.5:.3f}:d=3[a];"
             f"[1:a]afade=t=in:d=0.6,adelay={round(t2 * 1000)}:all=1[b];"
             "[a][b]amix=inputs=2:normalize=0:duration=longest[o]",
             "-map", "[o]", "-c:a", "pcm_s16le", dst])
    res = dict(shots=out, vos=vos, music=mfile, dur=frame)
    if join is not None:
        res["next"] = frame / FPS - OVERLAP - (join - LEAD)  # posicao da 2a musica na emenda
    return res


if __name__ == "__main__":
    only = sys.argv[4:] or ["cartorio", "recepcao", "casal", "cartorio2", "recepcao2"]
    tl_path = os.path.join(ROOT, "src", "timeline.json")
    tl = json.load(open(tl_path)) if os.path.exists(tl_path) else {}
    for name, shots in (("cartorio", CARTORIO), ("recepcao", RECEPCAO), ("casal", CASAL),
                        ("cartorio2", CARTORIO2), ("recepcao2", RECEPCAO2)):
        if name in only:
            off = tl.get("cartorio", {}).get("next", 0.0) if name == "recepcao" else (1.0 if name == "recepcao2" else 0.0)
            tl[name] = build(name, shots, off)
            print(name, f"{tl[name]['dur'] / FPS:.1f}s", len(shots), "takes")
    json.dump(tl, open(tl_path, "w"), indent=1)
