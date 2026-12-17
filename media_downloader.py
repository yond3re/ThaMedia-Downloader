"""Pirate Every video - Made by fedevkq0"""
import json
import math
import os
import random
import struct
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
import wave
from pathlib import Path
from tkinter import filedialog, messagebox
import urllib.parse
import urllib.request
from urllib.parse import urlparse

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import pygame
import yt_dlp
from PIL import Image, ImageTk

SITI = ("twitter.com", "x.com", "youtube.com", "youtu.be", "tiktok.com")
BG, FG, ROSSO = "#050505", "#c9c9c9", "#5c0000"


def sito(url):
    host = (urlparse(url).hostname or "").lower()
    return next((s for s in SITI if host == s or host.endswith("." + s)), None)


def pulisci(url):
    url = url.strip()
    if sito(url) == "tiktok.com":
        url = url.split("?")[0]  # strip tracking parameters
    return url


def opzioni(url, filigrana, cookie, cartella):
    o = {
        "format": "bv*+ba/b",
        "format_sort": ["res", "fps"],  # highest resolution first, then fps
        "merge_output_format": "mp4/mkv",
        "outtmpl": str(Path(cartella) / "%(title).80s [%(id)s].%(ext)s"),
        "noplaylist": True,
    }
    if sito(url) == "tiktok.com":
        o["format"] = (
            "download/b" if filigrana
            else "b[format_id!=download][format_note!*=watermark]/b[format_id!=download]"
        )
    if cookie:
        o["cookiesfrombrowser"] = ("firefox",)
    return o


def gallery(url, cookie, extra):
    """Fallback for photos (Twitter)."""
    # the exe calls itself, the source version calls the script
    base = [sys.executable] if getattr(sys, "frozen", False) else [sys.executable, __file__]
    if cookie:
        extra = [*extra, "--cookies-from-browser", "firefox"]
    with tempfile.TemporaryDirectory() as tmp:
        out, err = Path(tmp) / "out.txt", Path(tmp) / "err.txt"
        r = subprocess.run([*base, "--gallery", str(out), str(err), *extra, url])
        testo = out.read_text("utf-8").strip() if out.exists() else ""
        if r.returncode != 0 or not testo:
            errore = err.read_text("utf-8").strip() if err.exists() else ""
            raise RuntimeError(errore or "No content found")
    return testo


def tikwm(url):
    """TikTok fallback without login, through the third-party service tikwm.com."""
    dati = urllib.parse.urlencode({"url": url, "hd": 1}).encode()
    richiesta = urllib.request.Request("https://www.tikwm.com/api/", dati, {"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(richiesta, timeout=30) as r:
        risposta = json.load(r)
    if risposta.get("code") != 0:
        raise RuntimeError("TikTok fallback failed: " + str(risposta.get("msg")))
    return risposta["data"]


def completo(link):
    return urllib.parse.urljoin("https://www.tikwm.com/", link)


def salva(link, file, progresso):
    richiesta = urllib.request.Request(link, headers={"User-Agent": "Mozilla/5.0"})
    parziale = file.with_name(file.name + ".part")
    with urllib.request.urlopen(richiesta, timeout=30) as r, open(parziale, "wb") as f:
        totale = int(r.headers.get("Content-Length") or 0)
        fatto, inizio = 0, time.monotonic()
        while blocco := r.read(65536):
            f.write(blocco)
            fatto += len(blocco)
            progresso({"status": "downloading", "downloaded_bytes": fatto, "total_bytes": totale,
                       "speed": fatto / max(time.monotonic() - inizio, 0.001)})
    parziale.replace(file)


def riserva_tiktok(url, scarica, filigrana, cartella, progresso):
    d = tikwm(url)
    if d.get("images"):
        link, est = [completo(i) for i in d["images"]], "jpg"
    else:
        scelto = d.get("wmplay") if filigrana else (d.get("hdplay") or d.get("play"))
        if not scelto:
            raise RuntimeError("No link found")
        link, est = [completo(scelto)], "mp4"
    if not scarica:
        return "\n".join(link)
    for n, uno in enumerate(link, 1):
        salva(uno, Path(cartella) / f"tiktok_{int(d['id'])}_{n}.{est}", progresso)
    return "Downloaded to " + cartella


def lavora(url, scarica, filigrana, cookie, cartella, progresso):
    try:
        o = opzioni(url, filigrana, cookie, cartella)
        o["progress_hooks"] = [progresso]
        with yt_dlp.YoutubeDL(o) as ydl:
            info = ydl.extract_info(url, download=scarica)
        if scarica:
            return "Downloaded to " + cartella
        voci = info.get("entries") or [info]
        link = [f["url"] for v in voci for f in (v.get("requested_formats") or [v]) if f.get("url")]
        if not link:
            raise RuntimeError("No link found")
        return "\n".join(link)
    except Exception:
        if sito(url) == "tiktok.com":
            return riserva_tiktok(url, scarica, filigrana, cartella, progresso)
        if sito(url) not in ("twitter.com", "x.com"):
            raise
        if scarica:
            gallery(url, cookie, ["-D", cartella])
            return "Downloaded to " + cartella
        return gallery(url, cookie, ["-g"])


def progresso(d):
    if d["status"] == "finished":
        app.after(0, stato.set, "Merging and saving...")
        return
    if d["status"] != "downloading":
        return
    fatto = d.get("downloaded_bytes") or 0
    totale = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
    velocita = d.get("speed") or 0
    testo = f"{fatto / 1e6:.1f} MB"
    if totale:
        testo += f" / {totale / 1e6:.1f} MB"
    testo += f"  |  {velocita / 1e6:.2f} MB/s"
    app.after(0, mostra, testo, min(fatto / totale, 1) if totale else 0)


def mostra(testo, quota):
    stato.set(testo)
    barra.coords(riempimento, 0, 0, 440 * quota, 10)


def scheda(url, cookie):
    o = opzioni(url, False, cookie, ".")
    with yt_dlp.YoutubeDL(o) as ydl:
        info = ydl.extract_info(url, download=False)
    v = next(iter(info.get("entries") or []), info)
    scelti = v.get("requested_formats") or [v]
    video = max(scelti, key=lambda f: f.get("height") or 0)
    w, h, fps = video.get("width"), video.get("height"), video.get("fps")
    massimo = f"{min(w, h)}p ({w}x{h})" if w and h else "unknown"
    if fps:
        massimo += f" a {fps:.0f} fps"
    peso = sum(f.get("filesize") or f.get("filesize_approx") or 0 for f in scelti)
    durata = v.get("duration")
    righe = [f"Title: {(v.get('title') or 'untitled')[:60]}",
             f"Author: {v.get('uploader') or 'unknown'}",
             f"Max quality: {massimo}"]
    if durata:
        righe.append(f"Duration: {int(durata) // 60}:{int(durata) % 60:02d}")
    if peso:
        righe.append(f"Estimated size: {peso / 1e6:.1f} MB")
    return "\n".join(righe)


def scheda_tiktok(url):
    d = tikwm(url)
    righe = [f"Title: {(d.get('title') or 'untitled')[:60]}",
             f"Author: {(d.get('author') or {}).get('nickname') or 'unknown'}",
             "Max quality: best available from TikTok"]
    peso = d.get("hd_size") or d.get("size")
    if d.get("duration"):
        righe.append(f"Duration: {d['duration'] // 60}:{d['duration'] % 60:02d}")
    if peso:
        righe.append(f"Estimated size: {peso / 1e6:.1f} MB")
    return "\n".join(righe)


def analizza(_=None):
    url = pulisci(campo.get())
    if not sito(url):
        dettagli.set("Unsupported link")
        return
    nome = {"youtube.com": "YouTube", "youtu.be": "YouTube", "tiktok.com": "TikTok"}.get(sito(url), "Twitter/X")
    usa_cookie = cookie.get()
    dettagli.set(f"Platform: {nome}\nAnalyzing...")

    def thread():
        try:
            try:
                testo = scheda(url, usa_cookie)
            except Exception:
                if sito(url) != "tiktok.com":
                    raise
                testo = scheda_tiktok(url)
        except Exception:
            testo = "No video info (photo or non-public post)"
        app.after(0, dettagli.set, f"Platform: {nome}\n{testo}")

    threading.Thread(target=thread, daemon=True).start()


def cambia_cursore():
    nome = puntatore.get()
    valore = ("@" + (RISORSE / f"{nome}.cur").as_posix(),) if nome else ""

    def applica(w):
        try:
            w.configure(cursor=valore)
        except tk.TclError:
            pass
        for figlio in w.winfo_children():
            applica(figlio)

    applica(app)


def avvia(scarica):
    url = pulisci(campo.get())
    if not sito(url):
        messagebox.showerror("Error", "Paste a Twitter/X, YouTube or TikTok link.")
        return
    args = (url, scarica, filigrana.get(), cookie.get(), cartella.get(), progresso)
    for b in bottoni:
        b.config(state="disabled")
    mostra("Summoning the file...", 0)

    def fine(testo, errore):
        for b in bottoni:
            b.config(state="normal")
        if errore:
            mostra("Error", 0)
            messagebox.showerror("Error", testo[:600])
        elif scarica:
            mostra(testo, 1)
        else:
            app.clipboard_clear()
            app.clipboard_append(testo)
            mostra("Link copied to clipboard", 0)

    def thread():
        try:
            testo, errore = lavora(*args), False
        except Exception as e:
            testo, errore = str(e), True
        app.after(0, fine, testo, errore)

    threading.Thread(target=thread, daemon=True).start()


def scegli():
    d = filedialog.askdirectory()
    if d:
        cartella.set(d)


def crea_drone():
    """Original dark ambient drone, generated at startup."""
    file = Path(tempfile.gettempdir()) / "pirate_drone.wav"
    hz, secondi = 22050, 12
    dati = bytearray()
    for i in range(hz * secondi):
        t = i / hz
        onda = sum(math.sin(2 * math.pi * f * t) for f in (55, 58.25, 82.5)) / 3
        respiro = 0.6 + 0.4 * math.sin(2 * math.pi * t / 6)
        dati += struct.pack("<h", int(onda * respiro * 20000))
    with wave.open(str(file), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(hz)
        w.writeframes(bytes(dati))
    return file


def avvia_musica():
    try:
        pygame.mixer.init()
        pygame.mixer.music.load(str(crea_drone()))
        pygame.mixer.music.set_volume(volume.get() / 100)
        pygame.mixer.music.play(-1)
    except Exception:
        stato.set("Audio unavailable")


def regola(v):
    if pygame.mixer.get_init():
        pygame.mixer.music.set_volume(float(v) / 100)


def anima():
    for g in gocce:
        scena.move(g, 0, 9)
        if scena.coords(g)[1] > 260:
            x, y = random.randint(0, 480), random.randint(-60, 0)
            scena.coords(g, x, y, x, y + 14)
    scena.itemconfig(titolo, fill=random.choice(["#8b0000"] * 12 + ["#ff1a1a", "#2a0000"]))
    app.after(50, anima)


if sys.argv[1:2] == ["--gallery"]:
    sys.stdout = open(sys.argv[2], "w", encoding="utf-8")
    sys.stderr = open(sys.argv[3], "w", encoding="utf-8")
    sys.argv = ["gallery-dl", *sys.argv[4:]]
    import gallery_dl
    sys.exit(gallery_dl.main())

DESTINAZIONE = Path.home() / "Desktop" / "ThaMedia Downloader Made by fedevkq0"
DESTINAZIONE.mkdir(parents=True, exist_ok=True)
RISORSE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
ICONA = RISORSE / "logo.ico"
BANNER = RISORSE / "banner.png"

app = tk.Tk()
app.title("♱ Pirate Every video ♱")
app.iconbitmap(ICONA)
app.configure(bg=BG, padx=20, pady=10)
app.resizable(False, False)
filigrana, cookie = tk.BooleanVar(), tk.BooleanVar(value=False)  # no login
cartella, stato = tk.StringVar(value=str(DESTINAZIONE)), tk.StringVar(value="Waiting to pirate some videos")

scena = tk.Canvas(app, width=480, height=260, bg=BG, highlightthickness=0)
scena.pack()
gocce = []
for _ in range(60):
    x, y = random.randint(0, 480), random.randint(0, 260)
    gocce.append(scena.create_line(x, y, x, y + 14, fill="#3a0000"))
sorgente = next(p for p in (RISORSE / "logo.png", ICONA) if p.exists())
immagine = Image.open(sorgente).convert("RGB")
immagine = immagine.resize((360, 203) if sorgente.suffix == ".png" else (200, 200))
logo = ImageTk.PhotoImage(immagine)
w, h = immagine.size
scena.create_rectangle(237 - w // 2, 109 - h // 2, 243 + w // 2, 115 + h // 2, outline="#8b0000", width=3)
scena.create_image(240, 112, image=logo)
titolo = scena.create_text(240, 240, text="♱ Pirate Every video ♱", font=("Old English Text MT", 24),
                           fill="#8b0000")

campo = tk.Entry(app, bg="#120000", fg=FG, insertbackground="#ff1a1a", relief="flat", justify="center")
campo.pack(fill="x", ipady=7, pady=6)
for testo, var in (("TikTok with watermark", filigrana),):
    tk.Checkbutton(app, text=testo, variable=var, bg=BG, fg=FG, selectcolor=BG,
                   activebackground=BG, activeforeground=FG).pack(anchor="w")
dettagli = tk.StringVar(value="Platforms: YouTube, TikTok, Twitter/X")
tk.Label(app, textvariable=dettagli, bg="#120000", fg=FG, justify="left", anchor="w",
         font=("Consolas", 9), wraplength=460, padx=8, pady=4).pack(fill="x", pady=4)
campo.bind("<Return>", analizza)
bottoni = []
for testo, comando in (("Analyze video", analizza), ("♱ Download ♱", lambda: avvia(True)), ("Copy direct link", lambda: avvia(False)),
                       ("Choose folder", scegli)):
    b = tk.Button(app, text=testo, command=comando, bg=ROSSO, fg=FG, relief="flat",
                  activebackground="#8b0000", activeforeground="white")
    b.pack(fill="x", pady=1)
    bottoni.append(b)
barra = tk.Canvas(app, width=440, height=10, bg="#1a1a1a", highlightthickness=0)
barra.pack(pady=(8, 2))
riempimento = barra.create_rectangle(0, 0, 0, 10, fill="#b30000", width=0)
tk.Label(app, textvariable=stato, bg=BG, fg="#d94040", font=("Consolas", 11), wraplength=440).pack()
volume = tk.IntVar(value=30)
tk.Scale(app, from_=0, to=100, orient="horizontal", variable=volume, command=regola, label="Music volume",
         bg=BG, fg=FG, troughcolor="#1a1a1a", activebackground=ROSSO, highlightthickness=0).pack(fill="x")
puntatore = tk.StringVar(value="")
riga = tk.Frame(app, bg=BG)
riga.pack()
tk.Label(riga, text="Cursor:", bg=BG, fg=FG).pack(side="left")
for testo, valore in (("Normal", ""), ("Sword", "sword"), ("UwU", "UwU")):
    tk.Radiobutton(riga, text=testo, value=valore, variable=puntatore, command=cambia_cursore,
                   bg=BG, fg=FG, selectcolor=BG, activebackground=BG, activeforeground=FG).pack(side="left")
avvia_musica()
anima()
if BANNER.exists():  # splash banner at screen center on startup
    app.withdraw()
    intro = tk.Toplevel(app)
    intro.overrideredirect(True)
    foto = ImageTk.PhotoImage(Image.open(BANNER).convert("RGB").resize((500, 497)))
    tk.Label(intro, image=foto, bd=0).pack()
    x, y = (app.winfo_screenwidth() - 500) // 2, (app.winfo_screenheight() - 497) // 2
    intro.geometry(f"500x497+{x}+{y}")
    app.after(3000, lambda: (intro.destroy(), app.deiconify()))
app.mainloop()
