
[app]
title = HediFi
package.name = hedifi
package.domain = com.hedifi
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 0.1

# Все нужные библиотеки для Flask + pyjnius для WebView
requirements = python3,flask,werkzeug,jinja2,markupsafe,itsdangerous,click,blinker,pyjnius

orientation = portrait
fullscreen = 0

# Разрешения: интернет + доступ к локальному серверу http://127.0.0.1
android.permissions = INTERNET
android.uses_cleartext_traffic = True

# Стабильные версии API и NDK, которые не вызывают ошибку 38.0.0rc1
android.api = 33
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
