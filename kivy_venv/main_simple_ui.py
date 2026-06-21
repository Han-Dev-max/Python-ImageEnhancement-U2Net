from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label


class SimpleUI(BoxLayout):
    def __init__(self, **kwargs):
        super(SimpleUI, self).__init__(orientation='vertical', **kwargs)

        self.input = TextInput(hint_text='Enter your text here', multiline=False, size_hint_y=None, height=40)
        self.add_widget(self.input)

        self.button = Button(text='Display Text', size_hint_y=None, height=40)
        self.button.bind(on_press=self.display_text)
        self.add_widget(self.button)

        self.label = Label(text='Your text will appear here.')
        self.add_widget(self.label)

    def display_text(self, instance):
        self.label.text = f"You typed: {self.input.text}"


class MyApp(App):
    def build(self):
        return SimpleUI()


if __name__ == '__main__':
    MyApp().run()
