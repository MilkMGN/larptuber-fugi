#!/usr/bin/python3
"""Larptuber: native click-through Fugi overlay for KDE Wayland."""
import fcntl, json, os, re, shutil, signal, subprocess, tempfile, threading
from pathlib import Path
import gi
gi.require_version("Gtk","3.0")
gi.require_version("AppIndicator3","0.1")
from gi.repository import Gtk, GLib, AppIndicator3
from settings import read, save, render, write_layout, LAYOUT_KEYS
home=Path.home()
base=Path(__file__).resolve().parent
config=Path(os.environ.get("XDG_CONFIG_HOME",home/".config"))/"larptuber/config.ini"
runtime=Path(os.environ.get("XDG_RUNTIME_DIR",f"/run/user/{os.getuid()}"))
runner=base/"larptuber-host"
fd=os.open(runtime/"larptuber.lock",os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
try: fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError: raise SystemExit("Larptuber is already running")
temporary=tempfile.TemporaryDirectory(prefix="larptuber.",dir=runtime)
path=Path(temporary.name)/"overlay.qml"
layout_path=Path(temporary.name)/"layout.json"
template=(base/"overlay.qml.in").read_text()
process=None
def dialog(text):
    d=Gtk.MessageDialog(message_type=Gtk.MessageType.ERROR,buttons=Gtk.ButtonsType.CLOSE,text=text)
    d.run();d.destroy()
def logs(p):
    for line in p.stdout:
        if "Larptuber:" in line:
            safe=line[line.index("Larptuber:"):].strip()
            if re.fullmatch(r"Larptuber: (overlay ready|page load status [0-9]+|browser error)",safe):
                print(safe,flush=True)
def stop():
    global process
    if process is not None:
        if process.poll() is None:
            process.terminate()
            try: process.wait(timeout=3)
            except subprocess.TimeoutExpired: process.kill();process.wait()
        process=None
def start():
    global process
    try:
        v=read(config)
        qml=render(template,v)
        if not Path(runner).is_file(): raise ValueError("Larptuber native host missing. See installation instructions.")
        stop()
        path.write_text(qml);path.chmod(0o600)
        write_layout(layout_path,v)
        env=dict(os.environ,QT_QPA_PLATFORM="wayland")
        process=subprocess.Popen([str(runner),str(path),v["monitor"],str(layout_path)],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        threading.Thread(target=logs,args=(process,),daemon=True).start()
        state.set_label("Hide overlay")
    except Exception as exc: dialog(str(exc) if isinstance(exc,ValueError) else "Couldn't start Larptuber.")
def monitors():
    try:
        o=json.loads(subprocess.check_output(["kscreen-doctor","-j"],timeout=3,stderr=subprocess.DEVNULL)).get("outputs",[])
        return [d["name"] for d in o if d.get("enabled") and d.get("connected")]
    except (OSError,ValueError,subprocess.SubprocessError): return []
def edit(*_):
    v=read(config)
    d=Gtk.Dialog(title="Larptuber settings",flags=Gtk.DialogFlags.MODAL)
    d.add_buttons("Cancel",Gtk.ResponseType.CANCEL,"Save",Gtk.ResponseType.OK)
    g=Gtk.Grid(column_spacing=12,row_spacing=8,margin=16);d.get_content_area().add(g)
    widgets={}
    def row(key,label,w):
        g.attach(Gtk.Label(label=label,xalign=0),0,len(widgets),1,1)
        g.attach(w,1,len(widgets),1,1);widgets[key]=w
    e=Gtk.Entry();e.set_text(v["url"]);e.set_visibility(False);e.set_width_chars(45);row("url","Fugi browser source",e)
    m=Gtk.ComboBoxText();m.append("","Default monitor")
    for name in dict.fromkeys(monitors()+([v["monitor"]] if v["monitor"] else [])):m.append(name,name)
    m.set_active_id(v["monitor"]);row("monitor","Monitor",m)
    for k,label,lo,hi,step in [("width","Width (px)",100,3840,20),("height","Height (px)",64,2160,10),("side_margin","Side margin",0,400,4),("vertical_margin","Vertical margin",0,400,4),("opacity","Opacity",.1,1,.05)]:
        w=Gtk.SpinButton.new_with_range(lo,hi,step);w.set_value(v[k]);row(k,label,w)
    for k,options in [("horizontal",["left","center","right"]),("vertical",["top","bottom"])]:
        w=Gtk.ComboBoxText()
        for x in options:w.append(x,x.title())
        w.set_active_id(v[k]);row(k,k.title()+" alignment",w)
    def values():
        new={}
        for k,w in widgets.items():
            if isinstance(w,Gtk.Entry):new[k]=w.get_text()
            elif isinstance(w,Gtk.SpinButton):new[k]=w.get_value() if k=="opacity" else w.get_value_as_int()
            else:new[k]=w.get_active_id() or ""
        return new
    def preview(*_):
        if process is not None and process.poll() is None:
            write_layout(layout_path,values())
    for k in LAYOUT_KEYS:
        w=widgets[k]
        w.connect("value-changed" if isinstance(w,Gtk.SpinButton) else "changed",preview)
    hint=Gtk.Label(label="Layout changes preview live. Source or monitor changes reconnect on Save.",xalign=0)
    hint.set_line_wrap(True);g.attach(hint,0,len(widgets),2,1)
    d.show_all()
    while d.run()==Gtk.ResponseType.OK:
        new=values()
        try:
            render(template,new)
            saved=read(config)
            save(config,new)
            d.destroy()
            if process is None or process.poll() is not None or new["url"].strip()!=saved["url"] or new["monitor"]!=saved["monitor"]:
                start()
            else:
                write_layout(layout_path,new)
            return
        except ValueError:dialog("Paste a valid HTTPS Fugi browser source.")
    if process is not None and process.poll() is None:
        write_layout(layout_path,v)
    d.destroy()
def toggle(*_):
    if process is not None and process.poll() is None:
        stop();state.set_label("Show overlay")
    elif read(config)["url"]:start()
    else:edit()
def quit_app(*_):
    stop();Gtk.main_quit()
    return False
def poll():
    if process is not None and process.poll() is not None:state.set_label("Show overlay")
    return True
tray=AppIndicator3.Indicator.new("larptuber","video-display",AppIndicator3.IndicatorCategory.APPLICATION_STATUS)
tray.set_title("Larptuber");tray.set_status(AppIndicator3.IndicatorStatus.ACTIVE)
menu=Gtk.Menu()
header=Gtk.MenuItem(label="Larptuber");header.set_sensitive(False);menu.append(header)
state=Gtk.MenuItem(label="Show overlay");state.connect("activate",toggle);menu.append(state)
for label,cb in [("Settings",edit),("Reload overlay",lambda *_:start()),("Quit",quit_app)]:
    item=Gtk.MenuItem(label=label);item.connect("activate",cb);menu.append(item)
menu.show_all();tray.set_menu(menu)
for sig in (signal.SIGTERM,signal.SIGINT):GLib.unix_signal_add(GLib.PRIORITY_DEFAULT,sig,quit_app)
GLib.timeout_add_seconds(2,poll)
try:
    if read(config)["url"]:start()
    else:GLib.idle_add(lambda:(edit(),False)[1])
    Gtk.main()
finally:stop();temporary.cleanup();os.close(fd)

