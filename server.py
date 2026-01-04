import os
import time
import json
import patoolib
from pathlib import Path
from fastapi import FastAPI,BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
import threading
import uvicorn
import shutil


path = "Box/"
to_send = "toSend/"

ipvar="127.0.0.1"
portvar=2137

found_games_list=[]
version="indev1"

class bcolors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def scan():
    print("\nscanning...")
    contents = os.listdir(path)

    #scanning for changes in Box folder
    for item in contents:
        if item not in found_games_list:
            print(bcolors.OKGREEN+"found: "+item+bcolors.ENDC)
            found_games_list.append(item)
            checktype(item)
    for item in found_games_list:
        if item not in contents:
            found_games_list.remove(item)
            print (bcolors.WARNING+"removed "+item+bcolors.ENDC)

    #saving scan to file
    with open('games.json', 'w') as f:
        json.dump(found_games_list,f,indent=2)

def checktype(file):
    full_path = os.path.join(path, file)
    info_path = os.path.join(full_path, "info.json")
    if os.path.isdir(full_path):
        print(file + " is dir")
        if os.path.exists(info_path):
            print(file+" have info.json")
        else:
             create_info_file(full_path, file)
    else:
        if file.lower().endswith(('.rar', '.zip', '.7z')):
            print(file + " is archive. exctracting")
            filename=Path(full_path).stem
            patoolib.extract_archive(full_path, outdir=path+filename)
            os.remove(full_path)
        else:
            print(bcolors.FAIL+file + " is not archive nor directory. removing from list"+bcolors.ENDC)
            if file in found_games_list:
                found_games_list.remove(file)

def create_info_file(folder_path, folder_name):
    info_data = {
        "name": folder_name,
        "version": "1.0",
        "isSteamDeck": False
    }

    info_path = os.path.join(folder_path, "info.json")
    with open(info_path, "w") as f:
        json.dump(info_data, f, indent=2)
    
    print(f"info.json created for {folder_name}")

# ---------------------- FastAPI ----------------------
app = FastAPI()

@app.get("/download/{game_name}")
def download_game(game_name: str, background_tasks: BackgroundTasks):
    folder_path = os.path.join("Box", game_name)
    if not os.path.exists(folder_path):
        return {"error": "Nie znaleziono gry"}

    # folder tymczasowy
    os.makedirs("toSend", exist_ok=True)
    zip_path = os.path.join("toSend", f"{game_name}.zip")

    # usuń stary zip jeśli istnieje
    if os.path.exists(zip_path):
        os.remove(zip_path)

    # tworzymy zip z samej zawartości folderu gry (bez dodatkowego Box/game_name)
    shutil.make_archive(
        base_name=os.path.join("toSend", game_name),  # gdzie zapisujemy zip
        format='zip',
        root_dir=folder_path,  # folder, którego zawartość pakujemy
        base_dir='.'           # używamy zawartości jako root w zipie
    )

    # funkcja do usunięcia zipa po wysłaniu
    def remove_file(path):
        if os.path.exists(path):
            os.remove(path)

    background_tasks.add_task(remove_file, zip_path)

    # zwracamy plik
    return FileResponse(zip_path, filename=f"{game_name}.zip")

@app.get("/games")
def get_games():
    return JSONResponse(content=found_games_list)

def server_thread():
    uvicorn.run(app, host=ipvar, port=portvar)

def serverstart():

    threading.Thread(target=server_thread, daemon=True).start()
    print(bcolors.OKGREEN+"server started on: "+ipvar+":"+str(portvar)+bcolors.ENDC)

#------------------------------------------------------------------------



def preload():

    #make folder to send
    os.makedirs("toSend", exist_ok=True)


    #load games list
    global found_games_list
    if os.path.exists('games.json'):
        with open('games.json', 'r') as f:
            found_games_list=json.load(f)
        print("- Loaded games list")
    else:
        print(bcolors.WARNING+"No games.json found"+bcolors.ENDC)

def main():
    #clear terminal
    os.system('cls' if os.name == 'nt' else 'clear')
    
    #print logo
    ascii_art = """
    ░▒▓███████▓▒░░▒▓█▓▒░       ░▒▓██████▓▒░░▒▓█▓▒░░▒▓█▓▒░▒▓███████▓▒░ ░▒▓██████▓▒░░▒▓█▓▒░░▒▓█▓▒░ 
    ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░ 
    ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░ 
    ░▒▓███████▓▒░░▒▓█▓▒░      ░▒▓████████▓▒░░▒▓██████▓▒░░▒▓███████▓▒░░▒▓█▓▒░░▒▓█▓▒░░▒▓██████▓▒░  
    ░▒▓█▓▒░      ░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░  ░▒▓█▓▒░   ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░ 
    ░▒▓█▓▒░      ░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░  ░▒▓█▓▒░   ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░ 
    ░▒▓█▓▒░      ░▒▓████████▓▒░▒▓█▓▒░░▒▓█▓▒░  ░▒▓█▓▒░   ░▒▓███████▓▒░ ░▒▓██████▓▒░░▒▓█▓▒░░▒▓█▓▒░ 
    """
    print(ascii_art)
    print(bcolors.BOLD+"version: "+version+bcolors.ENDC)
    print(bcolors.HEADER+"\nLoading..."+bcolors.ENDC)
    preload()
    print(bcolors.HEADER+"\nServer starting..."+bcolors.ENDC)
    serverstart()
    
    print(bcolors.HEADER+"\nStarting scanning..."+bcolors.ENDC)
    while True:
        time.sleep(2.5)
        scan()




main()