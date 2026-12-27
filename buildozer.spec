[app]
title = File Sorter Mobile
package.name = filesorter
package.domain = org.example
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 0.1
requirements = python3,kivy
orientation = portrait
fullscreen = 0

android.permissions = READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE
android.api = 30
android.minapi = 24
android.ndk = 23b
android.archs = arm64-v8a, armeabi-v7a
android.build_tools_version = 30.0.3
android.allow_backup = True
android.skip_update = True

[buildozer]
log_level = 2
warn_on_root = 1
