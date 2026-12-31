# EVERMORE Android preview

This project builds a **debug-preview APK** of the existing EVERMORE companion using Capacitor.

## What it includes

- The full static Kaevoryn Studios website is bundled as local app assets so companion links and relative assets continue to work.
- The app opens directly into `evermore-companion-preview.html`.
- The Android package ID is `com.kaevorystudios.evermore`.
- The companion's existing browser-local journal, profile and family-circle data remain local to the app's WebView storage.

## Build

Run the **EVERMORE Android preview APK** workflow manually from GitHub Actions, or let it run on a pull request that changes the app shell. Download the `evermore-android-debug-apk` artifact from a successful workflow run.

## Important limits

- This is a debug APK for testing, not a signed production release and not Play Store-ready.
- No signing keystore, release credentials, paid build service, cloud account system or sync service is created.
- Existing local journal data in Chrome does not automatically transfer into the Android app. Export a journal backup in the browser and restore it inside the app if you want to move those entries.
- The app's existing localStorage data is stored separately on each device/app installation. It is not encrypted or synchronized by this preview shell.
- Uninstalling the app or clearing its storage may remove its local data. Export backups regularly.
