// Nord Light splash: a slowly turning snowflake over a thin progress line.
import QtQuick

Rectangle {
    id: root
    color: "#ECEFF4"

    property int stage

    onStageChanged: {
        if (stage === 2) {
            introAnimation.running = true
        }
    }

    Item {
        id: content
        anchors.fill: parent
        opacity: 0

        OpacityAnimator on opacity {
            id: introAnimation
            running: false
            from: 0
            to: 1
            duration: 700
            easing.type: Easing.OutCubic
        }

        Image {
            id: flake
            anchors.centerIn: parent
            anchors.verticalCenterOffset: -32
            width: 104
            height: 104
            source: "images/snowflake.svg"
            sourceSize.width: 208
            sourceSize.height: 208

            RotationAnimator on rotation {
                from: 0
                to: 360
                duration: 14000
                loops: Animation.Infinite
                running: true
            }
        }

        Rectangle {
            id: track
            anchors.top: flake.bottom
            anchors.topMargin: 56
            anchors.horizontalCenter: parent.horizontalCenter
            width: 180
            height: 3
            radius: 1.5
            color: "#D8DEE9"

            Rectangle {
                height: parent.height
                radius: parent.radius
                width: parent.width * Math.min(1, root.stage / 6)
                color: "#4C6A92"

                Behavior on width {
                    NumberAnimation { duration: 450; easing.type: Easing.OutCubic }
                }
            }
        }
    }
}
