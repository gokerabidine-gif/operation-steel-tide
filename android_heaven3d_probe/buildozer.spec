[app]
title = Heaven3D Android Probe
package.name = heaven3dprobe
package.domain = org.operationsteeltide
source.dir = .
source.include_exts = py,txt
version = 0.1
requirements = python3,pygame,moderngl,numpy,pyglm
orientation = landscape
fullscreen = 1

[buildozer]
log_level = 2
warn_on_root = 1

[app]
android.api = 35
android.minapi = 26
android.ndk = 27c
android.archs = arm64-v8a
android.accept_sdk_license = True
p4a.branch = develop
