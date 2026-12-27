// Pixelated Heaven · SDDM login theme.
// A calm frosted-glass card over the pixaven wallpaper: clock, date, user
// name, password box and a Sign in button. Uses QtQuick only (no extra QML
// modules), so it works on both Qt 5 and Qt 6 builds of SDDM.
//
// Installed to /usr/share/sddm/themes/pixaven by install.sh.

import QtQuick 2.15

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "#0d0f15"

    property string userName: typeof userModel !== "undefined" && userModel.lastUser ? userModel.lastUser : ""
    property int sessionIndex: typeof sessionModel !== "undefined" ? sessionModel.lastIndex : 0
    property bool busy: false

    function signIn() {
        if (root.busy || password.text.length === 0)
            return;
        root.busy = true;
        message.text = "";
        sddm.login(root.userName, password.text, root.sessionIndex);
    }

    Connections {
        target: sddm
        function onLoginSucceeded() {
            root.busy = false;
        }
        function onLoginFailed() {
            root.busy = false;
            password.text = "";
            message.text = "Wrong password. Please try again.";
            password.forceActiveFocus();
        }
    }

    Image {
        id: background
        anchors.fill: parent
        source: "background.png"
        fillMode: Image.PreserveAspectCrop
        asynchronous: false

        // slow zoom: calm, alive background
        NumberAnimation on scale {
            from: 1.0
            to: 1.06
            duration: 30000
            loops: Animation.Infinite
            running: true
            easing.type: Easing.InOutSine
        }
    }

    // soft dark veil so text stays readable
    Rectangle {
        anchors.fill: parent
        color: Qt.rgba(0.04, 0.05, 0.08, 0.28)
    }

    // ---------------------------------------------------------- frosted card
    Rectangle {
        id: card
        width: 420
        height: 505
        radius: 22
        anchors.centerIn: parent
        color: config.card
        border.color: config.cardBorder
        border.width: 1

        // pixaven banner (logo + PIXAVEN — PIXELATED HEAVEN)
        Image {
            id: banner
            anchors.horizontalCenter: parent.horizontalCenter
            y: 14
            width: 196
            height: 113
            source: "banner.svg"
            fillMode: Image.PreserveAspectFit
            sourceSize.width: 392
            sourceSize.height: 226
            smooth: false
        }

        Column {
            anchors.horizontalCenter: parent.horizontalCenter
            y: 136
            spacing: 6

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: Qt.formatTime(new Date(), "HH:mm")
                color: config.fg
                font.family: config.font
                font.pixelSize: 64
                font.weight: Font.Bold

                Timer {
                    interval: 1000
                    running: true
                    repeat: true
                    onTriggered: parent.text = Qt.formatTime(new Date(), "HH:mm")
                }
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: Qt.formatDate(new Date(), "dddd, d MMMM")
                color: config.dim
                font.family: config.font
                font.pixelSize: 15
            }
        }

        // avatar circle with the first letter of the user name
        Rectangle {
            id: avatar
            width: 64
            height: 64
            radius: 32
            anchors.horizontalCenter: parent.horizontalCenter
            y: 240
            color: config.accent

            Text {
                anchors.centerIn: parent
                text: root.userName.length > 0 ? root.userName.charAt(0).toUpperCase() : "?"
                color: config.buttonText
                font.family: config.font
                font.pixelSize: 28
                font.weight: Font.Bold
            }
        }

        Text {
            id: userLabel
            anchors.horizontalCenter: parent.horizontalCenter
            y: 314
            text: root.userName.length > 0 ? root.userName : "user"
            color: config.fg
            font.family: config.font
            font.pixelSize: 17
            font.weight: Font.DemiBold
        }

        // ------------------------------------------------------ password box
        Rectangle {
            id: box
            anchors.horizontalCenter: parent.horizontalCenter
            y: 356
            width: 340
            height: 48
            radius: 12
            color: config.input
            border.width: password.activeFocus ? 2 : 1
            border.color: password.activeFocus ? config.accent : config.inputBorder

            TextInput {
                id: password
                anchors.fill: parent
                anchors.leftMargin: 16
                anchors.rightMargin: 16
                verticalAlignment: TextInput.AlignVCenter
                echoMode: TextInput.Password
                passwordCharacter: "●"
                color: config.fg
                selectionColor: config.accent
                selectedTextColor: config.buttonText
                font.family: config.font
                font.pixelSize: 16
                focus: true
                clip: true

                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    visible: password.text.length === 0
                    text: "Enter password"
                    color: config.dim
                    font.family: config.font
                    font.pixelSize: 15
                }

                Keys.onReturnPressed: root.signIn()
                Keys.onEnterPressed: root.signIn()
            }
        }

        // --------------------------------------------------------- sign in
        Rectangle {
            id: button
            anchors.horizontalCenter: parent.horizontalCenter
            y: 420
            width: 340
            height: 46
            radius: 12
            color: mouse.containsMouse ? Qt.lighter(config.accent, 1.12) : config.accent

            Text {
                anchors.centerIn: parent
                text: root.busy ? "Signing in…" : "Sign in"
                color: config.buttonText
                font.family: config.font
                font.pixelSize: 16
                font.weight: Font.DemiBold
            }

            MouseArea {
                id: mouse
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: root.signIn()
            }
        }

        Text {
            id: message
            anchors.horizontalCenter: parent.horizontalCenter
            y: 478
            text: ""
            color: config.error
            font.family: config.font
            font.pixelSize: 13
        }
    }

    // -------------------------------------------------------------- footer
    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 36
        text: "Pixelated Heaven · pixaven shell · Hyprland"
        color: config.dim
        font.family: config.font
        font.pixelSize: 13
    }
}
