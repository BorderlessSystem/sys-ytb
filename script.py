import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from yt_dlp import YoutubeDL
import os

# Variável global para armazenar o diretório de destino
diretorio_destino = ''

# Função para escolher o diretório
def escolher_diretorio():
    global diretorio_destino
    diretorio = filedialog.askdirectory()
    if diretorio:
        diretorio_destino = diretorio
        caminho_var.set(f"Destino: {diretorio_destino}")
    else:
        caminho_var.set("Nenhum diretório selecionado.")

# Função para atualizar a barra de progresso com base no hook
def hook_progresso(d):
    if d['status'] == 'downloading':
        total = d.get('total_bytes') or d.get('total_bytes_estimate')
        baixado = d.get('downloaded_bytes', 0)
        if total:
            porcentagem = baixado / total * 100
            progresso_bar['value'] = porcentagem
            progresso_var.set(f"{porcentagem:.2f}%")
            janela.update_idletasks()

# Função genérica para baixar vídeo ou áudio
def baixar_midia(url, modo):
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

# Funções específicas para os botões
def baixar_mp4():
    url = entrada_url_mp4.get()
    baixar_midia(url, "mp4")

def baixar_mp3():
    url = entrada_url_mp3.get()
    baixar_midia(url, "mp3")

# Criação da interface gráfica
janela = tk.Tk()
janela.title("YouTube Downloader")
janela.geometry("600x400")
janela.resizable(False, False)

# Campo de entrada do link MP4
tk.Label(janela, text="Link para download em MP4 (vídeo):").pack(pady=(10, 0))
entrada_url_mp4 = tk.Entry(janela, width=70)
entrada_url_mp4.pack(pady=(0, 10))

# Botão MP4
botao_baixar_mp4 = tk.Button(janela, text="Baixar em MP4", command=baixar_mp4)
botao_baixar_mp4.pack()

# Campo de entrada do link MP3
tk.Label(janela, text="Link para download em MP3 (áudio):").pack(pady=(20, 0))
entrada_url_mp3 = tk.Entry(janela, width=70)
entrada_url_mp3.pack(pady=(0, 10))

# Botão MP3
botao_baixar_mp3 = tk.Button(janela, text="Baixar em MP3", command=baixar_mp3)
botao_baixar_mp3.pack()

# Botão para escolher diretório
botao_diretorio = tk.Button(janela, text="Selecionar pasta de destino", command=escolher_diretorio)
botao_diretorio.pack(pady=15)

# Label para mostrar caminho escolhido
caminho_var = tk.StringVar()
caminho_var.set("Nenhum diretório selecionado.")
label_caminho = tk.Label(janela, textvariable=caminho_var, fg="gray")
label_caminho.pack()

# Barra de progresso
progresso_var = tk.StringVar()
progresso_var.set("0%")

progresso_bar = ttk.Progressbar(janela, orient="horizontal", length=400, mode="determinate")
progresso_bar.pack(pady=(20, 5))
progresso_label = tk.Label(janela, textvariable=progresso_var)
progresso_label.pack()

# Status do processo
status_var = tk.StringVar()
status_var.set("")
status_label = tk.Label(janela, textvariable=status_var, fg="blue")
status_label.pack(pady=10)

# Executar a janela
janela.mainloop()
