from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
import os
import shutil
import subprocess
import shutil
import datetime
from PIL import Image as PILImage
import os
from print_images import print_folder_images  # import your printing function


class ImageSlot(BoxLayout):
    def __init__(self, side, **kwargs):
        super().__init__(orientation='vertical', size_hint_y=None, height=180, spacing=5, **kwargs)
        self.image = None
        self.side = side
        self.image_widget = Image(size_hint_y=None, height=120, allow_stretch=True)
        self.remove_btn = Button(text=f"Remove {side}", size_hint_y=None, height=40)
        self.remove_btn.bind(on_release=self.clear_image)
        self.add_widget(Label(text=side, size_hint_y=None, height=20))
        self.add_widget(self.image_widget)
        self.add_widget(self.remove_btn)

    def set_image(self, path):
        self.image = path
        self.image_widget.source = path
        self.image_widget.reload()

    def clear_image(self, instance=None):
        self.image = None
        self.image_widget.source = ""

class DocumentRow(BoxLayout):
    def __init__(self, index, **kwargs):
        super().__init__(orientation='horizontal', size_hint_y=None, height=200, spacing=10, **kwargs)
        self.index = index
        self.front_slot = ImageSlot("Front")
        self.back_slot = ImageSlot("Back")
        self.copies_input = TextInput(text='1', input_filter='int', size_hint=(None, None), size=(60, 40))
        self.copies_box = BoxLayout(orientation='vertical', size_hint=(None, 1), width=80)
        self.copies_box.add_widget(Label(text="Copies", size_hint_y=None, height=20))
        self.copies_box.add_widget(self.copies_input)

        self.add_widget(self.front_slot)
        self.add_widget(self.back_slot)
        self.add_widget(self.copies_box)

    def get_widgets(self):
        return [self.front_slot, self.back_slot, self.copies_input]

class DocumentList(GridLayout):
    def __init__(self, **kwargs):
        super().__init__(cols=1, spacing=10, size_hint_y=None, **kwargs)
        self.bind(minimum_height=self.setter('height'))
        self.document_rows = []

    def create_rows(self, count):
        for row in self.document_rows:
            self.remove_widget(row)
        self.document_rows = []

        for i in range(count):
            row = DocumentRow(i)
            self.document_rows.append(row)
            self.add_widget(row)

    def set_image_by_position(self, path, x_pos, y_pos):
        for row in self.document_rows:
            for slot in [row.front_slot, row.back_slot]:
                sx, sy = slot.to_window(*slot.pos)
                sw, sh = slot.size
                if sx <= x_pos <= sx + sw and sy <= y_pos <= sy + sh:
                    slot.set_image(path)
                    return

class DoubleSidedApp(App):
    def build(self):
        self.root = BoxLayout(orientation='vertical', padding=10, spacing=10)

        control_bar = BoxLayout(size_hint_y=None, height=50, spacing=10)
        control_bar.add_widget(Label(text="Number of Pages:", size_hint_x=None, width=130))

        self.page_input = TextInput(text='1', input_filter='int', multiline=False, size_hint_x=None, width=80)
        self.page_input.bind(on_text_validate=self.create_slots)
        control_bar.add_widget(self.page_input)

        create_btn = Button(text="Create Slots")
        create_btn.bind(on_release=self.create_slots)
        control_bar.add_widget(create_btn)

        save_btn = Button(text="Save")
        save_btn.bind(on_release=self.save_images)
        control_bar.add_widget(save_btn)

        prepare_btn = Button(text="Prepare")
        prepare_btn.bind(on_release=self.run_prepare)
        control_bar.add_widget(prepare_btn)

        print_front_btn = Button(text="Print Front")
        print_front_btn.bind(on_release=self.run_print_front)
        control_bar.add_widget(print_front_btn)

        print_back_btn = Button(text="Print Back")
        print_back_btn.bind(on_release=self.run_print_back)
        control_bar.add_widget(print_back_btn)

        self.root.add_widget(control_bar)

        self.scroll = ScrollView()
        self.doc_list = DocumentList()
        self.scroll.add_widget(self.doc_list)
        self.root.add_widget(self.scroll)

        # Add a status label at the bottom of the app
        self.status_label = Label(text="", size_hint_y=None, height=30)
        self.root.add_widget(self.status_label)

        clear_btn = Button(text="Clear the trash")
        clear_btn.bind(on_release=self.clear_trash)
        control_bar.add_widget(clear_btn)

        Window.bind(on_dropfile=self.on_file_drop)

        self.create_slots()



        return self.root

    def create_slots(self, instance=None):
        try:
            count = int(self.page_input.text)
            if count > 0:
                self.doc_list.create_rows(count)
        except ValueError:
            pass

    def on_file_drop(self, window, file_path):
        path = file_path.decode("utf-8")
        if not os.path.splitext(path)[1].lower() in ['.png', '.jpg', '.jpeg', '.bmp']:
            return

        x, y = Window.mouse_pos
        if self._inside(x, y, self.scroll):
            self.doc_list.set_image_by_position(path, x, y)

    def _inside(self, x, y, widget):
        wx, wy = widget.to_window(*widget.pos)
        w, h = widget.size
        return wx <= x <= wx + w and wy <= y <= wy + h



    def rotate_portraits_to_landscape(self,folder_path):
        for filename in os.listdir(folder_path):
            if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
                image_path = os.path.join(folder_path, filename)
                try:
                    with PILImage.open(image_path) as img:
                        width, height = img.size
                        if height > width:
                            rotated = img.rotate(-90, expand=True)  # 90 degrees clockwise
                            rotated.save(image_path)
                            print(f"🔄 Rotated {filename} to landscape.")
                        else:
                            print(f"➡️ {filename} is already landscape.")
                except Exception as e:
                    print(f"❌ Failed to process {filename}: {e}")

    def save_images(self, instance=None):
        front_dir = 'front_images'
        back_dir = 'back_images'
        os.makedirs(front_dir, exist_ok=True)
        os.makedirs(back_dir, exist_ok=True)

        total_rows = len(self.doc_list.document_rows)

        for i, row in enumerate(self.doc_list.document_rows, 1):
            front_path = row.front_slot.image
            back_path = row.back_slot.image

            try:
                copies = int(row.copies_input.text)
                if copies < 1:
                    raise ValueError
            except ValueError:
                copies = 1  # Fallback to 1 if invalid

            if front_path:
                front_name = f"{i}_{copies}.jpg"
                shutil.copy(front_path, os.path.join(front_dir, front_name))

            if back_path:
                reverse_index = total_rows - i + 1
                back_name = f"{reverse_index}_{copies}.jpg"
                shutil.copy(back_path, os.path.join(back_dir, back_name))

        print("✅ Images saved successfully with copy counts in filenames.")
        self.status_label.text = "✅ Images saved successfully with copy counts in filenames."
        
        self.status_label.text += "🔄 Checking and rotating portraits...\n"
        #self.rotate_portraits_to_landscape(front_dir)
        #self.rotate_portraits_to_landscape(back_dir)







    def run_prepare(self, instance=None):
        try:
            base_dir = os.getcwd()
            front_input = os.path.join(base_dir, "front_images")
            back_input = os.path.join(base_dir, "back_images")

            front_mask = os.path.join(base_dir, "front_masks")
            back_mask = os.path.join(base_dir, "back_masks")

            front_output = os.path.join(base_dir, "front_prepared")
            back_output = os.path.join(base_dir, "back_prepared")

            # Ensure directories exist
            for folder in [front_mask, back_mask, front_output, back_output]:
                os.makedirs(folder, exist_ok=True)

            # Step 1: Generate masks using bg_rm_mask.py
            print("🎭 Generating masks...")
            self.status_label.text = "🎭 Generating masks..."


            subprocess.run([r'F:\AI_Projects\U-2-Net\u2net-env\Scripts\python.exe', 'F:/AI_Projects/U-2-Net/bg_rm_mask_v2.py',front_input,
front_mask
], check=True)
            subprocess.run([r'F:\AI_Projects\U-2-Net\u2net-env\Scripts\python.exe', 'F:/AI_Projects/U-2-Net/bg_rm_mask_v2.py',back_input,
back_mask
], check=True)

            # Step 2: Create legal format with masks using legal_edit_v1.py
            print("🖼️ Creating legal pages...")

            subprocess.run([r'F:\AI_Projects\U-2-Net\u2net-env\Scripts\python.exe', 'F:/AI_Projects/U-2-Net/legal_edit_v2.py',front_input, front_mask, front_output
], check=True)
            
            subprocess.run([r'F:\AI_Projects\U-2-Net\u2net-env\Scripts\python.exe', 'F:/AI_Projects/U-2-Net/legal_edit_v2.py', back_input, back_mask, back_output
], check=True)

            print("✅ Prepare step completed.")
            self.status_label.text = "✅ Prepare step completed."


        except subprocess.CalledProcessError as e:
            print("❌ Error during preparation:", e)
            self.status_label.text = f"❌ Error during preparation: {str(e)}"




    def run_print_front(self, instance=None):
        try:
            base_dir = os.getcwd()
            front_folder = os.path.join(base_dir, "front_prepared")
            print("Front folder path:", front_folder)
            printer_name = "Canon MF230 Series UFRII LT"  # adjust to your printer name
            print_folder_images(front_folder, printer_name)
            print("🖨️ Front pages printed.")
            self.status_label.text = f"🖨️ Front pages printed."

        except Exception as e:
            print("❌ Error printing front pages:", e)
            self.status_label.text = f"❌ Error printing front pages: {str(e)}"


    def run_print_back(self, instance=None):
        try:
            base_dir = os.getcwd()
            back_folder = os.path.join(base_dir, "back_prepared")
            print("back_folder folder path:", back_folder)
            printer_name = "Canon MF230 Series UFRII LT"  # adjust to your printer name
            print_folder_images(back_folder, printer_name)
            print("🖨️ Back pages printed.")
            self.status_label.text = f"🖨️ Back pages printed."

        except Exception as e:
            print("❌ Error printing back pages:", e)
            self.status_label.text = f"❌ Error printing back pages : {str(e)}"





    def on_stop(self):
        try:
            base_dir = os.getcwd()
            folders_to_backup = [
                "front_images",
                "back_images",
                "front_masks",
                "back_masks",
                "front_prepared",
                "back_prepared"
            ]

            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_dir = os.path.join(base_dir, f"backup_{timestamp}")
            os.makedirs(backup_dir, exist_ok=True)

            for folder in folders_to_backup:
                folder_path = os.path.join(base_dir, folder)
                if os.path.exists(folder_path):
                    backup_subfolder = os.path.join(backup_dir, folder)
                    os.makedirs(backup_subfolder, exist_ok=True)
                    for filename in os.listdir(folder_path):
                        src = os.path.join(folder_path, filename)
                        dst = os.path.join(backup_subfolder, filename)
                        if os.path.isfile(src):
                            shutil.move(src, dst)

            # Update label text (use Clock.schedule_once to ensure it updates on UI thread)
            from kivy.clock import Clock
            Clock.schedule_once(lambda dt: self.status_label.setter('text')(self.status_label, f"✅ Backup done to: {backup_dir}"), 0)

        except Exception as e:
            from kivy.clock import Clock
            Clock.schedule_once(lambda dt: self.status_label.setter('text')(self.status_label, f"❌ Backup error: {e}"), 0)

    def clear_trash(self,*args):
        try:
            base_dir = os.getcwd()
            folders_to_backup = [
                "front_images",
                "back_images",
                "front_masks",
                "back_masks",
                "front_prepared",
                "back_prepared"
            ]

            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_dir = os.path.join(base_dir, f"backup_{timestamp}")
            os.makedirs(backup_dir, exist_ok=True)

            for folder in folders_to_backup:
                folder_path = os.path.join(base_dir, folder)
                if os.path.exists(folder_path):
                    backup_subfolder = os.path.join(backup_dir, folder)
                    os.makedirs(backup_subfolder, exist_ok=True)
                    for filename in os.listdir(folder_path):
                        src = os.path.join(folder_path, filename)
                        dst = os.path.join(backup_subfolder, filename)
                        if os.path.isfile(src):
                            shutil.move(src, dst)

            # Update label text (use Clock.schedule_once to ensure it updates on UI thread)
            from kivy.clock import Clock
            Clock.schedule_once(lambda dt: self.status_label.setter('text')(self.status_label, f"✅ Backup done to: {backup_dir}"), 0)

        except Exception as e:
            from kivy.clock import Clock
            Clock.schedule_once(lambda dt: self.status_label.setter('text')(self.status_label, f"❌ Backup error: {e}"), 0)


if __name__ == '__main__':
    DoubleSidedApp().run()
