import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import subprocess
import sys

# Tenta importar yt_dlp, se falhar, define como None
try:
    from yt_dlp import YoutubeDL
except ImportError:
    YoutubeDL = None

diretorio_destino = ''  # Diretório onde o vídeo será salvo

# Função para escolher o diretório de destino
def escolher_diretorio():
    global diretorio_destino
    diretorio = filedialog.askdirectory()
    if diretorio:
        diretorio_destino = diretorio
        caminho_var.set(f"Destino: {diretorio_destino}")
    else:
        caminho_var.set("Nenhum diretório selecionado.")

# Hook de progresso usado pelo yt_dlp
def hook_progresso(d):
    if d['status'] == 'downloading':
        total = d.get('total_bytes') or d.get('total_bytes_estimate')
        baixado = d.get('downloaded_bytes', 0)
        if total:
            porcentagem = baixado / total * 100
            progresso_bar['value'] = porcentagem
            progresso_var.set(f"{porcentagem:.2f}%")
            janela.update_idletasks()

# Função genérica para baixar MP3 ou MP4
def baixar_midia(url, modo):
    global YoutubeDL

    if YoutubeDL is None:
        messagebox.showerror("Erro", "A biblioteca 'yt_dlp' não está instalada.")
        return

    if not url:
        messagebox.showwarning("Aviso", "Por favor, insira um link do YouTube.")
        return

    if not diretorio_destino:
        messagebox.showwarning("Aviso", "Por favor, selecione uma pasta de destino.")
        return

    try:
        progresso_bar['value'] = 0
        progresso_var.set("0%")
        status_var.set("Iniciando download...")
        janela.update_idletasks()

        if modo == "mp4":
            opcoes = {
                'format': 'bestvideo+bestaudio/best',
                'outtmpl': os.path.join(diretorio_destino, '%(title)s.%(ext)s'),
                'progress_hooks': [hook_progresso],
                'merge_output_format': 'mp4'
            }
        elif modo == "mp3":
            opcoes = {
                'format': 'bestaudio/best',
                'outtmpl': os.path.join(diretorio_destino, '%(title)s.%(ext)s'),
                'progress_hooks': [hook_progresso],
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            }

        with YoutubeDL(opcoes) as ydl:
            ydl.download([url])

        status_var.set("Download concluído!")
        messagebox.showinfo("Sucesso", f"O arquivo foi baixado com sucesso em {modo.upper()}.")

    except Exception as e:
        status_var.set("Erro no download.")
        messagebox.showerror("Erro", f"Ocorreu um erro ao baixar:\n{str(e)}")

# Botões de download
def baixar_mp4():
    url = entrada_url_mp4.get()
    baixar_midia(url, "mp4")

def baixar_mp3():
    url = entrada_url_mp3.get()
    baixar_midia(url, "mp3")

# Instalação automática da dependência yt_dlp
def instalar_yt_dlp():
    resposta = messagebox.askyesno("Instalação de Dependência",
                                   "Este processo irá instalar a biblioteca 'yt-dlp'. Deseja continuar?")
    if resposta:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "yt-dlp"])
            messagebox.showinfo("Sucesso", "Biblioteca 'yt-dlp' instalada com sucesso.")
            # Recarrega a biblioteca
            global YoutubeDL
            from yt_dlp import YoutubeDL
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao instalar 'yt-dlp':\n{str(e)}")

# Interface
janela = tk.Tk()
janela.title("YouTube Downloader")
janela.geometry("600x450")
janela.resizable(False, False)

# Campo MP4
tk.Label(janela, text="Link para download em MP4 (vídeo):").pack(pady=(10, 0))
entrada_url_mp4 = tk.Entry(janela, width=70)
entrada_url_mp4.pack(pady=(0, 10))
tk.Button(janela, text="Baixar em MP4", command=baixar_mp4).pack()

# Campo MP3
tk.Label(janela, text="Link para download em MP3 (áudio):").pack(pady=(20, 0))
entrada_url_mp3 = tk.Entry(janela, width=70)
entrada_url_mp3.pack(pady=(0, 10))
tk.Button(janela, text="Baixar em MP3", command=baixar_mp3).pack()

# Escolher diretório
tk.Button(janela, text="Selecionar pasta de destino", command=escolher_diretorio).pack(pady=15)
caminho_var = tk.StringVar()
caminho_var.set("Nenhum diretório selecionado.")
tk.Label(janela, textvariable=caminho_var, fg="gray").pack()

# Barra de progresso
progresso_var = tk.StringVar()
progresso_var.set("0%")
progresso_bar = ttk.Progressbar(janela, orient="horizontal", length=400, mode="determinate")
progresso_bar.pack(pady=(20, 5))
tk.Label(janela, textvariable=progresso_var).pack()

# Status
status_var = tk.StringVar()
status_var.set("")
tk.Label(janela, textvariable=status_var, fg="blue").pack(pady=10)

# Botão de injeção de dependências (instalação automática)
tk.Button(janela, text="🧩 Injeção de Dependências", command=instalar_yt_dlp).place(x=420, y=400)

# Rodar
janela.mainloop()
