#!/usr/bin/python3
import os
import subprocess
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib

CSS = b"""
* { font-family: 'Inter', 'SF Pro Display', 'Noto Sans', sans-serif; }
window { background: transparent; color: #f7fbff; }
.topbar { background: rgba(15, 28, 48, 0.78); border: 1px solid rgba(255,255,255,.25); border-radius: 0 0 18px 18px; }
.dock { background: rgba(20, 34, 57, 0.72); border: 1px solid rgba(255,255,255,.35); border-radius: 24px; }
.glass-button { background: linear-gradient(145deg, rgba(255,255,255,.25), rgba(160,205,255,.09)); border: 1px solid rgba(255,255,255,.24); border-radius: 15px; color: #f7fbff; padding: 9px 14px; }
.glass-button:hover { background: rgba(155,205,255,.34); }
.brand { font-size: 15px; font-weight: 700; color: white; }
.clock { color: #edf6ff; font-size: 12px; }
.launcher { background: rgba(12, 24, 42, .94); border: 1px solid rgba(255,255,255,.24); border-radius: 24px; }
.app-title { font-size: 24px; font-weight: 700; color: white; }
.app-subtitle { color: #b9cde3; }
"""
def run(command):
    try:
        subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    except Exception:
        pass

class BreezeShell:
    def __init__(self):
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.screen = Gdk.Screen.get_default()
        self.width = self.screen.get_width()
        self.height = self.screen.get_height()
        self.top = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        self.top.set_decorated(False); self.top.set_keep_above(True); self.top.stick()
        self.top.set_type_hint(Gdk.WindowTypeHint.DOCK)
        self.top.set_default_size(self.width, 46); self.top.move(0, 0)
        bar = Gtk.Box(spacing=16); bar.set_margin_start(18); bar.set_margin_end(18)
        bar.get_style_context().add_class("topbar")
        self.top.add(bar)
        brand = Gtk.Button(label="◈  BreezeOS"); brand.get_style_context().add_class("glass-button")
        brand.connect("clicked", self.toggle_launcher); bar.pack_start(brand, False, False, 0)
        menu = Gtk.Button(label="Applications"); menu.get_style_context().add_class("glass-button")
        menu.connect("clicked", self.toggle_launcher); bar.pack_start(menu, False, False, 0)
        bar.pack_start(Gtk.Label(label=""), True, True, 0)
        self.clock = Gtk.Label(); self.clock.get_style_context().add_class("clock")
        bar.pack_end(self.clock, False, False, 8)
        self.update_clock(); GLib.timeout_add_seconds(1, self.update_clock)
        self.dock = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        self.dock.set_decorated(False); self.dock.set_keep_above(True); self.dock.stick()
        self.dock.set_type_hint(Gdk.WindowTypeHint.DOCK)
        dockbox = Gtk.Box(spacing=8); dockbox.set_margin_top(9); dockbox.set_margin_bottom(9)
        dockbox.set_margin_start(12); dockbox.set_margin_end(12); dockbox.get_style_context().add_class("dock")
        self.dock.add(dockbox)
        for label, command in [("Files", ["thunar"]), ("Web", ["firefox"]), ("Settings", ["xfce4-settings-manager"]), ("Terminal", ["xfce4-terminal"]), ("Install", None)]:
            button = Gtk.Button(label=label); button.get_style_context().add_class("glass-button")
            if command: button.connect("clicked", lambda _b, c=command: run(c))
            else: button.connect("clicked", self.choose_file)
            dockbox.pack_start(button, False, False, 0)
        self.dock.show_all(); self.top.show_all()
        if os.environ.get("USER") == "breezeguest":
            GLib.timeout_add_seconds(3, self.open_guest_accounts)
        self.position_dock()
        self.dock.connect("configure-event", self.position_dock)
        self.launcher = None

    def open_guest_accounts(self):
        run(["/usr/local/bin/breezeos-users"])
        return False

    def update_clock(self):
        from datetime import datetime
        self.clock.set_text(datetime.now().strftime("%a %d %b   %H:%M"))
        return True

    def position_dock(self, *_):
        self.dock.resize(470, 62)
        self.dock.move(max(0, (self.width - 470)//2), max(50, self.height - 82))
        return False

    def toggle_launcher(self, *_):
        if self.launcher:
            self.launcher.destroy(); self.launcher = None; return
        win = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        win.set_title("BreezeOS Applications"); win.set_default_size(520, 430)
        win.set_position(Gtk.WindowPosition.CENTER); win.set_keep_above(True)
        win.get_style_context().add_class("launcher")
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        outer.set_margin_top(24); outer.set_margin_bottom(24); outer.set_margin_start(24); outer.set_margin_end(24)
        title = Gtk.Label(label="BreezeOS"); title.get_style_context().add_class("app-title")
        outer.pack_start(title, False, False, 0)
        subtitle = Gtk.Label(label="Your workspace, your apps"); subtitle.get_style_context().add_class("app-subtitle")
        outer.pack_start(subtitle, False, False, 0)
        grid = Gtk.Grid(column_spacing=12, row_spacing=12)
        apps = [("Files", ["thunar"]), ("Browser", ["firefox"]), ("Settings", ["xfce4-settings-manager"]), ("Terminal", ["xfce4-terminal"]), ("Accounts", ["breezeos-users"]), ("Install app", None)]
        for i, (name, command) in enumerate(apps):
            button = Gtk.Button(label=name); button.set_size_request(140, 72); button.get_style_context().add_class("glass-button")
            if command: button.connect("clicked", lambda _b, c=command, w=win: (run(c), w.destroy()))
            else: button.connect("clicked", lambda _b, w=win: (w.destroy(), self.choose_file()))
            grid.attach(button, i % 3, i // 3, 1, 1)
        outer.pack_start(grid, True, True, 0)
        win.add(outer); win.connect("destroy", lambda *_: setattr(self, "launcher", None))
        win.show_all(); self.launcher = win

    def choose_file(self, *_):
        dialog = Gtk.FileChooserDialog(title="Install or open a file", parent=None,
            action=Gtk.FileChooserAction.OPEN)
        dialog.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, "Open", Gtk.ResponseType.ACCEPT)
        response = dialog.run()
        path = dialog.get_filename() if response == Gtk.ResponseType.ACCEPT else None
        dialog.destroy()
        if path: run(["/usr/local/bin/breezeos-install-file", path])

BreezeShell()
Gtk.main()
