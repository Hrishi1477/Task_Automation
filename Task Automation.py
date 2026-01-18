import os
import shutil

from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.properties import StringProperty, ListProperty

KV = """
ScreenManager:
    SelectScreen:
        name: "select"
    OutputScreen:
        name: "output"

<SelectScreen>:
    BoxLayout:
        orientation: "vertical"
        spacing: dp(10)
        padding: dp(10)
        Label:
            text: "Select Source and Destination"
            size_hint_y: None
            height: dp(30)
        BoxLayout:
            size_hint_y: None
            height: dp(40)
            Label:
                text: "Source:"
            Button:
                text: root.src_path if root.src_path else "Choose Source"
                on_release: root.choose_source()
        BoxLayout:
            size_hint_y: None
            height: dp(40)
            Label:
                text: "Destination:"
            Button:
                text: root.dst_path if root.dst_path else "Choose Dest"
                on_release: root.choose_dest()
        Button:
            text: "Next →"
            size_hint_y: None
            height: dp(50)
            on_release:
                root.manager.current = "output"
                root.manager.get_screen("output").run_move(root.src_path, root.dst_path)

<OutputScreen>:
    BoxLayout:
        orientation: "vertical"
        padding: dp(10)
        spacing: dp(10)
        Label:
            id: lbl
            text: root.result_message
        ScrollView:
            do_scroll_x: False
            do_scroll_y: True
            size_hint_y: 1
            GridLayout:
                id: grid
                cols: 1
                size_hint_y: None
                height: self.minimum_height
        Button:
            text: "Back"
            size_hint_y: None
            height: dp(50)
            on_release: root.manager.current = "select"
"""

from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label

class SelectScreen(Screen):
    src_path = StringProperty("")
    dst_path = StringProperty("")

    def choose_source(self):
        self._show_dir_chooser(on_select=self.set_src)

    def choose_dest(self):
        self._show_dir_chooser(on_select=self.set_dst)

    def _show_dir_chooser(self, on_select):
        box = BoxLayout(orientation="vertical")
        chooser = FileChooserListView(dirselect=True)
        box.add_widget(chooser)
        btnbox = BoxLayout(size_hint_y=None, height=40)
        btn_ok = Button(text="OK")
        btn_cancel = Button(text="Cancel")
        btnbox.add_widget(btn_ok)
        btnbox.add_widget(btn_cancel)
        box.add_widget(btnbox)
        popup = Popup(title="Select folder", content=box, size_hint=(0.9, 0.9))
        def _on_ok(inst):
            sel = chooser.selection
            if sel:
                on_select(sel[0])
            popup.dismiss()
        def _on_cancel(inst):
            popup.dismiss()
        btn_ok.bind(on_release=_on_ok)
        btn_cancel.bind(on_release=_on_cancel)
        popup.open()

    def set_src(self, path):
        self.src_path = path

    def set_dst(self, path):
        self.dst_path = path

class OutputScreen(Screen):
    result_message = StringProperty("")
    moved_files = ListProperty([])

    def run_move(self, src, dst):
        # Clear old
        self.moved_files = []
        self.result_message = ""
        # Validate
        if not src or not dst:
            self.result_message = "❌ Source or destination not set."
            return
        if not os.path.isdir(src):
            self.result_message = f"❌ Source path invalid: {src}"
            return
        os.makedirs(dst, exist_ok=True)

        moved = 0
        for fname in os.listdir(src):
            srcp = os.path.join(src, fname)
            if os.path.isfile(srcp) and fname.lower().endswith(".jpg"):
                destp = os.path.join(dst, fname)
                try:
                    shutil.move(srcp, destp)
                    self.moved_files.append(fname)
                    moved += 1
                except Exception as e:
                    # You may want to log errors
                    print("Error moving:", fname, e)
        if moved == 0:
            self.result_message = "⚠️ No .jpg files found."
        else:
            self.result_message = f"✅ Moved {moved} .jpg file(s)."

        # Populate the grid with file names
        grid = self.ids.grid
        grid.clear_widgets()
        for fname in self.moved_files:
            lbl = Label(text=fname, size_hint_y=None, height=30)
            grid.add_widget(lbl)


class JPGMoverApp(App):
    def build(self):
        return Builder.load_string(KV)


if __name__ == "__main__":
    JPGMoverApp().run()
