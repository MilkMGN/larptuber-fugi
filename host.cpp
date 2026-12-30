#include <QGuiApplication>
#include <QScreen>
#include <QQmlApplicationEngine>
#include <QQmlContext>
#include <QQmlPropertyMap>
#include <QFile>
#include <QJsonDocument>
#include <QJsonObject>
#include <QTimer>
#include <QUrl>
#include <QtWebEngineQuick/qtwebenginequickglobal.h>

static void refreshLayout(QQmlPropertyMap &layout, const QString &path) {
    QFile file(path);
    if (!file.open(QIODevice::ReadOnly) || file.size() > 4096) return;
    const auto doc = QJsonDocument::fromJson(file.readAll());
    if (!doc.isObject()) return;
    const auto obj = doc.object();
    const QStringList keys = {"width", "height", "opacity", "horizontal", "vertical", "side_margin", "vertical_margin"};
    for (const auto &key : keys) {
        if (!obj.contains(key)) continue;
        const auto value = obj.value(key).toVariant();
        if (layout.value(key) != value) layout.insert(key, value);
    }
}
int main(int argc, char **argv) {
    if (argc != 4) return 2;
    QCoreApplication::setAttribute(Qt::AA_ShareOpenGLContexts);
    QtWebEngineQuick::initialize();
    QGuiApplication app(argc, argv);
    QScreen *target = app.primaryScreen();
    const QString requested = QString::fromLocal8Bit(argv[2]);
    for (auto *screen : app.screens()) {
        if (screen->name() == requested) { target = screen; break; }
    }
    QQmlPropertyMap layout;
    const QString path = QString::fromLocal8Bit(argv[3]);
    refreshLayout(layout, path);
    if (layout.keys().size() != 7) return 3;
    QQmlApplicationEngine engine;
    engine.rootContext()->setContextProperty(QStringLiteral("larptuberScreen"), target);
    engine.rootContext()->setContextProperty(QStringLiteral("liveLayout"), &layout);
    QTimer timer;
    QObject::connect(&timer, &QTimer::timeout, [&]{ refreshLayout(layout, path); });
    timer.start(125);
    engine.load(QUrl::fromLocalFile(QString::fromLocal8Bit(argv[1])));
    if (engine.rootObjects().isEmpty()) return 1;
    return app.exec();
}
