import win32print
import win32ui
import win32con
from PIL import Image, ImageWin
import os
import re

def print_image(image_path, printer_name, copies=1):
    try:
        img = Image.open(image_path).convert("RGB")

        hDC = win32ui.CreateDC()
        hDC.CreatePrinterDC(printer_name)
        hDC.SetMapMode(win32con.MM_TEXT)

        printable_area = hDC.GetDeviceCaps(win32con.HORZRES), hDC.GetDeviceCaps(win32con.VERTRES)

        img_width, img_height = img.size
        scale = min(printable_area[0] / img_width, printable_area[1] / img_height)
        new_size = (int(img_width * scale), int(img_height * scale))
        img = img.resize(new_size, Image.LANCZOS)

        dib = ImageWin.Dib(img)
        x = int((printable_area[0] - new_size[0]) / 2)
        y = int((printable_area[1] - new_size[1]) / 2)

        for _ in range(copies):
            hDC.StartDoc(os.path.basename(image_path))
            hDC.StartPage()
            dib.draw(hDC.GetHandleOutput(), (x, y, x + new_size[0], y + new_size[1]))
            hDC.EndPage()
            hDC.EndDoc()

        hDC.DeleteDC()

        print(f"[✔] Printed: {os.path.basename(image_path)} x{copies}")

    except Exception as e:
        print(f"[❌] Failed to print {os.path.basename(image_path)}: {e}")

def parse_filename(filename):
    # Match pattern like 1_2.jpg or 10_1.png etc.
    match = re.match(r"(\d+)_+(\d+)\.\w+", filename)
    if match:
        return int(match.group(1)), int(match.group(2))
    return None, None

def print_folder_images(folder_path, printer_name):
    files = [f for f in os.listdir(folder_path) if re.match(r"\d+_\d+\.(jpg|jpeg|png)", f, re.IGNORECASE)]
    files_info = []

    for f in files:
        name_num, copy_num = parse_filename(f)
        if name_num is not None and copy_num is not None:
            files_info.append((name_num, f, copy_num))

    # Sort by first number in the filename
    files_info.sort(key=lambda x: x[0])

    for name_num, filename, copies in files_info:
        full_path = os.path.join(folder_path, filename)
        print_image(full_path, printer_name, copies)

# Example usage:
folder_path = r"F:\kivy\kivy_venv\MyScripts\front_prepared"
printer_name = "Canon MF230 Series UFRII LT"
print_folder_images(folder_path, printer_name)
