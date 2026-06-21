from PIL import Image
import os

def check_orientation(image_path):
    try:
        with Image.open(image_path) as img:
            width, height = img.size
            if height > width:
                return "Portrait"
            elif width > height:
                return "Landscape"
            else:
                return "Square"
    except Exception as e:
        return f"Error: {e}"

def scan_folder_for_orientation(folder_path):
    result = {}
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
            path = os.path.join(folder_path, filename)
            orientation = check_orientation(path)
            result[filename] = orientation
    return result

# Example usage
folder_path = "C:/Users/ShwePinSint/Documents/Zapya/Photo/20250512_0735"  # Change to your target folder
orientations = scan_folder_for_orientation(folder_path)

for filename, orientation in orientations.items():
    print(f"{filename}: {orientation}")
