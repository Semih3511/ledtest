[app]
title = LED Test
package.name = ledtest
package.domain = org.example
source.dir = .
source.include_exts = py
version = 0.1
requirements = python3,kivy,pyjnius
android.permissions = WAKE_LOCK
orientation = portrait
android.accept_sdk_license = True
android.archs = arm64-v8a, armeabi-v7a

[buildozer]
log_level = 2
