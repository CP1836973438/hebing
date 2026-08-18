import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Hebing 1.0

ApplicationWindow {
    id: win
    // teardown / 退出时 context 可能短暂为空，绑定必须判空
    readonly property bool hasVm: appVm != null
    width: 660
    height: 600
    minimumWidth: 560
    minimumHeight: 520
    visible: true
    title: win.hasVm ? appVm.title : ""
    color: "transparent"
    flags: Qt.Window | Qt.FramelessWindowHint | Qt.WindowSystemMenuHint | Qt.WindowMinimizeButtonHint
    opacity: 0

    Component.onCompleted: {
        if (win.hasVm) appVm.bindWindow(win)
        openAnim.start()
    }

    ParallelAnimation {
        id: openAnim
        NumberAnimation {
            target: win
            property: "opacity"
            from: 0
            to: 1
            duration: 220
            easing.type: Easing.OutCubic
        }
        NumberAnimation {
            target: chrome
            property: "scale"
            from: 0.985
            to: 1
            duration: 240
            easing.type: Easing.OutBack
            easing.overshoot: 1.1
        }
    }

    Rectangle {
        id: chrome
        anchors.fill: parent
        radius: 16
        color: Qt.rgba(1, 1, 1, 0.92)
        border.color: Qt.rgba(0.78, 0.78, 0.8, 0.55)
        border.width: 1
        clip: true
        transformOrigin: Item.Center
        scale: 1

        ColumnLayout {
            anchors.fill: parent
            spacing: 0

            TitleBar {
                Layout.fillWidth: true
                title: win.hasVm ? appVm.title : ""
                showMinimize: true
                topRadius: 16
                onCloseClicked: { if (win.hasVm) appVm.closeWindow() }
                onMinimizeClicked: { if (win.hasVm) appVm.minimizeWindow() }
            }

            ColumnLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.margins: 20
                spacing: 16

                Text {
                    text: "待合并 Excel 文件列表"
                    font.family: Theme.fontFamily
                    font.pixelSize: 13
                    font.bold: true
                    color: Theme.text
                }

                RowLayout {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    Layout.preferredHeight: 200
                    Layout.minimumHeight: 140
                    spacing: 15

                    Rectangle {
                        id: dropPanel
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        Layout.preferredWidth: 3
                        radius: 8
                        color: dropArea.containsDrag ? Theme.accentSoft : Qt.rgba(1, 1, 1, 0.55)
                        border.color: dropArea.containsDrag ? Theme.accent : Qt.rgba(0.7, 0.7, 0.7, 0.35)
                        border.width: dropArea.containsDrag ? 2 : 1
                        scale: dropArea.containsDrag ? 1.012 : 1
                        Behavior on border.color { ColorAnimation { duration: 140; easing.type: Easing.OutCubic } }
                        Behavior on color { ColorAnimation { duration: 140; easing.type: Easing.OutCubic } }
                        Behavior on scale {
                            NumberAnimation { duration: 160; easing.type: Easing.OutBack; easing.overshoot: 1.4 }
                        }
                        Behavior on border.width { NumberAnimation { duration: 120 } }

                        Item {
                            anchors.fill: parent

                            DropArea {
                                id: dropArea
                                anchors.fill: parent
                                onEntered: (drag) => { drag.acceptProposedAction() }
                                onDropped: (drop) => {
                                    drop.acceptProposedAction()
                                    var paths = []
                                    if (drop.hasUrls) {
                                        for (var i = 0; i < drop.urls.length; i++)
                                            paths.push(drop.urls[i])
                                    }
                                    if (win.hasVm) appVm.addDroppedFiles(paths)
                                    dropPulse.start()
                                }
                            }

                            SequentialAnimation {
                                id: dropPulse
                                NumberAnimation {
                                    target: dropPanel
                                    property: "scale"
                                    to: 1.02
                                    duration: 90
                                    easing.type: Easing.OutCubic
                                }
                                NumberAnimation {
                                    target: dropPanel
                                    property: "scale"
                                    to: 1
                                    duration: 160
                                    easing.type: Easing.OutBack
                                    easing.overshoot: 1.3
                                }
                            }

                            ListView {
                                id: fileList
                                anchors.fill: parent
                                anchors.margins: 6
                                clip: true
                                model: win.hasVm ? appVm.fileModel : null
                                spacing: 2
                                focus: true
                                Keys.onDeletePressed: { if (win.hasVm) appVm.removeSelectedFiles() }
                                HoverHandler { id: fileHover }
                                ScrollBar.vertical: HoverScrollBar { areaHovered: fileHover.hovered }
                                add: Transition {
                                    NumberAnimation { property: "opacity"; from: 0; to: 1; duration: 160 }
                                    NumberAnimation { property: "x"; from: -12; to: 0; duration: 180; easing.type: Easing.OutCubic }
                                }
                                remove: Transition {
                                    NumberAnimation { property: "opacity"; to: 0; duration: 100 }
                                }
                                displaced: Transition {
                                    NumberAnimation { properties: "x,y"; duration: 140; easing.type: Easing.OutCubic }
                                }

                                delegate: Rectangle {
                                    id: fileRow
                                    required property int index
                                    required property string name
                                    required property bool selected
                                    width: fileList.width
                                    height: 32
                                    radius: 5
                                    color: fileRow.selected ? Qt.rgba(0.06, 0.49, 0.25, 0.85)
                                         : (rowArea.containsMouse ? Qt.rgba(0, 0.44, 0.89, 0.07) : "transparent")
                                    Behavior on color { ColorAnimation { duration: 110; easing.type: Easing.OutCubic } }
                                    scale: rowArea.pressed ? 0.985 : 1
                                    Behavior on scale { NumberAnimation { duration: 80 } }

                                    Rectangle {
                                        width: 3
                                        height: parent.height - 8
                                        radius: 1.5
                                        anchors.left: parent.left
                                        anchors.leftMargin: 3
                                        anchors.verticalCenter: parent.verticalCenter
                                        color: fileRow.selected ? "#FFFFFF"
                                             : (rowArea.containsMouse ? Theme.accent : "transparent")
                                        opacity: fileRow.selected || rowArea.containsMouse ? 0.9 : 0
                                        Behavior on opacity { NumberAnimation { duration: 100 } }
                                        Behavior on color { ColorAnimation { duration: 100 } }
                                    }

                                    Row {
                                        anchors.verticalCenter: parent.verticalCenter
                                        anchors.left: parent.left
                                        anchors.leftMargin: 12
                                        anchors.right: parent.right
                                        anchors.rightMargin: 8
                                        spacing: 8

                                        TypeIcon {
                                            anchors.verticalCenter: parent.verticalCenter
                                            kind: "excel"
                                            light: fileRow.selected
                                        }
                                        Text {
                                            width: parent.width - 22
                                            anchors.verticalCenter: parent.verticalCenter
                                            text: fileRow.name
                                            color: fileRow.selected ? "white" : Theme.textSecondary
                                            font.family: Theme.fontFamily
                                            font.pixelSize: 12
                                            elide: Text.ElideMiddle
                                            Behavior on color { ColorAnimation { duration: 90 } }
                                        }
                                    }

                                    MouseArea {
                                        id: rowArea
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor
                                        acceptedButtons: Qt.LeftButton | Qt.RightButton
                                        onClicked: (mouse) => {
                                            if (mouse.button === Qt.RightButton) {
                                                ctxMenu.index = fileRow.index
                                                ctxMenu.popup()
                                            } else {
                                                var multi = mouse.modifiers & Qt.ControlModifier
                                                if (!multi) {
                                                    for (var i = 0; i < fileList.count; i++)
                                                        if (win.hasVm) appVm.setFileSelected(i, i === fileRow.index)
                                                } else {
                                                    if (win.hasVm) appVm.setFileSelected(fileRow.index, !fileRow.selected)
                                                }
                                                fileList.forceActiveFocus()
                                            }
                                        }
                                    }
                                }

                                Text {
                                    anchors.centerIn: parent
                                    visible: fileList.count === 0
                                    text: dropArea.containsDrag ? "松开以添加文件" : "拖入 Excel 文件到此处"
                                    color: dropArea.containsDrag ? Theme.accent : Theme.muted
                                    font.family: Theme.fontFamily
                                    font.pixelSize: dropArea.containsDrag ? 13 : 12
                                    font.bold: dropArea.containsDrag
                                    opacity: dropArea.containsDrag ? 1 : 0.85
                                    scale: dropArea.containsDrag ? 1.04 : 1
                                    Behavior on color { ColorAnimation { duration: 120 } }
                                    Behavior on scale {
                                        NumberAnimation { duration: 140; easing.type: Easing.OutBack; easing.overshoot: 1.5 }
                                    }
                                }
                            }
                        }

                        Menu {
                            id: ctxMenu
                            property int index: -1
                            MenuItem { text: "移除此文件"; onTriggered: { if (win.hasVm) appVm.removeFileAt(ctxMenu.index) } }
                            MenuItem { text: "打开所在文件夹"; onTriggered: { if (win.hasVm) appVm.openFileFolder(ctxMenu.index) } }
                            MenuSeparator {}
                            MenuItem { text: "移到最前"; onTriggered: { if (win.hasVm) appVm.moveFileFront(ctxMenu.index) } }
                            MenuItem { text: "移到最后"; onTriggered: { if (win.hasVm) appVm.moveFileBack(ctxMenu.index) } }
                        }
                    }

                    ColumnLayout {
                        Layout.preferredWidth: 118
                        Layout.maximumWidth: 130
                        Layout.fillHeight: true
                        spacing: 10

                        AppButton {
                            Layout.fillWidth: true
                            text: "➕ 浏览选择"
                            bg: Theme.blue
                            onClicked: { if (win.hasVm) appVm.browseFiles() }
                        }
                        AppButton {
                            Layout.fillWidth: true
                            text: "➖ 移除选中"
                            bg: Theme.orange
                            onClicked: { if (win.hasVm) appVm.removeSelectedFiles() }
                        }
                        AppButton {
                            Layout.fillWidth: true
                            text: "🗑️ 清空列表"
                            bg: "#FF3B30"
                            onClicked: { if (win.hasVm) appVm.clearFiles() }
                        }
                        Item { Layout.fillHeight: true }
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    height: 44
                    radius: 8
                    color: Qt.rgba(0.94, 0.94, 0.96, 0.45)

                    RowLayout {
                        anchors.fill: parent
                        anchors.margins: 12
                        spacing: 24
                        AppCheckBox {
                            Layout.fillWidth: true
                            text: "追加「来源文件」和「来源副表」信息列"
                            checked: win.hasVm ? appVm.appendSource : false
                            onToggled: (c) => { if (win.hasVm) appVm.appendSource = c }
                        }
                        AppCheckBox {
                            Layout.fillWidth: true
                            text: "导出时自动智能优化列宽"
                            checked: win.hasVm ? appVm.autoFit : false
                            onToggled: (c) => { if (win.hasVm) appVm.autoFit = c }
                        }
                    }
                }

                AppButton {
                    Layout.fillWidth: true
                    height: 42
                    text: win.hasVm ? appVm.mergeButtonText : ""
                    enabled: win.hasVm ? !appVm.mergeBusy : false
                    bg: Theme.green
                    bgHover: Theme.greenDark
                    radius: 8
                    py: 10
                    onClicked: { if (win.hasVm) appVm.startMerge() }
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    Layout.preferredHeight: 150
                    Layout.minimumHeight: 100
                    spacing: 8
                    Layout.bottomMargin: 0

                    Text {
                        text: "动态运行日志"
                        font.family: Theme.fontFamily
                        font.pixelSize: 13
                        font.bold: true
                        color: Theme.text
                    }

                    Rectangle {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        radius: 8
                        color: Qt.rgba(0.12, 0.12, 0.14, 0.05)

                        Flickable {
                            id: logFlick
                            anchors.fill: parent
                            anchors.margins: 8
                            contentWidth: width
                            contentHeight: logText.implicitHeight
                            clip: true
                            boundsBehavior: Flickable.StopAtBounds
                            Text {
                                id: logText
                                width: logFlick.width
                                text: win.hasVm ? appVm.logText : ""
                                wrapMode: Text.WrapAnywhere
                                font.family: "Consolas"
                                font.pixelSize: 12
                                color: Theme.textSecondary
                                onTextChanged: Qt.callLater(() => {
                                    logFlick.contentY = Math.max(0, logFlick.contentHeight - logFlick.height)
                                })
                            }
                        }
                    }

                    Rectangle {
                        visible: win.hasVm ? appVm.doneCardVisible : false
                        Layout.fillWidth: true
                        Layout.fillHeight: false
                        Layout.preferredHeight: visible ? 56 : 0
                        Layout.minimumHeight: visible ? 56 : 0
                        Layout.maximumHeight: visible ? 56 : 0
                        height: visible ? 56 : 0
                        radius: 8
                        color: Qt.rgba(0.2, 0.78, 0.35, 0.16)
                        border.color: Qt.rgba(0.2, 0.78, 0.35, 0.45)
                        clip: false
                        opacity: visible ? 1 : 0
                        scale: visible ? 1 : 0.96
                        transformOrigin: Item.Bottom
                        Behavior on opacity { NumberAnimation { duration: 200; easing.type: Easing.OutCubic } }
                        Behavior on height { NumberAnimation { duration: 200; easing.type: Easing.OutCubic } }
                        Behavior on Layout.preferredHeight { NumberAnimation { duration: 200; easing.type: Easing.OutCubic } }
                        Behavior on scale {
                            NumberAnimation { duration: 220; easing.type: Easing.OutBack; easing.overshoot: 1.3 }
                        }

                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 10
                            anchors.rightMargin: 8
                            anchors.topMargin: 8
                            anchors.bottomMargin: 8
                            spacing: 8
                            Text {
                                Layout.fillWidth: true
                                Layout.minimumWidth: 60
                                Layout.alignment: Qt.AlignVCenter
                                text: win.hasVm ? appVm.doneCardMessage : ""
                                font.family: Theme.fontFamily
                                font.pixelSize: 12
                                font.bold: true
                                color: "#1B5E20"
                                elide: Text.ElideMiddle
                                verticalAlignment: Text.AlignVCenter
                            }
                            AppButton {
                                text: "打开文件"
                                bg: "#FFFFFF"
                                fg: "#1B5E20"
                                px: 10
                                py: 6
                                Layout.fillWidth: false
                                Layout.preferredWidth: 84
                                Layout.minimumWidth: 84
                                Layout.alignment: Qt.AlignVCenter
                                onClicked: { if (win.hasVm) appVm.openDoneFile() }
                            }
                            AppButton {
                                text: "打开文件夹"
                                bg: "#FFFFFF"
                                fg: "#1B5E20"
                                px: 10
                                py: 6
                                Layout.fillWidth: false
                                Layout.preferredWidth: 96
                                Layout.minimumWidth: 96
                                Layout.alignment: Qt.AlignVCenter
                                onClicked: { if (win.hasVm) appVm.openDoneFolder() }
                            }
                        }
                    }
                }
            }
        }
    }

    Connections {
        target: win.hasVm ? appVm : null
        enabled: win.hasVm
        function onAlertRequested(title, message) {
            alertDialog.title = title
            alertDialog.text = message
            alertDialog.open()
        }
    }

    Dialog {
        id: alertDialog
        property alias text: alertBody.text
        modal: true
        anchors.centerIn: parent
        standardButtons: Dialog.Ok
        width: 360
        title: ""
        Label {
            id: alertBody
            wrapMode: Text.Wrap
            font.family: Theme.fontFamily
            width: parent ? parent.width : 320
        }
    }
}
