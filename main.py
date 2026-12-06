name: Build HediFi Flet APK

on:
  push:
    branches: [ "**" ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up JDK 17
        uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: "17"

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install Flet
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt

      - name: Build APK
        run: |
          flet build apk --project hedifi --product "HediFi" --yes || {
            FLUTTER_BIN=$(find "$HOME" -path "*/bin/flutter" -type f 2>/dev/null | head -n 1)
            if [ -n "$FLUTTER_BIN" ]; then
              yes | "$FLUTTER_BIN" doctor --android-licenses || true
              flet build apk --project hedifi --product "HediFi" --yes
            else
              exit 1
            fi
          }

      - name: Upload APK artifact
        uses: actions/upload-artifact@v4
        with:
          name: hedifi-apk
          path: build/apk/*.apk
