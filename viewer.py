import os
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from collections import Counter
import pydicom
import numpy as np
from PIL import Image, ImageTk


class DicomViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("DICOM Viewer")
        self.root.geometry("1100x750")
        self.ds = None
        self._build_ui()

    def _build_ui(self):
        # Top toolbar
        toolbar = tk.Frame(self.root, bg="#2b2b2b", pady=6)
        toolbar.pack(fill=tk.X)
        tk.Button(toolbar, text="Open DICOM File", command=self.open_file,
                  bg="#4a90d9", fg="white", font=("Helvetica", 11, "bold"),
                  padx=12, pady=4, relief=tk.FLAT).pack(side=tk.LEFT, padx=10)
        self.file_label = tk.Label(toolbar, text="No file loaded",
                                   bg="#2b2b2b", fg="#aaaaaa", font=("Helvetica", 10))
        self.file_label.pack(side=tk.LEFT, padx=8)

        # Path entry for extensionless files the picker can't show
        self.path_var = tk.StringVar()
        tk.Entry(toolbar, textvariable=self.path_var, font=("Helvetica", 10),
                 width=36, bg="#3c3c3c", fg="white", insertbackground="white"
                 ).pack(side=tk.LEFT, padx=(20, 4))
        tk.Button(toolbar, text="Load Path", command=self.load_from_path,
                  bg="#5a5a5a", fg="white", font=("Helvetica", 10),
                  padx=8, pady=4, relief=tk.FLAT).pack(side=tk.LEFT)
        tk.Button(toolbar, text="Check Folder Dates", command=self.check_folder,
                  bg="#7a4a9a", fg="white", font=("Helvetica", 10),
                  padx=8, pady=4, relief=tk.FLAT).pack(side=tk.LEFT, padx=(16, 0))

        # Main pane: image left, metadata right
        pane = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashwidth=6, bg="#444")
        pane.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        # Image panel
        img_frame = tk.Frame(pane, bg="#1a1a1a")
        pane.add(img_frame, minsize=400)
        self.canvas = tk.Canvas(img_frame, bg="#1a1a1a", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas_image = None

        # Metadata panel
        meta_frame = tk.Frame(pane, bg="#f5f5f5")
        pane.add(meta_frame, minsize=380)

        # Search bar
        search_bar = tk.Frame(meta_frame, bg="#e8e8e8", pady=4)
        search_bar.pack(fill=tk.X)
        tk.Label(search_bar, text="Filter:", bg="#e8e8e8",
                 font=("Helvetica", 10)).pack(side=tk.LEFT, padx=6)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.filter_tags())
        tk.Entry(search_bar, textvariable=self.search_var,
                 font=("Helvetica", 10), width=24).pack(side=tk.LEFT, padx=4)
        tk.Button(search_bar, text="Clear", command=self.clear_filter,
                  font=("Helvetica", 9)).pack(side=tk.LEFT, padx=4)

        # Treeview for tags
        cols = ("Tag", "Name", "Value")
        self.tree = ttk.Treeview(meta_frame, columns=cols, show="headings", selectmode="browse")
        self.tree.heading("Tag", text="Tag")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Value", text="Value")
        self.tree.column("Tag", width=90, anchor="w")
        self.tree.column("Name", width=200, anchor="w")
        self.tree.column("Value", width=280, anchor="w")

        vsb = ttk.Scrollbar(meta_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)

        # Style alternating rows
        self.tree.tag_configure("odd", background="#ffffff")
        self.tree.tag_configure("even", background="#f0f0f0")
        self.tree.tag_configure("highlight", background="#fff3b0")

        # Status bar
        self.status = tk.Label(self.root, text="Ready — open a .dcm file to begin",
                               bd=1, relief=tk.SUNKEN, anchor=tk.W,
                               font=("Helvetica", 9), fg="#555")
        self.status.pack(fill=tk.X, side=tk.BOTTOM)

        # Store all rows for filtering
        self.all_rows = []

    def load_from_path(self):
        path = self.path_var.get().strip().replace("\\ ", " ").replace("\n", "").replace("\r", "")
        if not path:
            return
        self._load(path)

    def open_file(self):
        path = filedialog.askopenfilename(
            title="Select DICOM file",
            filetypes=[("DICOM files", "*.dcm *.dicom"), ("All files", "*")]
        )
        if not path:
            return
        self._load(path)

    def _load(self, path):
        try:
            self.ds = pydicom.dcmread(path, force=True)
        except Exception as e:
            messagebox.showerror("Error", f"Could not read DICOM file:\n{e}")
            return

        self.file_label.config(text=path.split("/")[-1] or path)
        self.load_image()
        self.load_metadata()
        self.status.config(text=f"Loaded: {path}")

    def load_image(self):
        self.canvas.delete("all")
        if not hasattr(self.ds, "pixel_array"):
            self.canvas.create_text(
                self.canvas.winfo_width() // 2 or 200,
                self.canvas.winfo_height() // 2 or 200,
                text="No image data", fill="#888", font=("Helvetica", 14)
            )
            return
        try:
            arr = self.ds.pixel_array.astype(float)
            # Normalize to 0-255
            mn, mx = arr.min(), arr.max()
            if mx > mn:
                arr = (arr - mn) / (mx - mn) * 255
            arr = arr.astype(np.uint8)
            # Handle multi-frame: show first frame
            if arr.ndim == 3 and arr.shape[0] > 1 and arr.shape[2] not in (3, 4):
                arr = arr[0]
            img = Image.fromarray(arr)
            self.canvas.update_idletasks()
            w = max(self.canvas.winfo_width(), 400)
            h = max(self.canvas.winfo_height(), 600)
            img.thumbnail((w, h), Image.LANCZOS)
            self._tk_img = ImageTk.PhotoImage(img)
            self.canvas.create_image(w // 2, h // 2, anchor=tk.CENTER, image=self._tk_img)
        except Exception as e:
            self.canvas.create_text(200, 200, text=f"Cannot render image:\n{e}",
                                    fill="#cc4444", font=("Helvetica", 11))

    def load_metadata(self):
        self.tree.delete(*self.tree.get_children())
        self.all_rows = []
        for i, elem in enumerate(self.ds):
            if elem.tag == (0x7FE0, 0x0010):  # skip raw pixel data
                continue
            tag = str(elem.tag)
            name = elem.name if elem.name else "Unknown"
            try:
                value = str(elem.value)
                if len(value) > 200:
                    value = value[:200] + "…"
            except Exception:
                value = "<unreadable>"
            self.all_rows.append((tag, name, value))

        self._render_rows(self.all_rows)

    def _render_rows(self, rows):
        self.tree.delete(*self.tree.get_children())
        query = self.search_var.get().lower()
        for idx, (tag, name, value) in enumerate(rows):
            if query and query not in tag.lower() and query not in name.lower() and query not in value.lower():
                continue
            row_tag = "even" if idx % 2 == 0 else "odd"
            if query and (query in tag.lower() or query in name.lower() or query in value.lower()):
                row_tag = "highlight"
            self.tree.insert("", tk.END, values=(tag, name, value), tags=(row_tag,))

    def filter_tags(self):
        if self.all_rows:
            self._render_rows(self.all_rows)

    def clear_filter(self):
        self.search_var.set("")

    def check_folder(self):
        folder = filedialog.askdirectory(title="Select folder containing DICOM files")
        if not folder:
            return
        self.status.config(text="Scanning folder...")
        self.root.update()

        results = []
        for dirpath, _, filenames in os.walk(folder):
            for fname in filenames:
                fpath = os.path.join(dirpath, fname)
                try:
                    ds = pydicom.dcmread(fpath, force=True)
                    date = str(ds.get("AcquisitionDate", "")).strip() or "Missing"
                except Exception:
                    continue
                results.append((os.path.relpath(fpath, folder), date))

        if not results:
            messagebox.showinfo("Folder Check", "No readable DICOM files found.")
            self.status.config(text="Ready")
            return

        dates = [d for _, d in results if d != "Missing"]
        expected = Counter(dates).most_common(1)[0][0] if dates else None
        self._show_folder_results(results, expected)
        self.status.config(text=f"Scanned {len(results)} files in {folder}")

    def _show_folder_results(self, results, expected):
        win = tk.Toplevel(self.root)
        win.title("Acquisition Date Check")
        win.geometry("720x500")

        outliers = sum(1 for _, d in results if d != expected)
        summary = f"{len(results)} files scanned   |   Expected date: {expected or 'N/A'}   |   {outliers} outlier(s)"
        tk.Label(win, text=summary, font=("Helvetica", 11, "bold"),
                 fg="#cc4444" if outliers else "#2a7a2a",
                 bg="#f0f0f0", pady=8).pack(fill=tk.X)

        frame = tk.Frame(win)
        frame.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        cols = ("File", "Acquisition Date", "Status")
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        tree.heading("File", text="File")
        tree.heading("Acquisition Date", text="Acquisition Date")
        tree.heading("Status", text="Status")
        tree.column("File", width=400, anchor="w")
        tree.column("Acquisition Date", width=160, anchor="center")
        tree.column("Status", width=100, anchor="center")
        tree.tag_configure("ok", background="#e8f5e9")
        tree.tag_configure("diff", background="#ffebee")
        tree.tag_configure("missing", background="#fff8e1")

        vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True)

        for rel, date in sorted(results):
            if date == "Missing":
                row_tag, status = "missing", "Missing"
            elif date == expected:
                row_tag, status = "ok", "OK"
            else:
                row_tag, status = "diff", "DIFFERENT"
            tree.insert("", tk.END, values=(rel, date, status), tags=(row_tag,))


if __name__ == "__main__":
    root = tk.Tk()
    app = DicomViewer(root)
    root.mainloop()
