import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root
    property alias text: label.text
    property bool checked: false
    property bool partial: false
    property bool enabled: true
    signal toggled(bool checked)

    height: 28
    implicitWidth: row.implicitWidth
    opacity: enabled ? 1 : 0.45
    Behavior on opacity { NumberAnimation { duration: 120 } }

    Rectangle {
        anchors.fill: parent
        anchors.margins: -2
        radius: 5
        color: area.containsMouse && root.enabled
             ? Qt.rgba(0, 0.44, 0.89, 0.06) : "transparent"
        Behavior on color { ColorAnimation { duration: 100 } }
    }

    RowLayout {
        id: row
        anchors.fill: parent
        spacing: 10

        Rectangle {
            id: box
            width: 16
            height: 16
            radius: 4
            border.width: 1.5
            border.color: root.checked || root.partial ? "#1A7431"
                         : (area.containsMouse ? Theme.accent : "#AEAEB2")
            color: root.checked || root.partial ? Theme.greenDark
                 : (area.containsMouse ? Theme.accentSoft : "#FFFFFF")

            Behavior on color { ColorAnimation { duration: 130; easing.type: Easing.OutCubic } }
            Behavior on border.color { ColorAnimation { duration: 130; easing.type: Easing.OutCubic } }

            scale: area.pressed ? 0.86 : (area.containsMouse ? 1.06 : 1.0)
            Behavior on scale {
                NumberAnimation { duration: 100; easing.type: Easing.OutBack; easing.overshoot: 1.4 }
            }

            Text {
                id: mark
                anchors.centerIn: parent
                text: root.partial && !root.checked ? "−" : "✓"
                color: "white"
                font.pixelSize: 11
                font.bold: true
                opacity: (root.checked || root.partial) ? 1 : 0
                scale: (root.checked || root.partial) ? 1 : 0.35
                Behavior on opacity { NumberAnimation { duration: 100 } }
                Behavior on scale {
                    NumberAnimation { duration: 160; easing.type: Easing.OutBack; easing.overshoot: 2.2 }
                }
            }
        }

        Text {
            id: label
            Layout.fillWidth: true
            color: Theme.text
            font.family: Theme.fontFamily
            font.pixelSize: 12
            elide: Text.ElideRight
            verticalAlignment: Text.AlignVCenter
        }
    }

    MouseArea {
        id: area
        anchors.fill: parent
        enabled: root.enabled
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: root.toggled(!root.checked)
    }
}
