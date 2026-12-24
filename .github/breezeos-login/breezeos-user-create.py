#!/usr/bin/python3
import grp
import json
import os
import pwd
import re
import subprocess
import sys

def fail(message):
    print(message, file=sys.stderr)
    raise SystemExit(1)

if os.geteuid() != 0:
    fail("This helper must be started through BreezeOS authorization.")
try:
    data = json.load(sys.stdin)
except Exception:
    fail("Invalid account request.")

username = str(data.get("username", ""))
fullname = str(data.get("fullname", "")).strip()
password = str(data.get("password", ""))
admin = bool(data.get("admin", False))

if not re.fullmatch(r"[a-z_][a-z0-9_-]{0,30}", username):
    fail("Invalid username.")
if len(fullname) > 64 or any(ch in fullname for ch in "\\r\\n"):
    fail("Invalid display name.")
if len(password) < 10 or len(password) > 128 or any(ch in password for ch in "\\r\\n"):
    fail("Password must contain 10–128 characters and no line breaks.")
try:
    pwd.getpwnam(username)
    fail("That username already exists.")
except KeyError:
    pass

groups = []
for group in ("audio", "video", "plugdev", "netdev", "users"):
    try:
        grp.getgrnam(group)
        groups.append(group)
    except KeyError:
        pass
if admin:
    try:
        grp.getgrnam("sudo")
        groups.append("sudo")
    except KeyError:
        fail("The sudo group is unavailable on this system.")

command = ["/usr/sbin/useradd", "--create-home", "--shell", "/bin/bash"]
if fullname:
    command += ["--comment", fullname]
if groups:
    command += ["--groups", ",".join(groups)]
command.append(username)

try:
    subprocess.run(command, check=True, text=True, capture_output=True)
    subprocess.run(["/usr/sbin/chpasswd"], input=username + ":" + password + "\n",
                   text=True, check=True, capture_output=True)
except subprocess.CalledProcessError as exc:
    subprocess.run(["/usr/sbin/userdel", "--remove", username], capture_output=True)
    fail((exc.stderr or "The account could not be created.").strip())

print("BreezeOS account '" + username + "' created successfully.")
