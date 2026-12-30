"""Experimental Windows Larptuber host. Source URL stays in the user's local config."""
import os
import sys
from pathlib import Path
from PySide6.QtCore import QCoreApplication, QLockFile, QTimer, Qt, QUrl, qInstallMessageHandler
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QApplication, QSystemTrayIcon, QMenu, QDialog, QFormLayout,
    QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDialogButtonBox, QLabel, QStyle, QMessageBox)
from PySide6.QtQml import QQmlApplicationEngine, QQmlPropertyMap
from PySide6.QtQuick import QQuickWindow
from PySide6.QtWebEngineQuick import QtWebEngineQuick
from settings import read, save, render, normalize, LAYOUT_KEYS

BASE = Path(__file__).resolve().parent
CONFIG = Path(os.environ.get("APPDATA", Path.home() / "AppData/Roaming")) / "Larptuber" / "config.ini"
TEMPLATE = (BASE / "overlay_windows.qml.in").read_text(encoding="utf-8")

class Overlay:
    def __init__(self, app):
        self.app = app
        self.layout = QQmlPropertyMap()
        self.engine = None
        self.window = None
    def apply_layout(self, values):
        v = normalize(values)
        for key in LAYOUT_KEYS:
            self.layout.insert(key,v[key])
    def stop(self):
        if self.window is not None:
            self.window.hide()
            self.window.deleteLater()
            self.window = None
        if self.engine is not None:
            self.engine.deleteLater()
            self.engine = None
    def start(self, values, smoke=False):
        v = normalize(values)
        qml = TEMPLATE.replace("SOURCE_URL", '"about:blank"') if smoke else render(TEMPLATE, v)
        self.stop()
        self.apply_layout(v)
        target = next((s for s in self.app.screens() if s.name() == v["monitor"]), self.app.primaryScreen())
        if target is None:
            raise RuntimeError("No active display")
        engine = QQmlApplicationEngine()
        engine.rootContext().setContextProperty("liveLayout", self.layout)
        engine.loadData(qml.encode("utf-8"), QUrl.fromLocalFile(str(BASE / "overlay_windows.qml")))
        roots = engine.rootObjects()
        if not roots or not isinstance(roots[0], QQuickWindow):
            engine.deleteLater()
            raise RuntimeError("The Qt overlay renderer failed to load.")
        self.engine = engine
        self.window = roots[0]
        self.window.setScreen(target)
        self.window.setGeometry(target.geometry())
        self.window.show()
    def visible(self):
        return self.window is not None and self.window.isVisible()

class SettingsDialog(QDialog):
    def __init__(self, overlay):
        super().__init__()
        self.overlay = overlay
        self.old = read(CONFIG)
        self.setWindowTitle("Larptuber settings")
        self.form = QFormLayout(self)
        self.widgets = {}
        self.url = QLineEdit(self.old["url"])
        self.url.setEchoMode(QLineEdit.EchoMode.Password)
        self.url.setMinimumWidth(360)
        self.form.addRow("Fugi browser source",self.url)
        self.monitor = QComboBox()
        self.monitor.addItem("Default monitor","")
        for screen in QApplication.screens():
            self.monitor.addItem(screen.name(),screen.name())
        if self.old["monitor"] and self.monitor.findData(self.old["monitor"]) < 0:
            self.monitor.addItem(self.old["monitor"], self.old["monitor"])
        self.monitor.setCurrentIndex(max(0,self.monitor.findData(self.old["monitor"])))
        self.form.addRow("Monitor",self.monitor)
        for key,label,low,high,step in (("width","Width (px)",100,3840,20),("height","Height (px)",64,2160,10),
                 ("side_margin","Side margin",0,400,4),("vertical_margin","Vertical margin",0,400,4),
                 ("opacity","Opacity",.1,1,.05)):
            w = QDoubleSpinBox() if key == "opacity" else QSpinBox()
            w.setRange(low,high);w.setSingleStep(step);w.setValue(self.old[key])
            self.widgets[key]=w;self.form.addRow(label,w)
            w.valueChanged.connect(self.preview)
        for key,options in (("horizontal",("left","center","right")),("vertical",("top","bottom"))):
            w=QComboBox()
            for opt in options:w.addItem(opt.title(),opt)
            w.setCurrentIndex(max(0,w.findData(self.old[key])))
            self.widgets[key]=w;self.form.addRow(key.title()+" alignment",w)
            w.currentIndexChanged.connect(self.preview)
        hint=QLabel("Layout previews live. Source and monitor changes reconnect on Save.")
        hint.setWordWrap(True);self.form.addRow(hint)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.commit);buttons.rejected.connect(self.reject)
        self.form.addRow(buttons)
    def values(self):
        v={"url":self.url.text(),"monitor":self.monitor.currentData()}
        for k,w in self.widgets.items():
            v[k]=w.currentData() if isinstance(w,QComboBox) else w.value()
        return v
    def preview(self,*_):
        if len(self.widgets)==len(LAYOUT_KEYS):
            self.overlay.apply_layout(self.values())
    def commit(self):
        v=normalize(self.values())
        if not v["url"]:
            QMessageBox.warning(self,"Larptuber","Paste a valid HTTPS Fugi browser source.");return
        try:
            save(CONFIG,v)
            if not self.overlay.visible() or v["monitor"]!=self.old["monitor"] or v["url"]!=self.old["url"]:
                self.overlay.start(v)
            else:self.overlay.apply_layout(v)
            self.accept()
        except (OSError,RuntimeError,ValueError):
            QMessageBox.warning(self,"Larptuber","Unable to load the overlay.")
    def reject(self):
        self.overlay.apply_layout(self.old)
        super().reject()

def main():
    # Suppress web console messages and URLs; do not disable the WebEngine sandbox.
    qInstallMessageHandler(lambda *_:None)
    QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
    QtWebEngineQuick.initialize()
    app=QApplication(sys.argv)
    app.setApplicationName("Larptuber")
    app.setQuitOnLastWindowClosed(False)
    overlay=Overlay(app)
    if "--smoke-test" in sys.argv:
        try:
            overlay.start(normalize({}),smoke=True)
            overlay.apply_layout({"width":420,"height":120})
        except (RuntimeError,ValueError):
            return 1
        QTimer.singleShot(2500,app.quit)
        return app.exec()
    CONFIG.parent.mkdir(parents=True,exist_ok=True)
    lock=QLockFile(str(CONFIG.parent/"larptuber.lock"))
    if not lock.tryLock(0):return 0
    icon=app.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
    tray=QSystemTrayIcon(icon,app)
    tray.setToolTip("Larptuber")
    menu=QMenu()
    dialog=None
    def edit():
        nonlocal dialog
        dialog=SettingsDialog(overlay)
        dialog.exec()
        dialog=None
    def start():
        v=read(CONFIG)
        if not v["url"]:edit();return
        try:overlay.start(v)
        except (OSError,RuntimeError,ValueError):QMessageBox.warning(None,"Larptuber","Unable to start the overlay.")
    def toggle():
        if overlay.visible():overlay.stop()
        else:start()
    menu.addAction("Hide / show",toggle)
    menu.addAction("Settings",edit)
    menu.addAction("Reload",start)
    menu.addAction("Quit",app.quit)
    tray.setContextMenu(menu);tray.show()
    tray.activated.connect(lambda reason:edit() if reason==QSystemTrayIcon.ActivationReason.DoubleClick else None)
    app.aboutToQuit.connect(overlay.stop)
    QTimer.singleShot(0,start)
    return app.exec()

if __name__=="__main__":
    sys.exit(main())
