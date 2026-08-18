import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Hebing 1.0

Window {
    id: win
    width: 980
    height: 720
    minimumWidth: 800
    minimumHeight: 600
    title: "预览配置 — 选择副表与列"
    flags: Qt.Dialog | Qt.FramelessWindowHint
    color: "transparent"
    modality: Qt.ApplicationModal
    opacity: 0

    Component.onCompleted: openAnim.start()
    ParallelAnimation {
        id: openAnim
        NumberAnimation {
            target: win
            property: "opacity"
            from: 0
            to: 1
            duration: 200
            easing.type: Easing.OutCubic
        }
        NumberAnimation {
            target: frame
            property: "scale"
            from: 0.98
            to: 1
            duration: 220
            easing.type: Easing.OutBack
            easing.overshoot: 1.15
        }
    }

    Rectangle {
        id: frame
        anchors.fill: parent
        radius: 12
        color: Theme.bg
        border.color: Theme.border
        clip: true
        transformOrigin: Item.Center
        scale: 1

        ColumnLayout {
            anchors.fill: parent
            spacing: 0

            TitleBar {
                Layout.fillWidth: true
                title: "预览配置 — 选择副表与列"
                topRadius: 12
                onCloseClicked: previewVm.cancel()
            }

            ColumnLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.margins: 16
                spacing: 10

                SplitView {
                    id: mainSplit
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    orientation: Qt.Horizontal
                    handle: Item {
                        implicitWidth: 8
                        Rectangle {
                            anchors.horizontalCenter: parent.horizontalCenter
                            anchors.verticalCenter: parent.verticalCenter
                            width: (SplitHandle.hovered || SplitHandle.pressed) ? 3 : 1
                            height: parent.height
                            radius: 1
                            color: SplitHandle.pressed ? Theme.accent
                                 : (SplitHandle.hovered ? "#AEAEB2" : "transparent")
                            Behavior on color { ColorAnimation { duration: 100 } }
                            Behavior on width { NumberAnimation { duration: 80 } }
                        }
                    }

                    // 左侧
                    ColumnLayout {
                        SplitView.preferredWidth: 240
                        SplitView.minimumWidth: 180
                        SplitView.maximumWidth: 420
                        spacing: 6

                        RowLayout {
                            Layout.fillWidth: true
                            Text {
                                text: "文件 / 副表"
                                font.family: Theme.fontFamily
                                font.pixelSize: 12
                                font.bold: true
                                color: Theme.text
                                Layout.fillWidth: true
                            }
                            AppButton {
                                text: "全选"
                                bg: Theme.accentSoft
                                fg: Theme.accent
                                px: 10
                                py: 3
                                onClicked: previewVm.selectAllSheets()
                            }
                            AppButton {
                                text: "清空"
                                bg: Theme.accentSoft
                                fg: Theme.accent
                                px: 10
                                py: 3
                                onClicked: previewVm.clearAllSheets()
                            }
                        }

                        Rectangle {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            radius: 6
                            color: Theme.card
                            border.color: Theme.border

                            ListView {
                                id: treeView
                                anchors.fill: parent
                                anchors.margins: 4
                                clip: true
                                model: previewVm.treeModel
                                spacing: 1
                                property real keepY: 0
                                HoverHandler { id: treeHover }
                                ScrollBar.vertical: HoverScrollBar { areaHovered: treeHover.hovered }

                                Connections {
                                    target: previewVm.treeModel
                                    function onModelAboutToBeReset() {
                                        treeView.keepY = treeView.contentY
                                    }
                                    function onModelReset() {
                                        var y = treeView.keepY
                                        Qt.callLater(function() {
                                            treeView.contentY = Math.min(
                                                y, Math.max(0, treeView.contentHeight - treeView.height))
                                        })
                                    }
                                }

                                delegate: Rectangle {
                                    id: treeRow
                                    required property int index
                                    required property string nodeId
                                    required property string kind
                                    required property string path
                                    required property string sheet
                                    required property string label
                                    required property bool checked
                                    required property bool partial
                                    required property int indent
                                    readonly property bool isCurrent: treeRow.kind === "sheet"
                                        && treeRow.path === previewVm.currentPath
                                        && treeRow.sheet === previewVm.currentSheet
                                    width: treeView.width
                                    height: 30
                                    radius: 4
                                    color: treeRow.isCurrent ? Theme.accentSoft
                                         : (sheetArea.containsMouse ? Qt.rgba(0, 0.44, 0.89, 0.06) : "transparent")
                                    Behavior on color { ColorAnimation { duration: 100 } }
                                    scale: sheetArea.pressed ? 0.99 : 1
                                    Behavior on scale { NumberAnimation { duration: 70 } }

                                    Rectangle {
                                        width: 3
                                        height: parent.height - 8
                                        radius: 1.5
                                        anchors.left: parent.left
                                        anchors.leftMargin: 2
                                        anchors.verticalCenter: parent.verticalCenter
                                        color: Theme.accent
                                        opacity: treeRow.isCurrent ? 1 : 0
                                        Behavior on opacity { NumberAnimation { duration: 100 } }
                                    }

                                    RowLayout {
                                        anchors.fill: parent
                                        anchors.leftMargin: 6 + treeRow.indent * 16
                                        anchors.rightMargin: 6
                                        spacing: 6

                                        AppCheckBox {
                                            visible: treeRow.kind !== "error"
                                            Layout.preferredWidth: 18
                                            Layout.preferredHeight: 18
                                            text: ""
                                            checked: treeRow.checked
                                            partial: treeRow.partial
                                            onToggled: (c) => {
                                                var next = treeRow.partial ? false : c
                                                previewVm.setSheetChecked(treeRow.nodeId, next)
                                            }
                                        }

                                        Item {
                                            Layout.fillWidth: true
                                            Layout.fillHeight: true

                                            RowLayout {
                                                anchors.fill: parent
                                                spacing: 6
                                                TypeIcon {
                                                    Layout.preferredWidth: 14
                                                    Layout.preferredHeight: 14
                                                    kind: treeRow.kind === "error" ? "error"
                                                        : (treeRow.kind === "sheet" ? "sheet" : "file")
                                                }
                                                Text {
                                                    Layout.fillWidth: true
                                                    text: treeRow.label
                                                    font.family: Theme.fontFamily
                                                    font.pixelSize: 11
                                                    font.bold: treeRow.isCurrent
                                                    color: treeRow.kind === "error" ? "#FF3B30" : Theme.text
                                                    elide: Text.ElideRight
                                                }
                                            }

                                            MouseArea {
                                                id: sheetArea
                                                anchors.fill: parent
                                                hoverEnabled: true
                                                cursorShape: treeRow.kind === "sheet"
                                                             ? Qt.PointingHandCursor : Qt.ArrowCursor
                                                onClicked: {
                                                    if (treeRow.kind === "sheet")
                                                        previewVm.selectSheet(treeRow.path, treeRow.sheet)
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }

                        RowLayout {
                            Layout.fillWidth: true
                            Text {
                                text: "共有列"
                                font.family: Theme.fontFamily
                                font.pixelSize: 12
                                font.bold: true
                                color: Theme.text
                                Layout.fillWidth: true
                            }
                            AppButton {
                                text: "全选"
                                bg: Theme.accentSoft
                                fg: Theme.accent
                                px: 10
                                py: 3
                                onClicked: previewVm.selectAllCommonColumns()
                            }
                            AppButton {
                                text: "清空"
                                bg: Theme.accentSoft
                                fg: Theme.accent
                                px: 10
                                py: 3
                                onClicked: previewVm.clearCommonColumns()
                            }
                        }

                        Rectangle {
                            Layout.fillWidth: true
                            Layout.preferredHeight: 160
                            radius: 6
                            color: Theme.card
                            border.color: Theme.border

                            ListView {
                                id: commonList
                                anchors.fill: parent
                                anchors.margins: 4
                                clip: true
                                model: previewVm.commonColumnModel
                                spacing: 2
                                property real keepY: 0
                                HoverHandler { id: commonHover }
                                ScrollBar.vertical: HoverScrollBar { areaHovered: commonHover.hovered }
                                Connections {
                                    target: previewVm.commonColumnModel
                                    function onModelAboutToBeReset() {
                                        commonList.keepY = commonList.contentY
                                    }
                                    function onModelReset() {
                                        var y = commonList.keepY
                                        Qt.callLater(function() {
                                            commonList.contentY = Math.min(
                                                y, Math.max(0, commonList.contentHeight - commonList.height))
                                        })
                                    }
                                }
                                delegate: Item {
                                    id: commonRow
                                    required property int index
                                    required property string name
                                    required property bool checked
                                    width: ListView.view.width
                                    height: 28
                                    AppCheckBox {
                                        anchors.fill: parent
                                        text: commonRow.name
                                        checked: commonRow.checked
                                        onToggled: (c) => previewVm.setCommonColumnChecked(commonRow.index, c)
                                    }
                                }
                            }
                        }
                    }

                    // 右侧：列选择 / 预览可纵向拖动
                    ColumnLayout {
                        SplitView.fillWidth: true
                        SplitView.minimumWidth: 360
                        spacing: 8

                        RowLayout {
                            Layout.fillWidth: true
                            Text {
                                text: "列选择"
                                font.family: Theme.fontFamily
                                font.pixelSize: 12
                                font.bold: true
                                Layout.fillWidth: true
                            }
                            AppButton {
                                text: "全选"
                                bg: Theme.accentSoft
                                fg: Theme.accent
                                px: 10
                                py: 3
                                onClicked: previewVm.selectAllColumns()
                            }
                            AppButton {
                                text: "全不选"
                                bg: Theme.accentSoft
                                fg: Theme.accent
                                px: 10
                                py: 3
                                onClicked: previewVm.deselectAllColumns()
                            }
                        }

                        SplitView {
                            id: rightSplit
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            orientation: Qt.Vertical
                            handle: Item {
                                implicitHeight: 8
                                Rectangle {
                                    anchors.horizontalCenter: parent.horizontalCenter
                                    anchors.verticalCenter: parent.verticalCenter
                                    width: parent.width
                                    height: (SplitHandle.hovered || SplitHandle.pressed) ? 3 : 1
                                    radius: 1
                                    color: SplitHandle.pressed ? Theme.accent
                                         : (SplitHandle.hovered ? "#AEAEB2" : "transparent")
                                    Behavior on color { ColorAnimation { duration: 100 } }
                                    Behavior on height { NumberAnimation { duration: 80 } }
                                }
                            }

                            Rectangle {
                                SplitView.preferredHeight: 160
                                SplitView.minimumHeight: 80
                                Layout.fillWidth: true
                                radius: 6
                                color: Theme.card
                                border.color: Theme.border

                                GridView {
                                    id: colGrid
                                    anchors.fill: parent
                                    anchors.margins: 6
                                    clip: true
                                    model: previewVm.columnModel
                                    // 按宽度自动 2～3 列
                                    property int columns: Math.max(2, Math.min(3, Math.floor(width / 150)))
                                    cellWidth: width / columns
                                    cellHeight: 30
                                    boundsBehavior: Flickable.StopAtBounds
                                    ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
                                    property real keepY: 0
                                    Connections {
                                        target: previewVm.columnModel
                                        function onModelAboutToBeReset() {
                                            colGrid.keepY = colGrid.contentY
                                        }
                                        function onModelReset() {
                                            var y = colGrid.keepY
                                            Qt.callLater(function() {
                                                colGrid.contentY = Math.min(
                                                    y, Math.max(0, colGrid.contentHeight - colGrid.height))
                                            })
                                        }
                                    }

                                    delegate: Item {
                                        id: colCell
                                        required property int index
                                        required property string name
                                        required property bool checked
                                        width: colGrid.cellWidth
                                        height: colGrid.cellHeight

                                        AppCheckBox {
                                            anchors.fill: parent
                                            anchors.rightMargin: 6
                                            text: colCell.name
                                            checked: colCell.checked
                                            onToggled: (c) => previewVm.setColumnChecked(colCell.index, c)
                                        }
                                    }
                                }
                            }

                            ColumnLayout {
                                SplitView.fillHeight: true
                                SplitView.minimumHeight: 120
                                spacing: 6

                                Text {
                                    text: "数据预览（前 5 行 · 拖动表头可调整列顺序）"
                                    font.family: Theme.fontFamily
                                    font.pixelSize: 12
                                    font.bold: true
                                }

                                Rectangle {
                                    id: previewCard
                                    Layout.fillWidth: true
                                    Layout.fillHeight: true
                                    radius: 6
                                    color: Theme.card
                                    border.color: Theme.border
                                    clip: true

                                    Flickable {
                                        id: tableFlick
                                        anchors.fill: parent
                                        anchors.margins: 1
                                        contentWidth: Math.max(width, tableGrid.implicitWidth)
                                        contentHeight: tableGrid.implicitHeight
                                        clip: true
                                        boundsBehavior: Flickable.StopAtBounds
                                        opacity: 1
                                        interactive: !tableGrid.headerDragActive
                                        ScrollBar.horizontal: ScrollBar { policy: ScrollBar.AsNeeded }
                                        ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

                                        Connections {
                                            target: previewVm
                                            function onPreviewHeadersChanged() {
                                                previewFlash.start()
                                            }
                                        }
                                        SequentialAnimation {
                                            id: previewFlash
                                            NumberAnimation {
                                                target: tableFlick
                                                property: "opacity"
                                                to: 0.35
                                                duration: 70
                                            }
                                            NumberAnimation {
                                                target: tableFlick
                                                property: "opacity"
                                                to: 1
                                                duration: 160
                                                easing.type: Easing.OutCubic
                                            }
                                        }

                                        Column {
                                            id: tableGrid
                                            spacing: 0
                                            property bool headerDragActive: false
                                            property int headerDragFrom: -1
                                            property int headerDragHover: -1
                                            property string dragProxyText: ""
                                            property real dragProxyWidth: 100
                                            property real dragProxyX: 0
                                            property real dragProxyY: 0

                                            function columnIndexAt(xPos) {
                                                var acc = 0
                                                var headers = previewVm.previewHeaders
                                                var widths = previewVm.previewColWidths
                                                for (var i = 0; i < headers.length; i++) {
                                                    var w = (widths[i] !== undefined) ? widths[i] : 100
                                                    if (xPos < acc + w)
                                                        return i
                                                    acc += w
                                                }
                                                return Math.max(0, headers.length - 1)
                                            }

                                            function endHeaderDrag(commit) {
                                                var from = headerDragFrom
                                                var to = headerDragHover
                                                headerDragActive = false
                                                headerDragFrom = -1
                                                headerDragHover = -1
                                                dragProxyText = ""
                                                if (commit && from >= 0 && to >= 0 && from !== to && previewVm)
                                                    previewVm.reorderPreviewColumn(from, to)
                                            }

                                            Row {
                                                id: headerRow
                                                spacing: 0
                                                Repeater {
                                                    model: previewVm.previewHeaders
                                                    Rectangle {
                                                        id: headerCell
                                                        required property int index
                                                        required property string modelData
                                                        width: (previewVm.previewColWidths[index] !== undefined)
                                                               ? previewVm.previewColWidths[index] : 100
                                                        height: 30
                                                        color: {
                                                            if (tableGrid.headerDragActive && tableGrid.headerDragFrom === headerCell.index)
                                                                return "#D1D1D6"
                                                            if (tableGrid.headerDragActive && tableGrid.headerDragHover === headerCell.index)
                                                                return "#D6E8FF"
                                                            return "#E5E5EA"
                                                        }
                                                        border.color: tableGrid.headerDragActive
                                                                      && tableGrid.headerDragHover === headerCell.index
                                                                      && tableGrid.headerDragFrom !== headerCell.index
                                                                    ? Theme.accent : Theme.border
                                                        border.width: tableGrid.headerDragActive
                                                                      && tableGrid.headerDragHover === headerCell.index
                                                                      && tableGrid.headerDragFrom !== headerCell.index
                                                                    ? 2 : 1
                                                        opacity: tableGrid.headerDragActive
                                                                 && tableGrid.headerDragFrom === headerCell.index ? 0.32 : 1
                                                        scale: tableGrid.headerDragActive
                                                               && tableGrid.headerDragHover === headerCell.index
                                                               && tableGrid.headerDragFrom !== headerCell.index ? 1.02 : 1
                                                        Behavior on color { ColorAnimation { duration: 80 } }
                                                        Behavior on opacity { NumberAnimation { duration: 90 } }
                                                        Behavior on scale {
                                                            NumberAnimation { duration: 90; easing.type: Easing.OutCubic }
                                                        }

                                                        Rectangle {
                                                            visible: tableGrid.headerDragActive
                                                                     && tableGrid.headerDragHover === headerCell.index
                                                                     && tableGrid.headerDragFrom !== headerCell.index
                                                            width: 4
                                                            anchors.top: parent.top
                                                            anchors.bottom: parent.bottom
                                                            anchors.topMargin: 2
                                                            anchors.bottomMargin: 2
                                                            anchors.left: parent.left
                                                            anchors.leftMargin: -1
                                                            radius: 2
                                                            color: Theme.accent
                                                            z: 3
                                                            Rectangle {
                                                                anchors.centerIn: parent
                                                                width: 12
                                                                height: parent.height + 4
                                                                radius: 4
                                                                color: Theme.accent
                                                                opacity: 0.22
                                                            }
                                                        }

                                                        Text {
                                                            anchors.fill: parent
                                                            anchors.margins: 4
                                                            text: headerCell.modelData
                                                            font.family: Theme.fontFamily
                                                            font.pixelSize: 11
                                                            font.bold: true
                                                            color: tableGrid.headerDragActive
                                                                   && tableGrid.headerDragFrom === headerCell.index
                                                                 ? Theme.muted : Theme.text
                                                            elide: Text.ElideRight
                                                            horizontalAlignment: Text.AlignHCenter
                                                            verticalAlignment: Text.AlignVCenter
                                                        }

                                                        MouseArea {
                                                            anchors.fill: parent
                                                            cursorShape: pressed ? Qt.ClosedHandCursor : Qt.OpenHandCursor
                                                            preventStealing: true
                                                            onPressed: (mouse) => {
                                                                tableGrid.headerDragActive = true
                                                                tableGrid.headerDragFrom = headerCell.index
                                                                tableGrid.headerDragHover = headerCell.index
                                                                tableGrid.dragProxyText = headerCell.modelData
                                                                tableGrid.dragProxyWidth = Math.max(96, headerCell.width + 8)
                                                                var g = mapToItem(previewCard, mouse.x, mouse.y)
                                                                tableGrid.dragProxyX = g.x - tableGrid.dragProxyWidth / 2
                                                                tableGrid.dragProxyY = Math.max(6, g.y - 18)
                                                            }
                                                            onPositionChanged: (mouse) => {
                                                                if (!pressed)
                                                                    return
                                                                var p = mapToItem(headerRow, mouse.x, mouse.y)
                                                                tableGrid.headerDragHover = tableGrid.columnIndexAt(p.x)
                                                                var g = mapToItem(previewCard, mouse.x, mouse.y)
                                                                tableGrid.dragProxyX = g.x - tableGrid.dragProxyWidth / 2
                                                                tableGrid.dragProxyY = Math.max(6, Math.min(previewCard.height - 44, g.y - 18))
                                                            }
                                                            onReleased: tableGrid.endHeaderDrag(true)
                                                            onCanceled: tableGrid.endHeaderDrag(false)
                                                        }
                                                    }
                                                }
                                            }

                                            Repeater {
                                                model: previewVm.previewRows
                                                Row {
                                                    id: dataRow
                                                    required property var modelData
                                                    spacing: 0
                                                    opacity: tableGrid.headerDragActive ? 0.55 : 1
                                                    Behavior on opacity { NumberAnimation { duration: 100 } }
                                                    Repeater {
                                                        model: dataRow.modelData
                                                        Rectangle {
                                                            required property int index
                                                            required property string modelData
                                                            width: (previewVm.previewColWidths[index] !== undefined)
                                                                   ? previewVm.previewColWidths[index] : 100
                                                            height: 26
                                                            color: tableGrid.headerDragActive
                                                                   && tableGrid.headerDragFrom === index
                                                                 ? "#F2F2F7" : "#FFFFFF"
                                                            border.color: "#E5E5EA"
                                                            border.width: 1
                                                            Text {
                                                                anchors.fill: parent
                                                                anchors.margins: 4
                                                                text: modelData
                                                                font.family: Theme.fontFamily
                                                                font.pixelSize: 11
                                                                color: Theme.text
                                                                elide: Text.ElideRight
                                                                horizontalAlignment: Text.AlignHCenter
                                                                verticalAlignment: Text.AlignVCenter
                                                            }
                                                        }
                                                    }
                                                }
                                            }

                                            Text {
                                                visible: previewVm.previewHeaders.length === 0
                                                text: "  暂无预览数据"
                                                color: Theme.muted
                                                font.family: Theme.fontFamily
                                                font.pixelSize: 12
                                                height: 40
                                                verticalAlignment: Text.AlignVCenter
                                            }
                                        }
                                    }

                                    // 跟随鼠标的浮动表头（选中拖动感）
                                    Rectangle {
                                        id: colDragProxy
                                        visible: tableGrid.headerDragActive && tableGrid.dragProxyText.length > 0
                                        width: tableGrid.dragProxyWidth
                                        height: 34
                                        radius: 8
                                        x: tableGrid.dragProxyX
                                        y: tableGrid.dragProxyY
                                        z: 20
                                        color: Theme.accent
                                        border.color: Qt.darker(Theme.accent, 1.15)
                                        border.width: 1
                                        opacity: 0.95
                                        scale: visible ? 1.08 : 0.92
                                        transformOrigin: Item.Center
                                        Behavior on scale {
                                            NumberAnimation { duration: 120; easing.type: Easing.OutBack; easing.overshoot: 1.6 }
                                        }

                                        // soft shadow
                                        Rectangle {
                                            anchors.fill: parent
                                            anchors.margins: -3
                                            radius: 10
                                            color: "#000000"
                                            opacity: 0.14
                                            z: -1
                                        }

                                        Text {
                                            anchors.fill: parent
                                            anchors.margins: 6
                                            text: tableGrid.dragProxyText
                                            color: "white"
                                            font.family: Theme.fontFamily
                                            font.pixelSize: 12
                                            font.bold: true
                                            elide: Text.ElideRight
                                            horizontalAlignment: Text.AlignHCenter
                                            verticalAlignment: Text.AlignVCenter
                                        }
                                    }
                                }

                            }
                        }
                    }
                }

                Rectangle { Layout.fillWidth: true; height: 1; color: Theme.border }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 10
                    AppCheckBox {
                        text: "合并后去重，依据列："
                        checked: previewVm.dedupeEnabled
                        onToggled: (c) => previewVm.dedupeEnabled = c
                    }
                    AppComboBox {
                        id: dedupeCombo
                        Layout.preferredWidth: 200
                        model: previewVm.outputColumns
                        enabled: previewVm.dedupeEnabled
                        onActivated: previewVm.dedupeCol = currentText
                        Connections {
                            target: previewVm
                            function onDedupeColChanged() {
                                var i = previewVm.outputColumns.indexOf(previewVm.dedupeCol)
                                if (i >= 0) dedupeCombo.currentIndex = i
                            }
                            function onOutputColumnsChanged() {
                                var i = previewVm.outputColumns.indexOf(previewVm.dedupeCol)
                                dedupeCombo.currentIndex = i >= 0 ? i : 0
                            }
                        }
                        Component.onCompleted: {
                            var i = previewVm.outputColumns.indexOf(previewVm.dedupeCol)
                            currentIndex = i >= 0 ? i : 0
                        }
                    }
                    Item { Layout.fillWidth: true }
                }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 10
                    AppCheckBox {
                        text: "合并后多条件排序"
                        checked: previewVm.sortEnabled
                        onToggled: (c) => previewVm.sortEnabled = c
                    }
                    Text {
                        text: "主列排序模式："
                        font.family: Theme.fontFamily
                        font.pixelSize: 12
                        color: Theme.text
                    }
                    AppComboBox {
                        Layout.preferredWidth: 100
                        model: previewVm.sortModeLabels
                        enabled: previewVm.sortEnabled
                        onActivated: previewVm.sortModeLabel = currentText
                        Component.onCompleted: {
                            var i = previewVm.sortModeLabels.indexOf(previewVm.sortModeLabel)
                            currentIndex = i >= 0 ? i : 1
                        }
                    }
                    AppButton {
                        text: "添加条件"
                        enabled: previewVm.canAddSort
                        bg: Theme.accentSoft
                        fg: Theme.accent
                        onClicked: previewVm.addSortRule()
                    }
                    Item { Layout.fillWidth: true }
                }

                Text {
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                    text: "条件 1 为主排序列，使用上方模式；条件 2 及以后自动识别列类型（如 U 位→数值）。模式：文本=字典序 | 自然=机柜编码（A→B→AA）| 数值 | 日期"
                    font.family: Theme.fontFamily
                    font.pixelSize: 10
                    color: Theme.muted
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 6
                    Repeater {
                        model: previewVm.sortRuleModel
                        delegate: RowLayout {
                            id: ruleRow
                            required property int index
                            required property int ruleNo
                            required property string column
                            required property bool ascending
                            Layout.fillWidth: true
                            spacing: 8
                            enabled: previewVm.sortEnabled
                            opacity: enabled ? 1 : 0.45
                            Behavior on opacity { NumberAnimation { duration: 140 } }

                            Text {
                                text: "条件 " + ruleRow.ruleNo
                                Layout.preferredWidth: 48
                                Layout.maximumWidth: 48
                                font.family: Theme.fontFamily
                                font.pixelSize: 11
                                color: "#636366"
                            }
                            Text {
                                text: "列"
                                font.pixelSize: 11
                                font.family: Theme.fontFamily
                                Layout.preferredWidth: 16
                            }
                            AppComboBox {
                                id: colCombo
                                Layout.fillWidth: true
                                Layout.preferredWidth: 160
                                Layout.minimumWidth: 100
                                Layout.maximumWidth: 260
                                model: previewVm.outputColumns
                                onActivated: previewVm.setSortRuleColumn(ruleRow.index, currentText)
                                Component.onCompleted: syncCol()
                                Connections {
                                    target: previewVm
                                    function onOutputColumnsChanged() { colCombo.syncCol() }
                                }
                                function syncCol() {
                                    var i = previewVm.outputColumns.indexOf(ruleRow.column)
                                    currentIndex = i >= 0 ? i : 0
                                }
                            }
                            Text {
                                text: "方向"
                                font.pixelSize: 11
                                font.family: Theme.fontFamily
                                Layout.preferredWidth: 28
                            }
                            AppComboBox {
                                Layout.preferredWidth: 96
                                Layout.minimumWidth: 96
                                Layout.maximumWidth: 96
                                Layout.fillWidth: false
                                model: ["升序", "降序"]
                                currentIndex: ruleRow.ascending ? 0 : 1
                                onActivated: previewVm.setSortRuleDir(ruleRow.index, currentIndex)
                            }
                            AppButton {
                                text: "删除"
                                bg: Theme.accentSoft
                                fg: Theme.accent
                                Layout.fillWidth: false
                                Layout.preferredWidth: 52
                                enabled: previewVm.sortRuleModel.rowCount() > 1
                                onClicked: previewVm.removeSortRule(ruleRow.index)
                            }
                        }
                    }
                }

                RowLayout {
                    Layout.fillWidth: true
                    Item { Layout.fillWidth: true }
                    AppButton {
                        text: "取消"
                        bg: "#E5E5EA"
                        fg: Theme.text
                        px: 20
                        py: 8
                        onClicked: previewVm.cancel()
                    }
                    AppButton {
                        text: "确认并合并"
                        bg: Theme.green
                        bgHover: Theme.greenDark
                        px: 24
                        py: 8
                        radius: 7
                        onClicked: previewVm.confirm()
                    }
                }
            }
        }
    }

    Connections {
        target: previewVm
        function onToast(title, message) {
            toastDialog.title = title
            toastBody.text = message
            toastDialog.open()
        }
        function onAccepted() { win.close() }
        function onRejected() { win.close() }
    }

    Dialog {
        id: toastDialog
        modal: true
        anchors.centerIn: parent
        standardButtons: Dialog.Ok
        width: 360
        Label {
            id: toastBody
            wrapMode: Text.Wrap
            font.family: Theme.fontFamily
            width: 320
        }
    }
}
