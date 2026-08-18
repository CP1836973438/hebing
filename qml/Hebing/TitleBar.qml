import QtQuick
import QtQuick.Window

Rectangle {
    id: root
    property alias title: titleText.text
    property bool showMinimize: false
    property real topRadius: 0
    signal closeClicked()
    signal minimizeClicked()
    signal dragDelta(real dx, real dy)

    height: 45
    color: "#E8E8ED"
    topLeftRadius: topRadius
    topRightRadius: topRadius
    bottomLeftRadius: 0
    bottomRightRadius: 0

    Text {
        id: titleText
        z: 0
        anchors.left: parent.left
        anchors.leftMargin: 18
        anchors.right: btnRow.left
        anchors.rightMargin: 12
        anchors.verticalCenter: parent.verticalCenter
        font.family: Theme.fontFamily
        font.pixelSize: 13
        font.bold: true
        color: Theme.text
        elide: Text.ElideRight
    }

    MouseArea {
        id: dragArea
        anchors.fill: parent
        anchors.rightMargin: showMinimize ? 70 : 40
        z: 1
        acceptedButtons: Qt.LeftButton
        cursorShape: Qt.SizeAllCursor
        property real pressX: 0
        property real pressY: 0
        onPressed: (mouse) => {
            pressX = mouse.x
            pressY = mouse.y
        }
        onPositionChanged: (mouse) => {
            if (!pressed)
                return
            var w = root.Window.window
            if (!w)
                return
            w.x += mouse.x - pressX
            w.y += mouse.y - pressY
        }
    }

    Row {
        id: btnRow
        anchors.right: parent.right
        anchors.rightMargin: 14
        anchors.verticalCenter: parent.verticalCenter
        spacing: 8
        z: 2

        Rectangle {
            visible: root.showMinimize
            width: 22
            height: 22
            radius: 11
            color: minArea.containsMouse ? "#D1D1D6" : "#E5E5EA"
            Behavior on color { ColorAnimation { duration: 110 } }
            scale: minArea.pressed ? 0.88 : (minArea.containsMouse ? 1.08 : 1.0)
            Behavior on scale {
                NumberAnimation { duration: 110; easing.type: Easing.OutBack; easing.overshoot: 1.6 }
            }
            Text {
                anchors.centerIn: parent
                text: "–"
                color: Theme.text
                font.bold: true
            }
            MouseArea {
                id: minArea
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: root.minimizeClicked()
            }
        }

        Rectangle {
            width: 22
            height: 22
            radius: 11
            color: closeArea.containsMouse ? "#E0483F" : Theme.danger
            Behavior on color { ColorAnimation { duration: 110 } }
            scale: closeArea.pressed ? 0.88 : (closeArea.containsMouse ? 1.08 : 1.0)
            Behavior on scale {
                NumberAnimation { duration: 110; easing.type: Easing.OutBack; easing.overshoot: 1.6 }
            }
            Text {
                anchors.centerIn: parent
                text: "×"
                color: "white"
                font.bold: true
                font.pixelSize: 13
            }
            MouseArea {
                id: closeArea
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: root.closeClicked()
            }
        }
    }
}
