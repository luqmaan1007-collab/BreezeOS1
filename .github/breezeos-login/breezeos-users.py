#!/usr/bin/python3
import json
import re
import subprocess
import pwd
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

CSS = b"""
window { background-color: #0b1428; color: #f4f7ff; }
.card { background-color: rgba(28, 47, 78, 0.92); border: 1px solid rgba(205, 229, 255, .24); border-radius: 22px; }
.title { color: #f7fbff; font-size: 23px; font-weight: 700; }
.subtitle { color: #b7c9e2; }
entry { color: #f7fbff; background-color: rgba(245, 249, 255, .10); border: 1px solid rgba(220, 238, 255, .25); border-radius: 11px; padding: 10px; }
button.suggested-action { color: #08172b; background-image: linear-gradient(to bottom, #c4eaff, #83c4ff); border: 0; border-radius: 12px; padding: 10px 18px; font-weight: 700; }
checkbutton { color: #e8f2ff; }
"""

def message(parent, text, error=False):
    dialog = Gtk.MessageDialog(transient_for=parent, flags=Gtk.DialogFlags.MODAL,
        message_type=Gtk.MessageType.ERROR if error else Gtk.MessageType.INFO,
        buttons=Gtk.ButtonsType.OK, text=text)
    dialog.run()
    dialog.destroy()

class Accounts(Gtk.Window):
    def __init__(self):
        super().__init__(title="BreezeOS Accounts")
        self.set_default_size(590, 610)
        self.set_position(Gtk.WindowPosition.CENTER)
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        outer.set_margin_top(28); outer.set_margin_bottom(28)
        outer.set_margin_start(30); outer.set_margin_end(30)
        self.add(outer)

        title = Gtk.Label()
        title.set_text("BreezeOS Accounts")
        title.get_style_context().add_class("title")
        title.set_xalign(0)
        outer.pack_start(title, False, False, 0)

        subtitle = Gtk.Label(label="Create another local account for this computer.")
        subtitle.set_xalign(0)
        subtitle.get_style_context().add_class("subtitle")
        outer.pack_start(subtitle, False, False, 0)

        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=11)
        card.get_style_context().add_class("card")
        card.set_border_width(22)
        outer.pack_start(card, True, True, 0)

        self.username = self.field(card, "Username", "e.g. alex")
        self.fullname = self.field(card, "Display name", "Your name")
        self.password = self.field(card, "Password (10+ characters)", "Create a password", True)
        self.confirm = self.field(card, "Confirm password", "Enter it again", True)

        self.admin = Gtk.CheckButton(label="Give this account administrator permissions")
        card.pack_start(self.admin, False, False, 5)

        self.status = Gtk.Label(label=self.summary())
        self.status.set_xalign(0)
        self.status.get_style_context().add_class("subtitle")
        card.pack_start(self.status, False, False, 5)

        button = Gtk.Button(label="Create account")
        button.get_style_context().add_class("suggested-action")
        button.connect("clicked", self.create_account)
        card.pack_start(button, False, False, 5)

        foot = Gtk.Label(label="Administrator changes require system authorization.")
        foot.get_style_context().add_class("subtitle")
        outer.pack_start(foot, False, False, 0)

    def field(self, parent, label_text, placeholder, secret=False):
        label = Gtk.Label(label=label_text)
        label.set_xalign(0)
        parent.pack_start(label, False, False, 0)
        entry = Gtk.Entry()
        entry.set_placeholder_text(placeholder)
        entry.set_visibility(not secret)
        parent.pack_start(entry, False, False, 0)
        return entry

    def summary(self):
        names = sorted({p.pw_name for p in pwd.getpwall()
                        if p.pw_uid >= 1000 and p.pw_name != "nobody"})
        return "Local accounts: " + (", ".join(names) if names else "none")

    def create_account(self, _button):
        username = self.username.get_text().strip()
        fullname = self.fullname.get_text().strip()
        password = self.password.get_text()
        confirm = self.confirm.get_text()

        if not re.fullmatch(r"[a-z_][a-z0-9_-]{0,30}", username):
            message(self, "Use a lowercase username beginning with a letter or underscore.", True)
            return
        if any(c in fullname for c in "\r\n") or len(fullname) > 64:
            message(self, "The display name is too long or contains invalid characters.", True)
            return
        if len(password) < 10 or len(password) > 128:
            message(self, "Choose a password between 10 and 128 characters.", True)
            return
        if password != confirm:
            message(self, "The passwords do not match.", True)
            return

        payload = {"username": username, "fullname": fullname,
                   "password": password, "admin": self.admin.get_active()}
        try:
            result = subprocess.run(["pkexec", "/usr/local/libexec/breezeos-user-create"],
                input=json.dumps(payload), text=True, capture_output=True,
                timeout=90, check=False)
        except Exception as exc:
            message(self, "Could not start account creation: " + str(exc), True)
            return

        output = (result.stdout or result.stderr or "").strip()
        if result.returncode == 0:
            self.password.set_text(""); self.confirm.set_text("")
            self.status.set_text(self.summary())
            message(self, output or ("Account '" + username + "' created."))
        else:
            message(self, output or "Account creation was cancelled or failed.", True)

window = Accounts()
window.connect("destroy", Gtk.main_quit)
window.show_all()
Gtk.main()
