import os
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk

import config
from auth.face_recognition import authenticate
from auth.enroll_face import enroll_face as enroll
from VAULT.vault_manager import (
    add_file,
    open_file,
    open_intruder_gallery,
    unhide_files
)
from HONEYPOT.decoy import activate
import requests, tempfile, shutil, sys

APP_VERSION = "1.0"
VERSION_URL = "https://yourlink/version.txt"
UPDATE_URL = "https://yourlink/VAULT-X.exe"

def check_for_update():
    try:
        latest = requests.get(VERSION_URL, timeout=3).text.strip()
        if latest != APP_VERSION:
            if messagebox.askyesno(
                "Update Available",
                f"New version {latest} available.\nDownload now?"
            ):
                download_update()
    except:
        pass
def download_update():
    tmp = tempfile.gettempdir()
    new_exe = os.path.join(tmp, "VAULT-X-new.exe")

    r = requests.get(UPDATE_URL, stream=True)
    with open(new_exe, "wb") as f:
        for chunk in r.iter_content(1024):
            f.write(chunk)

    messagebox.showinfo("Update", "Update downloaded. Restarting...")
    os.startfile(new_exe)
    sys.exit()
    root.after(3000, check_for_update)



# ================= PATHS =================
ICON_PATH = "ASSETS/ICONS/vaultx.ico"
ENTRY_IMG_PATH = "ASSETS/ICONS/entry.png"
FILE_ICON_PATH = "ASSETS/ICONS/image.png"

REAL_VAULT_DIR = "VAULT/real_vault"
FAKE_VAULT_DIR = "VAULT/honeypot_vault"
INTRUDER_DIR = "EVIDENCE/INTRUDERS"

for d in (REAL_VAULT_DIR, FAKE_VAULT_DIR, INTRUDER_DIR):
    os.makedirs(d, exist_ok=True)

# =====================================================
# PASSWORD POPUP
# =====================================================
def ask_password():
    root.update_idletasks()

    # Dark overlay
    overlay = tk.Toplevel(root)
    overlay.overrideredirect(True)
    overlay.attributes("-alpha", 0.35)
    overlay.configure(bg="black")

    # Match overlay to root window position & size
    rx = root.winfo_rootx()
    ry = root.winfo_rooty()
    rw = root.winfo_width()
    rh = root.winfo_height()
    overlay.geometry(f"{rw}x{rh}+{rx}+{ry}")

    # Password popup
    popup = tk.Toplevel(root)
    popup.overrideredirect(True)
    popup.configure(bg="#0d1117")

    POPUP_W, POPUP_H = 420, 200

    # Center relative to ROOT window
    px = rx + (rw - POPUP_W) // 2
    py = ry + (rh - POPUP_H) // 2
    popup.geometry(f"{POPUP_W}x{POPUP_H}+{px}+{py}")

    frame = tk.Frame(
        popup,
        bg="#161b22",
        highlightbackground="#00ff9c",
        highlightthickness=2
    )
    frame.pack(fill="both", expand=True)

    tk.Label(
        frame,
        text="ENTER VAULT PASSWORD",
        fg="#00ff9c",
        bg="#161b22",
        font=("Consolas", 14, "bold")
    ).pack(pady=(28, 12))

    pwd_entry = tk.Entry(
        frame,
        show="●",
        font=("Consolas", 14),
        bg="#0d1117",
        fg="#ffffff",
        insertbackground="#00ff9c",
        relief="flat",
        width=24
    )
    pwd_entry.pack(pady=8)
    pwd_entry.focus()

    result = {"pwd": None}

    def confirm():
        result["pwd"] = pwd_entry.get()
        popup.destroy()
        overlay.destroy()

    tk.Button(
        frame,
        text="CONFIRM",
        bg="#00ff9c",
        fg="#000",
        font=("Consolas", 11, "bold"),
        bd=0,
        padx=22,
        pady=6,
        command=confirm
    ).pack(pady=14)

    popup.grab_set()
    root.wait_window(popup)

    return result["pwd"]


# =====================================================
# AUTH FLOW (FACE + PASSWORD)
# =====================================================
import config

def unlock():
    entered_password = ask_password()
    if not entered_password:
        return

    face_result = authenticate()
    password_ok = config.verify_password(entered_password)

    #  FACE + PASSWORD → REAL
    if face_result is True and password_ok:
        open_vault("REAL")

   
    elif password_ok and face_result is not True:
        activate()            
        open_vault("FAKE")

   
    else:
        activate()           
        return


# =====================================================
# VAULT WINDOW
# =====================================================
def open_vault(vault_type="REAL"):
    root.withdraw()

    v = tk.Toplevel()
    v.title("V.A.U.L.T-X Secure Vault")
    v.state("zoomed")
    v.configure(bg="#0d1117")

    vault_dir = REAL_VAULT_DIR if vault_type == "REAL" else FAKE_VAULT_DIR
    selected_files = set()

    def on_close():
        v.destroy()
        root.deiconify()

    v.protocol("WM_DELETE_WINDOW", on_close)

    # ---------------- NAV BAR ----------------
    nav = tk.Frame(v, bg="#0b3d2e", height=50)
    nav.pack(fill="x")

    try:
        logo = ImageTk.PhotoImage(Image.open(ICON_PATH).resize((26, 26)))
        tk.Label(nav, image=logo, bg="#0b3d2e").pack(side="left", padx=12)
        nav.logo = logo
    except:
        pass

    tk.Label(
        nav,
        text=f"V.A.U.L.T-X — {'REAL VAULT' if vault_type=='REAL' else 'DECOY VAULT'}",
        fg="#00ff9c",
        bg="#0b3d2e",
        font=("Consolas", 14, "bold")
    ).pack(side="left")

    tk.Button(
        nav,
        text="🚨 Intruders",
        bg="#ff5555",
        fg="#fff",
        font=("Consolas", 11, "bold"),
        bd=0,
        command=open_intruder_gallery
    ).pack(side="right", padx=8)

    if vault_type == "REAL":
        tk.Button(
            nav,
            text="📤 Unhide",
            bg="#ffaa00",
            font=("Consolas", 11, "bold"),
            command=lambda: unhide_selected()
        ).pack(side="right", padx=8)

        tk.Button(
            nav,
            text="➕ Add File",
            bg="#00ff9c",
            font=("Consolas", 11, "bold"),
            command=lambda: add_and_refresh()
        ).pack(side="right", padx=8)

    # ---------------- FILE GRID ----------------
    container = tk.Frame(v, bg="#0d1117")
    container.pack(fill="both", expand=True, padx=40, pady=30)

    canvas = tk.Canvas(container, bg="#0d1117", highlightthickness=0)
    canvas.pack(side="left", fill="both", expand=True)

    scrollbar = tk.Scrollbar(container, command=canvas.yview)
    scrollbar.pack(side="right", fill="y")
    canvas.configure(yscrollcommand=scrollbar.set)

    grid_frame = tk.Frame(canvas, bg="#0d1117")
    canvas.create_window((0, 0), window=grid_frame, anchor="nw")

    FILE_ICON = ImageTk.PhotoImage(Image.open(FILE_ICON_PATH).resize((64, 64)))
    COLS = 4

    def refresh_files():
        selected_files.clear()
        for w in grid_frame.winfo_children():
            w.destroy()

        files = os.listdir(vault_dir)
        if not files:
            tk.Label(
                grid_frame,
                text="[ Empty ]",
                fg="#777",
                bg="#0d1117",
                font=("Consolas", 18)
            ).grid(pady=80)
            return

        row = col = 0
        for fname in files:
            card = tk.Frame(
                grid_frame,
                width=240,
                height=160,
                bg="#161b22",
                highlightbackground="#00ff9c",
                highlightthickness=1
            )
            card.grid(row=row, column=col, padx=20, pady=20)
            card.grid_propagate(False)

            tk.Label(card, image=FILE_ICON, bg="#161b22").pack(pady=15)

            tk.Label(
                card,
                text=fname,
                fg="#00ff9c",
                bg="#161b22",
                wraplength=200,
                font=("Consolas", 11, "bold")
            ).pack()

            def toggle(_, f=fname, c=card):
                if f in selected_files:
                    selected_files.remove(f)
                    c.configure(bg="#161b22")
                else:
                    selected_files.add(f)
                    c.configure(bg="#1f6f50")

            card.bind("<Button-1>", toggle)

            if vault_type == "REAL":
                card.bind(
                    "<Double-Button-1>",
                    lambda e, f=fname: decrypt_and_open(f)
                )

            col += 1
            if col >= COLS:
                col = 0
                row += 1

        grid_frame.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))

    def decrypt_and_open(filename):
        dummy = tk.Listbox()
        dummy.insert(0, filename)
        dummy.select_set(0)
        open_file(dummy, vault_dir)

    def add_and_refresh():
        add_file(vault_dir)
        refresh_files()

    def unhide_selected():
        if not selected_files:
            messagebox.showwarning("No selection", "Select files to unhide")
            return
        dummy = tk.Listbox()
        for f in selected_files:
            dummy.insert(tk.END, f)
            dummy.select_set(tk.END)
        unhide_files(dummy, vault_dir)
        refresh_files()

    refresh_files()

# =====================================================
# ENTRY SCREEN
# =====================================================
root = tk.Tk()
root.title("V.A.U.L.T-X")
root.geometry("900x550")

try:
    root.iconbitmap(ICON_PATH)
except:
    pass

canvas = tk.Canvas(root, highlightthickness=0)
canvas.pack(fill="both", expand=True)

bg_img = Image.open(ENTRY_IMG_PATH)

unlock_btn = tk.Button(
    root,
    text="🔐 UNLOCK VAULT",
    font=("Consolas", 14, "bold"),
    bg="#00ff9c",
    fg="#000",
    command=unlock
)

def resize_bg(event):
    canvas.delete("all")
    img = bg_img.resize((event.width, event.height), Image.LANCZOS)
    canvas.bg = ImageTk.PhotoImage(img)
    canvas.create_image(0, 0, image=canvas.bg, anchor="nw")
    canvas.create_window(event.width//2, int(event.height*0.78), window=unlock_btn)

canvas.bind("<Configure>", resize_bg)
root.mainloop()
