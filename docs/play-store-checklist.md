# STACKR Google Play Console checklist

Use this when submitting the **play** flavor App Bundle (`bundlePlayRelease`). The **sideload** APK is not for Play.

Privacy policy URL (enable GitHub Pages from the `/docs` folder first):

`https://localaiops.github.io/Stackrv1/privacy.html`

## Remaining manual steps

1. Create the Play Console app for `com.builttoearn.stackr`.
2. Enable GitHub Pages for this repository with source **Deploy from a branch**, branch `main`, folder `/docs`. Confirm the privacy URL loads.
3. Upload `app-play-release.aab` from the `main` / `workflow_dispatch` CI artifact `STACKR-Play-Release-AAB`.
4. Complete Data safety, the Accessibility declaration, content rating, target audience (18+ drivers), and store listing using the paste-ready text below.
5. Do **not** upload the sideload APK to Play. That flavor still auto-accepts when the driver turns the toggle on.

## Data safety (ready to paste)

**Does your app collect or share any of the required user data types?**  
Yes — location is accessed on device. It is **not** collected off-device and **not** shared.

**Is all of the user data collected by your app encrypted in transit?**  
Not applicable for off-device transfer: STACKR does not transmit user data off the device. Navigation handoff opens Google Maps or Waze.

**Do you provide a way for users to request that their data is deleted?**  
Yes. Users can clear app storage or uninstall STACKR. Backup is disabled.

### Location

- Approximate location: accessed on device, not collected, not shared  
- Precise location: accessed on device for mileage and arrival detection, not collected, not shared  
- Processed ephemerally: No (mileage totals persist locally until the user resets or uninstalls)  
- Required: No — the driver can turn Location off  
- Purpose: App functionality (mileage tracking)

### Personal info / Financial / Messages / Photos / Audio / Files / Calendar / Contacts / Health

Not collected.

### App activity (offer card text)

Offer card text from DoorDash, Grubhub, and Uber Driver is read through Accessibility, graded on device, and discarded after the grade. It is not stored as a raw screen dump in release builds and is not transmitted.

- Collected: No (on-device processing only)  
- Shared: No  
- Purpose: App functionality

### Device or other IDs

Not collected.

**Data is encrypted in transit:** No off-device user-data transfer.

**Users can request deletion:** Yes, via uninstall / clear storage.

## AccessibilityService declaration (ready to paste)

**Does your app use AccessibilityService?** Yes.

**Core functionality that requires AccessibilityService:**  
STACKR is a delivery-driver co-pilot. The accessibility service reads offer-card text only in DoorDash Dasher (`com.doordash.driverapp`), Grubhub for Drivers (`com.grubhub.driver`), and Uber Driver (`com.ubercab.driver`) so the app can grade payout per mile and per hour, corridor fit, and late-delivery risk, then show a floating HUD. The Play Store build is advisory-only: it does not click, accept, decline, or otherwise control those apps.

**Is this a disability-support tool?** No. It is a driver productivity tool that uses Accessibility solely to read offer cards the driver is already viewing.

**Prominent disclosure (in-app, shown before the system Accessibility screen):**  
STACKR uses Accessibility to read offer cards only in DoorDash, Grubhub, and Uber Eats so it can grade pay per mile and per hour on this device and show a floating HUD. This Play Store build never taps, accepts, or declines offers. Offer, mileage, and trip data stay on this phone and are never uploaded. It does not read passwords, messages, or other apps.

**Data handling:** Offer text is processed locally. Nothing is uploaded.

## Store listing copy (Play-safe)

**Title:** STACKR Driver Co-Pilot

**Short description:**  
Grade DoorDash, Grubhub, and Uber Eats offers on your route. HUD advice, mileage, on-device only.

**Full description:**  
STACKR is an on-device co-pilot for multi-app delivery drivers.

See a floating HUD grade when a DoorDash, Grubhub, or Uber Eats offer appears. STACKR reads the offer card, estimates pay per mile and per hour, checks whether the drop-off stays on your current corridor, and warns when a stack would risk a late delivery.

This Play Store version is advisory only. You accept or skip every offer yourself in the delivery app. STACKR does not tap, auto-accept, or auto-decline.

Mileage tracking runs in a visible foreground notification while you deliver. Location, trips, and offer grades stay on your phone. STACKR has no account and no cloud sync.

You need:
- Accessibility permission, used only to read offer cards in the three driver apps
- Display-over-other-apps permission for the HUD
- Location permission for mileage
- Notification permission on Android 13+ so the mileage notice can appear

Privacy policy: https://localaiops.github.io/Stackrv1/privacy.html

**Do not use in the Play listing:** auto-accept, auto-tap, bot, hands-free accept, or “accepts offers for you.”

## Permission justifications

| Permission | Why Play needs it |
| --- | --- |
| AccessibilityService | Read offer cards in the three driver apps for on-device grading |
| SYSTEM_ALERT_WINDOW | Floating HUD over navigation / delivery apps |
| ACCESS_FINE_LOCATION / ACCESS_COARSE_LOCATION | Mileage and arrival while the foreground service is running |
| FOREGROUND_SERVICE + FOREGROUND_SERVICE_LOCATION | Visible mileage tracking |
| POST_NOTIFICATIONS | Show the mileage foreground notification on Android 13+ |

Not requested: `ACCESS_BACKGROUND_LOCATION`, `INTERNET`.
