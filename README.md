# STACKR

On-device Android co-pilot for DoorDash, Grubhub, and Uber Eats. STACKR grades offer cards, shows a floating HUD, tracks driven miles, and keeps route state on the phone.

The Android project is generated at build time by `generate_stackr.py`. GitHub Actions runs that generator, then Gradle.

## Two builds

| Flavor | Artifact | Behavior |
| --- | --- | --- |
| `play` | App Bundle (`bundlePlayRelease`) | **Play Store, advisory-only.** HUD overlay, offer grading, mileage tracking, and read-only offer-card parsing. No automated taps, no auto-accept. |
| `sideload` | APK (`assembleSideloadRelease`) | Direct install. Same grading and HUD, plus optional Auto-Accept for stacked add-on offers (3-second cancel window, first order never auto-accepted). |

Install only one flavor at a time if you use the same application id. The Play build hides the Auto-Accept switch and never calls `AccessibilityNodeInfo.ACTION_CLICK`.

## Privacy

Location, mileage, trips, and offer grades stay on the device. There is no STACKR backend.

- Policy: [PRIVACY.md](PRIVACY.md)
- Hosted page (after GitHub Pages is enabled from `/docs`): https://localaiops.github.io/Stackrv1/privacy.html
- Play Console paste sheet: [docs/play-store-checklist.md](docs/play-store-checklist.md)

## Build

```bash
python3 generate_stackr.py
gradle assemblePlayDebug assembleSideloadDebug
# Play upload:
gradle bundlePlayRelease
# Direct APK:
gradle assembleSideloadRelease
```

CI builds debug APKs on pull requests (no signing secrets required) and, on `main` / `workflow_dispatch`, the Play release App Bundle plus the sideload release APK.

## Version

`versionCode` 17 · `versionName` 2.4.1-uber-fix · `targetSdk` 36
