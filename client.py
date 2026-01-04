import customtkinter as ctk
import requests
import patoolib
import os
from tkinter import messagebox

# ----------------- KONFIG -----------------
SERVER_URL = "http://127.0.0.1:2137"
DOWNLOAD_FOLDER = "DownloadedGames"

# upewniamy się, że folder istnieje
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# ----------------- USTAWIENIA CTK -----------------
ctk.set_appearance_mode("dark")  # dark / light
ctk.set_default_color_theme("blue")  # blue / green / dark-blue

# ----------------- FUNKCJE -----------------
def get_games():
    """Pobiera listę gier z serwera"""
    try:
        response = requests.get(f"{SERVER_URL}/games")
        if response.status_code == 200:
            return response.json()
        else:
            messagebox.showerror("Błąd", f"Nie udało się pobrać listy gier: {response.status_code}")
            return []
    except Exception as e:
        messagebox.showerror("Błąd", f"Nie udało się połączyć z serwerem:\n{e}")
        return []

def download_game(game_name):
    """Pobiera grę z serwera i rozpakowuje"""
    url = f"{SERVER_URL}/download/{game_name}"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            zip_path = os.path.join(DOWNLOAD_FOLDER, f"{game_name}.zip")
            with open(zip_path, "wb") as f:
                f.write(response.content)
            
            # rozpakowywanie zipa w folderze DownloadedGames/game_name
            out_dir = os.path.join(DOWNLOAD_FOLDER, game_name)
            patoolib.extract_archive(zip_path, outdir=out_dir)
            os.remove(zip_path)  # usuwamy zip po rozpakowaniu

            messagebox.showinfo("Sukces", f"Pobrano i rozpakowano grę: {game_name}")
            refresh_games()  # odśwież listę gier w GUI
        else:
            messagebox.showerror("Błąd", f"Nie udało się pobrać gry: {response.status_code}")
    except Exception as e:
        messagebox.showerror("Błąd", f"Nie udało się pobrać gry:\n{e}")

def refresh_games():
    """Odświeża listę gier w scrollable frame"""
    for widget in scrollable_frame.winfo_children():
        widget.destroy()

    games = get_games()
    for game in games:
        # każdy przycisk gry pobiera ją po kliknięciu
        btn = ctk.CTkButton(scrollable_frame, text=game,
                            command=lambda g=game: download_game(g))
        btn.pack(fill="x", pady=5, padx=10)

# ----------------- GUI -----------------
root = ctk.CTk()
root.title("PlayBox Launcher")
root.geometry("450x500")

# Scrollable frame do wyświetlania gier
scrollable_frame = ctk.CTkScrollableFrame(root, width=400, height=400)
scrollable_frame.pack(pady=20, padx=10, fill="both", expand=True)

# Przycisk odświeżania listy gier
refresh_btn = ctk.CTkButton(root, text="Odśwież listę", command=refresh_games)
refresh_btn.pack(pady=(0, 20))

# Załaduj gry przy starcie
refresh_games()

root.mainloop()
 