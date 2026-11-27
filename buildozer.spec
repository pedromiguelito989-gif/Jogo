[app]
title = Neon Subway
package.name = neonsubway
package.domain = org.example
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1

[android]
android.archs = arm64-v8a
android.minapi = 23
android.accept_sdk_license = True
