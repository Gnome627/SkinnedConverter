import numpy as np
from PIL import Image
import tkinter as tk
from tkinter import filedialog, messagebox
import os

def select_file(title, filetypes):
    file_path = filedialog.askopenfilename(title=title, filetypes=filetypes)
    return file_path

def ask_yes_no(title, message):
    return messagebox.askyesno(title, message)

def get_pbr_settings():
    settings = {"roughness": 0.5, "metallic": 1.25}
    top = tk.Toplevel()
    top.title("Настройки PBR")
    top.geometry("300x220")
    top.attributes("-topmost", True)
    top.update_idletasks()
    x = (top.winfo_screenwidth() // 2) - (top.winfo_width() // 2)
    y = (top.winfo_screenheight() // 2) - (top.winfo_height() // 2)
    top.geometry(f"+{x}+{y}")
    def save_and_close():
        try:
            settings["roughness"] = float(r_scale.get())
            settings["metallic"] = float(m_scale.get())
        finally:
            top.destroy()
    tk.Label(top, text="Коэффициент Roughness:").pack(pady=(10, 0))
    r_scale = tk.Scale(top, from_=0, to=10, resolution=0.05, orient=tk.HORIZONTAL, length=200)
    r_scale.set(settings["roughness"])
    r_scale.pack()
    tk.Label(top, text="Коэффициент Metallic:").pack(pady=(10, 0))
    m_scale = tk.Scale(top, from_=0, to=10, resolution=0.05, orient=tk.HORIZONTAL, length=200)
    m_scale.set(settings["metallic"])
    m_scale.pack()
    tk.Button(top, text="Принять", command=save_and_close, width=15).pack(pady=20)
    top.wait_window()
    return settings["roughness"], settings["metallic"]

def process_car_textures():
    diffuse_path = select_file("Выберите старую DIFFUSE текстуру", [("game files", "*.dds *.tga"), ("All files", "*.*")])
    if not diffuse_path: return
    bump_path = select_file("Выберите старую BUMP (Normal) текстуру", [("game files", "*.dds *.tga"), ("All files", "*.*")])
    if not bump_path: return
    mask_path = None
    if ask_yes_no("Маска покраски", "У вас есть текстура MASK из M113/Green Mask?"):
        mask_path = select_file("Выберите текстуру MASK", [("DDS files", "*.dds *.tga"), ("All files", "*.*")])
    r_coeff, m_coeff = get_pbr_settings()
    output_dir = os.path.dirname(diffuse_path)
    base_name = os.path.splitext(os.path.basename(diffuse_path))[0]
    def load_as_array(path):
        with Image.open(path) as img:
            return np.array(img.convert("RGBA"), dtype=np.float32) / 255.0
    diff_arr = load_as_array(diffuse_path)
    bump_arr = load_as_array(bump_path)
    # Albedo
    if mask_path:
        mask_arr = load_as_array(mask_path)[:, :, :3]
        m_intensity = np.max(mask_arr, axis=2, keepdims=True)
        gray = (0.299 * diff_arr[:,:,0] + 0.587 * diff_arr[:,:,1] + 0.114 * diff_arr[:,:,2])
        gray = np.power(gray, 1.2)
        gray = np.stack([gray] * 3, axis=2)
        new_albedo_rgb = diff_arr[:, :, :3] * (1.0 - m_intensity) + gray * m_intensity
        albedo_alpha = m_intensity
    else:
        new_albedo_rgb = diff_arr[:, :, :3]
        albedo_alpha = np.zeros_like(diff_arr[:, :, 3:4])
    new_albedo = np.concatenate([new_albedo_rgb, albedo_alpha], axis=2)
    # Lightmap
    roughness = 1 - bump_arr[:, :, 3:4] 
    roughness = np.clip(roughness * r_coeff, 0, 1) 
    metallic = diff_arr[:, :, 3:4]
    metallic = np.clip(metallic * m_coeff, 0, 1)
    ao = np.ones_like(roughness) 
    new_lightmap = np.concatenate([roughness, metallic, ao], axis=2)
    def save_tga(array, suffix):
        out_path = os.path.join(output_dir, f"{base_name}_{suffix}.tga")
        if os.path.exists(out_path):
            if not messagebox.askyesno("Файл уже существует", f"Заменить {os.path.basename(out_path)}?"):
                return None

        data = (array * 255.0).clip(0, 255).astype(np.uint8)
        mode = "RGBA" if data.shape[2] == 4 else "RGB"
        Image.fromarray(data, mode=mode).save(out_path)
        return out_path
    save_tga(new_albedo, "albedo")
    save_tga(new_lightmap, "lightmap")
    messagebox.showinfo("Успех", f"Текстуры сохранены в:\n{output_dir}")

if __name__ == "__main__":
    standalone_root = tk.Tk()
    standalone_root.withdraw()
    process_car_textures()
    standalone_root.destroy()