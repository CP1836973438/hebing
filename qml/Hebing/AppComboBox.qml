import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ComboBox {
    id: root
    property int popupRowHeight: 30

    font.family: Theme.fontFamily
    font.pixelSize: 11
    implicitHeight: 30
    hoverEnabled: true
    opacity: enabled ? 1 : 0.55
    Behavior on opacity { NumberAnimation { duration: 120 } }

    background: Rectangle {
        radius: 5
        color: root.enabled ? "#FFFFFF" : "#F0F0F2"
        border.width: 1
        border.color: !root.enabled ? Theme.border
                     : (root.pressed || root.popup.visible) ? Theme.accent
                     : (root.hovered ? "#8E8E93" : Theme.border)
        Behavior on border.color { ColorAnimation { duration: 120; easing.type: Easing.OutCubic } }
        Behavior on color { ColorAnimation { duration: 100 } }

        scale: root.pressed ? 0.985 : 1
        Behavior on scale { NumberAnimation { duration: 90; easing.type: Easing.OutCubic } }
    }

    contentItem: Text {
        leftPadding: 8
        rightPadding: root.indicator.width + 10
        text: root.displayText
        font: root.font
        color: root.enabled ? Theme.text : Theme.muted
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }

    indicator: Item {
        width: 22
        height: root.height
        anchors.right: parent.right
        Rectangle {
            anchors.fill: parent
            color: root.hovered || root.popup.visible ? Theme.accentSoft : "#F5F5F7"
            radius: 5
            Behavior on color { ColorAnimation { duration: 110 } }
            Rectangle {
                anchors.left: parent.left
                width: 1
                height: parent.height
                color: Theme.border
            }
        }
        Text {
            anchors.centerIn: parent
            text: "▾"
            color: root.popup.visible ? Theme.accent : "#636366"
            font.pixelSize: 10
            rotation: root.popup.visible ? 180 : 0
            Behavior on rotation { NumberAnimation { duration: 140; easing.type: Easing.OutCubic } }
            Behavior on color { ColorAnimation { duration: 110 } }
        }
    }

    popup: Popup {
        y: root.height + 2
        width: root.width
        padding: 4
        implicitHeight: Math.min(contentItem.implicitHeight + 8, 240)
        enter: Transition {
            NumberAnimation { property: "opacity"; from: 0; to: 1; duration: 120; easing.type: Easing.OutCubic }
            NumberAnimation { property: "scale"; from: 0.96; to: 1; duration: 140; easing.type: Easing.OutBack; easing.overshoot: 1.2 }
        }
        exit: Transition {
            NumberAnimation { property: "opacity"; from: 1; to: 0; duration: 90 }
        }
        transformOrigin: Item.Top

        background: Rectangle {
            color: "#FFFFFF"
            border.color: Theme.border
            radius: 6
        }

        contentItem: ListView {
            clip: true
            implicitHeight: contentHeight
            model: root.popup.visible ? root.delegateModel : null
            currentIndex: root.highlightedIndex
            ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
            delegate: root.delegate
        }
    }

    delegate: ItemDelegate {
        width: root.width - 8
        height: root.popupRowHeight
        highlighted: root.highlightedIndex === index

        contentItem: Text {
            text: modelData
            color: highlighted ? "white" : Theme.text
            font.family: Theme.fontFamily
            font.pixelSize: 11
            elide: Text.ElideRight
            verticalAlignment: Text.AlignVCenter
            leftPadding: 8
            Behavior on color { ColorAnimation { duration: 70 } }
        }

        background: Rectangle {
            radius: 4
            color: highlighted ? Theme.accent : (hovered ? Theme.accentSoft : "transparent")
            Behavior on color { ColorAnimation { duration: 90 } }
            scale: highlighted ? 1 : (hovered ? 1.01 : 1)
            Behavior on scale { NumberAnimation { duration: 80 } }
        }
    }
}
