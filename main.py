from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
import subprocess

class HediFiLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = 20
        self.spacing = 10
        
        self.query = TextInput(hint_text='Название трека', size_hint=(1, 0.2))
        self.add_widget(self.query)
        
        btn = Button(text='Играть', size_hint=(1, 0.2))
        btn.bind(on_press=self.play)
        self.add_widget(btn)
        
    def play(self, instance):
        q = self.query.text
        if q:
            print(f"Play: {q}")

class HediFiApp(App):
    def build(self):
        return HediFiLayout()

if __name__ == '__main__':
    HediFiApp().run()
  
