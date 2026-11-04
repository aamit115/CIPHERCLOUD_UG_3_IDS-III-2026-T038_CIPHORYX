import os
import customtkinter as ctk
from tkinter import filedialog, messagebox
from client.network_client import network_client

net_client = network_client(host="127.0.0.1", port=5050)
current_user = "guest"

def do_login():
    global current_user
    user = user_entry.get().strip().lower()
    pwd = pass_entry.get().strip()
    res = net_client.send_request({"command": "login", "username": user, "password": pwd})
    if res.get("status") == "ok":
        current_user = user
        status_label.configure(text=f"logged in as: {current_user}")
        refresh_list()
    else:
        messagebox.showerror("login failed", res.get("message"))

def do_register():
    user = user_entry.get().strip().lower()
    pwd = pass_entry.get().strip()
    res = net_client.send_request({"command": "register", "username": user, "password": pwd})
    messagebox.showinfo("register", res.get("message"))

def do_upload():
    filepath = filedialog.askopenfilename()
    if not filepath:
        return
    fname = os.path.basename(filepath).lower()
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        fdata = f.read()
    res = net_client.send_request({
        "command": "upload",
        "username": current_user,
        "filename": fname,
        "filedata": fdata
    })
    messagebox.showinfo("upload", res.get("message"))
    refresh_list()

def do_search():
    query = search_entry.get().strip().lower()
    res = net_client.send_request({"command": "search", "username": current_user, "filename": query})
    messagebox.showinfo("hash search result", res.get("message"))

def do_delete():
    query = search_entry.get().strip().lower()
    res = net_client.send_request({"command": "delete", "username": current_user, "filename": query})
    messagebox.showinfo("delete", res.get("message"))
    refresh_list()

def refresh_list():
    res = net_client.send_request({"command": "list", "username": current_user})
    if res.get("status") == "ok":
        file_box.delete("1.0", "end")
        file_box.insert("end", "=== folder tree & files ===\n")
        for item in res.get("files", []):
            file_box.insert("end", f"[{item[1]}] {item[0]} (owner: {item[2]})\n")
            
        file_box.insert("end", "\n=== recent activity stack (lifo) ===\n")
        for act in reversed(res.get("recent_stack", [])):
            file_box.insert("end", f"-> {act}\n")

ctk.set_appearance_mode("dark")
app = ctk.CTk()
app.title("ciphercloud - modern frontend client")
app.geometry("600x550")

user_entry = ctk.CTkEntry(app, placeholder_text="username (lowercase)")
user_entry.pack(pady=5)

pass_entry = ctk.CTkEntry(app, placeholder_text="password", show="*")
pass_entry.pack(pady=5)

btn_frame = ctk.CTkFrame(app)
btn_frame.pack(pady=5)

login_btn = ctk.CTkButton(btn_frame, text="login", command=do_login, width=100)
login_btn.pack(side="left", padx=5)

reg_btn = ctk.CTkButton(btn_frame, text="register", command=do_register, width=100)
reg_btn.pack(side="left", padx=5)

status_label = ctk.CTkLabel(app, text="not logged in")
status_label.pack(pady=5)

upload_btn = ctk.CTkButton(app, text="upload file to cloud", command=do_upload)
upload_btn.pack(pady=5)

search_entry = ctk.CTkEntry(app, placeholder_text="enter filename to search or delete", width=250)
search_entry.pack(pady=5)

act_frame = ctk.CTkFrame(app)
act_frame.pack(pady=5)

search_btn = ctk.CTkButton(act_frame, text="search (hash)", command=do_search, width=120)
search_btn.pack(side="left", padx=5)

del_btn = ctk.CTkButton(act_frame, text="delete file", command=do_delete, width=120)
del_btn.pack(side="left", padx=5)

file_box = ctk.CTkTextbox(app, width=520, height=220)
file_box.pack(pady=10)

app.mainloop()