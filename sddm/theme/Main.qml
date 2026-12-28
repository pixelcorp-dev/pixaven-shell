// Pixelated Heaven · SDDM login theme.
// A calm frosted-glass card over the pixaven wallpaper: clock, date, username,
// password box, session picker and a Sign in button. Uses QtQuick only (no
// extra QML modules), so it works on both Qt 5 and Qt 6 builds of SDDM.
//
// The username is prefilled from the last logged-in user (or the first user
// in userModel) and can always be typed. The session defaults to Hyprland
// when it is installed, so login never depends on SDDM's last-user/session
// cache (which is empty before the first successful graphical login).
//
// Installed to /usr/share/sddm/themes/pixaven by install.sh.

import QtQuick 2.15

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "#0d0f15"

    property string userName: ""
    property int sessionIndex: 0
    property string sessionName: ""
    property bool busy: false

    // Last user is empty until one graphical login succeeds. Fall back to the
    // first user in the model; the field is editable either way.
    function firstUserName() {
        try {
            if (typeof userModel === "undefined" || !userModel)
                return "";
            if (userModel.lastUser)
                return String(userModel.lastUser);
            if (userModel.count > 0) {
                var idx = userModel.index(0, 0);
                return String(userModel.data(idx, Qt.UserRole + 1) || "");
            }
        } catch (e) {}
        return "";
    }

    // SessionModel roles: Directory +1, File +2, Type +3, Name +4.
    function sessionCount() {
        try {
            if (typeof sessionModel !== "undefined" && sessionModel)
                return sessionModel.count || 0;
        } catch (e) {}
        return 0;
    }

    function sessionNameAt(index) {
        try {
            if (index >= 0 && index < sessionCount()) {
                var idx = sessionModel.index(index, 0);
                return String(sessionModel.data(idx, Qt.UserRole + 4) || "");
            }
        } catch (e) {}
        return "";
    }

    function sessionFileAt(index) {
        try {
            if (index >= 0 && index < sessionCount()) {
                var idx = sessionModel.index(index, 0);
                return String(sessionModel.data(idx, Qt.UserRole + 2) || "");
            }
        } catch (e) {}
        return "";
    }

    function findSession() {
        var count = sessionCount();
        if (count === 0)
            return 0;
        var fallback = 0;
        try {
            var last = sessionModel.lastIndex;
            if (typeof last === "number" && last >= 0 && last < count)
                fallback = last;
            for (var i = 0; i < count; i++) {
                var text = (sessionNameAt(i) + " " + sessionFileAt(i)).toLowerCase();
                if (text.indexOf("hyprland") !== -1)
                    return i;
            }
        } catch (e) {}
        return fallback;
    }

    function updateSession(index) {
        root.sessionIndex = index;
        var name = sessionNameAt(index);
        root.sessionName = name.length > 0 ? name : "Session";
    }

    function cycleSession() {
        var count = sessionCount();
        if (count <= 1)
            return;
        updateSession((root.sessionIndex + 1) % count);
        password.forceActiveFocus();
    }

    function signIn() {
        if (root.busy)
            return;
        var user = String(userField.text).trim();
        if (user.length === 0) {
            message.text = "Enter your username.";
            userField.forceActiveFocus();
            return;
        }
        if (password.text.length === 0) {
            message.text = "Enter your password.";
            password.forceActiveFocus();
            return;
        }
        root.userName = user;
        root.busy = true;
        message.text = "";
        sddm.login(user, password.text, root.sessionIndex);
    }

    Component.onCompleted: {
        var startUser = firstUserName();
        if (startUser.length > 0) {
            userField.text = startUser;
            root.userName = startUser;
        }
        updateSession(findSession());
        if (userField.text.length > 0)
            password.forceActiveFocus();
        else
            userField.forceActiveFocus();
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
        source: "background.jpg"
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

    // dark veil so text stays readable on any wallpaper
    Rectangle {
        anchors.fill: parent
        color: Qt.rgba(0.05, 0.06, 0.10, 0.65)
    }

    // ---------------------------------------------------------- frosted card
    Rectangle {
        id: card
        width: 440
        height: 552
        radius: 22
        anchors.centerIn: parent
        color: config.card
        border.color: config.cardBorder
        border.width: 1

        // pixaven banner (logo + PIXAVEN — PIXELATED HEAVEN)
        Image {
            id: banner
            anchors.horizontalCenter: parent.horizontalCenter
            y: 16
            width: 180
            height: 104
            source: "banner.svg"
            fillMode: Image.PreserveAspectFit
            sourceSize.width: 360
            sourceSize.height: 208
            smooth: false
        }

        Column {
            anchors.horizontalCenter: parent.horizontalCenter
            y: 126
            spacing: 2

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

        // avatar circle with the first letter of the typed user name
        Rectangle {
            id: avatar
            width: 56
            height: 56
            radius: 28
            anchors.horizontalCenter: parent.horizontalCenter
            y: 232
            color: config.accent

            Text {
                anchors.centerIn: parent
                text: {
                    var name = String(userField.text).trim();
                    return name.length > 0 ? name.charAt(0).toUpperCase() : "?";
                }
                color: config.buttonText
                font.family: config.font
                font.pixelSize: 24
                font.weight: Font.Bold
            }
        }

        // ------------------------------------------------------ username box
        Rectangle {
            id: userBox
            anchors.horizontalCenter: parent.horizontalCenter
            y: 300
            width: 340
            height: 42
            radius: 12
            color: config.input
            border.width: userField.activeFocus ? 2 : 1
            border.color: userField.activeFocus ? config.accent : config.inputBorder

            TextInput {
                id: userField
                objectName: "userField"
                anchors.fill: parent
                anchors.leftMargin: 14
                anchors.rightMargin: 14
                verticalAlignment: TextInput.AlignVCenter
                color: config.fg
                selectionColor: config.accent
                selectedTextColor: config.buttonText
                font.family: config.font
                font.pixelSize: 15
                clip: true
                selectByMouse: true
                activeFocusOnTab: true
                focus: false

                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    visible: userField.text.length === 0
                    text: "Username"
                    color: config.dim
                    font.family: config.font
                    font.pixelSize: 14
                }

                onTextChanged: root.userName = text.trim()

                Keys.onReturnPressed: {
                    if (userField.text.trim().length > 0)
                        password.forceActiveFocus();
                }
                Keys.onEnterPressed: {
                    if (userField.text.trim().length > 0)
                        password.forceActiveFocus();
                }
                Keys.onTabPressed: password.forceActiveFocus()
                Keys.onDownPressed: password.forceActiveFocus()
            }
        }

        // ------------------------------------------------------ password box
        Rectangle {
            id: box
            anchors.horizontalCenter: parent.horizontalCenter
            y: 352
            width: 340
            height: 44
            radius: 12
            color: config.input
            border.width: password.activeFocus ? 2 : 1
            border.color: password.activeFocus ? config.accent : config.inputBorder

            TextInput {
                id: password
                objectName: "passwordField"
                anchors.fill: parent
                anchors.leftMargin: 14
                anchors.rightMargin: 14
                verticalAlignment: TextInput.AlignVCenter
                echoMode: TextInput.Password
                passwordCharacter: "●"
                color: config.fg
                selectionColor: config.accent
                selectedTextColor: config.buttonText
                font.family: config.font
                font.pixelSize: 16
                focus: false
                clip: true
                selectByMouse: true
                activeFocusOnTab: true

                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    visible: password.text.length === 0
                    text: "Password"
                    color: config.dim
                    font.family: config.font
                    font.pixelSize: 14
                }

                Keys.onReturnPressed: root.signIn()
                Keys.onEnterPressed: root.signIn()
                Keys.onTabPressed: userField.forceActiveFocus()
                Keys.onBacktabPressed: userField.forceActiveFocus()
                Keys.onUpPressed: userField.forceActiveFocus()
            }
        }

        // --------------------------------------------------------- sign in
        Rectangle {
            id: button
            anchors.horizontalCenter: parent.horizontalCenter
            y: 410
            width: 340
            height: 44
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
            y: 462
            width: 340
            height: 18
            horizontalAlignment: Text.AlignHCenter
            text: ""
            color: config.error
            font.family: config.font
            font.pixelSize: 13
        }

        // --------------------------------------------------- session picker
        Rectangle {
            id: sessionPill
            anchors.horizontalCenter: parent.horizontalCenter
            y: 498
            width: 340
            height: 32
            radius: 16
            color: "transparent"
            border.width: 1
            border.color: config.inputBorder

            Text {
                anchors.centerIn: parent
                text: root.sessionName.length > 0 ? "Session · " + root.sessionName : "Session"
                color: config.dim
                font.family: config.font
                font.pixelSize: 13
            }

            MouseArea {
                id: sessionMouse
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: root.sessionCount() > 1 ? Qt.PointingHandCursor : Qt.ArrowCursor
                onClicked: root.cycleSession()
            }
        }
    }

    // -------------------------------------------------------------- footer
    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 28
        text: "Pixelated Heaven · pixaven shell · Hyprland"
        color: config.dim
        font.family: config.font
        font.pixelSize: 13
    }
}
