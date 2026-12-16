import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import shutil


CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp"],
    "Documents": [".pdf", ".docx", ".xlsx", ".txt", ".pptx"],
    "Videos": [".mp4", ".mkv", ".avi"],
    "Music": [".mp3", ".wav"],
    "Archives": [".zip", ".rar", ".7z"],
}


class DesktopCleaner:
    def __init__(self, root):
        self.root = root
        self.root.title("Desktop Cleaner")
        self.root.geometry("750x500")

        self.desktop = self.find_desktop()
        self.files = []

        top_frame = ttk.Frame(root, padding=10)
        top_frame.pack(fill="x")

        ttk.Label(top_frame, text="โฟลเดอร์:").pack(side="left")

        self.path_var = tk.StringVar(value=str(self.desktop))
        ttk.Entry(top_frame, textvariable=self.path_var, width=70).pack(
            side="left", padx=5
        )

        ttk.Button(
            top_frame,
            text="เลือกโฟลเดอร์",
            command=self.choose_folder
        ).pack(side="left")

        button_frame = ttk.Frame(root, padding=10)
        button_frame.pack(fill="x")

        ttk.Button(
            button_frame,
            text="Scan",
            command=self.scan_files
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="เลือกทั้งหมด",
            command=self.select_all
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="ล้างการเลือก",
            command=self.clear_selection
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="จัดระเบียบไฟล์",
            command=self.organize_files
        ).pack(side="right", padx=5)

        self.listbox = tk.Listbox(
            root,
            selectmode=tk.EXTENDED,
            width=110,
            height=20
        )
        self.listbox.pack(fill="both", expand=True, padx=10, pady=10)

        self.status_var = tk.StringVar(value="พร้อมทำงาน")
        ttk.Label(
            root,
            textvariable=self.status_var,
            padding=10
        ).pack(anchor="w")

    def find_desktop(self):
        desktop = Path.home() / "Desktop"

        if not desktop.exists():
            desktop = Path.home() / "OneDrive" / "Desktop"

        return desktop

    def choose_folder(self):
        folder = filedialog.askdirectory()

        if folder:
            self.desktop = Path(folder)
            self.path_var.set(str(self.desktop))
            self.scan_files()

    def get_category(self, file):
        extension = file.suffix.lower()

        for category, extensions in CATEGORIES.items():
            if extension in extensions:
                return category

        return "Others"

    def scan_files(self):
        self.listbox.delete(0, tk.END)
        self.files.clear()

        if not self.desktop.exists():
            messagebox.showerror(
                "ไม่พบโฟลเดอร์",
                f"ไม่พบโฟลเดอร์:\n{self.desktop}"
            )
            return

        for file in self.desktop.iterdir():
            if file.is_file():
                category = self.get_category(file)
                self.files.append((file, category))

                text = f"{file.name}   →   {category}"
                self.listbox.insert(tk.END, text)

        self.status_var.set(f"พบไฟล์ทั้งหมด {len(self.files)} ไฟล์")

    def select_all(self):
        self.listbox.select_set(0, tk.END)

    def clear_selection(self):
        self.listbox.selection_clear(0, tk.END)

    def organize_files(self):
        selected_indexes = self.listbox.curselection()

        if not selected_indexes:
            messagebox.showwarning(
                "ยังไม่ได้เลือกไฟล์",
                "กรุณาเลือกไฟล์ที่ต้องการจัดระเบียบ"
            )
            return

        confirm = messagebox.askyesno(
            "ยืนยัน",
            f"ต้องการย้ายไฟล์ {len(selected_indexes)} ไฟล์หรือไม่?"
        )

        if not confirm:
            return

        moved = 0

        for index in selected_indexes:
            file, category = self.files[index]

            target_folder = self.desktop / category
            target_folder.mkdir(exist_ok=True)

            target_file = target_folder / file.name
            counter = 1

            while target_file.exists():
                target_file = (
                    target_folder /
                    f"{file.stem}_{counter}{file.suffix}"
                )
                counter += 1

            try:
                shutil.move(str(file), str(target_file))
                moved += 1
            except Exception as error:
                print(f"ย้ายไฟล์ไม่สำเร็จ: {file.name} - {error}")

        messagebox.showinfo(
            "เสร็จสิ้น",
            f"ย้ายไฟล์สำเร็จ {moved} ไฟล์"
        )

        self.scan_files()


root = tk.Tk()
app = DesktopCleaner(root)
root.mainloop()