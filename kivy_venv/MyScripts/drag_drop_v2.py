from kivy.app import App
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.core.window import Window
import os


class DragDropImagePreview(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', **kwargs)

        # Label to show file path or messages
        self.label = Label(text="Drag and drop an image file here", size_hint_y=0.2)
        self.add_widget(self.label)

        # Image widget to preview image
        self.image_preview = Image(size_hint_y=0.8)
        self.add_widget(self.image_preview)

        # Enable drag-and-drop
        Window.bind(on_dropfile=self._on_file_drop)

    def _on_file_drop(self, window, file_path):
        path = file_path.decode("utf-8")

        if os.path.isfile(path) and path.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
            self.label.text = f"File dropped:\n{path}"
            self.image_preview.source = path
            self.image_preview.reload()
        else:
            self.label.text = f"Unsupported file type:\n{path}"


class ImageDropApp(App):
    def build(self):
        return DragDropImagePreview()


if __name__ == '__main__':
    ImageDropApp().run()
