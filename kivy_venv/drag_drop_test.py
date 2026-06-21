from kivy.app import App
from kivy.uix.label import Label
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout


class DragDropWidget(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', **kwargs)
        self.label = Label(text="Drag and drop a file into this window", halign='center', valign='middle')
        self.add_widget(self.label)

        # Bind dropfile event
        Window.bind(on_dropfile=self._on_file_drop)

    def _on_file_drop(self, window, file_path):
        # file_path is a byte string, decode it
        path = file_path.decode("utf-8")
        self.label.text = f"File dropped:\n{path}"


class DragDropApp(App):
    def build(self):
        return DragDropWidget()


if __name__ == '__main__':
    DragDropApp().run()
