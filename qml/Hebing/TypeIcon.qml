import QtQuick

Item {
    id: root
    /** file / excel / sheet / error */
    property string kind: "file"
    /** 选中行上使用浅色反相 */
    property bool light: false

    width: 14
    height: 14

    // ── Excel 文件：绿底文档 ──────────────────────────
    Item {
        anchors.fill: parent
        visible: root.kind === "file" || root.kind === "excel"

        Rectangle {
            id: fileBody
            anchors.fill: parent
            radius: 2
            color: root.light ? "#FFFFFF" : "#217346"
        }
        // 右上折角
        Canvas {
            id: fold
            anchors.fill: parent
            onPaint: {
                var ctx = getContext("2d")
                ctx.reset()
                ctx.fillStyle = root.light ? "#C8E6C9" : "#163E2A"
                ctx.beginPath()
                ctx.moveTo(width - 5, 0)
                ctx.lineTo(width, 0)
                ctx.lineTo(width, 5)
                ctx.closePath()
                ctx.fill()
                // 折线
                ctx.strokeStyle = root.light ? "#81C784" : "#3D8B5F"
                ctx.lineWidth = 1
                ctx.beginPath()
                ctx.moveTo(width - 5, 0)
                ctx.lineTo(width - 5, 5)
                ctx.lineTo(width, 5)
                ctx.stroke()
            }
            Component.onCompleted: requestPaint()
            Connections {
                target: root
                function onLightChanged() { fold.requestPaint() }
            }
        }
        // 表格横线
        Column {
            anchors.centerIn: parent
            anchors.verticalCenterOffset: 1.5
            spacing: 2
            Repeater {
                model: 3
                Rectangle {
                    width: 7
                    height: 1.2
                    radius: 0.6
                    color: root.light ? "#217346" : "#E8F5E9"
                }
            }
        }
    }

    // ── 副表：蓝框网格 ──────────────────────────────
    Item {
        anchors.fill: parent
        visible: root.kind === "sheet"

        Rectangle {
            anchors.fill: parent
            radius: 2
            color: root.light ? "#FFFFFF" : "#EAF2FF"
            border.width: 1.2
            border.color: root.light ? "#D6E4FF" : "#0071E3"
        }
        // 横线
        Repeater {
            model: [4, 7, 10]
            Rectangle {
                x: 2
                y: modelData
                width: 10
                height: 1
                color: root.light ? "#0071E3" : "#0071E3"
                opacity: root.light ? 0.75 : 0.55
            }
        }
        // 竖线
        Repeater {
            model: [5, 9]
            Rectangle {
                x: modelData
                y: 2
                width: 1
                height: 10
                color: root.light ? "#0071E3" : "#0071E3"
                opacity: root.light ? 0.75 : 0.55
            }
        }
    }

    // ── 错误：红圆叉 ────────────────────────────────
    Item {
        anchors.fill: parent
        visible: root.kind === "error"

        Rectangle {
            anchors.fill: parent
            radius: width / 2
            color: "#FF3B30"
        }
        Rectangle {
            width: 8
            height: 1.6
            radius: 0.8
            anchors.centerIn: parent
            rotation: 45
            color: "white"
        }
        Rectangle {
            width: 8
            height: 1.6
            radius: 0.8
            anchors.centerIn: parent
            rotation: -45
            color: "white"
        }
    }
}
