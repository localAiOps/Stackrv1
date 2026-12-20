# STACKR Privacy Policy

**Effective date:** December 20, 2026  
**App:** STACKR (`com.builttoearn.stackr`)  
**Developer:** Local AI Ops

STACKR is a driver co-pilot for DoorDash, Grubhub, and Uber Eats. This policy describes what the app reads, where that data lives, and what it never does.

## Data stays on the device

STACKR does **not** operate a backend, analytics pipeline, advertising SDK, or cloud account. Location, mileage, trip history, offer grades, Flex block details, home pin, and settings stay in on-device storage (`stackr_*` SharedPreferences and in-memory route state). Nothing is transmitted to Local AI Ops or any other server.

The Play Store build and the sideload build both follow this on-device rule.

## What STACKR accesses

### Accessibility (offer cards)

When you enable the STACKR accessibility service, the app reads on-screen text from the DoorDash Dasher, Grubhub for Drivers, and Uber Driver apps only. It uses that text to grade pay per mile, pay per hour, corridor fit, and late-delivery risk, then shows a floating HUD.

- **Play Store build:** advisory only. STACKR never taps, accepts, or declines offers.
- **Sideload build:** can tap Accept on stacked add-on offers when you turn Auto-Accept on. Your first order is never auto-accepted, and add-on auto-accept has a 3-second cancel window.

STACKR does not read passwords, messages, contacts, or other apps.

### Location and mileage

STACKR uses precise location while you are delivering so it can count driven miles and detect arrival at a stop. Location is collected by a visible foreground service (`MileageService`) with an ongoing notification. STACKR does **not** request background location permission.

### Overlay

The floating HUD uses the “display over other apps” permission so grades remain visible over navigation and delivery apps.

### Notifications

On Android 13 and later, STACKR asks for notification permission so the mileage foreground service can show its ongoing notice.

## What STACKR does not collect

- No account, email, or phone number
- No payment card data
- No advertising ID use
- No sale or sharing of personal data
- No off-device transmission of location, mileage, trips, or offer text

Opening Navigate launches Google Maps or Waze with a maps URL. That handoff is handled by those apps under their own policies.

## Data retention and deletion

Trip and settings data remain on the phone until you clear app storage or uninstall STACKR. Because backup is disabled, uninstalling removes the local data.

## Children

STACKR is intended for adult delivery drivers and is not directed at children.

## Contact

Questions: open an issue on [github.com/localAiOps/Stackrv1](https://github.com/localAiOps/Stackrv1).

Hosted copy: [https://localaiops.github.io/Stackrv1/privacy.html](https://localaiops.github.io/Stackrv1/privacy.html)
