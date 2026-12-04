[app]
title = Heaven3D Startup Diagnostic
package.name = heaven3dglprobe
package.domain = org.operationsteeltide
source.dir = .
source.include_exts = py,txt,java
version = 0.5
requirements = python3,pygame,moderngl,pyglm,numpy,pyjnius
orientation = landscape
fullscreen = 1
android.api = 35
android.minapi = 26
android.ndk = 27c
android.archs = arm64-v8a
android.accept_sdk_license = True
android.add_src = src
android.activity_class_name = org.operationsteeltide.DiagnosticActivity
p4a.branch = develop

[buildozer]
log_level = 2
warn_on_root = 1
