[app]
title = Heaven3D HQ FPS Arena
package.name = heaven3dhqfps
package.domain = org.operationsteeltide
source.dir = .
source.include_exts = py,txt,java,json,heaven3d,npz,glb,gltf,bin,png,jpg,jpeg,wav,ogg,mp3,ttf,otf,vert,frag,glsl,md,csv
version = 1.0
requirements = python3,pygame,moderngl,pyglm,numpy,pyjnius
orientation = landscape
fullscreen = 1
android.api = 35
android.minapi = 26
android.ndk = 27c
android.archs = arm64-v8a
android.sdk_path = /usr/local/lib/android/sdk
android.skip_update = True
android.accept_sdk_license = True
p4a.branch = develop

[buildozer]
log_level = 2
warn_on_root = 1
