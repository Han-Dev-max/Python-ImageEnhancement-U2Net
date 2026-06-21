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
        self.document_rows = []  # renamed from self.rows to avoid conflict

    def create_rows(self, count):
        # Remove existing rows from widget and list
        for row in self.document_rows:
            self.remove_widget(row)
        self.document_rows = []

        # Create new rows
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

        self.page_input = TextInput(text='2', input_filter='int', multiline=False, size_hint_x=None, width=80)
        self.page_input.bind(on_text_validate=self.create_slots)
        control_bar.add_widget(self.page_input)

        create_btn = Button(text="Create Slots")
        create_btn.bind(on_release=self.create_slots)
        control_bar.add_widget(create_btn)

        self.root.add_widget(control_bar)

        self.scroll = ScrollView()
        self.doc_list = DocumentList()
        self.scroll.add_widget(self.doc_list)
        self.root.add_widget(self.scroll)

        Window.bind(on_dropfile=self.on_file_drop)

        # Create initial slots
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


if __name__ == '__main__':
    DoubleSidedApp().run()
