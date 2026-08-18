pragma Singleton
import QtQuick

QtObject {
    readonly property color bg: "#F5F5F7"
    readonly property color card: "#FFFFFF"
    readonly property color text: "#1C1C1E"
    readonly property color textSecondary: "#2C2C2E"
    readonly property color muted: "#8E8E93"
    readonly property color border: "#C8C8CC"
    readonly property color accent: "#0071E3"
    readonly property color accentSoft: "#E5F0FF"
    readonly property color green: "#34C759"
    readonly property color greenDark: "#248A3D"
    readonly property color danger: "#FF5F56"
    readonly property color orange: "#FF9500"
    readonly property color blue: "#007AFF"
    readonly property string fontFamily: "Microsoft YaHei"
    readonly property real radius: 8

    // Motion tokens
    readonly property int motionFast: 90
    readonly property int motion: 140
    readonly property int motionSlow: 220
}
