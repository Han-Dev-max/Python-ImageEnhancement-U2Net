import win32print
import win32ui
import win32con
from PIL import Image, ImageWin
import os

def print_image(image_path, printer_name):
    # Open image and convert to RGB
    img = Image.open(image_path).convert("RGB")

    # Set up printer DC
    hDC = win32ui.CreateDC()
    hDC.CreatePrinterDC(printer_name)
    hDC.SetMapMode(win32con.MM_TEXT)  # Use pixel coordinates

    # Get printable area in pixels
    printable_area = hDC.GetDeviceCaps(win32con.HORZRES), hDC.GetDeviceCaps(win32con.VERTRES)

    # Resize image to fit page
    img_width, img_height = img.size
    scale = min(printable_area[0] / img_width, printable_area[1] / img_height)
    new_size = (int(img_width * scale), int(img_height * scale))
    img = img.resize(new_size, Image.LANCZOS)

    # Create a DIB
    dib = ImageWin.Dib(img)

    # Center the image on the page
    x = int((printable_area[0] - new_size[0]) / 2)
    y = int((printable_area[1] - new_size[1]) / 2)

    # Start printing
    hDC.StartDoc(os.path.basename(image_path))
    hDC.StartPage()
    dib.draw(hDC.GetHandleOutput(), (x, y, x + new_size[0], y + new_size[1]))
    hDC.EndPage()
    hDC.EndDoc()
    hDC.DeleteDC()




print_image("/kivy/kivy_venv/test_images/test_legal.jpg","Canon MF230 Series UFRII LT")