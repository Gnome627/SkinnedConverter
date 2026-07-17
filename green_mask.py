import numpy as np
from PIL import Image, ImageFilter
import os
import tkinter as tk
from tkinter import messagebox, filedialog

def generate_green_mask():
    path = filedialog.askopenfilename(title="Выберите DIFFUSE с зеленым скином", 
                                      filetypes=[("Game Files", "*.dds *.tga"), ("All files", "*.*")])
    if not path: return
    img = Image.open(path).convert("RGB")
    hsv_img = img.convert("HSV")
    h, s, v = hsv_img.split()
    h_arr = np.array(h, dtype=np.float32) / 255.0
    s_arr = np.array(s, dtype=np.float32) / 255.0
    v_arr = np.array(v, dtype=np.float32) / 255.0
    # зеленый диапазон
    is_green = (h_arr > 0.18) & (h_arr < 0.58)
    # мягкая насыщенность
    s_soft = np.power(s_arr, 1.2) 
    # поднять зеленый
    mask_final = np.where(is_green, s_soft * v_arr, 0.0)
    mask_final = mask_final * 3.0
    # убрать красный
    is_red = (h_arr < 0.07) | (h_arr > 0.93)
    mask_final = np.where(is_red, 0.0, mask_final)
    mask_final = np.clip(mask_final, 0, 1)
    mask_out = Image.fromarray((mask_final * 255).astype(np.uint8), mode="L")
    mask_out = mask_out.filter(ImageFilter.GaussianBlur(radius=0.3))
    output_path = os.path.splitext(path)[0] + "_green_mask.tga"
    mask_out.save(output_path)
    messagebox.showinfo("Готово", "Маска создана.")

if __name__ == "__main__":
    standalone_root = tk.Tk()
    standalone_root.withdraw()
    generate_green_mask()
    standalone_root.destroy()