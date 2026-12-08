[app]
title = MARCHÉ FACILE
package.name = marchefacile
package.domain = org.marchefacile
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas
version = 1.0.0
requirements = python3,kivy==2.3.0,requests,urllib3,idna,charset-normalizer,certifi
orientation = portrait
fullscreen = 0

[android]
android.api = 34
android.minapi = 23
android.permissions = INTERNET,READ_EXTERNAL_STORAGE,READ_MEDIA_IMAGES
android.archs = arm64-v8a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
