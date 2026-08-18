import QtQuick
import QtQuick.Controls

ScrollBar {
    id: root
    property bool areaHovered: false

    policy: ScrollBar.AlwaysOn
    padding: 2
    implicitWidth: orientation === Qt.Vertical ? 10 : 10
    implicitHeight: orientation === Qt.Horizontal ? 10 : 10
    interactive: opacity > 0.05
    opacity: (size < 0.999) && (areaHovered || hovered || pressed) ? 1 : 0
    Behavior on opacity {
        NumberAnimation { duration: Theme.motion; easing.type: Easing.OutCubic }
    }

    contentItem: Rectangle {
        implicitWidth: 4
        implicitHeight: 4
        radius: 2
        color: root.pressed ? Theme.accent
             : (root.hovered ? "#8E8E93" : "#C8C8CC")
        Behavior on color { ColorAnimation { duration: Theme.motionFast } }
    }
}
