import QtQuick
import QtQuick.Controls

Button {
    id: root
    property color bg: Theme.accent
    property color bgHover: Qt.darker(bg, 1.12)
    property color fg: "white"
    property int radius: 6
    property int px: 12
    property int py: 6

    flat: true
    padding: 0
    leftPadding: px
    rightPadding: px
    topPadding: py
    bottomPadding: py
    hoverEnabled: true
    opacity: enabled ? 1 : 0.55
    scale: !enabled ? 1 : (down ? 0.96 : (hovered ? 1.02 : 1))

    Behavior on opacity { NumberAnimation { duration: 120 } }
    Behavior on scale {
        NumberAnimation { duration: 110; easing.type: Easing.OutCubic }
    }

    background: Rectangle {
        radius: root.radius
        color: !root.enabled ? "#D1D1D6"
             : root.down ? Qt.darker(root.bg, 1.22)
             : root.hovered ? root.bgHover
             : root.bg
        border.width: root.hovered && root.enabled ? 0 : 0
        Behavior on color { ColorAnimation { duration: 120; easing.type: Easing.OutCubic } }

        // soft lift on hover
        y: root.enabled && root.hovered && !root.down ? -0.5 : 0
        Behavior on y { NumberAnimation { duration: 110; easing.type: Easing.OutCubic } }
    }

    contentItem: Text {
        text: root.text
        color: root.fg
        font.family: Theme.fontFamily
        font.pixelSize: 12
        font.bold: true
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        opacity: root.down ? 0.92 : 1
        Behavior on opacity { NumberAnimation { duration: 80 } }
    }
}
