[app]
title = ماشین حساب جدید
package.name = mohasebejadid
package.domain = org.example
source.dir = .
source.include_exts = py,png,jpg,kv,json,ttf
version = 1.0.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0
icon.filename = %(source.dir)s/icon.png

# Before release, replace org.example with a unique domain/package namespace
# that you control. Keep the same package name for all future updates.
android.api = 35
android.minapi = 23
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
