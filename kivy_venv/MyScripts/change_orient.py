from PIL import Image
import os

def rotate_portraits_to_landscape(folder_path):
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
            image_path = os.path.join(folder_path, filename)
            try:
                with Image.open(image_path) as img:
                    width, height = img.size
                    if height > width:
                        rotated = img.rotate(-90, expand=True)  # 90 degrees clockwise
                        rotated.save(image_path)
                        print(f"🔄 Rotated {filename} to landscape.")
                    else:
                        print(f"➡️ {filename} is already landscape.")
            except Exception as e:
                print(f"❌ Failed to process {filename}: {e}")


folder_path = "C:/Users/ShwePinSint/Documents/Zapya/Photo/20250512_0735"  # Change to your target folder
rotate_portraits_to_landscape(folder_path)