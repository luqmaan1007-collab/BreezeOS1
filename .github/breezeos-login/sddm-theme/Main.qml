import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import SddmComponents 2.0

Rectangle {
    id: root
    width: 1280
    height: 720
    color: "#081421"

    property string statusText: "Sign in to continue"
    property color accent: "#8bcaff"

    Image {
        anchors.fill: parent
        source: "file:///usr/share/backgrounds/breezeos-liquid-glass.svg"
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
    }

    Rectangle {
        anchors.fill: parent
        color: "#55101b2c"
    }

    Column {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: parent.top
        anchors.topMargin: 76
        spacing: 10

        Image {
            anchors.horizontalCenter: parent.horizontalCenter
            source: "file:///usr/share/pixmaps/breezeos.svg"
            width: 68
            height: 68
            fillMode: Image.PreserveAspectFit
        }

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: "BreezeOS"
            color: "#f5f9ff"
            font.pixelSize: 34
            font.weight: Font.DemiBold
        }

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.formatDateTime(new Date(), "dddd, d MMMM")
            color: "#c5d9ec"
            font.pixelSize: 15
        }
    }

    Rectangle {
        id: loginCard
        width: 410
        height: 390
        anchors.centerIn: parent
        radius: 28
        color: "#c91b2b40"
        border.width: 1
        border.color: "#65e5f3ff"

        Rectangle {
            anchors.fill: parent
            anchors.margins: 1
            radius: 27
            color: "#16ffffff"
            border.width: 1
            border.color: "#20ffffff"
        }

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 34
            spacing: 16

            Text {
                Layout.fillWidth: true
                text: "Welcome back"
                color: "#f6faff"
                font.pixelSize: 25
                font.weight: Font.DemiBold
            }

            Text {
                Layout.fillWidth: true
                text: "Sign in with your BreezeOS account"
                color: "#c0d2e6"
                font.pixelSize: 13
            }

            TextField {
                id: usernameField
                Layout.fillWidth: true
                Layout.preferredHeight: 52
                placeholderText: "Username"
                text: userModel.lastUser.length > 0 ? userModel.lastUser : "breezeos"
                color: "#ffffff"
                placeholderTextColor: "#b7c8dc"
                leftPadding: 17
                background: Rectangle {
                    radius: 14
                    color: "#38ffffff"
                    border.color: usernameField.activeFocus ? "#9bd5ff" : "#55d9eaff"
                    border.width: 1
                }
                onAccepted: passwordField.forceActiveFocus()
            }

            TextField {
                id: passwordField
                Layout.fillWidth: true
                Layout.preferredHeight: 52
                placeholderText: "Password"
                echoMode: TextInput.Password
                color: "#ffffff"
                placeholderTextColor: "#b7c8dc"
                leftPadding: 17
                background: Rectangle {
                    radius: 14
                    color: "#38ffffff"
                    border.color: passwordField.activeFocus ? "#9bd5ff" : "#55d9eaff"
                    border.width: 1
                }
                onAccepted: doLogin()
            }

            ComboBox {
                id: sessionBox
                Layout.fillWidth: true
                Layout.preferredHeight: 42
                model: sessionModel
                textRole: "name"
                currentIndex: 0
                editable: false
            }

            Button {
                Layout.fillWidth: true
                Layout.preferredHeight: 50
                text: "Sign In"
                onClicked: doLogin()
                background: Rectangle {
                    radius: 15
                    color: parent.down ? "#77bfff" : "#a8dfff"
                    border.color: "#e9f8ff"
                    border.width: 1
                }
                contentItem: Text {
                    text: parent.text
                    color: "#092039"
                    font.pixelSize: 16
                    font.weight: Font.DemiBold
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 10

                Button {
                    Layout.fillWidth: true
                    text: "Create Account"
                    onClicked: enterGuest(true)
                    background: Rectangle {
                        radius: 13
                        color: "#35ffffff"
                        border.color: "#70d9eeff"
                    }
                    contentItem: Text {
                        text: parent.text
                        color: "#f4f9ff"
                        font.pixelSize: 13
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }
                }

                Button {
                    Layout.fillWidth: true
                    text: "Guest Session"
                    onClicked: enterGuest(false)
                    background: Rectangle {
                        radius: 13
                        color: "#25ffffff"
                        border.color: "#50d9eeff"
                    }
                    contentItem: Text {
                        text: parent.text
                        color: "#e2efff"
                        font.pixelSize: 13
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }
                }
            }

            Text {
                Layout.fillWidth: true
                text: root.statusText
                color: "#d9e9f8"
                font.pixelSize: 12
                horizontalAlignment: Text.AlignHCenter
            }
        }
    }

    Row {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 28
        spacing: 24

        Text {
            text: "BreezeOS • Liquid Glass"
            color: "#b7cce0"
            font.pixelSize: 12
        }
    }

    function enterGuest(createAccount) {
        usernameField.text = "breezeguest"
        passwordField.text = ""
        root.statusText = createAccount ? "Opening secure account setup…" : "Starting temporary guest session…"
        sddm.login("breezeguest", "", sessionBox.currentIndex)
    }

    function doLogin() {
        if (usernameField.text.trim().length === 0) {
            root.statusText = "Enter your username"
            usernameField.forceActiveFocus()
            return
        }
        if (passwordField.text.length === 0) {
            root.statusText = "Enter your password"
            passwordField.forceActiveFocus()
            return
        }
        root.statusText = "Signing in…"
        sddm.login(usernameField.text.trim(), passwordField.text, sessionBox.currentIndex)
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            root.statusText = "Incorrect username or password. Try again."
            passwordField.text = ""
            passwordField.forceActiveFocus()
        }
    }

    Component.onCompleted: {
        if (usernameField.text.length > 0)
            passwordField.forceActiveFocus()
        else
            usernameField.forceActiveFocus()
    }
}
