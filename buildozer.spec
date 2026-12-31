[app]
title = ASCENSION Wild Realm
package.name = ascensionwildrealm
package.domain = org.openai
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3,kivy
orientation = landscape
fullscreen = 1
android.permissions = VIBRATE
android.api = 33
android.minapi = 23
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.sdk_path =
android.ndk = 25b
android.build_tools_version = 33.0.2
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
