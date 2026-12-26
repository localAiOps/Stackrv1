import os

dirs = [
    "app/src/main/java/com/builttoearn/stackr",
    "app/src/main/res/drawable",
    "app/src/main/res/layout",
    "app/src/main/res/values",
    "app/src/main/res/xml",
    "app/src/main/res/mipmap-mdpi",
    "app/src/main/res/mipmap-hdpi",
    "app/src/main/res/mipmap-xhdpi",
    "app/src/main/res/mipmap-xxhdpi",
    "app/src/main/res/mipmap-xxxhdpi",
    "app/src/main/res/mipmap-anydpi-v26",
    "app/src/play/res/values",
    "app/src/play/res/xml",
    "app/src/sideload/res/values",
    "app/src/sideload/res/xml",
    "app/src/test/java/com/builttoearn/stackr",
]
for d in dirs:
   os.makedirs(d, exist_ok=True)

files = {}

files["settings.gradle.kts"] = '''pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        maven { url = uri("https://maven-central.storage-download.googleapis.com/maven2") }
        mavenCentral()
    }
}
rootProject.name = "STACKR"
include(":app")
'''

files["build.gradle.kts"] = '''plugins {
    id("com.android.application") version "8.13.2" apply false
    id("org.jetbrains.kotlin.android") version "2.0.21" apply false
}
'''

files["gradle.properties"] = '''org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
kotlin.code.style=official
'''

files["app/build.gradle.kts"] = '''plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.builttoearn.stackr"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.builttoearn.stackr"
        minSdk = 26
        targetSdk = 36
        versionCode = 17
        versionName = "2.4.1-uber-fix"
    }

    flavorDimensions += "distribution"
    productFlavors {
        create("play") {
            dimension = "distribution"
            buildConfigField("boolean", "PLAY_ADVISORY_ONLY", "true")
        }
        create("sideload") {
            dimension = "distribution"
            buildConfigField("boolean", "PLAY_ADVISORY_ONLY", "false")
        }
    }

    signingConfigs {
        create("release") {
            val keystore = file("release.keystore")
            if (keystore.exists()) {
                storeFile = keystore
                storePassword = System.getenv("KEYSTORE_PASSWORD") ?: ""
                keyAlias = System.getenv("KEY_ALIAS") ?: ""
                keyPassword = System.getenv("KEY_PASSWORD") ?: ""
            }
        }
    }

    buildTypes {
        release {
            val keystore = file("release.keystore")
            if (keystore.exists()) {
                signingConfig = signingConfigs.getByName("release")
            }
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
        debug {
            isMinifyEnabled = false
            isShrinkResources = false
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
    buildFeatures {
        buildConfig = true
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("com.google.android.material:material:1.12.0")
    implementation("com.google.android.gms:play-services-location:21.3.0")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.6")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.8.1")
    testImplementation("junit:junit:4.13.2")
}
'''

files["app/proguard-rules.pro"] = '''# Manifest-registered components. AGP already keeps these, but the
# explicit rules survive library consumer-rule drift.
-keep class com.builttoearn.stackr.MainActivity { *; }
-keep class com.builttoearn.stackr.MapActivity { *; }
-keep class com.builttoearn.stackr.StackrAccessibilityService { *; }
-keep class com.builttoearn.stackr.MileageService { *; }

# Flavor flag read from Kotlin at runtime.
-keep class com.builttoearn.stackr.BuildConfig { *; }

# Overlay inflation and HUD view binding.
-keepclassmembers class com.builttoearn.stackr.StackrOverlayManager { *; }

# Play Services Location (FusedLocationProviderClient).
-keep class com.google.android.gms.location.** { *; }
-dontwarn com.google.android.gms.**
-dontwarn com.google.android.gms.common.**

# Kotlin coroutines used by StackrEvents / lifecycleScope.
-keepnames class kotlinx.coroutines.internal.MainDispatcherFactory {}
-keepnames class kotlinx.coroutines.CoroutineExceptionHandler {}
-keepclassmembers class kotlinx.coroutines.** {
    volatile <fields>;
}

-keepattributes *Annotation*, InnerClasses, Signature, EnclosingMethod, RuntimeVisibleAnnotations
'''

files["app/src/main/AndroidManifest.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
    <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />
    <uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_LOCATION" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <queries>
        <package android:name="com.waze" />
        <package android:name="com.google.android.apps.maps" />
        <package android:name="com.doordash.driverapp" />
        <package android:name="com.grubhub.driver" />
        <package android:name="com.ubercab.driver" />
    </queries>
    <application
        android:allowBackup="false"
        android:label="@string/app_name"
        android:icon="@mipmap/ic_launcher"
        android:roundIcon="@mipmap/ic_launcher_round"
        android:supportsRtl="true"
        android:theme="@style/Theme.Stackr">
        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:windowSoftInputMode="adjustResize"
            android:screenOrientation="portrait">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
        <activity
            android:name=".MapActivity"
            android:exported="false"
            android:windowSoftInputMode="adjustResize"
            android:screenOrientation="portrait" />
        <service
            android:name=".StackrAccessibilityService"
            android:permission="android.permission.BIND_ACCESSIBILITY_SERVICE"
            android:exported="true">
            <intent-filter>
                <action android:name="android.accessibilityservice.AccessibilityService" />
            </intent-filter>
            <meta-data
                android:name="android.accessibilityservice"
                android:resource="@xml/accessibility_service_config" />
        </service>
        <service
            android:name=".MileageService"
            android:exported="false"
            android:foregroundServiceType="location" />
    </application>
</manifest>
'''

files["app/src/main/res/xml/accessibility_service_config.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<accessibility-service xmlns:android="http://schemas.android.com/apk/res/android"
    android:accessibilityEventTypes="typeWindowStateChanged|typeWindowContentChanged|typeWindowsChanged"
    android:accessibilityFlags="flagRetrieveInteractiveWindows|flagIncludeNotImportantViews|flagReportViewIds"
    android:packageNames="com.doordash.driverapp,com.grubhub.driver,com.ubercab.driver"
    android:accessibilityFeedbackType="feedbackSpoken"
    android:notificationTimeout="150"
    android:canRetrieveWindowContent="true"
    android:description="@string/accessibility_service_description" />
'''

files["app/src/play/res/xml/accessibility_service_config.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<accessibility-service xmlns:android="http://schemas.android.com/apk/res/android"
    android:accessibilityEventTypes="typeWindowStateChanged|typeWindowContentChanged|typeWindowsChanged"
    android:accessibilityFlags="flagRetrieveInteractiveWindows|flagIncludeNotImportantViews|flagReportViewIds"
    android:packageNames="com.doordash.driverapp,com.grubhub.driver,com.ubercab.driver"
    android:accessibilityFeedbackType="feedbackSpoken"
    android:notificationTimeout="150"
    android:canRetrieveWindowContent="true"
    android:description="@string/accessibility_service_description" />
'''

files["app/src/sideload/res/xml/accessibility_service_config.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<accessibility-service xmlns:android="http://schemas.android.com/apk/res/android"
    android:accessibilityEventTypes="typeWindowStateChanged|typeWindowContentChanged|typeWindowsChanged"
    android:accessibilityFlags="flagRetrieveInteractiveWindows|flagIncludeNotImportantViews|flagReportViewIds"
    android:packageNames="com.doordash.driverapp,com.grubhub.driver,com.ubercab.driver"
    android:accessibilityFeedbackType="feedbackSpoken"
    android:notificationTimeout="150"
    android:canRetrieveWindowContent="true"
    android:description="@string/accessibility_service_description" />
'''

files["app/src/main/res/values/strings.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">STACKR</string>
    <string name="accessibility_service_description">Reads incoming DoorDash, GrubHub, and Uber Eats offer cards on this device, displays the floating Co-Pilot HUD overlay, evaluates live corridor stacking, tracks driven miles while a visible mileage notification is showing, and speaks route updates. Offer, mileage, and trip data stay on this phone.</string>
    <string name="privacy_policy_url">https://localaiops.github.io/Stackrv1/privacy.html</string>
    <string name="privacy_policy_label">Privacy policy</string>
</resources>
'''

files["app/src/play/res/values/strings.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">STACKR</string>
    <string name="accessibility_service_description">Reads DoorDash, GrubHub, and Uber Eats offer cards so STACKR can grade pay per mile and per hour on this device and show a floating HUD. This Play Store build never taps, accepts, or declines offers. Offer text is parsed locally and is not uploaded. Mileage uses on-device location while a visible tracking notification is showing.</string>
</resources>
'''

files["app/src/sideload/res/values/strings.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">STACKR Sideload</string>
    <string name="accessibility_service_description">Reads incoming DoorDash, GrubHub, and Uber Eats offer cards, displays the floating Co-Pilot HUD overlay, evaluates live corridor stacking across three apps at once and SLA deadlines, guards your acceptance rate, and can auto-accept profitable stacked add-on offers when you turn Auto-Accept on. Tracks real driven miles, routes remaining stops in Google Maps, and speaks arrival and route updates. Offer, mileage, and trip data stay on this phone.</string>
</resources>
'''

files["app/src/main/res/values/themes.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="Theme.Stackr" parent="Theme.Material3.Dark.NoActionBar">
        <item name="android:windowBackground">#070A11</item>
        <item name="colorPrimary">#19C37D</item>
        <item name="colorSecondary">#2F5AFF</item>
    </style>
</resources>
'''

files["app/src/main/res/drawable/bg_pill.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#EE0F1520" />
    <corners android:radius="24dp" />
    <stroke android:width="1.5dp" android:color="#2A3A56" />
</shape>
'''

files["app/src/main/res/drawable/bg_flash_stack.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#F50D231B" />
    <corners android:radius="18dp" />
    <stroke android:width="2dp" android:color="#19C37D" />
</shape>
'''

files["app/src/main/res/drawable/bg_flash_skip.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <!-- v2.3.3 (fix 7): semi-transparent dark instead of near-opaque
         black — the old #F5261115 blanket was way too intrusive
         over the navigation map. Green STACK bg untouched. -->
    <solid android:color="#B31A1216" />
    <corners android:radius="18dp" />
    <stroke android:width="2dp" android:color="#FF4D4F" />
</shape>
'''

files["app/src/main/res/drawable/bg_cancel_btn.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#FF4D4F" />
    <corners android:radius="12dp" />
</shape>
'''

files["app/src/main/res/layout/overlay_hud.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="wrap_content"
    android:layout_height="wrap_content"
    android:gravity="center_horizontal"
    android:orientation="vertical">
    <!-- v2.3.6 (pill fix): the overlay root is a vertical stack
         now, not a FrameLayout — pill on top, flash below, never
         overlapping. The pill is a fixed-height single-line bar
         (40dp); it can never render as a tall empty oval, and
         refreshPill() hides it entirely when it has no content. -->
    <LinearLayout
        android:id="@+id/pillContainer"
        android:layout_width="wrap_content"
        android:layout_height="40dp"
        android:layout_gravity="center_horizontal"
        android:background="@drawable/bg_pill"
        android:gravity="center_vertical"
        android:orientation="horizontal"
        android:paddingStart="13dp"
        android:paddingEnd="14dp">
        <TextView
            android:id="@+id/overlayDot"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="●"
            android:textColor="#19C37D"
            android:textSize="12sp"
            android:layout_marginEnd="6dp" />
        <TextView
            android:id="@+id/overlayPillTitle"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:ellipsize="end"
            android:maxLines="1"
            android:text="STACKR • AUTO"
            android:textColor="#FFFFFF"
            android:textSize="12sp"
            android:textStyle="bold" />
        <TextView
            android:id="@+id/overlayPillSub"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:ellipsize="end"
            android:maxLines="1"
            android:text="$1.75/m • $35/h"
            android:textColor="#9FB0C8"
            android:textSize="11.5sp"
            android:layout_marginStart="8dp" />
    </LinearLayout>
    <LinearLayout
        android:id="@+id/flashContainer"
        android:layout_width="316dp"
        android:layout_height="wrap_content"
        android:layout_gravity="center_horizontal"
        android:background="@drawable/bg_flash_stack"
        android:orientation="vertical"
        android:padding="14dp"
        android:visibility="gone">
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:gravity="center_vertical"
            android:orientation="horizontal">
            <TextView
                android:id="@+id/flashTitle"
                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_weight="1"
                android:text="STACK • +$8.50"
                android:textColor="#19C37D"
                android:textSize="17sp"
                android:textStyle="bold" />
            <TextView
                android:id="@+id/flashBadge"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:text="ON-CORRIDOR"
                android:textColor="#E8EEF8"
                android:textSize="10sp"
                android:textStyle="bold" />
            <TextView
                android:id="@+id/flashGuardBadge"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginStart="6dp"
                android:text="RATE GUARD"
                android:textColor="#FFCC4D"
                android:textSize="10sp"
                android:textStyle="bold"
                android:visibility="gone" />
        </LinearLayout>
        <TextView
            android:id="@+id/flashReason"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="4dp"
            android:text="+0.3 mi • $28.67/marg mi • 8m SLA cushion"
            android:textColor="#E8EEF8"
            android:textSize="12.5sp" />
        <TextView
            android:id="@+id/flashNextStop"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="3dp"
            android:text="Next: PICKUP Clintonville"
            android:textColor="#9FB0C8"
            android:textSize="11.5sp" />
        <TextView
            android:id="@+id/flashHint"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="6dp"
            android:gravity="center"
            android:text="Tap card to ACCEPT • Hold card to SKIP"
            android:textColor="#9FB0C8"
            android:textSize="10.5sp" />
        <TextView
            android:id="@+id/btnFlashNavigate"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="8dp"
            android:background="#1E2633"
            android:paddingStart="12dp"
            android:paddingTop="8dp"
            android:paddingEnd="12dp"
            android:paddingBottom="8dp"
            android:gravity="center"
            android:text="NAVIGATE WITH GOOGLE MAPS →"
            android:textColor="#19C37D"
            android:textSize="12sp"
            android:textStyle="bold" />
        <LinearLayout
            android:id="@+id/flashActionRow"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="10dp"
            android:gravity="center_vertical"
            android:orientation="horizontal">
            <TextView
                android:id="@+id/flashCountdown"
                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_weight="1"
                android:text="Auto-accepting in 3s..."
                android:textColor="#19C37D"
                android:textSize="12sp"
                android:textStyle="bold" />
            <TextView
                android:id="@+id/btnFlashCancel"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:background="@drawable/bg_cancel_btn"
                android:paddingStart="14dp"
                android:paddingTop="7dp"
                android:paddingEnd="14dp"
                android:paddingBottom="7dp"
                android:text="CANCEL"
                android:textColor="#FFFFFF"
                android:textSize="11.5sp"
                android:textStyle="bold" />
        </LinearLayout>
    </LinearLayout>
</LinearLayout>
'''

files["app/src/main/res/layout/activity_main.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<ScrollView xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/rootScroll"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="#070A11"
    android:clipToPadding="false"
    android:padding="16dp">
    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="vertical">
        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="STACKR."
            android:textColor="#FFFFFF"
            android:textSize="30sp"
            android:textStyle="bold"
            android:layout_marginBottom="14dp" />
        <!-- v2.3.6: Settings screen — START DELIVERING opens the
             separate Map screen. No hamburger menu anywhere. -->
        <Button
            android:id="@+id/btnStartDelivering"
            android:layout_width="match_parent"
            android:layout_height="56dp"
            android:layout_marginBottom="12dp"
            android:backgroundTint="#19C37D"
            android:text="▶ START DELIVERING"
            android:textColor="#05110C"
            android:textSize="16sp"
            android:textStyle="bold" />
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:background="#0F1520"
            android:orientation="vertical"
            android:padding="14dp"
            android:layout_marginBottom="12dp">
            <TextView
                android:id="@+id/statusBadge"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:text="○ SCREEN AGENT OFF"
                android:textColor="#FF4D4F"
                android:textSize="12.5sp"
                android:textStyle="bold" />
            <TextView
                android:id="@+id/overlayBadge"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:text="○ OVERLAY PERMISSION NEEDED"
                android:textColor="#FFCC4D"
                android:textSize="12.5sp"
                android:textStyle="bold"
                android:layout_marginTop="4dp" />
            <TextView
                android:id="@+id/lastEventText"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="Waiting for incoming offer behind Waze..."
                android:textColor="#E8EEF8"
                android:textSize="13sp"
                android:layout_marginTop="8dp" />
            <TextView
                android:id="@+id/acceptRateText"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="Accept rate — no offers tracked yet • Guard off"
                android:textColor="#FFCC4D"
                android:textSize="12.5sp"
                android:textStyle="bold"
                android:layout_marginTop="6dp" />
            <Button
                android:id="@+id/btnEnableOverlay"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:minHeight="52dp"
                android:textSize="13sp"
                android:maxLines="2"
                android:paddingStart="8dp"
                android:paddingEnd="8dp"
                android:paddingTop="10dp"
                android:paddingBottom="10dp"
                android:layout_marginTop="10dp"
                android:backgroundTint="#2F5AFF"
                android:text="1. GRANT FLOATING OVERLAY PERMISSION"
                android:textColor="#FFFFFF"
                android:textStyle="bold" />
            <Button
                android:id="@+id/btnEnableAccessibility"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:minHeight="52dp"
                android:textSize="13sp"
                android:maxLines="2"
                android:paddingStart="8dp"
                android:paddingEnd="8dp"
                android:paddingTop="10dp"
                android:paddingBottom="10dp"
                android:layout_marginTop="8dp"
                android:backgroundTint="#19C37D"
                android:text="2. ENABLE BACKGROUND SCREEN AGENT"
                android:textColor="#05110C"
                android:textStyle="bold" />
        </LinearLayout>
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:background="#0F1520"
            android:orientation="vertical"
            android:padding="14dp"
            android:layout_marginBottom="12dp">
            <Switch
                android:id="@+id/switchOverlay"
                android:layout_width="match_parent"
                android:layout_height="42dp"
                android:text="Show Floating Pill Over Waze"
                android:textColor="#E8EEF8"
                android:textStyle="bold" />
            <Switch
                android:id="@+id/switchAutoAccept"
                android:layout_width="match_parent"
                android:layout_height="42dp"
                android:text="Auto-Accept STACK Offers (3s Cancel Window)"
                android:textColor="#E8EEF8"
                android:textStyle="bold" />
            <Switch
                android:id="@+id/switchWaze"
                android:layout_width="match_parent"
                android:layout_height="42dp"
                android:text="Auto-Send Route to Maps"
                android:textColor="#E8EEF8"
                android:textStyle="bold" />
            <Switch
                android:id="@+id/switchDeadhead"
                android:layout_width="match_parent"
                android:layout_height="42dp"
                android:text="Include Deadhead Return (Anchor)"
                android:textColor="#E8EEF8"
                android:textStyle="bold" />
            <Switch
                android:id="@+id/switchLocation"
                android:layout_width="match_parent"
                android:layout_height="42dp"
                android:text="Location On — Mileage Tracking"
                android:textColor="#E8EEF8"
                android:textStyle="bold" />
        </LinearLayout>
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:background="#0F1520"
            android:orientation="vertical"
            android:padding="14dp"
            android:layout_marginBottom="12dp">
            <TextView
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="STACKR LIMITS \u2014 drag to adjust"
                android:textColor="#19C37D"
                android:textSize="13sp"
                android:textStyle="bold" />
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="8dp"
                android:orientation="horizontal">
                <TextView
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:text="Area gap (mi)"
                    android:textColor="#E8EEF8"
                    android:textSize="12sp" />
                <TextView
                    android:id="@+id/valAreaGap"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="10 mi"
                    android:textColor="#19C37D"
                    android:textSize="12sp"
                    android:textStyle="bold" />
            </LinearLayout>
            <SeekBar
                android:id="@+id/seekAreaGap"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:max="20" />
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="8dp"
                android:orientation="horizontal">
                <TextView
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:text="Max detour (min)"
                    android:textColor="#E8EEF8"
                    android:textSize="12sp" />
                <TextView
                    android:id="@+id/valDetourMins"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="15 min"
                    android:textColor="#19C37D"
                    android:textSize="12sp"
                    android:textStyle="bold" />
            </LinearLayout>
            <SeekBar
                android:id="@+id/seekDetourMins"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:max="30" />
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="8dp"
                android:orientation="horizontal">
                <TextView
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:text="Max detour (mi)"
                    android:textColor="#E8EEF8"
                    android:textSize="12sp" />
                <TextView
                    android:id="@+id/valDetourMiles"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="8 mi"
                    android:textColor="#19C37D"
                    android:textSize="12sp"
                    android:textStyle="bold" />
            </LinearLayout>
            <SeekBar
                android:id="@+id/seekDetourMiles"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:max="20" />
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="8dp"
                android:orientation="horizontal">
                <TextView
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:text="Anchor floor ($/mi)"
                    android:textColor="#E8EEF8"
                    android:textSize="12sp" />
                <TextView
                    android:id="@+id/valAnchorMile"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="$1.55/mi"
                    android:textColor="#19C37D"
                    android:textSize="12sp"
                    android:textStyle="bold" />
            </LinearLayout>
            <SeekBar
                android:id="@+id/seekAnchorMile"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:max="50" />
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="8dp"
                android:orientation="horizontal">
                <TextView
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:text="Anchor floor ($/hr)"
                    android:textColor="#E8EEF8"
                    android:textSize="12sp" />
                <TextView
                    android:id="@+id/valAnchorHour"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="$33/hr"
                    android:textColor="#19C37D"
                    android:textSize="12sp"
                    android:textStyle="bold" />
            </LinearLayout>
            <SeekBar
                android:id="@+id/seekAnchorHour"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:max="50" />
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="8dp"
                android:orientation="horizontal">
                <TextView
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:text="Add-on floor ($/mi)"
                    android:textColor="#E8EEF8"
                    android:textSize="12sp" />
                <TextView
                    android:id="@+id/valMargMile"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="$2.00/mi"
                    android:textColor="#19C37D"
                    android:textSize="12sp"
                    android:textStyle="bold" />
            </LinearLayout>
            <SeekBar
                android:id="@+id/seekMargMile"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:max="70" />
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="8dp"
                android:orientation="horizontal">
                <TextView
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:text="Add-on floor ($/hr)"
                    android:textColor="#E8EEF8"
                    android:textSize="12sp" />
                <TextView
                    android:id="@+id/valMargHour"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="$38/hr"
                    android:textColor="#19C37D"
                    android:textSize="12sp"
                    android:textStyle="bold" />
            </LinearLayout>
            <SeekBar
                android:id="@+id/seekMargHour"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:max="60" />
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="8dp"
                android:orientation="horizontal">
                <TextView
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:text="Late-delivery cushion (min)"
                    android:textColor="#E8EEF8"
                    android:textSize="12sp" />
                <TextView
                    android:id="@+id/valSlaBuffer"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="5 min"
                    android:textColor="#19C37D"
                    android:textSize="12sp"
                    android:textStyle="bold" />
            </LinearLayout>
            <SeekBar
                android:id="@+id/seekSlaBuffer"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:max="15" />
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="8dp"
                android:orientation="horizontal">
                <TextView
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:text="Accept-rate guard (%)"
                    android:textColor="#E8EEF8"
                    android:textSize="12sp" />
                <TextView
                    android:id="@+id/valGuardThreshold"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="50%"
                    android:textColor="#19C37D"
                    android:textSize="12sp"
                    android:textStyle="bold" />
            </LinearLayout>
            <SeekBar
                android:id="@+id/seekGuardThreshold"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:max="100" />
            <!-- v2.3.6: plain-language guard caption — the % was
                 confusing. Guard default stays 50%; behavior
                 unchanged (floors loosen $0.20/mi + $3/hr when the
                 accept rate falls below it). -->
            <TextView
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="4dp"
                android:text="When you accept fewer than this % of offers, your $/mi and $/hr floors loosen so more orders come through."
                android:textColor="#9FB0C8"
                android:textSize="11.5sp" />
        </LinearLayout>
        <!-- v2.3.6: route view moved to the separate Map screen
             (activity_map.xml / MapActivity). Settings keeps
             sliders, permissions, Flex setup and About only. -->
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:background="#0F1520"
            android:orientation="vertical"
            android:padding="14dp"
            android:layout_marginBottom="12dp">
            <TextView
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="AMAZON FLEX — ENTER YOUR BLOCK BY HAND"
                android:textColor="#19C37D"
                android:textSize="13sp"
                android:textStyle="bold" />
            <TextView
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="Flex blocks are picked in the Flex app — STACKR does not read it. Enter the block here and STACKR stacks DoorDash / GrubHub / Uber Eats offers around it. It never accepts or declines Flex."
                android:textColor="#BCD0EA"
                android:textSize="11.5sp"
                android:layout_marginTop="4dp" />
            <TextView
                android:id="@+id/flexStatusText"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="No Flex block entered."
                android:textColor="#FFFFFF"
                android:textSize="12.5sp"
                android:textStyle="bold"
                android:layout_marginTop="8dp" />
            <EditText
                android:id="@+id/etFlexStation"
                android:layout_width="match_parent"
                android:layout_height="44dp"
                android:layout_marginTop="8dp"
                android:background="#1E2633"
                android:hint="Station — e.g. Lockbourne VOH3"
                android:textColor="#FFFFFF"
                android:textColorHint="#7A8AA5"
                android:textSize="13sp" />
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:orientation="horizontal"
                android:layout_marginTop="8dp">
                <Button
                    android:id="@+id/btnFlexVOH3"
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:minHeight="44dp"
                    android:layout_weight="1"
                    android:layout_marginEnd="4dp"
                    android:backgroundTint="#1E2633"
                    android:text="LOCKBOURNE VOH3"
                    android:textColor="#FFFFFF"
                    android:textSize="11sp"
                    android:maxLines="2"
                    android:paddingStart="6dp"
                    android:paddingEnd="6dp"
                    android:paddingTop="8dp"
                    android:paddingBottom="8dp" />
                <Button
                    android:id="@+id/btnFlexUOH4"
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:minHeight="44dp"
                    android:layout_weight="1"
                    android:layout_marginStart="4dp"
                    android:layout_marginEnd="4dp"
                    android:backgroundTint="#1E2633"
                    android:text="COLUMBUS UOH4"
                    android:textColor="#FFFFFF"
                    android:textSize="11sp"
                    android:maxLines="2"
                    android:paddingStart="6dp"
                    android:paddingEnd="6dp"
                    android:paddingTop="8dp"
                    android:paddingBottom="8dp" />
                <Button
                    android:id="@+id/btnFlexStationHere"
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:minHeight="44dp"
                    android:layout_weight="1"
                    android:layout_marginStart="4dp"
                    android:backgroundTint="#1E2633"
                    android:text="SET STATION HERE"
                    android:textColor="#FFFFFF"
                    android:textSize="11sp"
                    android:maxLines="2"
                    android:paddingStart="6dp"
                    android:paddingEnd="6dp"
                    android:paddingTop="8dp"
                    android:paddingBottom="8dp" />
            </LinearLayout>
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:orientation="horizontal"
                android:layout_marginTop="8dp">
                <EditText
                    android:id="@+id/etFlexStart"
                    android:layout_width="0dp"
                    android:layout_height="44dp"
                    android:layout_weight="1"
                    android:layout_marginEnd="4dp"
                    android:background="#1E2633"
                    android:hint="Start — 2:15 PM"
                    android:textColor="#FFFFFF"
                    android:textColorHint="#7A8AA5"
                    android:textSize="13sp" />
                <EditText
                    android:id="@+id/etFlexEnd"
                    android:layout_width="0dp"
                    android:layout_height="44dp"
                    android:layout_weight="1"
                    android:layout_marginStart="4dp"
                    android:background="#1E2633"
                    android:hint="End — 5:15 PM"
                    android:textColor="#FFFFFF"
                    android:textColorHint="#7A8AA5"
                    android:textSize="13sp" />
                <EditText
                    android:id="@+id/etFlexPay"
                    android:layout_width="0dp"
                    android:layout_height="44dp"
                    android:layout_weight="1"
                    android:layout_marginStart="4dp"
                    android:background="#1E2633"
                    android:hint="Pay $"
                    android:inputType="numberDecimal"
                    android:textColor="#FFFFFF"
                    android:textColorHint="#7A8AA5"
                    android:textSize="13sp" />
            </LinearLayout>
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:orientation="horizontal"
                android:layout_marginTop="8dp">
                <Button
                    android:id="@+id/btnStartFlex"
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:minHeight="44dp"
                    android:textSize="11.5sp"
                    android:maxLines="2"
                    android:paddingStart="6dp"
                    android:paddingEnd="6dp"
                    android:paddingTop="8dp"
                    android:paddingBottom="8dp"
                    android:layout_weight="1"
                    android:layout_marginEnd="4dp"
                    android:backgroundTint="#19C37D"
                    android:text="START FLEX ROUTE"
                    android:textColor="#05110C" />
                <Button
                    android:id="@+id/btnFlexDone"
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:minHeight="44dp"
                    android:textSize="11.5sp"
                    android:maxLines="2"
                    android:paddingStart="6dp"
                    android:paddingEnd="6dp"
                    android:paddingTop="8dp"
                    android:paddingBottom="8dp"
                    android:layout_weight="1"
                    android:layout_marginStart="4dp"
                    android:backgroundTint="#1E2633"
                    android:text="FLEX DONE"
                    android:textColor="#FFFFFF" />
                <Button
                    android:id="@+id/btnEndReturn"
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:minHeight="44dp"
                    android:textSize="11.5sp"
                    android:maxLines="2"
                    android:paddingStart="6dp"
                    android:paddingEnd="6dp"
                    android:paddingTop="8dp"
                    android:paddingBottom="8dp"
                    android:layout_weight="1"
                    android:layout_marginStart="4dp"
                    android:backgroundTint="#1E2633"
                    android:text="END RETURN"
                    android:textColor="#FFFFFF" />
            </LinearLayout>
            <TextView
                android:id="@+id/homeStatusText"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="Home not set."
                android:textColor="#BCD0EA"
                android:textSize="12.5sp"
                android:layout_marginTop="12dp" />
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:orientation="horizontal"
                android:layout_marginTop="8dp">
                <EditText
                    android:id="@+id/etHomeAddress"
                    android:layout_width="0dp"
                    android:layout_height="44dp"
                    android:layout_weight="1"
                    android:layout_marginEnd="6dp"
                    android:background="#1E2633"
                    android:hint="Home address (optional)"
                    android:textColor="#FFFFFF"
                    android:textColorHint="#7A8AA5"
                    android:textSize="13sp" />
                <Button
                    android:id="@+id/btnSetHome"
                    android:layout_width="wrap_content"
                    android:layout_height="44dp"
                    android:backgroundTint="#1E2633"
                    android:text="SET HOME HERE"
                    android:textColor="#FFFFFF" />
            </LinearLayout>
            <Switch
                android:id="@+id/switchFinishHome"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="10dp"
                android:text="Finish close to home"
                android:textColor="#FFFFFF" />
        </LinearLayout>
        <Button
            android:id="@+id/btnSimulatePing"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:minHeight="48dp"
            android:textSize="13sp"
            android:maxLines="2"
            android:paddingStart="8dp"
            android:paddingEnd="8dp"
            android:paddingTop="10dp"
            android:paddingBottom="10dp"
            android:backgroundTint="#2F5AFF"
            android:text="TEST FLOATING OVERLAY PING (1 → 4)"
            android:textColor="#FFFFFF"
            android:textStyle="bold" />
        <TextView
            android:id="@+id/privacyPolicyLink"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="12dp"
            android:gravity="center"
            android:text="@string/privacy_policy_label"
            android:textColor="#19C37D"
            android:textSize="12sp"
            android:textStyle="bold" />
        <TextView
            android:id="@+id/versionFooter"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="8dp"
            android:gravity="center"
            android:text="STACKR v2.4.1-uber-fix • Local AI Ops"
            android:textColor="#7A8AA5"
            android:textSize="11sp" />
    </LinearLayout>
</ScrollView>
'''

files["app/src/main/res/layout/activity_map.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<!-- v2.3.6: the Map screen — route view only. Opened from
     Settings via START DELIVERING; the gear goes back to
     Settings. No hamburger menu. Navigation opens Google Maps
     (no Maps SDK in the app — the map panel shows the route). -->
<ScrollView xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/rootScroll"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="#070A11"
    android:clipToPadding="false"
    android:padding="16dp">
    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="vertical">
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:gravity="center_vertical"
            android:orientation="horizontal"
            android:layout_marginBottom="12dp">
            <TextView
                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_weight="1"
                android:text="STACKR — MAP"
                android:textColor="#FFFFFF"
                android:textSize="24sp"
                android:textStyle="bold" />
            <Button
                android:id="@+id/btnSettingsGear"
                android:layout_width="48dp"
                android:layout_height="48dp"
                android:backgroundTint="#1E2633"
                android:text="⚙"
                android:textColor="#19C37D"
                android:textSize="20sp" />
        </LinearLayout>
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:background="#0F1520"
            android:orientation="vertical"
            android:padding="14dp"
            android:layout_marginBottom="12dp">
            <TextView
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="ROUTE MAP"
                android:textColor="#19C37D"
                android:textSize="13sp"
                android:textStyle="bold" />
            <TextView
                android:id="@+id/mapStatusText"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="Waiting for orders…"
                android:textColor="#E8EEF8"
                android:textSize="13sp"
                android:layout_marginTop="6dp" />
            <TextView
                android:id="@+id/mapNextText"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="Next: —"
                android:textColor="#19C37D"
                android:textSize="13sp"
                android:textStyle="bold"
                android:layout_marginTop="6dp" />
            <TextView
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:id="@+id/mapOfferHint"
                android:text="Tap NAVIGATE to open the route in Google Maps. Offers appear as a pill over the map — tap it to accept, hold it to skip."
                android:textColor="#9FB0C8"
                android:textSize="11.5sp"
                android:layout_marginTop="6dp" />
        </LinearLayout>
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:background="#0F1520"
            android:orientation="vertical"
            android:padding="14dp"
            android:layout_marginBottom="12dp">
            <TextView
                android:id="@+id/routeSummaryText"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="Active Orders: 0 • Locked Corridor Pay: $0.00"
                android:textColor="#19C37D"
                android:textSize="13sp"
                android:textStyle="bold" />
            <TextView
                android:id="@+id/stopsListText"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="No active stops."
                android:textColor="#BCD0EA"
                android:textSize="12.5sp"
                android:layout_marginTop="8dp" />
            <TextView
                android:id="@+id/mileageText"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="Route miles: 0.0 • Today: 0.0 mi • $0.00"
                android:textColor="#19C37D"
                android:textSize="12.5sp"
                android:textStyle="bold"
                android:layout_marginTop="8dp" />
            <LinearLayout
                android:id="@+id/locationBanner"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:background="#3A2A10"
                android:orientation="horizontal"
                android:padding="10dp"
                android:layout_marginTop="8dp"
                android:visibility="gone">
                <TextView
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:text="Location is off — mileage paused."
                    android:textColor="#FFCC4D"
                    android:textSize="12.5sp"
                    android:textStyle="bold" />
                <Button
                    android:id="@+id/btnEnableLocation"
                    android:layout_width="wrap_content"
                    android:layout_height="40dp"
                    android:backgroundTint="#19C37D"
                    android:text="TURN ON LOCATION"
                    android:textColor="#05110C"
                    android:textStyle="bold" />
            </LinearLayout>
            <TextView
                android:id="@+id/lastEventText"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="Waiting for incoming offer…"
                android:textColor="#E8EEF8"
                android:textSize="13sp"
                android:layout_marginTop="8dp" />
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:orientation="horizontal"
                android:layout_marginTop="12dp">
                <!-- v2.3.3 (fix 3): BACK undoes the last stop advance
                     so an accidental tap never strands the driver past
                     their orders with the mileage zeroed. Kept in 2.3.6. -->
                <Button
                    android:id="@+id/btnBackStop"
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:minHeight="44dp"
                    android:textSize="11.5sp"
                    android:maxLines="2"
                    android:paddingStart="6dp"
                    android:paddingEnd="6dp"
                    android:paddingTop="8dp"
                    android:paddingBottom="8dp"
                    android:layout_weight="1"
                    android:layout_marginEnd="6dp"
                    android:backgroundTint="#1E2633"
                    android:text="← BACK"
                    android:textColor="#19C37D" />
                <Button
                    android:id="@+id/btnCompleteStop"
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:minHeight="44dp"
                    android:textSize="11.5sp"
                    android:maxLines="2"
                    android:paddingStart="6dp"
                    android:paddingEnd="6dp"
                    android:paddingTop="8dp"
                    android:paddingBottom="8dp"
                    android:layout_weight="1"
                    android:layout_marginEnd="6dp"
                    android:backgroundTint="#1E2633"
                    android:text="Complete Stop"
                    android:textColor="#FFFFFF" />
                <Button
                    android:id="@+id/btnResetRoute"
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:minHeight="44dp"
                    android:textSize="11.5sp"
                    android:maxLines="2"
                    android:paddingStart="6dp"
                    android:paddingEnd="6dp"
                    android:paddingTop="8dp"
                    android:paddingBottom="8dp"
                    android:layout_weight="1"
                    android:layout_marginStart="6dp"
                    android:backgroundTint="#1E2633"
                    android:text="Reset Route"
                    android:textColor="#FF7A7C" />
            </LinearLayout>
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:orientation="horizontal"
                android:layout_marginTop="8dp">
                <Button
                    android:id="@+id/btnNavigateNext"
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:minHeight="44dp"
                    android:textSize="11.5sp"
                    android:maxLines="2"
                    android:paddingStart="6dp"
                    android:paddingEnd="6dp"
                    android:paddingTop="8dp"
                    android:paddingBottom="8dp"
                    android:layout_weight="1"
                    android:layout_marginEnd="6dp"
                    android:backgroundTint="#19C37D"
                    android:text="NAVIGATE — ALL STOPS"
                    android:textColor="#05110C" />
                <Button
                    android:id="@+id/btnNavApp"
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:minHeight="44dp"
                    android:textSize="11.5sp"
                    android:maxLines="2"
                    android:paddingStart="6dp"
                    android:paddingEnd="6dp"
                    android:paddingTop="8dp"
                    android:paddingBottom="8dp"
                    android:layout_weight="1"
                    android:layout_marginStart="6dp"
                    android:backgroundTint="#1E2633"
                    android:text="NAV: GOOGLE MAPS"
                    android:textColor="#FFFFFF" />
            </LinearLayout>
        </LinearLayout>
        <Button
            android:id="@+id/btnPause"
            android:layout_width="match_parent"
            android:layout_height="48dp"
            android:layout_marginBottom="12dp"
            android:backgroundTint="#FFCC4D"
            android:text="⏸ PAUSE STACKR"
            android:textColor="#1A1200"
            android:textStyle="bold" />
    </LinearLayout>
</ScrollView>
'''

files["app/src/main/java/com/builttoearn/stackr/RouteStackEngine.kt"] = r'''package com.builttoearn.stackr

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.location.LocationManager
import androidx.core.app.ActivityCompat
import com.google.android.gms.location.LocationRequest
import com.google.android.gms.location.LocationSettingsRequest
import com.google.android.gms.location.Priority
import java.util.Calendar
import java.util.Locale
import kotlin.math.*

data class Waypoint(
    val stopId: String,
    val orderId: String,
    val platform: String,
    val stopType: String,
    val label: String,
    val lat: Double,
    val lng: Double,
    val deadlineMs: Long,
    val dwellMins: Double,
    val payout: Double = 0.0,
    val orderName: String = "",
    val hasRealCoords: Boolean = true
)

data class EvaluationResult(
    val verdict: String,
    val mode: String,
    val autoAccept: Boolean,
    val orderId: String,
    val payout: Double,
    val metricPerMile: Double,
    val metricPerHour: Double,
    val slaBufferMins: Double,
    val reason: String,
    val ttsSpeech: String,
    val wazeNavUrl: String,
    val optimizedStops: List<String>,
    val platform: String = "Delivery",
    val guardActive: Boolean = false,
    val guardBadge: String = "",
    val appBadge: String = "",
    val isCrossApp: Boolean = false,
    val flexBadge: String = "",
    // v2.3.3 (fix 6): drop-off area name from the offer screen
    // (matchedZones) so the verdict can announce it. Empty when
    // the gate that built this result never saw the offer text.
    val dropoffArea: String = ""
)

// v2.3.6: LocationFlow — one shared location-enable flow used by
// the Settings toggle (MainActivity) and the Map-screen banner
// (MapActivity). The toggle / banner button triggers the system
// prompt; nothing is ever enabled silently. Step 1: the FINE
// location runtime permission. Step 2: system location settings
// via SettingsClient (LocationSettingsRequest) — if system
// location is off, the system shows its own enable prompt.
// The toggle pref defaults to true so upgrades keep the current
// auto-start mileage behavior; the switch itself always shows
// the real state (pref AND permission AND system location on).
object LocationFlow {
    const val PREFS_NAME = "stackr_location"
    const val KEY_LOCATION_ENABLED = "location_enabled"

    fun isPermissionGranted(context: Context): Boolean =
        ActivityCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED

    fun isSystemLocationOn(context: Context): Boolean {
        val lm = context.getSystemService(Context.LOCATION_SERVICE) as LocationManager
        return lm.isProviderEnabled(LocationManager.GPS_PROVIDER) || lm.isProviderEnabled(LocationManager.NETWORK_PROVIDER)
    }

    fun isLocationReady(context: Context): Boolean =
        isPermissionGranted(context) && isSystemLocationOn(context)

    fun isToggleOn(context: Context): Boolean =
        context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE).getBoolean(KEY_LOCATION_ENABLED, true)

    fun setToggleOn(context: Context, on: Boolean) {
        context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE).edit().putBoolean(KEY_LOCATION_ENABLED, on).apply()
    }

    fun buildSettingsRequest(): LocationSettingsRequest {
        val request = LocationRequest.Builder(Priority.PRIORITY_HIGH_ACCURACY, 5000L).build()
        return LocationSettingsRequest.Builder().addLocationRequest(request).build()
    }
}

object RouteStackEngine {
    var anchorMinPerMile = 1.55
    var anchorMinPerHour = 33.00
    var marginalMinPerMile = 2.00
    var marginalMinPerHour = 38.00
    var slaSafetyBufferMins = 5.0
    var maxDetourMins = 15.0
    var maxDetourMiles = 8.0
    var maxAreaGapMiles = 10.0
    var pickupDwellMins = 5.0
    var dropoffDwellMins = 2.0
    var fallbackAvgMph = 32.0
    var roadTortuosity = 1.32
    var deadheadReturnMph = 35.0

    // --- FEATURE 1: Acceptance-rate guard (Nov 15, 2026) ---
    // Declines and let-expire/timeouts count EXACTLY the same: both
    // are declines. STACKR never auto-declines an anchor.
    var guardThresholdPct = 50.0
    var guardLoosenPerMile = 0.20
    var guardLoosenPerHour = 3.0
    var guardHardFloorPerMile = 1.00
    var guardHardFloorPerHour = 20.0
    private val acceptCounts = mutableMapOf<String, Int>()
    private val declineCounts = mutableMapOf<String, Int>()
    var onAcceptanceCountsChanged: (() -> Unit)? = null

    fun normalizedPlatform(platform: String): String = when {
        platform.contains("doordash", ignoreCase = true) -> "DoorDash"
        platform.contains("grubhub", ignoreCase = true) -> "GrubHub"
        platform.contains("uber", ignoreCase = true) -> "UberEats"
        else -> platform
    }

    // v2.3.5: TTS-friendly platform names for arrival / route
    // announcements. "UberEats" as one word mumbles in TTS and
    // "GrubHub" reads as two words - with three apps live at once
    // the platform has to land clearly on the first hearing.
    fun spokenPlatform(platform: String): String = when (normalizedPlatform(platform)) {
        "DoorDash" -> "DoorDash"
        "GrubHub" -> "Grubhub"
        "UberEats" -> "Uber Eats"
        else -> normalizedPlatform(platform)
    }

    // Small app badge on every stop so the driver knows which app
    // each stop belongs to: DD / GH / UE.
    fun appBadge(platform: String): String = when (normalizedPlatform(platform)) {
        "DoorDash" -> "DD"
        "GrubHub" -> "GH"
        "UberEats" -> "UE"
        else -> platform.take(2).uppercase(Locale.US)
    }

    fun totalAccepts(): Int = acceptCounts.values.sum()
    fun totalDeclines(): Int = declineCounts.values.sum()
    fun totalOffersTracked(): Int = totalAccepts() + totalDeclines()
    fun acceptsFor(platform: String): Int = acceptCounts[normalizedPlatform(platform)] ?: 0
    fun declinesFor(platform: String): Int = declineCounts[normalizedPlatform(platform)] ?: 0

    fun acceptanceRatePct(): Double {
        val total = totalOffersTracked()
        if (total == 0) return 100.0 // No history yet: guard stays off.
        return totalAccepts().toDouble() / total.toDouble() * 100.0
    }

    fun isGuardActive(): Boolean = totalOffersTracked() > 0 && acceptanceRatePct() < guardThresholdPct

    // Loosened anchor floors while the guard is active. Never below
    // the hard floor of $1.00/mi and $20/hr.
    fun effectiveAnchorMinPerMile(): Double =
        if (isGuardActive()) maxOf(guardHardFloorPerMile, anchorMinPerMile - guardLoosenPerMile) else anchorMinPerMile

    fun effectiveAnchorMinPerHour(): Double =
        if (isGuardActive()) maxOf(guardHardFloorPerHour, anchorMinPerHour - guardLoosenPerHour) else anchorMinPerHour

    fun guardBadgeText(): String = if (isGuardActive()) "RATE GUARD" else ""

    fun acceptanceSummaryText(): String {
        val rate = acceptanceRatePct()
        val state = if (totalOffersTracked() == 0) "no offers tracked yet • Guard off"
        else if (isGuardActive()) "guard on — floors loosened to rebuild rate"
        else "guard off"
        return String.format(Locale.US, "Accept rate %.0f%% — %s • DD %d/%d • GH %d/%d • UE %d/%d",
            rate, state,
            acceptsFor("DoorDash"), acceptsFor("DoorDash") + declinesFor("DoorDash"),
            acceptsFor("GrubHub"), acceptsFor("GrubHub") + declinesFor("GrubHub"),
            acceptsFor("UberEats"), acceptsFor("UberEats") + declinesFor("UberEats"))
    }

    fun recordAccept(platform: String) {
        val key = normalizedPlatform(platform)
        acceptCounts[key] = (acceptCounts[key] ?: 0) + 1
        onAcceptanceCountsChanged?.invoke()
    }

    fun recordDecline(platform: String) {
        val key = normalizedPlatform(platform)
        declineCounts[key] = (declineCounts[key] ?: 0) + 1
        onAcceptanceCountsChanged?.invoke()
    }

    fun recordOutcome(platform: String, accepted: Boolean) {
        if (accepted) recordAccept(platform) else recordDecline(platform)
    }

    // Counts survive app restarts via SharedPreferences.
    fun loadAcceptanceCounts(context: Context) {
        val prefs = context.getSharedPreferences("stackr_acceptance", Context.MODE_PRIVATE)
        acceptCounts.clear()
        declineCounts.clear()
        for (app in listOf("DoorDash", "GrubHub", "UberEats")) {
            acceptCounts[app] = prefs.getInt("accept_$app", 0)
            declineCounts[app] = prefs.getInt("decline_$app", 0)
        }
    }

    fun saveAcceptanceCounts(context: Context) {
        val prefs = context.getSharedPreferences("stackr_acceptance", Context.MODE_PRIVATE)
        val editor = prefs.edit()
        for (app in listOf("DoorDash", "GrubHub", "UberEats")) {
            editor.putInt("accept_$app", acceptsFor(app))
            editor.putInt("decline_$app", declinesFor(app))
        }
        editor.apply()
    }

    // --- FEATURE 2: Three apps live together on one route ---
    // One route, one corridor, one SLA guard across all three apps. Never
    // run a separate guard per app, and never double-count pay or
    // miles: totalLockedPayout() sums each order's single DROPOFF
    // payout once, per distinct order.
    fun routePlatforms(): List<String> = activeWaypoints.map { normalizedPlatform(it.platform) }.distinct()
    fun anchorPlatform(): String? = activeWaypoints.firstOrNull()?.let { normalizedPlatform(it.platform) }
    fun isCrossAppCandidate(platform: String): Boolean {
        val norm = normalizedPlatform(platform)
        return activeWaypoints.isNotEmpty() && activeWaypoints.any { normalizedPlatform(it.platform) != norm }
    }
    fun routeHasThreeApps(): Boolean = routePlatforms().size >= 3

    // --- FEATURE 3 (v2.2): Navigation — Google Maps is the DEFAULT
    // nav app (Waze was giving problems). Maps takes ALL remaining
    // stops as waypoints in ONE directions link: origin = current
    // location, destination = last stop, waypoints = stops between
    // (max 9 intermediate waypoints). Waze has no multi-stop API:
    // it takes ONE destination per open, so Waze mode opens the
    // next stop only and auto-advances after each stop is done.
    // If a stop has no real coordinates, the nav link uses an
    // address search for that stop instead — never invent coords.
    var navApp = "Google Maps"

    fun isKnownZone(label: String): Boolean {
        val lower = label.lowercase(Locale.US)
        return columbusZones.keys.any { lower.contains(it) }
    }

    fun navUrlForStop(wp: Waypoint): String {
        val labelEnc = java.net.URLEncoder.encode(wp.label, "UTF-8")
        return if (navApp == "Waze") {
            if (wp.hasRealCoords) "https://www.waze.com/ul?ll=${wp.lat},${wp.lng}&navigate=yes"
            else "https://www.waze.com/ul?q=$labelEnc&navigate=yes"
        } else {
            if (wp.hasRealCoords) "https://www.google.com/maps/dir/?api=1&destination=${wp.lat},${wp.lng}"
            else "https://www.google.com/maps/dir/?api=1&destination=$labelEnc"
        }
    }

    fun navUrlForRemainingStops(): String {
        if (activeWaypoints.isEmpty()) return ""
        if (navApp == "Waze") return navUrlForStop(activeWaypoints.first())
        val stops = activeWaypoints.take(10)
        val dest = stops.last()
        val mids = stops.dropLast(1)
        val destParam = if (dest.hasRealCoords) "${dest.lat},${dest.lng}" else java.net.URLEncoder.encode(dest.label, "UTF-8")
        val wpParam = mids.joinToString("|") { if (it.hasRealCoords) "${it.lat},${it.lng}" else java.net.URLEncoder.encode(it.label, "UTF-8") }
        val base = "https://www.google.com/maps/dir/?api=1&origin=${driverLat},${driverLng}&destination=$destParam"
        return if (wpParam.isEmpty()) base else "$base&waypoints=$wpParam"
    }

    fun navUrlForNext(): String {
        if (activeWaypoints.isEmpty()) return ""
        return if (navApp == "Waze") navUrlForStop(activeWaypoints.first()) else navUrlForRemainingStops()
    }

    var autoAcceptEnabled = !BuildConfig.PLAY_ADVISORY_ONLY
    var autoLaunchWaze = true
    var deadheadMode = false
    var isRouteActive = false

    // --- FEATURE (v2.3): Amazon Flex route support ---
    // Flex blocks are picked in the Flex app — STACKR does NOT
    // read the Flex app. The driver enters the block by hand on
    // the home screen. STACKR only stacks DoorDash / GrubHub /
    // Uber Eats offers around it, and the Flex block itself is
    // NEVER auto-accepted or declined by STACKR.
    data class FlexBlock(
        val station: String,
        val stationLat: Double?,
        val stationLng: Double?,
        val startMs: Long,
        val endMs: Long,
        val pay: Double
    )
    var flexBlock: FlexBlock? = null
    var isReturnMode = false
    var homeLat: Double? = null
    var homeLng: Double? = null
    var homeLabel: String = ""
    var finishCloseToHome = false
    var isPaused = false
    var flexPreBlockBufferMins = 15.0
    var homeArrivalRadiusMeters = 100.0
    // Lockbourne VOH3 Flex blocks run out of the Collings Dr
    // area (6322 Collings Dr) — coords are approximate, tap
    // "Set station here" at the station to pin exact GPS.
    // UOH4 Columbus has no verified address on file, so its
    // coords stay unset until the driver pins them or types
    // an address that resolves to a known zone.
    val flexStationPresets: Map<String, Pair<Double, Double>?> = mapOf(
        "Lockbourne VOH3" to Pair(39.8085, -82.9725),
        "Columbus UOH4" to null
    )
    var flexStationPinLat: Double? = null
    var flexStationPinLng: Double? = null
    private var flexWarnedForStartMs: Long = -1L

    fun flexBadgeText(): String = when {
        isReturnMode -> "RETURN"
        flexBlock != null -> "FLEX"
        else -> ""
    }

    fun flexStationCoords(): Pair<Double, Double>? {
        flexStationPinLat?.let { la -> flexStationPinLng?.let { ln -> return Pair(la, ln) } }
        val block = flexBlock ?: return null
        return flexStationPresets[block.station]
    }

    fun flexStatusText(): String {
        val block = flexBlock
        return when {
            block == null && !isReturnMode -> "No Flex block entered. Enter your block below — STACKR stacks delivery offers around it."
            block != null -> {
                val fmt = java.text.SimpleDateFormat("h:mm a", Locale.US)
                val state = if (System.currentTimeMillis() < block.startMs) "starts soon" else if (System.currentTimeMillis() <= block.endMs) "BLOCK LIVE" else "block over"
                String.format(Locale.US, "FLEX %s • %s-%s • $%.2f • %s", block.station, fmt.format(java.util.Date(block.startMs)), fmt.format(java.util.Date(block.endMs)), block.pay, state)
            }
            else -> "RETURN MODE — looking for orders headed home."
        }
    }

    fun homeStatusText(): String {
        val la = homeLat
        val ln = homeLng
        return if (la == null || ln == null) "Home not set. Stand at home and tap SET HOME HERE, or type your address."
        else "Home: ${homeLabel.ifBlank { "set" }} (${String.format(Locale.US, "%.4f, %.4f", la, ln)})"
    }

    fun startFlexBlock(station: String, startMs: Long, endMs: Long, pay: Double) {
        val coords = flexStationPinLat?.let { la -> flexStationPinLng?.let { ln -> Pair(la, ln) } } ?: flexStationPresets[station]
        flexBlock = FlexBlock(station, coords?.first, coords?.second, startMs, endMs, pay)
        isReturnMode = false
        flexWarnedForStartMs = -1L
        isRouteActive = true
        routeMiles = 0.0
        completedRoutePay = 0.0
        announcedArrivals.clear()
        lastMileageLat = null
        lastMileageLng = null
        routeStartLat = driverLat
        routeStartLng = driverLng
        onRouteActiveChanged?.invoke(true)
        val mins = ((startMs - System.currentTimeMillis()) / 60_000L).coerceAtLeast(0L)
        fireRouteEvent("flex:start:${startMs}", "Flex block $station starts in $mins minutes. Head to $station.")
    }

    fun endFlexBlock() {
        val block = flexBlock ?: return
        flexBlock = null
        isReturnMode = true
        logTripIfAny("Flex")
        fireRouteEvent("flex:return:${block.endMs}", "Flex block done. Return trip mode. Looking for orders headed home.")
        onRouteActiveChanged?.invoke(true)
    }

    fun endReturnMode() {
        if (!isReturnMode) return
        isReturnMode = false
        logTripIfAny("Return")
        if (activeWaypoints.isEmpty()) {
            isRouteActive = false
            onRouteActiveChanged?.invoke(false)
        }
    }

    private fun logTripIfAny(appsLabel: String) {
        if (routeMiles <= 0.0 && completedRoutePay <= 0.0) return
        val today = java.text.SimpleDateFormat("yyyy-MM-dd", Locale.US).format(java.util.Date())
        tripLog.add(TripEntry(today, appsLabel, routeMiles, completedRoutePay))
        if (tripLog.size > 30) tripLog.removeAt(0)
        appContext?.let { saveTripLog(it) }
        dayPay += completedRoutePay
        routeMiles = 0.0
        completedRoutePay = 0.0
        routeStartLat = null
        routeStartLng = null
    }

    fun setHome(lat: Double, lng: Double, label: String) {
        homeLat = lat
        homeLng = lng
        homeLabel = label
        appContext?.let { saveFlexPrefs(it) }
    }

    fun loadFlexPrefs(context: Context) {
        val prefs = context.getSharedPreferences("stackr_flex", Context.MODE_PRIVATE)
        if (prefs.contains("home_lat")) {
            homeLat = prefs.getFloat("home_lat", 0f).toDouble()
            homeLng = prefs.getFloat("home_lng", 0f).toDouble()
            homeLabel = prefs.getString("home_label", "") ?: ""
        }
        finishCloseToHome = prefs.getBoolean("finish_close_home", false)
        isPaused = prefs.getBoolean("paused", false)
        setAppContext(context)
    }

    fun saveFlexPrefs(context: Context) {
        val prefs = context.getSharedPreferences("stackr_flex", Context.MODE_PRIVATE)
        val editor = prefs.edit()
        val la = homeLat
        val ln = homeLng
        if (la != null && ln != null) {
            editor.putFloat("home_lat", la.toFloat())
            editor.putFloat("home_lng", ln.toFloat())
            editor.putString("home_label", homeLabel)
        }
        editor.putBoolean("finish_close_home", finishCloseToHome)
        editor.putBoolean("paused", isPaused)
        editor.apply()
    }

    fun setPaused(paused: Boolean, context: Context?) {
        isPaused = paused
        if (context != null) saveFlexPrefs(context)
    }

    // Called on every location update. Auto-switches to return
    // mode when the block ends, and warns once 30 minutes before
    // the block starts.
    fun checkFlexTimers() {
        val block = flexBlock ?: return
        val now = System.currentTimeMillis()
        if (now >= block.endMs) {
            endFlexBlock()
            return
        }
        if (now >= block.startMs - 30L * 60_000L && now < block.startMs && flexWarnedForStartMs != block.startMs) {
            flexWarnedForStartMs = block.startMs
            val mins = ((block.startMs - now) / 60_000L).coerceAtLeast(1L)
            fireRouteEvent("flex:warn:${block.startMs}", "Flex block starts in $mins minutes, head to ${block.station}.")
        }
    }

    fun checkReturnArrival() {
        if (!isReturnMode) return
        val la = homeLat ?: return
        val ln = homeLng ?: return
        val distMeters = haversineMiles(driverLat, driverLng, la, ln) * 1609.34
        if (distMeters > homeArrivalRadiusMeters) return
        endReturnMode()
        fireRouteEvent("flex:home", "You are home. Return trip done.")
    }

    private fun flexGateResult(mode: String, reason: String, tts: String, orderId: String, payout: Double, platform: String, slaBuffer: Double): EvaluationResult {
        return EvaluationResult(
            verdict = "SKIP",
            mode = mode,
            autoAccept = false,
            orderId = orderId,
            payout = payout,
            metricPerMile = 0.0,
            metricPerHour = 0.0,
            slaBufferMins = slaBuffer,
            reason = reason,
            ttsSpeech = tts,
            wazeNavUrl = "",
            optimizedStops = activeWaypoints.map { "${it.stopType}: ${it.label}" },
            platform = platform,
            guardActive = isGuardActive(),
            guardBadge = guardBadgeText(),
            appBadge = appBadge(platform),
            isCrossApp = isCrossAppCandidate(platform),
            flexBadge = flexBadgeText()
        )
    }

    // v2.3 Flex / return corridor gate. Returns a SKIP result when
    // the candidate does not fit the active Flex block or return
    // leg, or null when it passes. Runs BEFORE floor grading.
    fun flexCorridorGate(dropoffLat: Double, dropoffLng: Double, totalMins: Double, orderId: String, payout: Double, platform: String, nowMs: Long): EvaluationResult? {
        val block = flexBlock
        if (block != null) {
            if (nowMs < block.startMs) {
                // BEFORE the block: the offer must finish at least
                // 15 minutes before block start, and end near the
                // station so he is never late to check-in.
                val finishMs = nowMs + (totalMins * 60_000.0).toLong()
                if (finishMs > block.startMs - (flexPreBlockBufferMins * 60_000.0).toLong()) {
                    return flexGateResult("OFF_FLEX_ROUTE", "OFF FLEX ROUTE: finishes too close to block start — would risk being late to ${block.station} check-in", "Skip. That would make you late to your Flex block.", orderId, payout, platform, 0.0)
                }
                val coords = flexStationCoords()
                if (coords != null) {
                    val distToStation = haversineMiles(dropoffLat, dropoffLng, coords.first, coords.second)
                    if (distToStation > maxAreaGapMiles) {
                        return flexGateResult("OFF_FLEX_ROUTE", String.format(Locale.US, "OFF FLEX ROUTE: dropoff %.1f mi from ${block.station} — not on the way to the station", distToStation), "Skip. That heads away from your Flex station.", orderId, payout, platform, 0.0)
                    }
                }
            } else {
                // DURING the block: pickup/dropoff must fall near
                // the station, the driver, or the live route —
                // the Flex delivery area itself is not visible to
                // STACKR, so proximity to those three is the test.
                val coords = flexStationCoords()
                val nearStation = coords != null && haversineMiles(dropoffLat, dropoffLng, coords.first, coords.second) <= maxAreaGapMiles
                val nearDriver = haversineMiles(dropoffLat, dropoffLng, driverLat, driverLng) <= maxAreaGapMiles
                val nearRoute = activeWaypoints.any { haversineMiles(dropoffLat, dropoffLng, it.lat, it.lng) <= maxAreaGapMiles }
                if (!nearStation && !nearDriver && !nearRoute) {
                    return flexGateResult("OFF_FLEX_ROUTE", "OFF FLEX ROUTE: dropoff is outside the Flex area around ${block.station}", "Skip. That is outside your Flex area.", orderId, payout, platform, 0.0)
                }
            }
            return null
        }
        if (isReturnMode) {
            val la = homeLat
            val ln = homeLng
            if (la != null && ln != null) {
                val distHome = haversineMiles(dropoffLat, dropoffLng, la, ln)
                val driverToHome = haversineMiles(driverLat, driverLng, la, ln)
                // Heads toward home: ends near home, or ends
                // closer to home than the driver is right now.
                if (distHome > maxAreaGapMiles && distHome >= driverToHome) {
                    return flexGateResult("OFF_RETURN", String.format(Locale.US, "Heads away from home: dropoff %.1f mi from home", distHome), "Skip. That heads away from home.", orderId, payout, platform, 0.0)
                }
            }
        }
        return null
    }

    // "Finish close to home": when ON, the route's last stop after
    // adding this offer must end within 10 mi of home. Applies to
    // ANY route, not just Flex return trips. No home set = no
    // constraint (the toggle only bites once home is set).
    fun finishCloseGate(lastLat: Double, lastLng: Double, orderId: String, payout: Double, platform: String): EvaluationResult? {
        if (!finishCloseToHome) return null
        val la = homeLat ?: return null
        val ln = homeLng ?: return null
        val distHome = haversineMiles(lastLat, lastLng, la, ln)
        if (distHome > maxAreaGapMiles) {
            return flexGateResult("ENDS_FAR_FROM_HOME", String.format(Locale.US, "ENDS FAR FROM HOME: route would end %.1f mi from home", distHome), "Skip. That order would leave you ending far from home.", orderId, payout, platform, 0.0)
        }
        return null
    }

    // Call this whether automated or manual
    fun activateRouteSession(anchorId: String) {
        isRouteActive = true
    }

    var driverLat = 39.9612
    var driverLng = -82.9988

    val activeWaypoints = mutableListOf<Waypoint>()
    private var pendingCandidateStops: List<Waypoint>? = null
    private var pendingCandidateOrderId: String? = null

    val columbusZones: Map<String, Pair<Double, Double>> = mapOf(
        "downtown" to Pair(39.9612, -82.9988),
        "short north" to Pair(39.9774, -83.0033),
        "osu" to Pair(40.0067, -83.0305),
        "campus" to Pair(40.0067, -83.0305),
        "clintonville" to Pair(40.0326, -83.0216),
        "german village" to Pair(39.9448, -82.9927),
        "harmon" to Pair(39.9415, -83.0258),
        "franklinton" to Pair(39.9575, -83.0250),
        "grandview" to Pair(39.9806, -83.0405),
        "upper arlington" to Pair(40.0256, -83.0630),
        "dublin" to Pair(40.0992, -83.1141),
        "polaris" to Pair(40.1456, -82.9810),
        "westerville" to Pair(40.1262, -82.9291),
        "easton" to Pair(40.0506, -82.9152),
        "gahanna" to Pair(40.0192, -82.8793),
        "reynoldsburg" to Pair(39.9548, -82.8121),
        "bexley" to Pair(39.9690, -82.9377),
        "whitehall" to Pair(39.9670, -82.8855),
        "hilliard" to Pair(40.0334, -83.1582),
        "grove city" to Pair(39.8815, -83.0930),
        "groveport" to Pair(39.8520, -82.8857),
        "canal winchester" to Pair(39.8431, -82.8055),
        "new albany" to Pair(40.0812, -82.8088),
        "lockbourne" to Pair(39.8085, -82.9725),
        "collings" to Pair(39.8085, -82.9725)
    )

    fun activeOrderCount(): Int = activeWaypoints.map { it.orderId }.distinct().size
    fun totalLockedPayout(): Double = activeWaypoints.filter { it.stopType == "DROPOFF" }.sumOf { it.payout }

    // --- FEATURE 1 (v2.2): Mileage tracker ---
    // GPS miles accumulate while a route is active, fed by
    // MileageService (FusedLocationProviderClient, foreground
    // service). Fixes more than 2 miles apart are treated as GPS
    // noise and ignored; sub-10 m jitter is ignored too. The day
    // total and a 30-trip log survive restarts (SharedPreferences).
    // If location is denied, mileage shows "location off" and
    // everything else keeps working — offers are never blocked.
    var routeMiles = 0.0
    var dayMiles = 0.0
    var dayPay = 0.0
    var mileageAvailable = false
    var mileageStatus = "location off"
    var arrivalRadiusMeters = 100.0
    var onMileageChanged: (() -> Unit)? = null
    var onRouteEvent: ((String) -> Unit)? = null
    var onRouteActiveChanged: ((Boolean) -> Unit)? = null
    private var lastMileageLat: Double? = null
    private var lastMileageLng: Double? = null
    private var routeStartLat: Double? = null
    private var routeStartLng: Double? = null
    private var lastTripDate = ""
    private var completedRoutePay = 0.0
    private var lastGuardState = false
    private val announcedArrivals = mutableSetOf<String>()
    // v2.3.3 (fix 3): history of completed stops so BACK can undo
    // the last advance (pill tap or completion screen). Bounded
    // so an all-day run cannot grow it without limit.
    private val completedStopHistory = ArrayDeque<Waypoint>()
    private var lastCompletedRouteMiles = 0.0
    private var lastCompletedRoutePay = 0.0
    private var lastCompletedWasRouteEnd = false
    // v2.3.3 (fix 4): fired whenever the stop list changes so the
    // floating pill can re-render after an auto-advance.
    var onStopsChanged: (() -> Unit)? = null
    private val announcedRouteEvents = mutableMapOf<String, Long>()
    private var appContext: Context? = null
    private val tripLog = mutableListOf<TripEntry>()

    data class TripEntry(val date: String, val apps: String, val miles: Double, val pay: Double)

    fun setAppContext(context: Context) { appContext = context.applicationContext }

    fun mileageSummaryText(): String {
        return if (!mileageAvailable) String.format(Locale.US, "Route miles: %.1f • Today: %.1f mi • $%.2f (location off — mileage paused)", routeMiles, dayMiles, dayPay)
        else String.format(Locale.US, "Route miles: %.1f • Today: %.1f mi • $%.2f", routeMiles, dayMiles, dayPay)
    }

    fun onLocationUpdate(lat: Double, lng: Double) {
        driverLat = lat
        driverLng = lng
        mileageAvailable = true
        mileageStatus = "tracking"
        val prevLat = lastMileageLat
        val prevLng = lastMileageLng
        lastMileageLat = lat
        lastMileageLng = lng
        if (prevLat == null || prevLng == null) return
        val leg = haversineMiles(prevLat, prevLng, lat, lng)
        if (leg > 2.0 || leg < 0.006) return
        if (isRouteActive) {
            routeMiles += leg
            dayMiles += leg
            onMileageChanged?.invoke()
        }
        checkArrival()
        checkFlexTimers()
        checkReturnArrival()
    }

    // --- FEATURE 4 (v2.2): Arrival voice alert ---
    // Within 100 m of the next pickup/dropoff, speak ONCE, in
    // short sentences so each piece lands while driving with
    // three apps live at once:
    //   "Arrived. Uber Eats. Dropoff. Order for Sarah."
    //   "Arrived. DoorDash. Pickup. Grandma's Pizza and Pasta."
    // The platform is spoken with spaces ("Uber Eats", not
    // "UberEats"). Pickup speaks the restaurant name, dropoff
    // speaks the customer name. Both come from the offer text;
    // when no name is in the offer data, the stop label is
    // spoken and the gap is said out loud ("No customer name
    // on the offer") instead of silently passing the label
    // off as a name. NEVER invent a name.
    fun checkArrival() {
        val next = activeWaypoints.firstOrNull() ?: return
        val distMeters = haversineMiles(driverLat, driverLng, next.lat, next.lng) * 1609.34
        if (distMeters > arrivalRadiusMeters) return
        if (!announcedArrivals.add(next.stopId)) return
        val spoken = spokenPlatform(next.platform)
        val msg = if (next.orderName.isNotBlank()) {
            if (next.stopType == "DROPOFF") "Arrived. $spoken. Dropoff. Order for ${next.orderName}."
            else "Arrived. $spoken. Pickup. ${next.orderName}."
        } else {
            if (next.stopType == "DROPOFF") "Arrived. $spoken. Dropoff. ${next.label}. No customer name on the offer."
            else "Arrived. $spoken. Pickup. ${next.label}. No restaurant name on the offer."
        }
        fireRouteEvent("arrived:${next.stopId}", msg)
        // v2.3.3 corrected Nov 17 (Travis): arrival ANNOUNCES only.
        // The app NEVER completes a stop by itself — completing a
        // stop is the driver's tap on Complete Stop. No auto-advance.
    }

    // Route-update voice: one short line per event, deduped by key
    // (same 60 s expiry as the verdict voice). Route events only.
    fun fireRouteEvent(key: String, message: String) {
        val now = System.currentTimeMillis()
        val last = announcedRouteEvents[key]
        if (last != null && (now - last) < 60_000L) return
        announcedRouteEvents[key] = now
        onRouteEvent?.invoke(message)
    }

    fun checkGuardTransition() {
        val active = isGuardActive()
        if (active == lastGuardState) return
        lastGuardState = active
        if (totalOffersTracked() == 0) return
        fireRouteEvent("guard:${if (active) "on" else "off"}",
            if (active) "Rate guard on. Floors loosened to rebuild accept rate." else "Rate guard off. Normal floors.")
    }

    fun loadTripLog(context: Context) {
        val prefs = context.getSharedPreferences("stackr_trips", Context.MODE_PRIVATE)
        tripLog.clear()
        val raw = prefs.getString("trips", "") ?: ""
        for (line in raw.lines()) {
            if (line.isBlank()) continue
            val parts = line.split("|")
            if (parts.size == 4) tripLog.add(TripEntry(parts[0], parts[1], parts[2].toDoubleOrNull() ?: 0.0, parts[3].toDoubleOrNull() ?: 0.0))
        }
        // Only seed the day totals from the log on first load, so a
        // later reload never wipes miles driven live since startup.
        if (dayMiles == 0.0 && dayPay == 0.0) {
            val today = java.text.SimpleDateFormat("yyyy-MM-dd", Locale.US).format(java.util.Date())
            dayMiles = tripLog.filter { it.date == today }.sumOf { it.miles }
            dayPay = tripLog.filter { it.date == today }.sumOf { it.pay }
            lastTripDate = today
        }
    }

    fun saveTripLog(context: Context) {
        val prefs = context.getSharedPreferences("stackr_trips", Context.MODE_PRIVATE)
        val raw = tripLog.takeLast(30).joinToString("\n") { "${it.date}|${it.apps}|${it.miles}|${it.pay}" }
        prefs.edit().putString("trips", raw).apply()
    }

    // Best-effort name extraction from offer screen text. Returns ""
    // when nothing matches — the arrival voice then falls back to
    // the stop label instead of guessing a name.
    fun extractOrderName(rawText: String, stopType: String): String {
        val clean = rawText.replace("\\s+".toRegex(), " ").trim()
        val patterns = if (stopType == "DROPOFF") listOf(
            Regex("""(?i)deliver to ([A-Z][A-Za-z'’-]{1,20})"""),
            Regex("""(?i)customer\s*:?\s*([A-Z][A-Za-z'’-]{1,20})""")
        ) else listOf(
            Regex("""(?i)pickup from ([A-Z][A-Za-z0-9 &'’-]{2,30}?)(?:\s+•|\s+pickup|\s+\$|$)"""),
            Regex("""(?i)from ([A-Z][A-Za-z0-9 &'’-]{2,30}?)(?:\s+•|\s+\$|$)""")
        )
        for (pattern in patterns) {
            val m = pattern.find(clean) ?: continue
            val name = m.groupValues[1].trim().trimEnd('.', ',')
            if (name.isBlank()) continue
            val lowerName = name.lowercase(Locale.US)
            if (lowerName.contains("doordash") || lowerName.contains("grubhub") || lowerName.contains("uber")) continue
            return name
        }
        return ""
    }

    fun haversineMiles(lat1: Double, lng1: Double, lat2: Double, lng2: Double): Double {
        val r = 3958.8
        val phi1 = Math.toRadians(lat1)
        val phi2 = Math.toRadians(lat2)
        val dPhi = Math.toRadians(lat2 - lat1)
        val dLambda = Math.toRadians(lng2 - lng1)
        val a = sin(dPhi / 2).pow(2.0) + cos(phi1) * cos(phi2) * sin(dLambda / 2).pow(2.0)
        return 2.0 * r * atan2(sqrt(a), sqrt(1.0 - a))
    }

    fun routeLeg(lat1: Double, lng1: Double, lat2: Double, lng2: Double): Pair<Double, Double> {
        if (abs(lat1 - lat2) < 1e-5 && abs(lng1 - lng2) < 1e-5) return Pair(0.0, 0.0)
        val crow = haversineMiles(lat1, lng1, lat2, lng2)
        val miles = crow * roadTortuosity
        val mins = (miles / fallbackAvgMph) * 60.0
        return Pair(miles, mins)
    }

    fun resolveCoords(label: String?, fallbackLat: Double, fallbackLng: Double): Pair<Double, Double> {
        if (label.isNullOrBlank()) return Pair(fallbackLat, fallbackLng)
        val lower = label.trim().lowercase(Locale.US)
        columbusZones[lower]?.let { return it }
        for ((zone, coords) in columbusZones) {
            if (lower.contains(zone)) return coords
        }
        return Pair(fallbackLat, fallbackLng)
    }

    private data class SimStats(
        val totalMiles: Double,
        val totalMins: Double,
        val minSlackMins: Double,
        val slaSafe: Boolean
    )

    private fun simulateSequence(seq: List<Waypoint>, nowMs: Long): SimStats {
        var curLat = driverLat
        var curLng = driverLng
        var curT = nowMs.toDouble()
        var totalMiles = 0.0
        var minSlack = Double.POSITIVE_INFINITY

        for (wp in seq) {
            val (legMi, legMin) = routeLeg(curLat, curLng, wp.lat, wp.lng)
            totalMiles += legMi
            curT += legMin * 60_000.0
            val slackMins = (wp.deadlineMs - curT) / 60_000.0
            if (slackMins < minSlack) minSlack = slackMins
            curT += wp.dwellMins * 60_000.0
            curLat = wp.lat
            curLng = wp.lng
        }

        val totalMins = (curT - nowMs) / 60_000.0
        val effectiveSlack = if (minSlack.isInfinite()) 99.0 else minSlack
        return SimStats(totalMiles, totalMins, effectiveSlack, effectiveSlack >= slaSafetyBufferMins)
    }

    // v2.3.1 PERF: lazy backtracking over stop orderings. Yields
    // only sequences where every dropoff comes after its own
    // pickup, pruning an invalid branch the moment a dropoff
    // precedes its pickup. The old permutations() built the
    // FULL list first — 8 stops = 40,320 lists in memory at
    // once before any filtering ran. This streams one valid
    // sequence at a time and never materializes the list.
    private fun validSequences(stops: List<Waypoint>): Sequence<List<Waypoint>> = sequence {
        val used = BooleanArray(stops.size)
        val pickedUp = mutableSetOf<String>()
        val current = ArrayList<Waypoint>(stops.size)
        suspend fun SequenceScope<List<Waypoint>>.dfs() {
            if (current.size == stops.size) {
                yield(ArrayList(current))
                return
            }
            for (i in stops.indices) {
                if (used[i]) continue
                val wp = stops[i]
                if (wp.stopType == "DROPOFF" && wp.orderId !in pickedUp) continue
                used[i] = true
                current.add(wp)
                if (wp.stopType == "PICKUP") pickedUp.add(wp.orderId)
                dfs()
                if (wp.stopType == "PICKUP") pickedUp.remove(wp.orderId)
                current.removeAt(current.size - 1)
                used[i] = false
            }
        }
        dfs()
    }

    fun evaluateRawScreenText(rawText: String, packageName: String, nowMs: Long = System.currentTimeMillis()): EvaluationResult? {
        // v2.3 PAUSE: while paused, live offers are not evaluated
        // at all — no flash, no verdict, no accept/decline record.
        if (isPaused) return null
        val clean = OfferScreenParser.stripItemPrices(rawText).replace("\\s+".toRegex(), " ").trim()
        val lower = clean.lowercase(Locale.US)
        val platform = when {
            packageName.contains("doordash") || lower.contains("dasher") -> "DoorDash"
            packageName.contains("grubhub") || lower.contains("grubhub") -> "GrubHub"
            packageName.contains("uber") -> "UberEats"
            else -> "Delivery"
        }
        val payout = OfferScreenParser.parsePayout(clean) ?: return null
        if (payout <= 0.0) return null

        val standaloneMiles = OfferScreenParser.parseMiles(clean)
        val standaloneMins = OfferScreenParser.parseMinutes(clean)
            ?: if (standaloneMiles > 0) (standaloneMiles / fallbackAvgMph) * 60.0 else 0.0

        val matchedZones = columbusZones.keys.filter { lower.contains(it) }
        val pickupLabel = matchedZones.getOrNull(0)?.replaceFirstChar { it.uppercase() } ?: "Pickup"
        val dropoffLabel = matchedZones.getOrNull(1)?.replaceFirstChar { it.uppercase() } ?: pickupLabel

        return evaluateStructuredOffer(
            platform = platform,
            payout = payout,
            standaloneMiles = standaloneMiles,
            standaloneMins = standaloneMins,
            pickupLabel = pickupLabel,
            dropoffLabel = dropoffLabel,
            pickupDueMins = 12.0,
            dropoffDueMins = max(standaloneMins + 12.0, 28.0),
            pickupName = extractOrderName(clean, "PICKUP"),
            dropoffName = extractOrderName(clean, "DROPOFF"),
            nowMs = nowMs
        )
    }

    fun evaluateStructuredOffer(
        platform: String,
        payout: Double,
        standaloneMiles: Double,
        standaloneMins: Double,
        pickupLabel: String,
        dropoffLabel: String,
        pickupDueMins: Double = 14.0,
        dropoffDueMins: Double = 38.0,
        pickupName: String = "",
        dropoffName: String = "",
        nowMs: Long = System.currentTimeMillis()
    ): EvaluationResult {
        val (pLat, pLng) = resolveCoords(pickupLabel, driverLat, driverLng)
        val (dLat, dLng) = resolveCoords(dropoffLabel, pLat, pLng)

        var estMiles = standaloneMiles
        var estMins = standaloneMins
        if (estMiles <= 0.0) {
            val (l1Mi, l1Min) = routeLeg(driverLat, driverLng, pLat, pLng)
            val (l2Mi, l2Min) = routeLeg(pLat, pLng, dLat, dLng)
            estMiles = max(0.5, l1Mi + l2Mi)
            estMins = max(5.0, l1Min + l2Min + pickupDwellMins)
        }

        val orderId = "${platform.take(2).uppercase(Locale.US)}-${(nowMs / 1000L) % 100000}"
        val newPickup = Waypoint("$orderId-P", orderId, platform, "PICKUP", pickupLabel, pLat, pLng, nowMs + (pickupDueMins * 60_000.0).toLong(), pickupDwellMins, payout = 0.0, orderName = pickupName, hasRealCoords = isKnownZone(pickupLabel))
        val newDropoff = Waypoint("$orderId-D", orderId, platform, "DROPOFF", dropoffLabel, dLat, dLng, nowMs + (dropoffDueMins * 60_000.0).toLong(), dropoffDwellMins, payout, orderName = dropoffName, hasRealCoords = isKnownZone(dropoffLabel))

        // v2.3: Flex / return corridor gate and Finish-close-to-home
        // gate run BEFORE floor grading, on the anchor path too.
        flexCorridorGate(newDropoff.lat, newDropoff.lng, estMins, orderId, payout, platform, nowMs)?.let { return it }
        finishCloseGate(newDropoff.lat, newDropoff.lng, orderId, payout, platform)?.let { return it }

        if (activeWaypoints.isEmpty()) {
            val effMiles = if (deadheadMode) estMiles * 2.0 else estMiles
            val returnMins = (estMiles / deadheadReturnMph) * 60.0
            val effMins = if (deadheadMode) estMins + returnMins else estMins
            val perMile = payout / max(0.1, effMiles)
            val perHour = payout / max(0.05, effMins / 60.0)
            val effAnchorMile = effectiveAnchorMinPerMile()
            val effAnchorHour = effectiveAnchorMinPerHour()
            val passes = perMile >= effAnchorMile && perHour >= effAnchorHour
            val candidateSeq = listOf(newPickup, newDropoff)
            // v2.3.6: stage the candidate for EVERY anchor offer,
            // passing or below floor — the driver can tap the pill
            // to accept even a red offer, and the tap needs a
            // staged candidate to commit. (The Nov 13 rule —
            // first order NEVER auto-accepted, verdict-only with a
            // 12s "I ACCEPTED IT" button — is SUPERSEDED by the
            // driver's Nov 19 design: single tap on the pill
            // accepts, STACKR taps Accept in the host app itself.
            // The 12s window started when the offer appeared, so
            // it expired before he could tap it after accepting in
            // DoorDash, and the offer was lost as a decline.)
            pendingCandidateOrderId = orderId
            pendingCandidateStops = candidateSeq
            // Anchor is never TIMED auto-accepted — the driver taps
            // the pill. Only add-ons to a live route count down.
            val autoAccept = false
            val reason = if (passes) {
                if (isGuardActive()) String.format(Locale.US, "$%.2f/mi • $%.0f/hr (Anchor • RATE GUARD floors $%.2f/mi • $%.0f/hr)", perMile, perHour, effAnchorMile, effAnchorHour)
                else String.format(Locale.US, "$%.2f/mi • $%.0f/hr (Anchor)", perMile, perHour)
            } else String.format(Locale.US, "Below floor ($%.2f/mi • $%.0f/hr)", perMile, perHour)
            // v2.3.3 (fix 6): announce the drop-off area — the
            // area name is all DoorDash/Uber show before accept;
            // the exact street address is never read or spoken.
            val tts = if (passes) {
                if (isGuardActive()) String.format(Locale.US, "Stack anchor. Rate guard on. %.2f dollars, %.2f per mile. Drop-off %s.", payout, perMile, dropoffLabel)
                else String.format(Locale.US, "Stack anchor. %.2f dollars, %.2f per mile. Drop-off %s.", payout, perMile, dropoffLabel)
            } else String.format(Locale.US, "Skip. %.2f per mile. Drop-off %s.", perMile, dropoffLabel)

            return EvaluationResult(
                verdict = if (passes) "STACK" else "SKIP",
                mode = "ANCHOR",
                autoAccept = autoAccept,
                orderId = orderId,
                payout = payout,
                metricPerMile = perMile,
                metricPerHour = perHour,
                slaBufferMins = dropoffDueMins - estMins,
                reason = reason,
                ttsSpeech = tts,
                dropoffArea = dropoffLabel,
                wazeNavUrl = navUrlForStop(newPickup),
                optimizedStops = candidateSeq.map { "${it.stopType}: ${it.label}" },
                platform = platform,
                guardActive = isGuardActive(),
                guardBadge = guardBadgeText(),
                appBadge = appBadge(platform),
                isCrossApp = isCrossAppCandidate(platform),
            flexBadge = flexBadgeText(),
            )
        }

        val baseline = simulateSequence(activeWaypoints, nowMs)

        // FEATURE 2: one route holds at most THREE apps at once. A
        // fourth app cannot join until an app's stops are complete.
        if (routeHasThreeApps() && normalizedPlatform(platform) !in routePlatforms()) {
            return EvaluationResult(
                verdict = "SKIP",
                mode = "THREE_APP_LIMIT",
                autoAccept = false,
                orderId = orderId,
                payout = payout,
                metricPerMile = 0.0,
                metricPerHour = 0.0,
                slaBufferMins = 0.0,
                reason = "Route already has 3 apps (${routePlatforms().joinToString(" + ")}): ${normalizedPlatform(platform)} cannot join this route",
                ttsSpeech = "Skip. Route already has three apps. Drop-off $dropoffLabel.",
                dropoffArea = dropoffLabel,
                wazeNavUrl = "",
                optimizedStops = activeWaypoints.map { "${it.stopType}: ${it.label}" },
                platform = platform,
                guardActive = isGuardActive(),
                guardBadge = guardBadgeText(),
                appBadge = appBadge(platform),
                isCrossApp = true,
            flexBadge = flexBadgeText(),
            )
        }

        // v2.3.1 PERF: hard cap of 3 active orders. The old
        // optimizer enumerated every permutation of all stops,
        // so a 4th order (8 stops) meant 40,320 sequences.
        // With the lazy pruned generator below, 3 orders is
        // still the safe bound for on-phone evaluation.
        if (activeOrderCount() >= 3) {
            return EvaluationResult(
                verdict = "SKIP",
                mode = "ORDER_LIMIT",
                autoAccept = false,
                orderId = orderId,
                payout = payout,
                metricPerMile = 0.0,
                metricPerHour = 0.0,
                slaBufferMins = 0.0,
                reason = "Route already has 3 active orders — finish or drop one before stacking more",
                ttsSpeech = "Skip. Route already has three orders. Drop-off $dropoffLabel.",
                dropoffArea = dropoffLabel,
                wazeNavUrl = "",
                optimizedStops = activeWaypoints.map { "${it.stopType}: ${it.label}" },
                platform = platform,
                guardActive = isGuardActive(),
                guardBadge = guardBadgeText(),
                appBadge = appBadge(platform),
                isCrossApp = isCrossAppCandidate(platform),
            flexBadge = flexBadgeText(),
            )
        }

        val allStops = activeWaypoints + listOf(newPickup, newDropoff)
        var bestEval: SimStats? = null
        var bestSeq: List<Waypoint>? = null

        for (seq in validSequences(allStops)) {
            val sim = simulateSequence(seq, nowMs)
            if (!sim.slaSafe) continue
            if (bestEval == null || sim.totalMins < bestEval.totalMins) {
                bestEval = sim
                bestSeq = seq
            }
        }

        if (bestEval == null || bestSeq == null) {
            return EvaluationResult(
                verdict = "SKIP",
                mode = "SLA_BLOCK",
                autoAccept = false,
                orderId = orderId,
                payout = payout,
                metricPerMile = 0.0,
                metricPerHour = 0.0,
                slaBufferMins = 0.0,
                reason = "SLA Guardrail: Detour risks late stop",
                ttsSpeech = "Skip. Off corridor or risks late delivery. Drop-off $dropoffLabel.",
                dropoffArea = dropoffLabel,
                wazeNavUrl = "",
                optimizedStops = activeWaypoints.map { "${it.stopType}: ${it.label}" },
                platform = platform,
                guardActive = isGuardActive(),
                guardBadge = guardBadgeText(),
                appBadge = appBadge(platform),
                isCrossApp = isCrossAppCandidate(platform),
            flexBadge = flexBadgeText(),
            )
        }

        // v2.3: Flex / return corridor gate, then Finish-close-to-home
        // (the route's last stop after adding must end near home).
        flexCorridorGate(newDropoff.lat, newDropoff.lng, bestEval.totalMins, orderId, payout, platform, nowMs)?.let { return it }
        val routeEndAfterAdd = bestSeq.last()
        finishCloseGate(routeEndAfterAdd.lat, routeEndAfterAdd.lng, orderId, payout, platform)?.let { return it }

        var marginalMiles = max(0.15, bestEval.totalMiles - baseline.totalMiles)
        // v2.2: calibrate the estimate with real driven miles — the
        // roads here run longer than the straight-line estimate by
        // this ratio, clamped so one bad fix cannot skew grading.
        val startLat = routeStartLat
        val startLng = routeStartLng
        if (routeMiles > 0.5 && startLat != null && startLng != null) {
            val estDriven = haversineMiles(startLat, startLng, driverLat, driverLng) * roadTortuosity
            if (estDriven > 0.5) marginalMiles *= (routeMiles / estDriven).coerceIn(0.8, 1.25)
        }
        val marginalMins = max(1.5, bestEval.totalMins - baseline.totalMins)
        if (marginalMins > maxDetourMins || marginalMiles > maxDetourMiles) {
            return EvaluationResult(
                verdict = "SKIP",
                mode = "OFF_CORRIDOR",
                autoAccept = false,
                orderId = orderId,
                payout = payout,
                metricPerMile = 0.0,
                metricPerHour = 0.0,
                slaBufferMins = bestEval.minSlackMins,
                reason = String.format(Locale.US, "Off corridor: +%.1f mi / %.0f min detour", marginalMiles, marginalMins),
                ttsSpeech = "Skip. Too far out of the way. Drop-off $dropoffLabel.",
                dropoffArea = dropoffLabel,
                wazeNavUrl = "",
                optimizedStops = activeWaypoints.map { "${it.stopType}: ${it.label}" },
                platform = platform,
                guardActive = isGuardActive(),
                guardBadge = guardBadgeText(),
                appBadge = appBadge(platform),
                isCrossApp = isCrossAppCandidate(platform),
            flexBadge = flexBadgeText(),
            )
        }
        val nearestStopMiles = activeWaypoints.minOfOrNull { haversineMiles(newDropoff.lat, newDropoff.lng, it.lat, it.lng) } ?: 0.0
        if (nearestStopMiles > maxAreaGapMiles) {
            return EvaluationResult(
                verdict = "SKIP",
                mode = "OFF_AREA",
                autoAccept = false,
                orderId = orderId,
                payout = payout,
                metricPerMile = 0.0,
                metricPerHour = 0.0,
                slaBufferMins = bestEval.minSlackMins,
                reason = String.format(Locale.US, "Too far from route: %.1f mi from nearest stop", nearestStopMiles),
                ttsSpeech = "Skip. Too far from your area. Drop-off $dropoffLabel.",
                dropoffArea = dropoffLabel,
                wazeNavUrl = "",
                optimizedStops = activeWaypoints.map { "${it.stopType}: ${it.label}" },
                platform = platform,
                guardActive = isGuardActive(),
                guardBadge = guardBadgeText(),
                appBadge = appBadge(platform),
                isCrossApp = isCrossAppCandidate(platform),
            flexBadge = flexBadgeText(),
            )
        }
        val margPerMile = payout / marginalMiles
        val margPerHour = payout / (marginalMins / 60.0)
        val passesStack = margPerMile >= marginalMinPerMile && margPerHour >= marginalMinPerHour
        val autoAccept = passesStack && autoAcceptEnabled && !BuildConfig.PLAY_ADVISORY_ONLY
        val nextStop = bestSeq.first()

        // v2.3.6: stage the candidate whether it passes the
        // floors or not — a tap on the pill accepts even a red
        // add-on, and the tap needs a staged candidate to commit.
        pendingCandidateOrderId = orderId
        pendingCandidateStops = bestSeq

        val crossApp = isCrossAppCandidate(platform)
        val crossLabel = if (crossApp) "Cross-app ${anchorPlatform() ?: ""}->${normalizedPlatform(platform)}: " else ""
        val reason = if (passesStack) String.format(Locale.US, "%s+%.1f mi • $%.2f/marg mi • %.0fm cushion", crossLabel, marginalMiles, margPerMile, bestEval.minSlackMins)
        else String.format(Locale.US, "%s+%.1f detour mi ($%.2f/marg mi)", crossLabel, marginalMiles, margPerMile)
        // v2.3.3 (fix 6): announce the drop-off area on add-ons too.
        val tts = if (passesStack) String.format(Locale.US, "Stack add-on%s, %.2f dollars. Adds %.1f miles. Drop-off %s.", if (crossApp) " from ${spokenPlatform(platform)}" else "", payout, marginalMiles, dropoffLabel)
        else String.format(Locale.US, "Skip. Adds %.1f detour miles. Drop-off %s.", marginalMiles, dropoffLabel)

        return EvaluationResult(
            verdict = if (passesStack) "STACK" else "SKIP",
            mode = "ON-CORRIDOR",
            autoAccept = autoAccept,
            orderId = orderId,
            payout = payout,
            metricPerMile = margPerMile,
            metricPerHour = margPerHour,
            slaBufferMins = bestEval.minSlackMins,
            reason = reason,
            ttsSpeech = tts,
            dropoffArea = dropoffLabel,
            wazeNavUrl = navUrlForStop(nextStop),
            optimizedStops = bestSeq.map { "${it.stopType}: ${it.label}" },
            platform = platform,
            guardActive = isGuardActive(),
            guardBadge = guardBadgeText(),
            appBadge = appBadge(platform),
            isCrossApp = isCrossAppCandidate(platform),
            flexBadge = flexBadgeText(),
        )
    }

    fun commitPendingCandidate(orderId: String? = null): Boolean {
        val stops = pendingCandidateStops ?: return false
        if (orderId != null && pendingCandidateOrderId != orderId) return false
        val committedOrderId = pendingCandidateOrderId
        val wasEmpty = activeWaypoints.isEmpty()
        activeWaypoints.clear()
        activeWaypoints.addAll(stops)
        isRouteActive = true
        pendingCandidateStops = null
        pendingCandidateOrderId = null
        if (wasEmpty) {
            // Route starts here: mileage tracker zeroes and starts.
            // v2.3.3 (fix 3): a new route also clears the BACK
            // history — stops from the old route cannot be undone
            // into the new one.
            completedStopHistory.clear()
            lastCompletedRouteMiles = 0.0
            lastCompletedRoutePay = 0.0
            lastCompletedWasRouteEnd = false
            routeMiles = 0.0
            completedRoutePay = 0.0
            announcedArrivals.clear()
            lastMileageLat = null
            lastMileageLng = null
            routeStartLat = driverLat
            routeStartLng = driverLng
            onRouteActiveChanged?.invoke(true)
        } else {
            // Stop added to a live route — one-line voice update
            // with the new route totals (miles + minutes).
            val sim = simulateSequence(activeWaypoints, System.currentTimeMillis())
            val added = stops.firstOrNull { it.orderId == committedOrderId && it.stopType == "DROPOFF" }
            if (added != null) {
                fireRouteEvent("added:${added.stopId}", String.format(Locale.US, "Added %s %s, %s. Route now %.1f miles, %.0f minutes.", spokenPlatform(added.platform), added.stopType.lowercase(Locale.US), added.label, sim.totalMiles, sim.totalMins))
            }
            if (sim.minSlackMins < 10.0) {
                fireRouteEvent("sla:${sim.minSlackMins.toInt()}", String.format(Locale.US, "Warning, %d minutes slack on the next dropoff.", sim.minSlackMins.toInt()))
            }
        }
        checkGuardTransition()
        return true
    }

    fun clearPendingCandidate() {
        pendingCandidateStops = null
        pendingCandidateOrderId = null
    }

    fun completeNextStop(): String {
        if (activeWaypoints.isEmpty()) return "No active stops."
        val apps = routePlatforms().joinToString("+").ifEmpty { "—" }
        val done = activeWaypoints.removeAt(0)
        // v2.3.3 (fix 3): remember the completed stop so BACK can
        // put it back. History is capped at 20 stops.
        completedStopHistory.addLast(done)
        if (completedStopHistory.size > 20) completedStopHistory.removeFirst()
        announcedArrivals.remove(done.stopId)
        if (done.stopType == "DROPOFF") completedRoutePay += done.payout
        if (activeWaypoints.isEmpty()) {
            // v2.3: a live Flex block or return leg means the
            // route is NOT over — mileage keeps running and the
            // trip is logged when the block / return actually ends.
            if (flexBlock != null || isReturnMode) {
                val tail = if (flexBlock != null) "Flex block still active." else "Return trip still going."
                lastCompletedWasRouteEnd = false
                onStopsChanged?.invoke()
                return "Completed ${done.stopType}: ${done.label}. $tail"
            }
            isRouteActive = false
            dayPay += completedRoutePay
            val today = java.text.SimpleDateFormat("yyyy-MM-dd", Locale.US).format(java.util.Date())
            tripLog.add(TripEntry(today, apps, routeMiles, completedRoutePay))
            if (tripLog.size > 30) tripLog.removeAt(0)
            appContext?.let { saveTripLog(it) }
            // v2.3.3 (fix 3): snapshot the totals BEFORE clearing
            // the pay accumulator so BACK can un-log this trip.
            // routeMiles is NOT zeroed here any more — the trip's
            // miles stay on screen until the NEXT route starts
            // (commitPendingCandidate zeroes them then), so an
            // accidental advance never blanks the mileage screen.
            lastCompletedRouteMiles = routeMiles
            lastCompletedRoutePay = completedRoutePay
            lastCompletedWasRouteEnd = true
            completedRoutePay = 0.0
            routeStartLat = null
            routeStartLng = null
            onRouteActiveChanged?.invoke(false)
            onMileageChanged?.invoke()
            onStopsChanged?.invoke()
            return "Completed ${done.stopType}: ${done.label}. Route complete."
        }
        lastCompletedWasRouteEnd = false
        onStopsChanged?.invoke()
        return "Completed ${done.stopType}: ${done.label}. Next -> ${activeWaypoints.first().label}"
    }

    // v2.3.3 (fix 3): BACK — undo the last stop advance, whether
    // it came from a pill tap, the completion screen, or the
    // arrival auto-advance (fix 4). If the undone stop had ended
    // the route, the trip it just logged is un-logged and the
    // route totals are restored, so the mileage screen never
    // shows zero after an accidental advance.
    fun undoLastStop(): String {
        val last = completedStopHistory.removeLastOrNull() ?: return "Nothing to go back to."
        if (lastCompletedWasRouteEnd) {
            val today = java.text.SimpleDateFormat("yyyy-MM-dd", Locale.US).format(java.util.Date())
            val lastEntry = tripLog.lastOrNull()
            if (lastEntry != null && lastEntry.date == today && lastEntry.miles == lastCompletedRouteMiles && lastEntry.pay == lastCompletedRoutePay) {
                tripLog.removeAt(tripLog.size - 1)
                appContext?.let { saveTripLog(it) }
            }
            dayPay = max(0.0, dayPay - lastCompletedRoutePay)
            routeMiles = lastCompletedRouteMiles
            completedRoutePay = lastCompletedRoutePay
            lastCompletedRouteMiles = 0.0
            lastCompletedRoutePay = 0.0
            lastCompletedWasRouteEnd = false
        } else if (last.stopType == "DROPOFF") {
            completedRoutePay = max(0.0, completedRoutePay - last.payout)
        }
        activeWaypoints.add(0, last)
        // Keep the undone stop from instantly re-announcing and
        // re-auto-advancing while the driver is still standing
        // at it — the driver advances it again by hand (or BACK
        // again) when they actually leave.
        announcedArrivals.add(last.stopId)
        isRouteActive = true
        onRouteActiveChanged?.invoke(true)
        onMileageChanged?.invoke()
        onStopsChanged?.invoke()
        return "Back to ${last.stopType}: ${last.label}"
    }

    fun resetRoute() {
        activeWaypoints.clear()
        // v2.3.3 (fix 3): a manual route reset also clears the
        // BACK history — there is nothing to go back to.
        completedStopHistory.clear()
        lastCompletedRouteMiles = 0.0
        lastCompletedRoutePay = 0.0
        lastCompletedWasRouteEnd = false
        // v2.3: a Flex block / return leg survives a route reset —
        // mileage keeps running until the block or return ends.
        isRouteActive = flexBlock != null || isReturnMode
        pendingCandidateStops = null
        pendingCandidateOrderId = null
        routeMiles = 0.0
        completedRoutePay = 0.0
        routeStartLat = null
        routeStartLng = null
        announcedArrivals.clear()
        onRouteActiveChanged?.invoke(false)
    }
}
'''

files["app/src/main/java/com/builttoearn/stackr/StackrOverlayManager.kt"] = r'''package com.builttoearn.stackr

import android.annotation.SuppressLint
import android.content.Context
import android.content.Intent
import android.graphics.PixelFormat
import android.net.Uri
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.view.Gravity
import android.view.LayoutInflater
import android.view.MotionEvent
import android.view.View
import android.view.WindowManager
import android.view.animation.TranslateAnimation
import android.widget.LinearLayout
import android.widget.TextView
import java.util.Locale
import kotlin.math.abs

@SuppressLint("StaticFieldLeak")
object StackrOverlayManager {
    var isOverlayEnabled = true
    var autoAcceptCountdownSecs = 3
    // v2.3.6 (Nov 19): add-on auto-accept countdown shortened
    // 5s → 3s — Travis says 5s is too long to wait.

    private var windowManager: WindowManager? = null
    private var rootView: View? = null
    private var layoutParams: WindowManager.LayoutParams? = null
    private val mainHandler = Handler(Looper.getMainLooper())
    private var activeFlashRunnable: Runnable? = null
    // v2.3.6 (pill fix): the collapse animation posts a second,
    // inner runnable that hides the flash and re-shows the pill.
    // It was untracked, so it could fire after a NEW offer flash
    // was already up and leave a background-only element (the
    // empty green oval Travis screenshotted) on screen. It is
    // tracked now and cancelled whenever a new flash shows or a
    // new collapse is scheduled.
    private var pendingCollapseInner: Runnable? = null
    // v2.3.6: the pill's hold-to-skip runnable is tracked too,
    // so a new flash cannot leave a stale hold firing into the
    // new offer's state.
    private var pendingHoldRunnable: Runnable? = null

    var onUserInteractionCallback: ((String) -> Unit)? = null

    fun show(context: Context) {
        if (!isOverlayEnabled || !Settings.canDrawOverlays(context)) return
        mainHandler.post {
            if (rootView != null) {
                refreshPill()
                return@post
            }
            try {
                val appCtx = context.applicationContext
                val wm = appCtx.getSystemService(Context.WINDOW_SERVICE) as WindowManager
                val view = LayoutInflater.from(appCtx).inflate(R.layout.overlay_hud, null)
                val overlayType = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O)
                    WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
                else @Suppress("DEPRECATION") WindowManager.LayoutParams.TYPE_PHONE

                val params = WindowManager.LayoutParams(
                    WindowManager.LayoutParams.WRAP_CONTENT,
                    WindowManager.LayoutParams.WRAP_CONTENT,
                    overlayType,
                    WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
                    PixelFormat.TRANSLUCENT
                ).apply {
                    // v2.3.3 (fix 7): slim top banner — centred at
                    // the very top so it never covers the middle of
                    // the screen where the navigation map (and the
                    // host app's own alerts) live. v2.3.6: the pill
                    // is pinned here — no dragging.
                    gravity = Gravity.TOP or Gravity.CENTER_HORIZONTAL
                    x = 0
                    val statusBarId = appCtx.resources.getIdentifier("status_bar_height", "dimen", "android")
                    val statusBar = if (statusBarId > 0) appCtx.resources.getDimensionPixelSize(statusBarId) else 32
                    y = statusBar + 8
                }

                setupTouchAndDrag(appCtx, view, wm, params)
                wm.addView(view, params)
                windowManager = wm
                rootView = view
                layoutParams = params
                refreshPill()
            } catch (_: Exception) {}
        }
    }

    fun hide() {
        mainHandler.post {
            activeFlashRunnable?.let { mainHandler.removeCallbacks(it) }
            activeFlashRunnable = null
            pendingCollapseInner?.let { mainHandler.removeCallbacks(it) }
            pendingCollapseInner = null
            pendingHoldRunnable?.let { mainHandler.removeCallbacks(it) }
            pendingHoldRunnable = null
            try {
                if (rootView != null && windowManager != null) windowManager?.removeView(rootView)
            } catch (_: Exception) {} finally {
                rootView = null
                windowManager = null
                layoutParams = null
            }
        }
    }

    // v2.3.6 (pill fix): the pill is PINNED to the top centre —
    // no dragging. Dragging is how the overlay ended up
    // mid-screen as an empty oval over the map. Tap behaviours
    // are unchanged: tap resumes when paused, a 450ms+ hold
    // toggles auto-accept, tap with an active route completes
    // the next stop. (The flash card has its own tap/hold
    // gestures in attachOfferGestures.)
    @SuppressLint("ClickableViewAccessibility")
    private fun setupTouchAndDrag(appCtx: Context, view: View, wm: WindowManager, params: WindowManager.LayoutParams) {
        val pillContainer = view.findViewById<LinearLayout>(R.id.pillContainer)
        var initialTouchX = 0f
        var initialTouchY = 0f
        var touchDownTime = 0L

        pillContainer.setOnTouchListener { _, event ->
            when (event.action) {
                MotionEvent.ACTION_DOWN -> {
                    initialTouchX = event.rawX
                    initialTouchY = event.rawY
                    touchDownTime = System.currentTimeMillis()
                    true
                }
                MotionEvent.ACTION_MOVE -> {
                    // v2.3.6: drag removed — the pill stays pinned
                    // to the top. Swallow the move so nothing else
                    // grabs it.
                    true
                }
                MotionEvent.ACTION_UP -> {
                    // Snap the window back to the top centre in
                    // case anything moved it.
                    if (params.x != 0 || params.y != 32) {
                        params.x = 0
                        params.y = 32
                        try { wm.updateViewLayout(view, params) } catch (_: Exception) {}
                    }
                    val dx = abs(event.rawX - initialTouchX)
                    val dy = abs(event.rawY - initialTouchY)
                    val elapsed = System.currentTimeMillis() - touchDownTime
                    if (dx < 14f && dy < 14f) {
                        if (RouteStackEngine.isPaused) {
                            RouteStackEngine.setPaused(false, appCtx)
                            refreshPill()
                            onUserInteractionCallback?.invoke("STACKR live — grading offers")
                        } else if (elapsed >= 450L) {
                            if (BuildConfig.PLAY_ADVISORY_ONLY) {
                                onUserInteractionCallback?.invoke("Play build is advisory-only — accept offers in the delivery app")
                            } else {
                                RouteStackEngine.autoAcceptEnabled = !RouteStackEngine.autoAcceptEnabled
                                refreshPill()
                                onUserInteractionCallback?.invoke(if (RouteStackEngine.autoAcceptEnabled) "Auto-Accept enabled" else "Co-Pilot mode")
                            }
                        } else if (RouteStackEngine.activeWaypoints.isNotEmpty()) {
                            val msg = RouteStackEngine.completeNextStop()
                            refreshPill()
                            onUserInteractionCallback?.invoke(msg)
                            val nxt = RouteStackEngine.activeWaypoints.firstOrNull()
                            if (nxt != null && RouteStackEngine.autoLaunchWaze) {
                                launchWaze(appCtx, RouteStackEngine.navUrlForNext())
                            }
                        }
                    }
                    true
                }
                else -> false
            }
        }
    }

    fun refreshPill() {
        mainHandler.post {
            val view = rootView ?: return@post
            val dot = view.findViewById<TextView>(R.id.overlayDot)
            val title = view.findViewById<TextView>(R.id.overlayPillTitle)
            val sub = view.findViewById<TextView>(R.id.overlayPillSub)

            if (RouteStackEngine.isPaused) {
                dot.setTextColor(0xFFFFCC4D.toInt())
                title.text = "STACKR • PAUSED"
                sub.text = "Tap pill to resume"
                return@post
            }

            if (RouteStackEngine.activeWaypoints.isNotEmpty()) {
                val nextStop = RouteStackEngine.activeWaypoints.first()
                dot.setTextColor(0xFF19C37D.toInt())
                title.text = String.format(Locale.US, "$%.2f • %d ORD", RouteStackEngine.totalLockedPayout(), RouteStackEngine.activeOrderCount())
                sub.text = "Next: ${nextStop.label}"
            } else {
                val autoOn = RouteStackEngine.autoAcceptEnabled && !BuildConfig.PLAY_ADVISORY_ONLY
                dot.setTextColor(if (autoOn) 0xFF19C37D.toInt() else 0xFFFFCC4D.toInt())
                title.text = if (BuildConfig.PLAY_ADVISORY_ONLY) "STACKR • ADVISORY" else if (autoOn) "STACKR • AUTO" else "STACKR • PILOT"
                sub.text = if (RouteStackEngine.isGuardActive()) String.format(Locale.US, "RATE GUARD $%.2f/m • $%.0f/h", RouteStackEngine.effectiveAnchorMinPerMile(), RouteStackEngine.effectiveAnchorMinPerHour()) else String.format(Locale.US, "$%.2f/m • $%.0f/h", RouteStackEngine.anchorMinPerMile, RouteStackEngine.anchorMinPerHour)
            }
            // v2.3.6 (pill fix, Nov 19): if there is ever no
            // content to show, hide the pill entirely instead of
            // drawing an empty outline. (The live build always
            // sets a title/sub, so this is a safety net — the
            // empty oval in Travis's screenshot was the
            // "I ACCEPTED IT" button, whose dark-green text was
            // invisible on the dark fill; that button is gone in
            // 2.3.6.) This never forces the pill visible — show()
            // and the flash collapse own showing.
            val pillContainer = view.findViewById<LinearLayout>(R.id.pillContainer)
            if (title.text.isNullOrBlank() && sub.text.isNullOrBlank()) {
                pillContainer.visibility = View.GONE
            }
        }
    }

    // v2.3.6: does the pill currently have anything to show?
    private fun pillHasContent(view: View): Boolean {
        val title = view.findViewById<TextView>(R.id.overlayPillTitle)
        val sub = view.findViewById<TextView>(R.id.overlayPillSub)
        return !title.text.isNullOrBlank() || !sub.text.isNullOrBlank()
    }

    // v2.3.6: the offer card itself is the pill — a single tap
    // on it ACCEPTS (STACKR taps Accept in the host app and
    // commits the staged candidate, even a red below-floor
    // offer), a hold of ~600ms SKIPS. The old 12-second manual
    // confirm button and its timeout are gone — see CHANGES.md.
    // onConfirmAutoAccept is still the timed add-on auto-accept;
    // onCancelAutoAccept records a decline.
    fun showVerdictFlash(context: Context, result: EvaluationResult, onConfirmAutoAccept: (() -> Unit)? = null, onPillTapAccept: (() -> Unit)? = null, onCancelAutoAccept: (() -> Unit)? = null, flashTimeoutMs: Long = 30000L) {
        if (!isOverlayEnabled || !Settings.canDrawOverlays(context)) return
        if (rootView == null) show(context)

        mainHandler.post {
            val view = rootView ?: return@post
            activeFlashRunnable?.let { mainHandler.removeCallbacks(it) }
            // v2.3.6 (pill fix): cancel any stale collapse/hold
            // runnables from the previous flash, or they can fire
            // into this flash's state.
            pendingCollapseInner?.let { mainHandler.removeCallbacks(it) }
            pendingCollapseInner = null
            pendingHoldRunnable?.let { mainHandler.removeCallbacks(it) }
            pendingHoldRunnable = null

            val pillContainer = view.findViewById<LinearLayout>(R.id.pillContainer)
            val flashContainer = view.findViewById<LinearLayout>(R.id.flashContainer)
            val flashTitle = view.findViewById<TextView>(R.id.flashTitle)
            val flashBadge = view.findViewById<TextView>(R.id.flashBadge)
            val flashReason = view.findViewById<TextView>(R.id.flashReason)
            val flashNextStop = view.findViewById<TextView>(R.id.flashNextStop)
            val flashHint = view.findViewById<TextView>(R.id.flashHint)
            val flashActionRow = view.findViewById<LinearLayout>(R.id.flashActionRow)
            val flashCountdown = view.findViewById<TextView>(R.id.flashCountdown)
            val btnCancel = view.findViewById<TextView>(R.id.btnFlashCancel)

            val isStack = result.verdict == "STACK"
            flashContainer.setBackgroundResource(if (isStack) R.drawable.bg_flash_stack else R.drawable.bg_flash_skip)
            flashTitle.setTextColor(if (isStack) 0xFF19C37D.toInt() else 0xFFFF4D4F.toInt())
            flashTitle.text = String.format(Locale.US, "%s • $%.2f", result.verdict, result.payout)
            flashBadge.text = result.mode + (if (result.flexBadge.isNotEmpty()) " • " + result.flexBadge else "") + (if (result.appBadge.isNotEmpty()) " • " + result.appBadge else "")
            val guardBadgeView = view.findViewById<TextView>(R.id.flashGuardBadge)
            if (result.guardActive) {
                guardBadgeView.visibility = View.VISIBLE
                guardBadgeView.text = "RATE GUARD — floors loosened to rebuild accept rate"
            } else {
                guardBadgeView.visibility = View.GONE
            }
            flashReason.text = result.reason
            flashHint.text = if (BuildConfig.PLAY_ADVISORY_ONLY) "Accept or skip in the delivery app" else "Tap card to ACCEPT • Hold card to SKIP"
            // v2.3.3 (fix 6): show the drop-off area on the alert.
            val nextStopLine = result.optimizedStops.firstOrNull()?.let { "Next: $it" } ?: ""
            val dropoffLine = if (result.dropoffArea.isNotBlank()) "Drop-off ${result.dropoffArea}" else ""
            flashNextStop.text = if (dropoffLine.isNotEmpty() && nextStopLine.isNotEmpty()) "$nextStopLine • $dropoffLine" else nextStopLine + dropoffLine
            val btnNavigate = view.findViewById<TextView>(R.id.btnFlashNavigate)
            btnNavigate.text = "NAVIGATE WITH " + RouteStackEngine.navApp.uppercase(Locale.US) + " →"
            btnNavigate.setOnClickListener {
                val url = RouteStackEngine.navUrlForNext().ifEmpty { result.wazeNavUrl }
                if (url.isNotEmpty()) launchWaze(context, url)
            }

            // v2.3.6 (Nov 19): SKIP is ONE single line now —
            // smaller than the v2.3.3 compact banner and gone in
            // ~2.5s. The title carries the whole message; the
            // reason/next-stop/nav/hint lines are hidden so the
            // card can never render tall or empty.
            val density = context.resources.displayMetrics.density
            if (!isStack) {
                val compactParams = flashContainer.layoutParams
                compactParams.width = (250 * density).toInt()
                flashContainer.layoutParams = compactParams
                flashContainer.setPadding((10 * density).toInt(), (6 * density).toInt(), (10 * density).toInt(), (6 * density).toInt())
                flashTitle.textSize = 12f
                flashTitle.maxLines = 1
                flashTitle.ellipsize = android.text.TextUtils.TruncateAt.END
                flashTitle.text = String.format(Locale.US, "SKIP • $%.2f • %s", result.payout, result.reason)
                flashReason.visibility = View.GONE
                flashNextStop.visibility = View.GONE
                flashHint.visibility = View.GONE
                btnNavigate.visibility = View.GONE
            } else {
                val fullParams = flashContainer.layoutParams
                fullParams.width = (316 * density).toInt()
                flashContainer.layoutParams = fullParams
                flashContainer.setPadding((14 * density).toInt(), (14 * density).toInt(), (14 * density).toInt(), (14 * density).toInt())
                flashTitle.textSize = 17f
                flashReason.textSize = 12.5f
                flashReason.maxLines = Int.MAX_VALUE
                flashReason.visibility = View.VISIBLE
                flashNextStop.visibility = View.VISIBLE
                flashHint.visibility = View.VISIBLE
                btnNavigate.visibility = View.VISIBLE
            }

            pillContainer.visibility = View.GONE
            flashContainer.visibility = View.VISIBLE
            // v2.3.3 (fix 7): the banner slides up into place
            // instead of popping over the map.
            flashContainer.startAnimation(TranslateAnimation(0f, 0f, 120f, 0f).apply { duration = 250L })

            // v2.3.6: the offer card itself is the pill. Single
            // tap = ACCEPT (even a red offer — the tap is the
            // decision, no floor gate). Hold ~600ms = SKIP. The
            // 12s "I ACCEPTED IT" button and its timeout are
            // GONE — that window started when the offer appeared,
            // so it expired before Travis could tap it after
            // accepting in DoorDash, and the offer was lost as a
            // decline with no way back.
            var acceptAction: (() -> Unit)? = null
            var skipAction: (() -> Unit)? = null
            if (!BuildConfig.PLAY_ADVISORY_ONLY && isStack && result.autoAccept && onConfirmAutoAccept != null) {
                flashActionRow.visibility = View.VISIBLE
                var cancelled = false
                var secondsLeft = autoAcceptCountdownSecs

                btnCancel.setOnClickListener {
                    cancelled = true
                    onCancelAutoAccept?.invoke()
                    activeFlashRunnable?.let { mainHandler.removeCallbacks(it) }
                    RouteStackEngine.clearPendingCandidate()
                    flashCountdown.setTextColor(0xFFFF4D4F.toInt())
                    flashCountdown.text = "✕ CANCELLED BY DRIVER"
                    scheduleCollapse(1400L)
                }

                val tickRunnable = object : Runnable {
                    override fun run() {
                        if (cancelled) return
                        if (secondsLeft > 0) {
                            flashCountdown.setTextColor(0xFF19C37D.toInt())
                            flashCountdown.text = "Auto-accepting in ${secondsLeft}s..."
                            secondsLeft--
                            mainHandler.postDelayed(this, 1000L)
                        } else {
                            onConfirmAutoAccept.invoke()
                            flashCountdown.setTextColor(0xFF19C37D.toInt())
                            flashCountdown.text = "✓ ACCEPTED & ROUTED"
                            scheduleCollapse(1400L)
                        }
                    }
                }
                activeFlashRunnable = tickRunnable
                mainHandler.post(tickRunnable)
                // Tap beats the countdown: accept right now.
                acceptAction = {
                    cancelled = true
                    activeFlashRunnable?.let { mainHandler.removeCallbacks(it) }
                    onConfirmAutoAccept.invoke()
                    flashCountdown.setTextColor(0xFF19C37D.toInt())
                    flashCountdown.text = "✓ ACCEPTED & ROUTED"
                    scheduleCollapse(1400L)
                }
                skipAction = {
                    cancelled = true
                    activeFlashRunnable?.let { mainHandler.removeCallbacks(it) }
                    onCancelAutoAccept?.invoke()
                    RouteStackEngine.clearPendingCandidate()
                    flashCountdown.setTextColor(0xFFFF4D4F.toInt())
                    flashCountdown.text = "✕ SKIPPED"
                    scheduleCollapse(1400L)
                }
            } else if (isStack) {
                flashActionRow.visibility = View.GONE
                acceptAction = {
                    if (BuildConfig.PLAY_ADVISORY_ONLY) {
                        flashReason.text = "Accept this offer in the delivery app"
                        scheduleCollapse(1400L)
                    } else if (onPillTapAccept != null) {
                        onPillTapAccept.invoke()
                        flashReason.text = "✓ ACCEPTED & ROUTED"
                        scheduleCollapse(1400L)
                    }
                }
                skipAction = {
                    onCancelAutoAccept?.invoke()
                    RouteStackEngine.clearPendingCandidate()
                    flashReason.text = "✕ SKIPPED"
                    scheduleCollapse(1400L)
                }
                // Safety net only: the card stays until tapped or
                // held, but never lingers forever if the offer
                // screen goes away. No decline is recorded on
                // this timeout — doing nothing is not a skip.
                // Real offers keep the full 30s (he may accept in
                // the host app first, then tap here); the test
                // ping passes a short timeout so a fake card
                // never sits on screen for half a minute.
                scheduleCollapse(flashTimeoutMs)
            } else {
                flashActionRow.visibility = View.GONE
                acceptAction = if (BuildConfig.PLAY_ADVISORY_ONLY) {
                    { scheduleCollapse(1400L) }
                } else if (onPillTapAccept != null) {
                    {
                        onPillTapAccept.invoke()
                        scheduleCollapse(1400L)
                    }
                } else null
                skipAction = {
                    // Already counted once as a decline when the
                    // SKIP was shown — do not count it twice.
                    RouteStackEngine.clearPendingCandidate()
                    scheduleCollapse(250L)
                }
                // v2.3.6: SKIP collapses after ~2.5s (was 4.2s).
                scheduleCollapse(2500L)
            }
            attachOfferGestures(flashContainer, acceptAction, skipAction)
        }
    }

    // v2.3.3 (fix 7): the banner slides down out of the way
    // instead of vanishing in place, then the pill comes back.
    // v2.3.6: cancel any previously scheduled collapse FIRST —
    // a stale one firing after a new flash is what could leave
    // a background-only element on screen. The inner runnable
    // that re-shows the pill is tracked now, and the pill only
    // comes back if it has content to show.
    private fun scheduleCollapse(delayMs: Long) {
        activeFlashRunnable?.let { mainHandler.removeCallbacks(it) }
        pendingCollapseInner?.let { mainHandler.removeCallbacks(it) }
        pendingCollapseInner = null
        val collapseRunnable = Runnable {
            val view = rootView ?: return@Runnable
            val flash = view.findViewById<LinearLayout>(R.id.flashContainer)
            flash.startAnimation(TranslateAnimation(0f, 0f, 0f, 120f).apply { duration = 220L })
            val inner = Runnable {
                flash.visibility = View.GONE
                refreshPill()
                mainHandler.post {
                    val pill = view.findViewById<LinearLayout>(R.id.pillContainer)
                    pill.visibility = if (pillHasContent(view)) View.VISIBLE else View.GONE
                }
            }
            pendingCollapseInner = inner
            mainHandler.postDelayed(inner, 240L)
        }
        activeFlashRunnable = collapseRunnable
        mainHandler.postDelayed(collapseRunnable, delayMs)
    }

    // v2.3.6: tap the offer card = ACCEPT, hold ~600ms = SKIP.
    // The flash card itself is the pill — no separate button, no
    // countdown race. Child buttons (NAVIGATE, CANCEL) keep
    // their own behaviour: a touch on them never reaches here,
    // because the clickable child gets the event first.
    @SuppressLint("ClickableViewAccessibility")
    private fun attachOfferGestures(flash: View, onTapAccept: (() -> Unit)?, onHoldSkip: (() -> Unit)?) {
        var downX = 0f
        var downY = 0f
        var downTime = 0L
        var holdFired = false
        val holdRunnable = Runnable {
            holdFired = true
            onHoldSkip?.invoke()
        }
        pendingHoldRunnable = holdRunnable
        flash.setOnTouchListener { _, event ->
            when (event.action) {
                MotionEvent.ACTION_DOWN -> {
                    downX = event.rawX
                    downY = event.rawY
                    downTime = System.currentTimeMillis()
                    holdFired = false
                    mainHandler.postDelayed(holdRunnable, 600L)
                    true
                }
                MotionEvent.ACTION_MOVE -> {
                    val dx = abs(event.rawX - downX)
                    val dy = abs(event.rawY - downY)
                    if (dx > 24f || dy > 24f) mainHandler.removeCallbacks(holdRunnable)
                    true
                }
                MotionEvent.ACTION_UP -> {
                    mainHandler.removeCallbacks(holdRunnable)
                    val dx = abs(event.rawX - downX)
                    val dy = abs(event.rawY - downY)
                    val elapsed = System.currentTimeMillis() - downTime
                    if (!holdFired && dx < 24f && dy < 24f && elapsed < 600L) {
                        onTapAccept?.invoke()
                    }
                    true
                }
                MotionEvent.ACTION_CANCEL -> {
                    mainHandler.removeCallbacks(holdRunnable)
                    true
                }
                else -> false
            }
        }
    }

    private fun launchWaze(context: Context, url: String) {
        try {
            val intent = Intent(Intent.ACTION_VIEW, Uri.parse(url)).apply { addFlags(Intent.FLAG_ACTIVITY_NEW_TASK) }
            context.startActivity(intent)
        } catch (_: Exception) {}
    }
}
'''

files["app/src/main/java/com/builttoearn/stackr/OfferScreenParser.kt"] = r'''package com.builttoearn.stackr

// v2.4.1: Uber offer cards put payout, minutes, and miles in any
// order, sometimes with a long "Guaranteed (incl. tips)" gap, and
// sometimes spell out "minutes". The gate is therefore order- and
// distance-independent after menu item prices are stripped.
object OfferScreenParser {
    private val itemPricePattern = Regex("""\$\s*\d+(?:\.\d{1,2})?\s*(?:ea|each)\b""", RegexOption.IGNORE_CASE)
    private val payoutPattern = Regex("""\$\s*\d+(?:\.\d{1,2})?""")
    private val payoutCapturePattern = Regex("""\$\s*(\d+(?:\.\d{1,2})?)""")
    private val timeOrDistancePattern = Regex("""\b\d+(?:\.\d+)?\s*(?:min|mins|minute|minutes|mi|miles?)\b""", RegexOption.IGNORE_CASE)
    private val milesPattern = Regex("""(\d+(?:\.\d+)?)\s*(?:mi|miles?)\b""", RegexOption.IGNORE_CASE)
    private val minutesPattern = Regex("""(\d+(?:\.\d+)?)\s*(?:min|mins|minute|minutes)\b""", RegexOption.IGNORE_CASE)

    fun stripItemPrices(text: String): String = itemPricePattern.replace(text, " ")

    fun isUberPackage(packageName: String): Boolean =
        packageName == "com.ubercab.driver" || packageName.contains("uber")

    fun looksLikeOffer(packageName: String, rawText: String, hasAcceptButton: Boolean): Boolean {
        val isUber = isUberPackage(packageName)
        val offerText = if (isUber) stripItemPrices(rawText) else rawText
        val hasPayout = payoutPattern.containsMatchIn(offerText)
        if (hasAcceptButton && hasPayout) return true
        if (!isUber) return false
        return hasPayout && timeOrDistancePattern.containsMatchIn(offerText)
    }

    fun parsePayout(rawText: String): Double? {
        val clean = stripItemPrices(rawText).replace("\\s+".toRegex(), " ").trim()
        return payoutCapturePattern.find(clean)?.groupValues?.get(1)?.toDoubleOrNull()
    }

    fun parseMiles(rawText: String): Double {
        val lower = stripItemPrices(rawText).lowercase()
        return milesPattern.find(lower)?.groupValues?.get(1)?.toDoubleOrNull() ?: 0.0
    }

    fun parseMinutes(rawText: String): Double? {
        val lower = stripItemPrices(rawText).lowercase()
        return minutesPattern.find(lower)?.groupValues?.get(1)?.toDoubleOrNull()
    }
}
'''

files["app/src/test/java/com/builttoearn/stackr/OfferScreenParserTest.kt"] = r'''package com.builttoearn.stackr

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class OfferScreenParserTest {
    @Test
    fun uberOffer_timeAndMilesBeforePayout_passes() {
        assertTrue(
            OfferScreenParser.looksLikeOffer(
                "com.ubercab.driver",
                "25 min (6.3 mi) total $8.42",
                hasAcceptButton = false
            )
        )
    }

    @Test
    fun uberOffer_guaranteedInclTipsGap_passes() {
        assertTrue(
            OfferScreenParser.looksLikeOffer(
                "com.ubercab.driver",
                "$8.42 Guaranteed (incl. tips) 25 min (6.3 mi) total",
                hasAcceptButton = false
            )
        )
    }

    @Test
    fun uberOffer_minutesWord_passes() {
        assertTrue(
            OfferScreenParser.looksLikeOffer(
                "com.ubercab.driver",
                "$8.42 25 minutes total",
                hasAcceptButton = false
            )
        )
    }

    @Test
    fun doorDashOffer_stillPasses() {
        assertTrue(
            OfferScreenParser.looksLikeOffer(
                "com.doordash.driverapp",
                "Accept $7.25 Guaranteed 3.1 mi 14 min",
                hasAcceptButton = true
            )
        )
    }

    @Test
    fun grubhubOffer_stillPasses() {
        assertTrue(
            OfferScreenParser.looksLikeOffer(
                "com.grubhub.driver",
                "Accept $9.10 4.0 miles 18 mins",
                hasAcceptButton = true
            )
        )
    }

    @Test
    fun uberEarningsScreen_withoutTimeOrMiles_doesNotTrigger() {
        assertFalse(
            OfferScreenParser.looksLikeOffer(
                "com.ubercab.driver",
                "Today's earnings $42.18 See details",
                hasAcceptButton = false
            )
        )
    }

    @Test
    fun uberMapScreen_withoutPayoutAndTripMetrics_doesNotTrigger() {
        assertFalse(
            OfferScreenParser.looksLikeOffer(
                "com.ubercab.driver",
                "You're online Go Offline 12 min remaining",
                hasAcceptButton = false
            )
        )
    }

    @Test
    fun uberItemPriceOnly_doesNotTrigger() {
        assertFalse(
            OfferScreenParser.looksLikeOffer(
                "com.ubercab.driver",
                "Burger Combo $3.99 ea 25 min",
                hasAcceptButton = false
            )
        )
    }

    @Test
    fun parsePayout_stripsEachItemPrices() {
        assertEquals(8.42, OfferScreenParser.parsePayout("Burger $3.99 ea $8.42 25 minutes")!!, 0.001)
    }

    @Test
    fun parseMinutes_acceptsMinuteAndMinutes() {
        assertEquals(25.0, OfferScreenParser.parseMinutes("$8.42 25 minutes total")!!, 0.001)
        assertEquals(18.0, OfferScreenParser.parseMinutes("$7.25 18 minute trip")!!, 0.001)
        assertEquals(14.0, OfferScreenParser.parseMinutes("$7.25 14 min")!!, 0.001)
    }
}
'''

files["app/src/main/java/com/builttoearn/stackr/StackrAccessibilityService.kt"] = r'''package com.builttoearn.stackr

import android.accessibilityservice.AccessibilityService
import android.content.Intent
import android.net.Uri
import android.os.Handler
import android.os.Looper
import android.speech.tts.TextToSpeech
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo
import java.util.Locale

class StackrAccessibilityService : AccessibilityService(), TextToSpeech.OnInitListener {
    private var tts: TextToSpeech? = null
    private var ttsReady = false
    private var lastEvaluatedHash = 0
    private var lastEvaluatedTimeMs = 0L
    private var lastTraverseTimeMs = 0L
    private var lastSpokenKey = ""
    private var lastSpokenTimeMs = 0L
    private var lastDeclineKey = ""
    private var lastCompletionTimeMs = 0L
    private var lastUberDiagTimeMs = 0L
    private val scanHandler = Handler(Looper.getMainLooper())
    private var trailingScanRunnable: Runnable? = null
    private var trailingScanPackage: String? = null
    private var lastScanUsedFallback = false
    private var lastScanWindowPackages: List<String> = emptyList()

    companion object {
        var isRunning = false
        var onStateUpdated: (() -> Unit)? = null
    }

    override fun onServiceConnected() {
        super.onServiceConnected()
        isRunning = true
        RouteStackEngine.loadAcceptanceCounts(this)
        RouteStackEngine.onAcceptanceCountsChanged = { RouteStackEngine.saveAcceptanceCounts(this) }
        RouteStackEngine.setAppContext(this)
        RouteStackEngine.loadTripLog(this)
        RouteStackEngine.loadFlexPrefs(this)
        RouteStackEngine.onRouteEvent = { msg ->
            speak(msg)
            StackrEvents.postLog(msg)
            onStateUpdated?.invoke()
        }
        if (BuildConfig.PLAY_ADVISORY_ONLY) RouteStackEngine.autoAcceptEnabled = false
        RouteStackEngine.onRouteActiveChanged = { active ->
            // MileageService is a location foreground service and
            // must be started from a visible Activity. Starting it
            // here (AccessibilityService / background) can throw
            // ForegroundServiceStartNotAllowedException on Android
            // 12+. Activities start it while STACKR is on screen;
            // if a route becomes active later, try start and
            // surface a blocked start instead of swallowing it.
            if (active && LocationFlow.isToggleOn(this)) MileageService.start(this)
            else if (!active) MileageService.stop(this)
        }
        RouteStackEngine.onMileageChanged = { onStateUpdated?.invoke() }
        // v2.3.3 (fix 4): after any stop advance (manual, arrival
        // auto-advance, or BACK undo) re-render the floating pill
        // so it shows the new next stop.
        RouteStackEngine.onStopsChanged = { StackrOverlayManager.refreshPill() }
        tts = TextToSpeech(this, this)
        StackrEvents.postLog("Agent Active • Listening behind Waze")
        StackrOverlayManager.onUserInteractionCallback = { msg ->
            StackrEvents.postLog(msg)
            speak(msg)
            onStateUpdated?.invoke()
        }
        StackrOverlayManager.show(this)
        onStateUpdated?.invoke()
    }

    override fun onInit(status: Int) {
        if (status == TextToSpeech.SUCCESS) {
            tts?.language = Locale.US
            ttsReady = true
        }
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        if (event == null) return
        val pkg = event.packageName?.toString().orEmpty()
        val windowsChanged = event.eventType == AccessibilityEvent.TYPE_WINDOWS_CHANGED
        // v2.3.1 PERF: the OS config already limits this service
        // to the three driver apps — check again here so a stray
        // event can never trigger a tree walk. TYPE_WINDOWS_CHANGED
        // can arrive with a blank package when an Uber offer overlay
        // opens, so those events still scan delivery windows.
        if (!windowsChanged && !isDeliveryPackage(pkg)) return
        // v2.3.1 PERF: throttle the tree walk to once per 500ms.
        // typeWindowContentChanged fires dozens of times a second
        // (map pans, timers, animations) and every event used to
        // walk the whole UI tree. A trailing rescan covers the
        // dropped event so a fast-rendering Uber card is still read
        // after it finishes drawing.
        val now = System.currentTimeMillis()
        val elapsed = now - lastTraverseTimeMs
        if (elapsed < 500L) {
            scheduleTrailingScan(pkg, 500L - elapsed)
            return
        }
        cancelTrailingScan()
        scanOfferWindows(pkg)
    }

    private fun isDeliveryPackage(pkg: String): Boolean =
        pkg == "com.doordash.driverapp" || pkg == "com.grubhub.driver" || pkg == "com.ubercab.driver"

    private fun scheduleTrailingScan(pkg: String, delayMs: Long) {
        if (isDeliveryPackage(pkg) || trailingScanPackage.isNullOrEmpty()) {
            trailingScanPackage = pkg
        }
        if (trailingScanRunnable != null) return
        val runnable = Runnable {
            trailingScanRunnable = null
            val scanPkg = trailingScanPackage.orEmpty()
            trailingScanPackage = null
            scanOfferWindows(scanPkg)
        }
        trailingScanRunnable = runnable
        scanHandler.postDelayed(runnable, delayMs.coerceAtLeast(1L))
    }

    private fun cancelTrailingScan() {
        trailingScanRunnable?.let { scanHandler.removeCallbacks(it) }
        trailingScanRunnable = null
        trailingScanPackage = null
    }

    private fun scanOfferWindows(eventPkg: String) {
        val now = System.currentTimeMillis()
        lastTraverseTimeMs = now
        val roots = deliveryWindowRoots()
        if (roots.isEmpty()) {
            maybeLogUberDiag(eventPkg, hasAcceptButton = false, fullText = "", clickableLabels = emptyList(), now = now)
            return
        }
        val collectedText = StringBuilder()
        val clickableLabels = mutableListOf<String>()
        var hasAcceptButton = false
        var isStopCompletionScreen = false

        fun traverse(node: AccessibilityNodeInfo?) {
            if (node == null) return
            val txt = listOfNotNull(node.text?.toString()?.trim(), node.contentDescription?.toString()?.trim())
                .filter { it.isNotEmpty() }.distinct().joinToString(" ")
              if (txt.isNotEmpty()) {
                collectedText.append(txt).append(" ")
                val lower = txt.lowercase(Locale.US)
                if (Regex("\\b(accept|match)\\b").containsMatchIn(lower)) hasAcceptButton = true
                if (lower.contains("confirm pickup") || lower.contains("complete delivery") || lower.contains("dropoff complete")) isStopCompletionScreen = true
            }
            if (node.isClickable) {
                val label = listOfNotNull(txt.takeIf { it.isNotEmpty() }, node.viewIdResourceName?.substringAfterLast('/'))
                    .filter { it.isNotEmpty() }.distinct().joinToString(":")
                if (label.isNotEmpty() && clickableLabels.size < 12) clickableLabels.add(label.take(48))
            }
            for (i in 0 until node.childCount) traverse(node.getChild(i))
        }

        roots.forEach { traverse(it) }
        val fullText = collectedText.toString().trim()
        val windowPkgs = roots.mapNotNull { it.packageName?.toString() }.distinct()
        val pkg = when {
            isDeliveryPackage(eventPkg) -> eventPkg
            windowPkgs.contains("com.ubercab.driver") -> "com.ubercab.driver"
            else -> windowPkgs.firstOrNull().orEmpty()
        }
        if (pkg.isEmpty()) return
        // v2.4.1: Uber offer cards are gated on payout + time/miles
        // anywhere in the stripped text, independent of order or gap.
        val offerText = if (OfferScreenParser.isUberPackage(pkg)) OfferScreenParser.stripItemPrices(fullText) else fullText
        val offerGate = OfferScreenParser.looksLikeOffer(pkg, fullText, hasAcceptButton)

        maybeLogUberDiag(pkg, hasAcceptButton, fullText, clickableLabels, now, offerGate)
        if (offerGate && !RouteStackEngine.isPaused) {
            val hash = offerText.hashCode()
            if (hash == lastEvaluatedHash && (now - lastEvaluatedTimeMs) < 12_000L) return
            lastEvaluatedHash = hash
            lastEvaluatedTimeMs = now

            val result = RouteStackEngine.evaluateRawScreenText(offerText, pkg, now) ?: return
            StackrEvents.postLog("[${result.verdict}] ${result.reason}")
            val spokenKey = "${result.verdict}|${result.payout}|${result.reason}"
            if (spokenKey != lastSpokenKey || (now - lastSpokenTimeMs) > 60_000L) {
                lastSpokenKey = spokenKey
                lastSpokenTimeMs = now
                speak(result.ttsSpeech)
            }

            // FEATURE 1: a SKIP the driver lets pass counts as a
            // decline, exactly like tapping decline. Dedupe by offer key.
            if (result.verdict == "SKIP" && spokenKey != lastDeclineKey) {
                lastDeclineKey = spokenKey
                RouteStackEngine.recordDecline(result.platform)
            }
            RouteStackEngine.checkGuardTransition()

            val executeAccept: (() -> Unit)? = if (!BuildConfig.PLAY_ADVISORY_ONLY && result.verdict == "STACK" && result.autoAccept) {
                {
                    val freshAcceptNode = findAcceptNodeInDeliveryWindows()
                    if (clickNodeOrParent(freshAcceptNode)) {
                        RouteStackEngine.commitPendingCandidate(result.orderId)
                        RouteStackEngine.recordAccept(result.platform)
                        RouteStackEngine.checkGuardTransition()
                        StackrEvents.postLog("[AUTO-ACCEPTED] ${result.reason}")
                        StackrOverlayManager.refreshPill()
                        if (RouteStackEngine.autoLaunchWaze && result.wazeNavUrl.isNotEmpty()) launchNav(RouteStackEngine.navUrlForNext())
                    }
                    onStateUpdated?.invoke()
                }
            } else null

            // Sideload: the pill tap accepts ANY floor-graded
            // offer (ANCHOR or ON-CORRIDOR add-on), even a red
            // below-floor one — the driver's tap is the decision,
            // no floor gate on it. STACKR taps Accept in the host
            // app itself, then commits the staged candidate.
            // Play: advisory-only — never perform ACTION_CLICK.
            val pillTapAccept: (() -> Unit)? = if (!BuildConfig.PLAY_ADVISORY_ONLY && (result.mode == "ANCHOR" || result.mode == "ON-CORRIDOR")) {
                {
                    val freshAcceptNode = findAcceptNodeInDeliveryWindows()
                    if (clickNodeOrParent(freshAcceptNode)) {
                        RouteStackEngine.commitPendingCandidate(result.orderId)
                        RouteStackEngine.recordAccept(result.platform)
                        RouteStackEngine.checkGuardTransition()
                        StackrEvents.postLog("[PILL-ACCEPTED] ${result.reason}")
                        StackrOverlayManager.refreshPill()
                        if (RouteStackEngine.autoLaunchWaze && result.wazeNavUrl.isNotEmpty()) launchNav(RouteStackEngine.navUrlForNext())
                    }
                    onStateUpdated?.invoke()
                }
            } else null

            StackrOverlayManager.showVerdictFlash(this, result, executeAccept, pillTapAccept,
                onCancelAutoAccept = { RouteStackEngine.recordDecline(result.platform) })
            onStateUpdated?.invoke()
            return
        }

        if (isStopCompletionScreen && RouteStackEngine.activeWaypoints.isNotEmpty() && (now - lastCompletionTimeMs) > 15_000L) {
            lastCompletionTimeMs = now
            val msg = RouteStackEngine.completeNextStop()
            StackrEvents.postLog(msg)
            speak(msg)
            StackrOverlayManager.refreshPill()
            val nextWp = RouteStackEngine.activeWaypoints.firstOrNull()
            if (nextWp != null && RouteStackEngine.autoLaunchWaze) launchNav(RouteStackEngine.navUrlForNext())
            onStateUpdated?.invoke()
        }
    }

    private fun maybeLogUberDiag(
        pkg: String,
        hasAcceptButton: Boolean,
        fullText: String,
        clickableLabels: List<String>,
        now: Long,
        offerGate: Boolean = false
    ) {
        val isUber = pkg == "com.ubercab.driver" || lastScanWindowPackages.contains("com.ubercab.driver")
        // Sideload keeps [UBER-DIAG] on release builds so a live
        // missed offer still leaves the raw window text in the
        // in-app log. Play stays off for store policy.
        if (BuildConfig.PLAY_ADVISORY_ONLY || !isUber || offerGate) return
        if ((now - lastUberDiagTimeMs) <= 10_000L) return
        lastUberDiagTimeMs = now
        StackrEvents.postLog(
            "[UBER-DIAG] accept=" + hasAcceptButton +
                " dollar=" + fullText.contains("$") +
                " windows=[" + lastScanWindowPackages.joinToString("|") + "]" +
                " fallback=" + lastScanUsedFallback +
                " click=[" + clickableLabels.joinToString("|") + "]" +
                " text=" + fullText.take(200)
        )
    }

    private fun deliveryWindowRoots(): List<AccessibilityNodeInfo> {
        val pkgs = setOf("com.doordash.driverapp", "com.grubhub.driver", "com.ubercab.driver")
        val roots = mutableListOf<AccessibilityNodeInfo>()
        val seenPkgs = mutableListOf<String>()
        lastScanUsedFallback = false
        try {
            for (w in windows) {
                val r = w.root ?: continue
                val windowPkg = r.packageName?.toString()
                if (!windowPkg.isNullOrEmpty()) seenPkgs.add(windowPkg)
                if (windowPkg in pkgs) roots.add(r)
            }
        } catch (_: Exception) {}
        lastScanWindowPackages = seenPkgs.distinct()
        if (roots.isEmpty()) {
            val active = rootInActiveWindow
            val activePkg = active?.packageName?.toString()
            if (active != null && activePkg in pkgs) {
                roots.add(active)
                lastScanUsedFallback = true
                if (!activePkg.isNullOrEmpty() && activePkg !in lastScanWindowPackages) {
                    lastScanWindowPackages = lastScanWindowPackages + activePkg
                }
            }
        }
        return roots
    }

    private fun findAcceptNodeInDeliveryWindows(): AccessibilityNodeInfo? {
        for (r in deliveryWindowRoots()) {
            val found = findAcceptNode(r)
            if (found != null) return found
        }
        return null
    }

    private fun findAcceptNode(root: AccessibilityNodeInfo?): AccessibilityNodeInfo? {
        if (root == null) return null
        val txt = listOfNotNull(root.text?.toString()?.trim(), root.contentDescription?.toString()?.trim())
            .joinToString(" ").lowercase(Locale.US)
        if (Regex("\\b(accept|match)\\b").containsMatchIn(txt)) return root
        for (i in 0 until root.childCount) {
            val found = findAcceptNode(root.getChild(i))
            if (found != null) return found
        }
        return null
    }

    private fun clickNodeOrParent(node: AccessibilityNodeInfo?): Boolean {
        if (BuildConfig.PLAY_ADVISORY_ONLY) return false
        var cur = node
        var depth = 0
        while (cur != null && depth < 5) {
            if (cur.isClickable) return cur.performAction(AccessibilityNodeInfo.ACTION_CLICK)
            cur = cur.parent
            depth++
        }
        return false
    }

    private fun launchNav(url: String) {
        if (url.isEmpty()) return
        try {
            startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)).apply { addFlags(Intent.FLAG_ACTIVITY_NEW_TASK) })
        } catch (_: Exception) {}
    }

    fun speak(message: String) {
        if (ttsReady) tts?.speak(message, TextToSpeech.QUEUE_FLUSH, null, "STACKR_TTS")
    }

    override fun onInterrupt() { isRunning = false }
    override fun onUnbind(intent: Intent?): Boolean {
        cancelTrailingScan()
        return super.onUnbind(intent)
    }
    override fun onDestroy() {
        cancelTrailingScan()
        isRunning = false
        StackrOverlayManager.hide()
        tts?.shutdown()
        super.onDestroy()
    }
}
'''

files["app/src/main/java/com/builttoearn/stackr/MileageService.kt"] = r'''package com.builttoearn.stackr

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.IBinder
import androidx.core.app.ActivityCompat
import androidx.core.app.NotificationCompat
import com.google.android.gms.location.LocationCallback
import com.google.android.gms.location.LocationRequest
import com.google.android.gms.location.LocationResult
import com.google.android.gms.location.LocationServices
import com.google.android.gms.location.Priority

// Mileage tracker: foreground service while a route is active. Feeds GPS
// fixes to RouteStackEngine, which accumulates real driven miles and checks
// arrival proximity. Started/stopped by the accessibility service via the
// engine's onRouteActiveChanged callback. If location permission is denied,
// the engine reports "location off" and offers keep working.
class MileageService : Service() {
    private var fused: com.google.android.gms.location.FusedLocationProviderClient? = null
    private var callback: LocationCallback? = null

    override fun onCreate() {
        super.onCreate()
        val channelId = "stackr_mileage"
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(channelId, "STACKR mileage tracking", NotificationManager.IMPORTANCE_LOW)
            (getSystemService(NOTIFICATION_SERVICE) as NotificationManager).createNotificationChannel(channel)
        }
        val notification: Notification = NotificationCompat.Builder(this, channelId)
            .setContentTitle("STACKR tracking miles")
            .setContentText("Mileage counts while your route is active.")
            .setSmallIcon(android.R.drawable.ic_menu_mylocation)
            .setOngoing(true)
            .build()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            startForeground(101, notification, android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION)
        } else {
            startForeground(101, notification)
        }
        fused = LocationServices.getFusedLocationProviderClient(this)
        // v2.3.1 PERF: 15s fixes instead of 5s. The engine ignores
        // moves under 10m and drops fixes under 0.006 mi anyway,
        // so 5s polling only burned battery. Accuracy stays HIGH
        // because mileage math needs real fixes.
        val request = LocationRequest.Builder(Priority.PRIORITY_HIGH_ACCURACY, 15000L)
            .setMinUpdateDistanceMeters(10f)
            .build()
        callback = object : LocationCallback() {
            override fun onLocationResult(result: LocationResult) {
                val loc = result.lastLocation ?: return
                RouteStackEngine.onLocationUpdate(loc.latitude, loc.longitude)
            }
        }
        if (ActivityCompat.checkSelfPermission(this, android.Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED) {
            try { fused?.requestLocationUpdates(request, callback!!, mainLooper) } catch (_: Exception) {}
        } else {
            RouteStackEngine.mileageAvailable = false
            RouteStackEngine.mileageStatus = "location off"
        }
    }

    override fun onDestroy() {
        try { callback?.let { fused?.removeLocationUpdates(it) } } catch (_: Exception) {}
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    companion object {
        fun start(context: Context) {
            try {
                val intent = Intent(context, MileageService::class.java)
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) context.startForegroundService(intent)
                else context.startService(intent)
            } catch (e: Exception) {
                val blocked = e.javaClass.name.contains("ForegroundServiceStartNotAllowedException")
                val msg = if (blocked) {
                    "Mileage tracking could not start from the background. Open STACKR to resume the visible mileage notification."
                } else {
                    "Mileage tracking failed to start (${e.javaClass.simpleName}). Open STACKR and turn Location on."
                }
                StackrEvents.postLog(msg)
                RouteStackEngine.mileageAvailable = false
                RouteStackEngine.mileageStatus = "mileage start blocked"
            }
        }
        fun stop(context: Context) {
            try { context.stopService(Intent(context, MileageService::class.java)) } catch (_: Exception) {}
        }
    }
}
'''

files["app/src/main/java/com/builttoearn/stackr/StackrEvents.kt"] = r'''package com.builttoearn.stackr

import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.asSharedFlow

// v2.3.2 (#4): the log channel. The service, the engine callbacks
// and MainActivity used to pass the latest log line around as a
// static string (StackrAccessibilityService.lastLogMessage) — no
// delivery guarantee, overwrites, stale after the service dies.
// A SharedFlow with replay=1 keeps the latest line for any new
// collector and delivers every new line in order. No DI framework
// needed — one object, tryEmit is thread-safe from any thread.
object StackrEvents {
    private val _log = MutableSharedFlow<String>(replay = 1, extraBufferCapacity = 32)
    val log: SharedFlow<String> = _log.asSharedFlow()

    init {
        _log.tryEmit("Waiting for incoming offer behind Waze...")
    }

    fun postLog(msg: String) {
        _log.tryEmit(msg)
    }
}
'''

files["app/src/main/java/com/builttoearn/stackr/MainActivity.kt"] = r'''package com.builttoearn.stackr

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.location.LocationListener
import android.location.LocationManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.speech.tts.TextToSpeech
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.SeekBar
import android.widget.Switch
import android.widget.TextView
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.activity.result.IntentSenderRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.app.ActivityCompat
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.lifecycle.lifecycleScope
import com.google.android.gms.common.api.ResolvableApiException
import com.google.android.gms.location.LocationServices
import kotlinx.coroutines.launch
import java.util.Locale

class MainActivity : AppCompatActivity(), TextToSpeech.OnInitListener {
    private lateinit var statusBadge: TextView
    private lateinit var overlayBadge: TextView
    private lateinit var lastEventText: TextView
    // v2.3.6: the route view (route summary, stops, mileage,
    // BACK / Complete / Reset / Navigate / Pause) moved to the
    // separate Map screen (activity_map.xml / MapActivity).
    // Settings keeps sliders, permissions, Flex and About only.
    private var localTts: TextToSpeech? = null
    private var simStep = 0
    // v2.3.2 (#1): the four switches are fields now so refreshUi()
    // can re-sync them from engine state whenever the background
    // service changes something — they used to be onCreate locals
    // set once and never updated again.
    private lateinit var switchOverlay: Switch
    private lateinit var switchAutoAccept: Switch
    private lateinit var switchWaze: Switch
    private lateinit var switchDeadhead: Switch
    private lateinit var switchLocation: Switch
    private var overlayPermissionPending = false
    // v2.3.2 (#2): overlay permission goes through a launcher so
    // the result is observed. A deny reverts the switch instead
    // of leaving it stuck On.
    private val overlayPermissionLauncher = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) {
        overlayPermissionPending = false
        if (Settings.canDrawOverlays(this)) {
            StackrOverlayManager.isOverlayEnabled = true
            StackrOverlayManager.show(this)
            StackrEvents.postLog("Floating pill on.")
            switchOverlay.isChecked = true
        } else {
            StackrOverlayManager.isOverlayEnabled = false
            switchOverlay.isChecked = false
            StackrEvents.postLog("Overlay permission denied — floating pill stays off.")
        }
        refreshUi()
    }
    // v2.3.6: Location toggle launchers — same pattern as the
    // overlay launcher above. Permission first, then the system
    // location-settings prompt. A deny/cancel reverts the
    // switch instead of leaving it stuck On.
    private var locationSettingsPending = false
    private var suppressLocationListener = false
    private var locationManager: LocationManager? = null
    private var locationListener: LocationListener? = null
    private val locationPermissionLauncher = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (granted) {
            checkLocationSettings()
        } else {
            LocationFlow.setToggleOn(this, false)
            RouteStackEngine.mileageAvailable = false
            RouteStackEngine.mileageStatus = "location off"
            StackrEvents.postLog("Location permission denied — mileage stays paused.")
            setLocationSwitchChecked(false)
            refreshUi()
        }
    }
    private val notificationPermissionLauncher = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (!granted) StackrEvents.postLog("Notifications off — mileage tracking still works, but the ongoing notice may be hidden.")
    }
    private val locationSettingsLauncher = registerForActivityResult(ActivityResultContracts.StartIntentSenderForResult()) { result ->
        locationSettingsPending = false
        if (result.resultCode == RESULT_OK) {
            LocationFlow.setToggleOn(this, true)
            requestGpsUpdates()
            startMileageServiceFromForeground()
            StackrEvents.postLog("Location on — mileage tracking.")
            setLocationSwitchChecked(true)
        } else {
            LocationFlow.setToggleOn(this, false)
            StackrEvents.postLog("Location left off — mileage stays paused.")
            setLocationSwitchChecked(false)
        }
        refreshUi()
    }
    private lateinit var seekAreaGap: SeekBar
    private lateinit var valAreaGap: TextView
    private lateinit var seekDetourMins: SeekBar
    private lateinit var valDetourMins: TextView
    private lateinit var seekDetourMiles: SeekBar
    private lateinit var valDetourMiles: TextView
    private lateinit var seekAnchorMile: SeekBar
    private lateinit var valAnchorMile: TextView
    private lateinit var seekAnchorHour: SeekBar
    private lateinit var valAnchorHour: TextView
    private lateinit var seekMargMile: SeekBar
    private lateinit var valMargMile: TextView
    private lateinit var seekMargHour: SeekBar
    private lateinit var valMargHour: TextView
    private lateinit var seekSlaBuffer: SeekBar
    private lateinit var valSlaBuffer: TextView
    private lateinit var seekGuardThreshold: SeekBar
    private lateinit var valGuardThreshold: TextView
    private lateinit var acceptRateText: TextView
    private lateinit var flexStatusText: TextView
    private lateinit var homeStatusText: TextView
    private lateinit var etFlexStation: EditText
    private lateinit var etFlexStart: EditText
    private lateinit var etFlexEnd: EditText
    private lateinit var etFlexPay: EditText
    private lateinit var etHomeAddress: EditText
    private lateinit var switchFinishHome: Switch
    private var pendingFlexStation: String = "Lockbourne VOH3"

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        WindowCompat.setDecorFitsSystemWindows(window, false)
        setContentView(R.layout.activity_main)
        applyStackrWindowInsets()
        requestNotificationPermissionIfNeeded()
        RouteStackEngine.loadAcceptanceCounts(this)
        RouteStackEngine.onAcceptanceCountsChanged = {
            RouteStackEngine.saveAcceptanceCounts(this)
            runOnUiThread { refreshUi() }
        }
        RouteStackEngine.setAppContext(this)
        RouteStackEngine.loadTripLog(this)
        RouteStackEngine.loadFlexPrefs(this)
        val navPrefs = getSharedPreferences("stackr_nav", MODE_PRIVATE)
        RouteStackEngine.navApp = navPrefs.getString("nav_app", "Google Maps") ?: "Google Maps"
        localTts = TextToSpeech(this, this)

        statusBadge = findViewById(R.id.statusBadge)
        overlayBadge = findViewById(R.id.overlayBadge)
        lastEventText = findViewById(R.id.lastEventText)

        // v2.3.6: START DELIVERING opens the Map screen. The
        // Settings screen is settings only — the route lives on
        // the Map screen now.
        val btnStartDelivering = findViewById<Button>(R.id.btnStartDelivering)
        btnStartDelivering.setOnClickListener {
            startActivity(Intent(this, MapActivity::class.java).apply { addFlags(Intent.FLAG_ACTIVITY_REORDER_TO_FRONT) })
        }

        val btnAccessibility = findViewById<Button>(R.id.btnEnableAccessibility)
        val btnOverlayPerm = findViewById<Button>(R.id.btnEnableOverlay)
        switchOverlay = findViewById(R.id.switchOverlay)
        switchAutoAccept = findViewById(R.id.switchAutoAccept)
        switchWaze = findViewById(R.id.switchWaze)
        switchDeadhead = findViewById(R.id.switchDeadhead)
        switchLocation = findViewById(R.id.switchLocation)
        seekAreaGap = findViewById(R.id.seekAreaGap)
        valAreaGap = findViewById(R.id.valAreaGap)
        seekDetourMins = findViewById(R.id.seekDetourMins)
        valDetourMins = findViewById(R.id.valDetourMins)
        seekDetourMiles = findViewById(R.id.seekDetourMiles)
        valDetourMiles = findViewById(R.id.valDetourMiles)
        seekAnchorMile = findViewById(R.id.seekAnchorMile)
        valAnchorMile = findViewById(R.id.valAnchorMile)
        seekAnchorHour = findViewById(R.id.seekAnchorHour)
        valAnchorHour = findViewById(R.id.valAnchorHour)
        seekMargMile = findViewById(R.id.seekMargMile)
        valMargMile = findViewById(R.id.valMargMile)
        seekMargHour = findViewById(R.id.seekMargHour)
        valMargHour = findViewById(R.id.valMargHour)
        seekSlaBuffer = findViewById(R.id.seekSlaBuffer)
        valSlaBuffer = findViewById(R.id.valSlaBuffer)
        seekGuardThreshold = findViewById(R.id.seekGuardThreshold)
        valGuardThreshold = findViewById(R.id.valGuardThreshold)
        acceptRateText = findViewById(R.id.acceptRateText)
        val btnSimulatePing = findViewById<Button>(R.id.btnSimulatePing)
        flexStatusText = findViewById(R.id.flexStatusText)
        homeStatusText = findViewById(R.id.homeStatusText)
        etFlexStation = findViewById(R.id.etFlexStation)
        etFlexStart = findViewById(R.id.etFlexStart)
        etFlexEnd = findViewById(R.id.etFlexEnd)
        etFlexPay = findViewById(R.id.etFlexPay)
        etHomeAddress = findViewById(R.id.etHomeAddress)
        switchFinishHome = findViewById(R.id.switchFinishHome)
        val btnFlexVOH3 = findViewById<Button>(R.id.btnFlexVOH3)
        val btnFlexUOH4 = findViewById<Button>(R.id.btnFlexUOH4)
        val btnFlexStationHere = findViewById<Button>(R.id.btnFlexStationHere)
        val btnStartFlex = findViewById<Button>(R.id.btnStartFlex)
        val btnFlexDone = findViewById<Button>(R.id.btnFlexDone)
        val btnEndReturn = findViewById<Button>(R.id.btnEndReturn)
        val btnSetHome = findViewById<Button>(R.id.btnSetHome)

        etFlexStation.setText(pendingFlexStation)
        switchFinishHome.isChecked = RouteStackEngine.finishCloseToHome

        btnFlexVOH3.setOnClickListener { pendingFlexStation = "Lockbourne VOH3"; etFlexStation.setText(pendingFlexStation); refreshUi() }
        btnFlexUOH4.setOnClickListener { pendingFlexStation = "Columbus UOH4"; etFlexStation.setText(pendingFlexStation); refreshUi() }
        btnFlexStationHere.setOnClickListener {
            RouteStackEngine.flexStationPinLat = RouteStackEngine.driverLat
            RouteStackEngine.flexStationPinLng = RouteStackEngine.driverLng
            StackrEvents.postLog("Flex station pinned at your current location.")
            refreshUi()
        }

        btnStartFlex.setOnClickListener {
            val station = etFlexStation.text.toString().trim().ifBlank { pendingFlexStation }
            val startMs = parseBlockTime(etFlexStart.text.toString().trim())
            val endMs = parseBlockTime(etFlexEnd.text.toString().trim())
            val pay = etFlexPay.text.toString().trim().toDoubleOrNull()
            if (startMs == null || endMs == null || endMs <= startMs || pay == null) {
                StackrEvents.postLog("Flex block needs a station, start/end times like 2:15 PM, and a pay amount.")
                refreshUi()
                return@setOnClickListener
            }
            pendingFlexStation = station
            RouteStackEngine.startFlexBlock(station, startMs, endMs, pay)
            StackrEvents.postLog("Flex block entered: $station.")
            StackrOverlayManager.refreshPill()
            refreshUi()
        }

        btnFlexDone.setOnClickListener {
            RouteStackEngine.endFlexBlock()
            StackrEvents.postLog("Flex block done — return mode on.")
            StackrOverlayManager.refreshPill()
            refreshUi()
        }

        btnEndReturn.setOnClickListener {
            RouteStackEngine.endReturnMode()
            localTts?.speak("Return trip done.", TextToSpeech.QUEUE_FLUSH, null, "FLEX")
            StackrEvents.postLog("Return trip done.")
            StackrOverlayManager.refreshPill()
            refreshUi()
        }

        btnSetHome.setOnClickListener {
            val typed = etHomeAddress.text.toString().trim()
            if (typed.isNotBlank()) {
                if (RouteStackEngine.isKnownZone(typed)) {
                    val (hLat, hLng) = RouteStackEngine.resolveCoords(typed, RouteStackEngine.driverLat, RouteStackEngine.driverLng)
                    RouteStackEngine.setHome(hLat, hLng, typed)
                    RouteStackEngine.saveFlexPrefs(this)
                    StackrEvents.postLog("Home set to $typed.")
                } else {
                    StackrEvents.postLog("Address not recognized — stand at home and tap SET HOME HERE.")
                }
            } else {
                RouteStackEngine.setHome(RouteStackEngine.driverLat, RouteStackEngine.driverLng, "Home")
                RouteStackEngine.saveFlexPrefs(this)
                StackrEvents.postLog("Home set to your current location.")
            }
            refreshUi()
        }

        switchFinishHome.setOnCheckedChangeListener { _, isChecked ->
            RouteStackEngine.finishCloseToHome = isChecked
            RouteStackEngine.saveFlexPrefs(this)
            if (isChecked) localTts?.speak("Finish close to home is on — only stacking orders that end near home.", TextToSpeech.QUEUE_FLUSH, null, "FLEX")
            refreshUi()
        }

        // v2.3.6: Complete / BACK / Reset / Navigate / Pause
        // live on the Map screen now (MapActivity) — not here.

        btnAccessibility.setOnClickListener { showAccessibilityDisclosure() }
        btnOverlayPerm.setOnClickListener { openOverlayPermissionSettings() }

        switchOverlay.isChecked = StackrOverlayManager.isOverlayEnabled
        if (BuildConfig.PLAY_ADVISORY_ONLY) {
            RouteStackEngine.autoAcceptEnabled = false
            switchAutoAccept.visibility = View.GONE
        }
        switchAutoAccept.isChecked = RouteStackEngine.autoAcceptEnabled
        switchWaze.isChecked = RouteStackEngine.autoLaunchWaze
        switchDeadhead.isChecked = RouteStackEngine.deadheadMode
        // v2.3.6: the Location switch shows the real state —
        // toggle pref AND permission AND system location on.
        switchLocation.isChecked = LocationFlow.isToggleOn(this) && LocationFlow.isLocationReady(this)

        switchOverlay.setOnCheckedChangeListener { _, isChecked ->
            if (isChecked) {
                if (Settings.canDrawOverlays(this)) {
                    StackrOverlayManager.isOverlayEnabled = true
                    StackrOverlayManager.show(this)
                } else {
                    // v2.3.2 (#2): do NOT claim the overlay is on
                    // yet — the launcher result decides. While the
                    // settings screen is open, refreshUi() skips
                    // re-syncing this switch (overlayPermissionPending).
                    overlayPermissionPending = true
                    openOverlayPermissionSettings()
                }
            } else {
                StackrOverlayManager.isOverlayEnabled = false
                StackrOverlayManager.hide()
            }
            refreshUi()
        }

        switchAutoAccept.setOnCheckedChangeListener { _, isChecked ->
            if (BuildConfig.PLAY_ADVISORY_ONLY) {
                RouteStackEngine.autoAcceptEnabled = false
                return@setOnCheckedChangeListener
            }
            RouteStackEngine.autoAcceptEnabled = isChecked
            StackrOverlayManager.refreshPill()
        }
        switchWaze.setOnCheckedChangeListener { _, isChecked -> RouteStackEngine.autoLaunchWaze = isChecked }
        switchDeadhead.setOnCheckedChangeListener { _, isChecked -> RouteStackEngine.deadheadMode = isChecked }
        switchLocation.setOnCheckedChangeListener { _, isChecked ->
            if (suppressLocationListener) return@setOnCheckedChangeListener
            if (isChecked) {
                ensureLocationEnabled()
            } else {
                LocationFlow.setToggleOn(this, false)
                stopGpsUpdates()
                MileageService.stop(this)
                RouteStackEngine.mileageAvailable = false
                RouteStackEngine.mileageStatus = "location off"
                StackrEvents.postLog("Location off — mileage paused.")
                refreshUi()
            }
        }

        fun bindSlider(seek: SeekBar, label: TextView, prefKey: String, minVal: Double, maxVal: Double, step: Double, startVal: Double, format: (Double) -> String, apply: (Double) -> Unit) {
            val prefs = getSharedPreferences("stackr_limits", MODE_PRIVATE)
            var value = prefs.getFloat(prefKey, startVal.toFloat()).toDouble()
            if (value < minVal) value = minVal
            if (value > maxVal) value = maxVal
            apply(value)
            val steps = ((maxVal - minVal) / step).toInt()
            seek.max = steps
            seek.progress = ((value - minVal) / step).toInt()
            label.text = format(value)
            seek.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(s: SeekBar?, p: Int, fromUser: Boolean) {
                    val v = minVal + p * step
                    label.text = format(v)
                    apply(v)
                    prefs.edit().putFloat(prefKey, v.toFloat()).apply()
                }
                override fun onStartTrackingTouch(s: SeekBar?) {}
                override fun onStopTrackingTouch(s: SeekBar?) {}
            })
        }
        bindSlider(seekAreaGap, valAreaGap, "area_gap", 0.0, 20.0, 1.0, RouteStackEngine.maxAreaGapMiles, { v -> "${v.toInt()} mi" }, { v -> RouteStackEngine.maxAreaGapMiles = v })
        bindSlider(seekDetourMins, valDetourMins, "detour_mins", 0.0, 30.0, 1.0, RouteStackEngine.maxDetourMins, { v -> "${v.toInt()} min" }, { v -> RouteStackEngine.maxDetourMins = v })
        bindSlider(seekDetourMiles, valDetourMiles, "detour_miles", 0.0, 20.0, 1.0, RouteStackEngine.maxDetourMiles, { v -> "${v.toInt()} mi" }, { v -> RouteStackEngine.maxDetourMiles = v })
        bindSlider(seekAnchorMile, valAnchorMile, "anchor_mile", 0.5, 3.0, 0.05, RouteStackEngine.anchorMinPerMile, { v -> "$" + "%.2f".format(v) + "/mi" }, { v -> RouteStackEngine.anchorMinPerMile = v })
        bindSlider(seekAnchorHour, valAnchorHour, "anchor_hour", 10.0, 60.0, 1.0, RouteStackEngine.anchorMinPerHour, { v -> "$" + v.toInt() + "/hr" }, { v -> RouteStackEngine.anchorMinPerHour = v })
        bindSlider(seekMargMile, valMargMile, "marg_mile", 0.5, 4.0, 0.05, RouteStackEngine.marginalMinPerMile, { v -> "$" + "%.2f".format(v) + "/mi" }, { v -> RouteStackEngine.marginalMinPerMile = v })
        bindSlider(seekMargHour, valMargHour, "marg_hour", 10.0, 70.0, 1.0, RouteStackEngine.marginalMinPerHour, { v -> "$" + v.toInt() + "/hr" }, { v -> RouteStackEngine.marginalMinPerHour = v })
        bindSlider(seekSlaBuffer, valSlaBuffer, "sla_buffer", 0.0, 15.0, 1.0, RouteStackEngine.slaSafetyBufferMins, { v -> "${v.toInt()} min" }, { v -> RouteStackEngine.slaSafetyBufferMins = v })
        bindSlider(seekGuardThreshold, valGuardThreshold, "guard_threshold", 0.0, 100.0, 1.0, RouteStackEngine.guardThresholdPct, { v -> "${v.toInt()}%" }, { v -> RouteStackEngine.guardThresholdPct = v })

        btnAccessibility.setOnClickListener { showAccessibilityDisclosure() }
        btnOverlayPerm.setOnClickListener { openOverlayPermissionSettings() }

        findViewById<TextView>(R.id.privacyPolicyLink).setOnClickListener {
            startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(getString(R.string.privacy_policy_url))))
        }
        findViewById<TextView>(R.id.versionFooter).text =
            if (BuildConfig.PLAY_ADVISORY_ONLY) "STACKR v2.4.1-uber-fix • Play advisory • Local AI Ops"
            else "STACKR v2.4.1-uber-fix • Sideload • Local AI Ops"

        btnSimulatePing.setOnClickListener {
            // Optional manual test trigger for simulation
            RouteStackEngine.activateRouteSession("simulated_ping")
            runNextSimulationPing()
        }
        StackrAccessibilityService.onStateUpdated = { runOnUiThread { refreshUi() } }

        // v2.3.2 (#4): log lines arrive on the StackrEvents
        // SharedFlow now — this collector owns lastEventText and
        // refreshUi() no longer reads a static string.
        lifecycleScope.launch {
            StackrEvents.log.collect { msg -> lastEventText.text = msg }
        }

        if (Settings.canDrawOverlays(this) && StackrOverlayManager.isOverlayEnabled) StackrOverlayManager.show(this)
        // v2.3.6: only auto-start GPS when the Location toggle
        // is on (it defaults on, so upgrades behave as before).
        if (LocationFlow.isToggleOn(this)) requestGpsUpdates()
        startMileageServiceFromForeground()
        refreshUi()
    }

    private fun applyStackrWindowInsets() {
        val root = findViewById<View>(R.id.rootScroll)
        val base = (16 * resources.displayMetrics.density).toInt()
        ViewCompat.setOnApplyWindowInsetsListener(root) { v, insets ->
            val bars = insets.getInsets(WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout())
            v.setPadding(base + bars.left, base + bars.top, base + bars.right, base + bars.bottom)
            insets
        }
        ViewCompat.requestApplyInsets(root)
    }

    private fun requestNotificationPermissionIfNeeded() {
        if (Build.VERSION.SDK_INT >= 33 &&
            ActivityCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            notificationPermissionLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
        }
    }

    private fun showAccessibilityDisclosure() {
        val message = if (BuildConfig.PLAY_ADVISORY_ONLY) {
            "STACKR uses Accessibility to read offer cards only in DoorDash, Grubhub, and Uber Eats so it can grade pay per mile and per hour on this device and show a floating HUD. This Play Store build never taps, accepts, or declines offers. Offer, mileage, and trip data stay on this phone and are never uploaded. It does not read passwords, messages, or other apps."
        } else {
            "STACKR reads offer cards only in DoorDash, Grubhub, and Uber Eats, to grade pay per mile and per hour. If auto-accept is on, it taps Accept only on stacked add-on offers - your first order is never auto-accepted, and you get a 3-second cancel window. Offer, mileage, and trip data stay on this phone. It does not read passwords, messages, or other apps."
        }
        AlertDialog.Builder(this)
            .setTitle("How STACKR uses Accessibility")
            .setMessage(message)
            .setPositiveButton("I understand - continue") { _, _ -> startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)) }
            .setNegativeButton("Cancel", null)
            .show()
    }

    private fun startMileageServiceFromForeground() {
        if (LocationFlow.isToggleOn(this) && LocationFlow.isLocationReady(this)) {
            MileageService.start(this)
        }
    }

    private fun openOverlayPermissionSettings() {
        // v2.3.2 (#2): launched through the result launcher so a
        // deny is observed and the switch is reverted.
        overlayPermissionLauncher.launch(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:$packageName")))
    }

    override fun onInit(status: Int) {
        if (status == TextToSpeech.SUCCESS) localTts?.language = Locale.US
    }

    override fun onResume() {
        super.onResume()
        // v2.3.2 (#2): if the permission was revoked while the app
        // was backgrounded, drop the overlay intent so the switch
        // cannot claim On with no permission behind it.
        if (!Settings.canDrawOverlays(this) && StackrOverlayManager.isOverlayEnabled) {
            StackrOverlayManager.isOverlayEnabled = false
        }
        if (Settings.canDrawOverlays(this) && StackrOverlayManager.isOverlayEnabled) StackrOverlayManager.show(this)
        // v2.3.6: re-point the service's state callback at this
        // screen — MapActivity sets it to itself while open, and
        // coming back here must restore it.
        StackrAccessibilityService.onStateUpdated = { runOnUiThread { refreshUi() } }
        startMileageServiceFromForeground()
        refreshUi()
    }

    private fun requestGpsUpdates() {
        if (ActivityCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED) {
            ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.ACCESS_FINE_LOCATION), 101)
            RouteStackEngine.mileageAvailable = false
            RouteStackEngine.mileageStatus = "location off"
            return
        }
        // v2.3.6: keep the listener so the Location toggle can
        // stop updates again; drop any previous registration
        // first so repeated calls never stack listeners.
        stopGpsUpdates()
        try {
            val lm = getSystemService(LOCATION_SERVICE) as LocationManager
            val listener = LocationListener { loc ->
                RouteStackEngine.driverLat = loc.latitude
                RouteStackEngine.driverLng = loc.longitude
            }
            locationManager = lm
            locationListener = listener
            lm.requestLocationUpdates(LocationManager.GPS_PROVIDER, 5000L, 25f, listener)
        } catch (_: Exception) {}
    }

    private fun stopGpsUpdates() {
        try {
            locationListener?.let { locationManager?.removeUpdates(it) }
        } catch (_: Exception) {}
        locationManager = null
        locationListener = null
    }

    // v2.3.6: the Location toggle / banner enable flow.
    // Permission first, then the system location-settings
    // prompt (SettingsClient). Nothing is enabled silently.
    private fun ensureLocationEnabled() {
        if (!LocationFlow.isPermissionGranted(this)) {
            locationPermissionLauncher.launch(Manifest.permission.ACCESS_FINE_LOCATION)
            return
        }
        checkLocationSettings()
    }

    private fun checkLocationSettings() {
        LocationServices.getSettingsClient(this)
            .checkLocationSettings(LocationFlow.buildSettingsRequest())
            .addOnSuccessListener {
                LocationFlow.setToggleOn(this, true)
                requestGpsUpdates()
                startMileageServiceFromForeground()
                StackrEvents.postLog("Location on — mileage tracking.")
                setLocationSwitchChecked(true)
                refreshUi()
            }
            .addOnFailureListener { e ->
                if (e is ResolvableApiException) {
                    locationSettingsPending = true
                    try {
                        locationSettingsLauncher.launch(IntentSenderRequest.Builder(e.resolution.intentSender).build())
                    } catch (_: Exception) {
                        locationSettingsPending = false
                        LocationFlow.setToggleOn(this, false)
                        StackrEvents.postLog("Could not open the location prompt — turn location on in system settings.")
                        setLocationSwitchChecked(false)
                        refreshUi()
                    }
                } else {
                    LocationFlow.setToggleOn(this, false)
                    StackrEvents.postLog("Location unavailable — mileage stays paused.")
                    setLocationSwitchChecked(false)
                    refreshUi()
                }
            }
    }

    private fun restartMileageServiceIfRouting() {
        // MileageService only requests fixes in onCreate, so a
        // route already active needs a restart before the first
        // fix after location is enabled can arrive.
        startMileageServiceFromForeground()
    }

    private fun setLocationSwitchChecked(checked: Boolean) {
        if (switchLocation.isChecked == checked) return
        suppressLocationListener = true
        switchLocation.isChecked = checked
        suppressLocationListener = false
    }

    private fun syncLocationSwitch() {
        if (locationSettingsPending) return
        setLocationSwitchChecked(LocationFlow.isToggleOn(this) && LocationFlow.isLocationReady(this))
    }

    private fun runNextSimulationPing() {
        simStep = (simStep % 4) + 1
        when (simStep) {
            1 -> {
                RouteStackEngine.resetRoute()
                RouteStackEngine.flexBlock = null
                RouteStackEngine.isReturnMode = false
                RouteStackEngine.driverLat = 39.9612
                RouteStackEngine.driverLng = -82.9988
                val res = RouteStackEngine.evaluateStructuredOffer("DoorDash", 22.50, 11.2, 22.0, "Short North", "Westerville", 14.0, 42.0)
                StackrEvents.postLog("[SIM 1: ${res.verdict}] ${res.reason}")
                localTts?.speak(res.ttsSpeech, TextToSpeech.QUEUE_FLUSH, null, "SIM")
                StackrOverlayManager.showVerdictFlash(this, res, flashTimeoutMs = 8000L, onConfirmAutoAccept = {
                    RouteStackEngine.commitPendingCandidate(res.orderId)
                    runOnUiThread { refreshUi() }
                }, onPillTapAccept = {
                    RouteStackEngine.commitPendingCandidate(res.orderId)
                    runOnUiThread { refreshUi() }
                })
            }
            2 -> {
                if (RouteStackEngine.activeWaypoints.firstOrNull()?.stopType == "PICKUP") RouteStackEngine.completeNextStop()
                RouteStackEngine.driverLat = 40.0280
                RouteStackEngine.driverLng = -83.0180
                // SIM 2: cross-app add-on — GrubHub joins the DoorDash anchor on one route.
                val res = RouteStackEngine.evaluateStructuredOffer("GrubHub", 8.50, 7.4, 16.0, "Clintonville", "Westerville", 15.0, 38.0)
                StackrEvents.postLog("[SIM 2: ${res.verdict}] ${res.reason}")
                localTts?.speak(res.ttsSpeech, TextToSpeech.QUEUE_FLUSH, null, "SIM")
                StackrOverlayManager.showVerdictFlash(this, res, flashTimeoutMs = 8000L, onConfirmAutoAccept = {
                    RouteStackEngine.commitPendingCandidate(res.orderId)
                    runOnUiThread { refreshUi() }
                }, onPillTapAccept = {
                    RouteStackEngine.commitPendingCandidate(res.orderId)
                    runOnUiThread { refreshUi() }
                })
            }
            3 -> {
                // SIM 3: third app joins a two-app route - UberEats stacks onto DD + GH (three-app limit).
                val res = RouteStackEngine.evaluateStructuredOffer("UberEats", 11.00, 9.0, 19.0, "Hilliard", "Grove City", 15.0, 35.0)
                StackrEvents.postLog("[SIM 3: ${res.verdict}] ${res.reason}")
                localTts?.speak(res.ttsSpeech, TextToSpeech.QUEUE_FLUSH, null, "SIM")
                StackrOverlayManager.showVerdictFlash(this, res, flashTimeoutMs = 8000L)
            }
            4 -> {
                // SIM 4: Flex pre-block stack — Lockbourne block starts in 2h;
                // a DoorDash offer ending at Lockbourne before the block stacks with a FLEX badge.
                RouteStackEngine.resetRoute()
                RouteStackEngine.flexBlock = null
                RouteStackEngine.isReturnMode = false
                RouteStackEngine.driverLat = 39.9612
                RouteStackEngine.driverLng = -82.9988
                val nowMs = System.currentTimeMillis()
                RouteStackEngine.startFlexBlock("Lockbourne VOH3", nowMs + 120L * 60_000L, nowMs + 300L * 60_000L, 96.00)
                val res = RouteStackEngine.evaluateStructuredOffer("DoorDash", 12.00, 6.0, 15.0, "Short North", "Lockbourne", 14.0, 38.0)
                StackrEvents.postLog("[SIM 4: ${res.verdict}] ${res.reason}")
                localTts?.speak(res.ttsSpeech, TextToSpeech.QUEUE_FLUSH, null, "SIM")
                StackrOverlayManager.showVerdictFlash(this, res, flashTimeoutMs = 8000L, onConfirmAutoAccept = {
                    RouteStackEngine.commitPendingCandidate(res.orderId)
                    runOnUiThread { refreshUi() }
                }, onPillTapAccept = {
                    RouteStackEngine.commitPendingCandidate(res.orderId)
                    runOnUiThread { refreshUi() }
                })
            }
        }
        refreshUi()
    }

    private fun parseBlockTime(text: String): Long? {
        if (text.isBlank()) return null
        for (pattern in listOf("h:mm a", "HH:mm", "h:mm")) {
            try {
                val sdf = java.text.SimpleDateFormat(pattern, Locale.US)
                sdf.isLenient = false
                val parsed = sdf.parse(text) ?: continue
                val cal = java.util.Calendar.getInstance()
                val tcal = java.util.Calendar.getInstance()
                tcal.time = parsed
                cal.set(java.util.Calendar.HOUR_OF_DAY, tcal.get(java.util.Calendar.HOUR_OF_DAY))
                cal.set(java.util.Calendar.MINUTE, tcal.get(java.util.Calendar.MINUTE))
                cal.set(java.util.Calendar.SECOND, 0)
                cal.set(java.util.Calendar.MILLISECOND, 0)
                return cal.timeInMillis
            } catch (_: Exception) {}
        }
        return null
    }

    private fun refreshUi() {
        val agentActive = StackrAccessibilityService.isRunning
        statusBadge.text = if (agentActive) "● SCREEN AGENT LIVE" else "○ SCREEN AGENT OFF"
        statusBadge.setTextColor(if (agentActive) 0xFF19C37D.toInt() else 0xFFFF4D4F.toInt())

        val canOverlay = Settings.canDrawOverlays(this)
        overlayBadge.text = if (canOverlay) "● FLOATING PILL READY" else "○ OVERLAY PERMISSION NEEDED"
        overlayBadge.setTextColor(if (canOverlay) 0xFF19C37D.toInt() else 0xFFFFCC4D.toInt())

        // v2.3.2 (#4): lastEventText is owned by the StackrEvents
        // collector now, not by refreshUi() — the old static read
        // is gone.
        acceptRateText.text = RouteStackEngine.acceptanceSummaryText()
        flexStatusText.text = RouteStackEngine.flexStatusText()
        homeStatusText.text = RouteStackEngine.homeStatusText()
        // v2.3.6: mileage, nav toggle, pause, route summary and
        // stops list live on the Map screen now (MapActivity
        // refreshes them) — not here.
        // v2.3.2 (#1): re-sync every switch from engine state on
        // each refresh — the background service changes these and
        // the switches used to go stale. The != guard keeps the
        // re-sync from re-firing the checked-change listeners.
        // The overlay switch is skipped while a permission
        // request is in flight (overlayPermissionPending).
        if (!overlayPermissionPending && switchOverlay.isChecked != StackrOverlayManager.isOverlayEnabled) switchOverlay.isChecked = StackrOverlayManager.isOverlayEnabled
        if (!BuildConfig.PLAY_ADVISORY_ONLY && switchAutoAccept.isChecked != RouteStackEngine.autoAcceptEnabled) switchAutoAccept.isChecked = RouteStackEngine.autoAcceptEnabled
        if (switchWaze.isChecked != RouteStackEngine.autoLaunchWaze) switchWaze.isChecked = RouteStackEngine.autoLaunchWaze
        if (switchDeadhead.isChecked != RouteStackEngine.deadheadMode) switchDeadhead.isChecked = RouteStackEngine.deadheadMode
        if (switchFinishHome.isChecked != RouteStackEngine.finishCloseToHome) switchFinishHome.isChecked = RouteStackEngine.finishCloseToHome
        // v2.3.6: re-sync the Location switch from the real
        // state (toggle pref AND permission AND system
        // location on) — e.g. after the driver flips system
        // location on/off while the app is open.
        syncLocationSwitch()
    }

    override fun onDestroy() {
        localTts?.shutdown()
        super.onDestroy()
    }
}
'''

files["app/src/main/java/com/builttoearn/stackr/MapActivity.kt"] = r'''package com.builttoearn.stackr

import android.Manifest
import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.view.View
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import androidx.activity.result.IntentSenderRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.lifecycle.lifecycleScope
import com.google.android.gms.common.api.ResolvableApiException
import com.google.android.gms.location.LocationServices
import kotlinx.coroutines.launch
import java.util.Locale

// v2.3.6: the Map screen — the route view, split out of the
// single Settings screen. Opened from Settings via START
// DELIVERING; the gear goes back to Settings. No hamburger
// menu. The map itself is Google Maps (opened by NAVIGATE) —
// there is no Maps SDK in the app, so this screen shows the
// live route, stops and mileage above the nav buttons.
class MapActivity : AppCompatActivity() {
    private lateinit var routeSummaryText: TextView
    private lateinit var stopsListText: TextView
    private lateinit var mileageText: TextView
    private lateinit var lastEventText: TextView
    private lateinit var mapStatusText: TextView
    private lateinit var mapNextText: TextView
    private lateinit var btnNavApp: Button
    private lateinit var btnNavigateNext: Button
    private lateinit var btnPause: Button
    private lateinit var locationBanner: LinearLayout
    // v2.3.6: Map-screen copy of the Settings location-enable
    // flow — the banner button runs the same prompt the
    // Settings toggle triggers (permission, then the system
    // location-settings prompt). A deny/cancel leaves the
    // banner up instead of claiming location is on.
    private var locationSettingsPending = false
    private val locationPermissionLauncher = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if (granted) {
            checkLocationSettings()
        } else {
            LocationFlow.setToggleOn(this, false)
            RouteStackEngine.mileageAvailable = false
            RouteStackEngine.mileageStatus = "location off"
            StackrEvents.postLog("Location permission denied — mileage stays paused.")
            refreshUi()
        }
    }
    private val locationSettingsLauncher = registerForActivityResult(ActivityResultContracts.StartIntentSenderForResult()) { result ->
        locationSettingsPending = false
        if (result.resultCode == RESULT_OK) {
            LocationFlow.setToggleOn(this, true)
            startMileageServiceFromForeground()
            StackrEvents.postLog("Location on — mileage tracking.")
        } else {
            LocationFlow.setToggleOn(this, false)
            StackrEvents.postLog("Location left off — mileage stays paused.")
        }
        refreshUi()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        WindowCompat.setDecorFitsSystemWindows(window, false)
        setContentView(R.layout.activity_map)
        applyStackrWindowInsets()
        val navPrefs = getSharedPreferences("stackr_nav", MODE_PRIVATE)

        routeSummaryText = findViewById(R.id.routeSummaryText)
        stopsListText = findViewById(R.id.stopsListText)
        mileageText = findViewById(R.id.mileageText)
        lastEventText = findViewById(R.id.lastEventText)
        mapStatusText = findViewById(R.id.mapStatusText)
        mapNextText = findViewById(R.id.mapNextText)
        btnNavApp = findViewById(R.id.btnNavApp)
        btnNavigateNext = findViewById(R.id.btnNavigateNext)
        btnPause = findViewById(R.id.btnPause)
        locationBanner = findViewById(R.id.locationBanner)
        val btnEnableLocation = findViewById<Button>(R.id.btnEnableLocation)
        btnEnableLocation.setOnClickListener { ensureLocationEnabled() }
        val btnSettingsGear = findViewById<Button>(R.id.btnSettingsGear)
        val btnCompleteStop = findViewById<Button>(R.id.btnCompleteStop)
        val btnBackStop = findViewById<Button>(R.id.btnBackStop)
        val btnResetRoute = findViewById<Button>(R.id.btnResetRoute)

        btnSettingsGear.setOnClickListener {
            startActivity(Intent(this, MainActivity::class.java).apply { addFlags(Intent.FLAG_ACTIVITY_REORDER_TO_FRONT) })
        }

        btnCompleteStop.setOnClickListener {
            // FIX: Explicitly activate route session on manual actions so stacking kicks in
            RouteStackEngine.activateRouteSession("manual_anchor_override")
            StackrEvents.postLog(RouteStackEngine.completeNextStop())
            StackrOverlayManager.refreshPill()
            refreshUi()
        }

        btnBackStop.setOnClickListener {
            // v2.3.3 (fix 3): BACK — undo the last stop advance
            // (pill tap or completion screen) so an accidental
            // advance never strands the driver past their orders
            // with the mileage zeroed. Kept in 2.3.6.
            StackrEvents.postLog(RouteStackEngine.undoLastStop())
            StackrOverlayManager.refreshPill()
            refreshUi()
        }

        btnResetRoute.setOnClickListener {
            RouteStackEngine.resetRoute()
            StackrEvents.postLog("Route cleared • Ready for Anchor ping")
            StackrOverlayManager.refreshPill()
            refreshUi()
        }

        btnPause.setOnClickListener {
            val nowPaused = !RouteStackEngine.isPaused
            RouteStackEngine.setPaused(nowPaused, this)
            StackrEvents.postLog(if (nowPaused) "STACKR paused — no offers will be graded." else "STACKR live — grading offers.")
            StackrOverlayManager.refreshPill()
            refreshUi()
        }

        // Nav app toggle: Google Maps (default) or Waze (one stop at a time).
        btnNavApp.setOnClickListener {
            RouteStackEngine.navApp = if (RouteStackEngine.navApp == "Waze") "Google Maps" else "Waze"
            navPrefs.edit().putString("nav_app", RouteStackEngine.navApp).apply()
            refreshUi()
        }
        btnNavigateNext.setOnClickListener {
            val url = RouteStackEngine.navUrlForNext()
            if (url.isNotEmpty()) {
                try { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)).apply { addFlags(Intent.FLAG_ACTIVITY_NEW_TASK) }) } catch (_: Exception) {}
            }
        }

        StackrAccessibilityService.onStateUpdated = { runOnUiThread { refreshUi() } }

        lifecycleScope.launch {
            StackrEvents.log.collect { msg -> lastEventText.text = msg }
        }

        startMileageServiceFromForeground()
        refreshUi()
    }

    override fun onResume() {
        super.onResume()
        // v2.3.6: re-point the service's state callback at this
        // screen — MainActivity sets it to itself while open.
        StackrAccessibilityService.onStateUpdated = { runOnUiThread { refreshUi() } }
        startMileageServiceFromForeground()
        refreshUi()
    }

    private fun applyStackrWindowInsets() {
        val root = findViewById<View>(R.id.rootScroll)
        val base = (16 * resources.displayMetrics.density).toInt()
        ViewCompat.setOnApplyWindowInsetsListener(root) { v, insets ->
            val bars = insets.getInsets(WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout())
            v.setPadding(base + bars.left, base + bars.top, base + bars.right, base + bars.bottom)
            insets
        }
        ViewCompat.requestApplyInsets(root)
    }

    private fun startMileageServiceFromForeground() {
        if (LocationFlow.isToggleOn(this) && LocationFlow.isLocationReady(this)) {
            MileageService.start(this)
        }
    }

    // v2.3.6: the same location-enable flow as the Settings
    // toggle (MainActivity) — permission first, then the
    // system location-settings prompt. Nothing is enabled
    // silently.
    private fun ensureLocationEnabled() {
        if (!LocationFlow.isPermissionGranted(this)) {
            locationPermissionLauncher.launch(Manifest.permission.ACCESS_FINE_LOCATION)
            return
        }
        checkLocationSettings()
    }

    private fun checkLocationSettings() {
        LocationServices.getSettingsClient(this)
            .checkLocationSettings(LocationFlow.buildSettingsRequest())
            .addOnSuccessListener {
                LocationFlow.setToggleOn(this, true)
                startMileageServiceFromForeground()
                StackrEvents.postLog("Location on — mileage tracking.")
                refreshUi()
            }
            .addOnFailureListener { e ->
                if (e is ResolvableApiException) {
                    locationSettingsPending = true
                    try {
                        locationSettingsLauncher.launch(IntentSenderRequest.Builder(e.resolution.intentSender).build())
                    } catch (_: Exception) {
                        locationSettingsPending = false
                        LocationFlow.setToggleOn(this, false)
                        StackrEvents.postLog("Could not open the location prompt — turn location on in system settings.")
                        refreshUi()
                    }
                } else {
                    LocationFlow.setToggleOn(this, false)
                    StackrEvents.postLog("Location unavailable — mileage stays paused.")
                    refreshUi()
                }
            }
    }

    private fun restartMileageServiceIfRouting() {
        startMileageServiceFromForeground()
    }

    private fun refreshUi() {
        routeSummaryText.text = String.format(Locale.US, "Active Orders: %d • Apps: %s • Locked Corridor Pay: $%.2f", RouteStackEngine.activeOrderCount(), RouteStackEngine.routePlatforms().joinToString("+").ifEmpty { "—" }, RouteStackEngine.totalLockedPayout())
        findViewById<TextView>(R.id.mapOfferHint).text = if (BuildConfig.PLAY_ADVISORY_ONLY)
            "Tap NAVIGATE to open the route in Google Maps. Offers appear as a HUD grade — accept or skip in the delivery app."
        else
            "Tap NAVIGATE to open the route in Google Maps. Offers appear as a pill over the map — tap it to accept, hold it to skip."
        mileageText.text = RouteStackEngine.mileageSummaryText()
        // v2.3.6: the banner shows whenever mileage is paused
        // because location is off (permission missing or system
        // location off) — not merely when no fix has arrived yet.
        locationBanner.visibility = if (!LocationFlow.isLocationReady(this)) View.VISIBLE else View.GONE
        btnNavApp.text = "NAV: " + RouteStackEngine.navApp.uppercase(Locale.US)
        btnPause.text = if (RouteStackEngine.isPaused) "▶ RESUME STACKR" else "⏸ PAUSE STACKR"
        btnNavigateNext.text = if (RouteStackEngine.navApp == "Waze") "NAVIGATE — NEXT STOP" else "NAVIGATE — ALL STOPS"

        if (RouteStackEngine.activeWaypoints.isEmpty()) {
            mapStatusText.text = "Waiting for orders…"
            mapNextText.text = "Next: —"
            stopsListText.text = "No active stops. Open Waze — floating pill will track incoming pings automatically."
        } else {
            val now = System.currentTimeMillis()
            val next = RouteStackEngine.activeWaypoints.first()
            val nextRem = ((next.deadlineMs - now) / 60_000.0).toInt()
            mapStatusText.text = String.format(Locale.US, "Route live • %d stops • $%.2f locked", RouteStackEngine.activeWaypoints.size, RouteStackEngine.totalLockedPayout())
            mapNextText.text = "Next: [${next.stopType}] ${next.label} (${next.platform}) • due in ${nextRem}m"
            stopsListText.text = RouteStackEngine.activeWaypoints.mapIndexed { idx, wp ->
                val rem = ((wp.deadlineMs - now) / 60_000.0).toInt()
                "${idx + 1}. [${RouteStackEngine.appBadge(wp.platform)}] [${wp.stopType}] ${wp.label} (${wp.platform}) • due in ${rem}m"
            }.joinToString("\n")
        }
    }
}
'''

files["app/src/main/res/values/colors.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ic_launcher_background">#0F1520</color>
</resources>
'''

files["app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background" />
    <foreground android:drawable="@mipmap/ic_launcher_foreground" />
</adaptive-icon>
'''

files["app/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background" />
    <foreground android:drawable="@mipmap/ic_launcher_foreground" />
</adaptive-icon>
'''

for path, content in files.items():
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

# v2.3.6: launcher icon - the STACKR brand mark (green pin +
# stacked Uber Eats / DoorDash / Grubhub boxes) from
# stackr-logo/. Embedded as base64 so the workflow stays a
# single file; Travis still only copies main.yml. roundIcon is
# a copy of the same PNGs. The adaptive-icon foreground is the
# 432px mark on transparency over a dark background
# (@color/ic_launcher_background, res/values/colors.xml).
import base64
import shutil
icons = {
    "app/src/main/res/mipmap-mdpi/ic_launcher.png": (
        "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"
        "jQP0P8aCyi+5BJzNAAAAAElFTkSuQmCC"
    ),
    "app/src/main/res/mipmap-hdpi/ic_launcher.png": (
        "iVBORw0KGgoAAAANSUhEUgAAAEgAAABICAIAAADajyQQAAAjfUlEQVR4nO17eZClR3FnHlXf8d7r"
        "u6d7emZ6rp6RZiTNoFsILCEhAUIgZOMVxhgbDMbGxjasbYx31w5fOBzsri8W71qAsQPjFawBySBk"
        "I4Ew6D5Gx2ju6ZnpY/q+Xne/976jqjL3j9cjWDv2z2UDh7OjIyrqqyszK7NeZf4KK50d8K+R6P/3"
        "Av5f0b8x9oNG/8bYDxr9q2XMIOK/qFSAdqW+XPruN90otPupXmgKAAgIqKD4z0bZ+AcEUNwoA/4f"
        "c+C/GBlebvgvF/Fd+r9+MK4o4Z/z1p4c2zzr964JgQABEVQ36hH0AjOoqqCIuPFFVS+MjAgIFFQA"
        "4MKw2l47Urtfe5EIoKqKG3y35YAKAKK40Uj1e1a50aYtPMSXxYPfsxvxgiRpY0LCjQ6AgEpETAYA"
        "ggQRxQuMA6AoIwJq0LZ6lBCBQJAwBEAiUGFjFFRCYGYRaY+gqkQIgKCABBJkY0QFRWVClQ3pqJe2"
        "5AAAVEAVEFFFERBeljKqSptfg9iWoSIikhFF3SgTBBVUJARVNoaRRNF7tyF1VNhQqxKKIglZVcDg"
        "GYEMqwABKAOoKpGC2DgJ3ot3IsLESBSCJ2JVERAkxqCAhAhEjKjtbUGggKgWxYcNmSMpSFs5CNDu"
        "AtqWFCCSqiAib+iqrQIkVUAEQGor27AhBmttXhRBhLGtYQwaXrYDYlYJAKTECsgIpBIkKCASIqAq"
        "hHwNgEy1ExFC6QgRERWVgERCkGBMhIhBhBAVFInEe9jgDtkY8U4lXNCogAIgAQiIvGw+L2sMAcyG"
        "3LHNDiJzcB4ZjLGIDIhehEC1vS0Ma3urSRDZ2O3M7H2pCgiIhEpGEdB5BUU2QEKqr/2PP18F+w9/"
        "9MngvCqICIiQ4eA9ESIxEoGoiAcmRFQvINKWsoSACsZaQPDOqSqAggoQIjGoSnCgimhUFVEB0HxX"
        "OW2lMaH6OEJAU3pFdKpKzAokzCqqEBBRQSNCEREFUCAGJmMMATEB+CAFAEYRB6+EodW64c9/a+t7"
        "b7s6Hkx2Dd3z3l+vdHYGL74sQcFEFohYMYSgCBQbCAECqG64JRUgwxrEuZIYbZKURQHa9hkirtiw"
        "LkDAlx0MGERQ9QCEgAioEkQCm1RCYBRRNaAAGCQgMRkj2NadeEQmQkBC4sh450PYcAlBAgIKx5RQ"
        "qC/t/8V37nvfm+599iGt7rnjJ946fvL04x/9i3RwwCKpBpWNraCgaIhIxDOAqKiigr682yGAiop3"
        "uTFGQ6kCCoRMhKQigIKAsnHYKCkSskFCQG1vUTZR8EGCB1ANQUCBKLYcMUeA5IQVLBsVYGOYiZmJ"
        "SFU9aFBRRmSEyGJkZa3Rf+v1t370A48ff8YbWGU3PXH2p37jF0d++NZyvWEqURAJEoAAGZQRiYBs"
        "23jYEBMRETKoItnYJjGwVUXUQCYWQABEYFVQJABSVUJqH1EESCobBSKNkxgRAYICEIExJEFQBRE1"
        "CKAaUlZgRRZAZENGCV0IFFsy3D6UVBWRwHnZ3PPaP/vIVGNqMqsbsIWGc+Wq5NnPfOL3ku2DzeXV"
        "KI6RWICALTIDIiiyJSQERkQmRjJGyrJsrJaNBogiWx8UQYkIN1ynwoXTS0URCRGROAJQZkRkBQTQ"
        "yCIAFGVADc4FAIwrVcNUOLWRkRCACRVA1cQRAgIRMICKDyGw0Tg2tdhFNhh7y2+8+5LXXXHPicfQ"
        "RBh0X9K3p9KbqhkZ3PbcM0f/9j3/IUKMKhXfaEorL1otQIyiiA2UzRIRJSiIBFcOX37J8A/fuD4+"
        "NfZ3DzezHJAIxFjjgqgPiggSNg5hDW2LwySJjcGiCADMxgQRQFLxESuAFqUgE2AETO3zQUNgE4kq"
        "EZHlELxBhMQm/b22vxOq1cboZGu1PnBw3zU/cecr33rTF8eenPYZIWnwu6KuXUlPl007Nd4ytP25"
        "Lzz05Je/OnHs5KatW3Sgq8jyxtwKBYWpOckLASLDZTPbunfnZR//xSNPPBNv6uqfyg79/l85QAQw"
        "htiY4L33AdtOcuMHj4AKxmmSWmllIiJtjx+CIFEUMSMAmjIosmFjte2kVdhGqqCo6D2mMW7uSwZ7"
        "ZD33CyvrEzMDBy5+/a+/b+jgnpkuOB4WTq3OxhQRIQbp5bjf1qocCUJDyovj/v2t5PwLZ7788U/P"
        "nT3bs3/nyJ2vS/bsPvNHn1w9dq6x0kw6asXK+q5336Y/dNHouz9mR7Ze/GfvH3/f3cV6EwC8Dxac"
        "sRy8huBFRYOoCiCDCjKbakqtzCmQiBpjCCUgM5FBKQICsrGW2Hjnicg7l1RTdSVa4sH+wASlL2YW"
        "QIJDuOFXf+bmX377JKw8eO9Xph4+BP0V6KlBZwU6qxAbCAplgLKEtSbMr8H8yp7Xvebtd9y1rdr3"
        "tT/9m3/8L39udw+lQwMdpbq46htZY3Q8m5y2147s/M23x199qfLKfZPZ0vQHPxOlFQSUUKovVZQI"
        "0FiHpGWhrkREJItAUSVBH0CVfAhIRlTiCGOmrJQgwUSpieNQlACYVgxhwAC8qafs66bVpp9ZzPJS"
        "1Mf9vT/yid/edtNlLzzwcH5+rbIY5l84N/7icxWT9/UYsLjulBA6LINgfU1ylw5evG/7tft8RatD"
        "Xa9825vHDp3+5C/9Vj4+1VHpUsbqzqFtIyOnj55cff5Yx2++pf+NV5ZZWf+tvwtPnYWK0bJUCa5o"
        "m1YgQrKJAqovmAwSY5wkKYfMoZAJQQEwjiA22Cop+ILYqBIyiYQoTbprURC1+/a0yiI7PhayotKZ"
        "opZaqb3zc3+cHRy494H77a8+0Ffrqg0N3H7z5deMbHKr86OTCyem18eXCwXc2V8ZGawOD3RUu/te"
        "mFh+4KFDqzPzDZbhP3n7TdfdQOebn/rJf5/NrQZXECJVK3TRzrSjw3FW/uw1+shJ+c//KGnCEkSC"
        "c4rBA2j78qSiaA0iKhIRGSmLnJANMQQkjGNGceuZ4ciwsYgYfNtWsRLbVhH4in0Rm/zZY0Bk4qjR"
        "Koj1PX/9+4u7K19+5htVr7kv1nxz/szJ0zgWT255ZEJPrUBnd0eaJlULL44vPfzc6W5qvf3Kvomp"
        "+qEjs30dNeyMC/UPHHn8hr0H33n3H979Ix/wpU+qHeC0+cxRHhmq3XR978htc18Y9ZaBuShCHNlI"
        "XOlFgQAQGMGQimgQQFEEUhsHk2SFGtQ4jhFRgKqxpibELBRKZuTYdPXWAKVyYDfW1xqPH6pULBtS"
        "IvX+1g+/X68a/vsXHknbB47zl+3fd82VV9x0x11zyyunT54489Kh0eefPvPckycPPTN15kzRaBw8"
        "+Iqo1jm855Jf+6Wf27trR97KmlnLGPOtEy/AJf1v+c1fiMs1jhg1dPd0FufnZp96etNEffiqK0Oa"
        "qPeGtHRBVZgtIKExgAzEEFkwFpiCAtVSjFiRqOmpCJCVmAfr1YggBB9bSA3GFFKjZmQoX15ZfeGk"
        "JyMuRIaozC969bUXv+sNXzr8WGoT71xx/CyLLMwvX7HvkiIe2Hzl7R/68Id/7r3v2rRpoCiKpfra"
        "RXtHDlx60Q2vuUmGr9t73e0WaGp2Hko//eLhlobIJt84+vSWd9x42ZveUK4uxFYay4uY2E3N5pO/"
        "9iurTz1z4MfeSh21vk0dCasHIkPECAgEAN5DEPAOXGBQjJJYhYJ4NhYAgxcyxsSxBAEIhIjWIIb+"
        "kcH1svRnZiuVKHeEQMGa9Xr9F774358aCS9NnavZpDU2Tp/6RnzcdO+v7r961+oh19e3aefObZ3d"
        "1U9/9h6fN4P3I3v2vfaG6wXg2UMvLeeL9dXVxmqGThrbm52//NbBnXuzvLVjcOut5dDck4e6hzZP"
        "njz39f95X9asa7W6Mrew5YeuNz1di/c/SM7nRZA8s5ENCgggPogE0IBINo6Qbdq+s7CNJAQbRReM"
        "CixRHkKtK+a+6sBlu8cfPZYvN2tGOxLONFpdb1522803fOJDnznxjZiilnPF5x6Ab4zVsv59b9iU"
        "buO5I3WNUDNePZYXQSMMIGB70stu3XHiiXM9e6udw0nPltroV+fHD6+3cB7euGvLO++sBbq+f6gP"
        "KmISII4rCSyuf/13PzX64hFFyJ0M33GrC+Xs1x+xeSnOhyK31gqgqIAqavvGAQYJxTtjYxVBBJUQ"
        "nAdAm0ZRhGWmABrt2jFzeNyW4ogyAXbSUQ3rTTr4ttc/tnIGAghROrdy+bS7Ysfu+08snDm5PNLV"
        "P7S/v2tnpbVUwHX64j3T0hAotXN7HHpaIzcMJv3x6kxr4nB9+nz9YnJ3jux4aiI/eug4H9j29NQs"
        "ONMX9aVRmkuRJ3jlb/zo+oeW5uZmI+LzD/zTyE+8BXdv1TPTTCRFBuBVDXMkGtQ7NGwIDKqwMWRM"
        "cKUqqCgQSfA+L3K1BACb+4vCr4/NEzMBIGNLI20Uu0eGwsHB0fmXrI0azfVPPTz647sPJF3Vd9eO"
        "PHRm6qH718+mXKbW9td2v2og7bZ5PWdGn4W1Js4eXdTlHGcaB615b8Xsu3Z4R2/3mxcWP27i00ml"
        "Wc/m/UquhStUGSWDel9j+FX7znzyVNfwUFlfbRTljb/9kW+9/1crTUFryVoLpfOFBAQAQkQQA8Sq"
        "4L0jYmzHnAAAieM4qHrD6eb+7MS4jSPvvGESQCBqNcPWqw/M1rybLq2xMr3UcXx0qnG02dkxUusY"
        "ft11128dOn1+ZvbIqaljM4cPT7c8txCJCI9M7zg9/WrE6vb+rW/9oX2benvHzsv0tDs8+aVNyZMH"
        "B/Z6ahV6V+2K7rTTJEkrFOi07Iy/2T+RWqsClWqlfmp0efZA3FEr5yeTJAllYWMsi1I9ECEIKJEJ"
        "zhMTAAbxAGht1K4HQl8UZsum2PL6Qp3ZEgAxCRBZZmPi3cNzRY5BgUSnF4oQKIqglS3V148tzMwN"
        "DVzUP/CT2/rNtt7VrBxv5seyshFwd2x6KnESWePc7Ni58ZcOhcJfJKbpw9hU3U/UF3rc5MTYRFfl"
        "THWuSkmVbcsXwaWrK3Vi8nkjimw4fHy+v6fa15NPzgTnfJBGxoox27YplcBkkAkQmYyoAoKIIFFA"
        "DcGHokj7OlfPTLWDlsQUFEQDAceJsYM99bzBgOQR6o2s5aSSooD29u56x7vdxMmlJx4bm53nnt4k"
        "TS/q79tarSzkJTdb1GjEa3VqNM2u4d1ve0/nsaOtR76dGXPVxPILH/vykWu3pjs3f6fvvJas6ikA"
        "EPFqDM+Nla6EPIh3tWpCRR5VooLQIXNkAUDEE2IIbAypqFEFIgREDY6IkK2qIKCUfmD3CFS7l49O"
        "tEMOkaVAxAoSQhyZ1QqtFk1QAAhQegkhBSkRZWmhe2Xlprve597x882Pf0yf/Cfv3crS4nEwvYaG"
        "SR1gLlL9T39w2eVX+6nzeuUNi08+4kt/UWc6MlE/rr7v2ougs1MKTxJRgi5C++jEyrG5qLtqmZCw"
        "Xl/tyfLIcmI4tsY7XxROfEAmijmUiiKGiADQuxJEgggBiUqC5oaPvIduP5iVYeruztG/ewjjBJBU"
        "ghPoqEQhhEX0ZVAJCkYZQQDAgy8yG8erf/mJ9VMnOm58bde73r/65LeBkZM4DQCIOapXQdXm5/+y"
        "9eQj8c23yeQ5bDSUbGqot79Ghax96dnaay7Gwc6goA7CM1Oth0ZNkvjgM+c70lgVor7+8vxMqYxB"
        "ghdAREIFYq++cC4Ew0yudO1QHgCiQWmUW998/dT1m0599FN2e++Wd7+m49nj6+MzLYLevv7YYtlY"
        "XlM7ROxUkUSQQ2RXRUxktH97WFo0iDFTx+vflD/6LY+AqkbEBwwISAgAZK0/ehiSCk5PNO/+E+gb"
        "oJ7+6tlRBJWB7hbaxlefN4M9I1ddPXfPo9ligyKTGBPy3PlQBzJDm/u2DJz89hNWBIiCgqqytSrq"
        "nWNmNGzChUNZRNgYRGKApW6kpeX00KyZzOdvb/n+qp2OCl8WEnp6U7fzkv07d2qcQGg6Yzta+YFI"
        "tlW4Vfj0muuBsZyfK8bPzv7UnbA4T6rqQmiHJwAEQCRgnlO104+fXb338/bGW03/Jp2YmDp6vCOm"
        "XaksbOtqbO+N+jptT9/6wlpgsAoOEInihB1q90XbiqXlcnXNAcdk2LCUgkgiTlRFwBgy4hwiIQAR"
        "gmooy4DQfPzEwI+/6sD/+OByzKMLZ7MXz2oUde3bv2Xfro4UF88uTn77qWR7Ur5+1zsmFn63tbZr"
        "a3Xqmr7nnpu3932+tmlr3+6R5MZbQ9aQxfkwdV6nJzkEUAoigCjVmu4dxs1b461bYXVtbfT09CPf"
        "Xm8u0GZ711D1p/u7ua/6e9W+r49sz042QbTW1+1ahZTOVhJflGpw+OqDx+77po0q6goJHpE1+HbU"
        "P45t8OBdMEgkzhGTTRJXlKiANvJnF+r3PfHsO68LzPCpQx3D23uuuzStVZcPv7i2sroyvZY0V/pO"
        "7ZFb9uw9emTz9PTs7h2bDu67bf/2+cm58ZMz48+f9Y99s2doZ/+u3fFll8M1r+QHv6r1hoBipSN6"
        "w1tkZaV1fnLssUfPNdc1DVeMVK/deVFnV7XguFn4TetrO5hM74FqnqPlspUBopNgA5QJ777rTdMv"
        "nPCzC7G1EjwyI5IEDwjEVBYFGqsajAQhQhEhUbbGlw6ZubdWfO1wuGU/FX6zr8Wv2zd/5MTY88f7"
        "qpJWouEeXufqwovjdqG5KtLKV1unj+fWpl29vQObtu3dWbaaczPLkyemzjx3Cp9Ke3oGN5dljMgA"
        "kGXn7//q4vKMrwQ3sru288CmwUHu6dDFY4tL0z5bcIUzAHm105caWs1Nd92ydug4LDc0hDLmi3/0"
        "9TaJx5950QgCgQRVce0klgYXRxZJGAqM1CAhIiOhdyURx5VqUAk+eIWLO/Yll+wY/+qfrj/wjaiZ"
        "7eyjJMK5ulvNESiuzdZ1dJ4MIxFGFiS4pbmVpbk6KG3d1bepe3jPNlcW8xNz507NjC76pRaC6Eqs"
        "HQNy9XU7h4Y3WWvPuPSp5dWzZ0fTMNnNZQAWa8U7E0fm/MqJzz1gtvTF2wftvh3Z8trBW2/kRvbc"
        "pz7PSr5oGo3i2IAvFcGA+lJEfBAtnaqCQWIFUFU2URAJhMamreZ6x8iePq6un5xyJ892I/d3QrPp"
        "zy1hlKQRO2DEotRDE3JJ6gJIEIsE1pLL6Jo78fYPzd/3X+nZb1S3be/ftX3L/t3La80yywzbrq6q"
        "ZdtYzxeWlnVufL40CzwcW4uGBTh4B6FlgjGVjvKZcShcNr3Ympzpf9db3viHv3Poi/ed++vPb6qm"
        "5HK1FVd6ZJPluXcSfFAQRECyCqWqGFFpJx8htFMt6F2+422vr3amp77wpcirrbf6a9hYK+azxJCw"
        "YXXeIAn58NRJ2j4CxqqShAJM5E3MB29FddUf/pVs/FDr7KnWZEK1ztWoI3T3ba7Gy3OLa3Pz2mqQ"
        "a3X99B/1Jn1b/+YPtutKIoW6VpR2rWx+ZdY7AlE9e+JBSE2yY6hv7y5W+w8//+tD11w6cvurFx87"
        "LC0NAVwpPlsjJPUBQFFRNRjDAohEBkXRMhEyUdRRcSF0XHsw2jZw/O4vDL7qqtr2wab4Vqi1UK0W"
        "xliXFcGHKDGlCMzVs0NjYRuFwvHgTs3qMncOTz0lU8elc8Bu3afL59GQNFe35CsnpqaOOtlZccwR"
        "hsy85p2y/4bu2TOv7ASamy9NtHjxG0917n9hxV9iEjlyrFJND/7yB2enplceejp/9DATjp0e2/uB"
        "d+wd2PrSp78oUoAIICiIgqi16gM4FREi8r40UZowU/AejfEKye6tPQf2j3/h65FwWGtguSl4aBXS"
        "XG3GcQSGsJS0mgYJgIw2KtfKSEsKjq56E3b0wplDbvG8ifZCay2MvaDGoCqAOmQktKxkjYQACtA/"
        "nD3997y+4ObGQtwZ9W15sXbpI6dnqmmSprkCVnftGHvosZWTY2FqMUoT8ZACTP75PYM3X5MeHFk7"
        "dCxKk1AWwXliJmulcIDsnbfWgKpBxLzZFAnGdLpQjrz11ubJCVhrcTVtzK/0Xbyna8vA6vSiAma5"
        "g0ZOhuOYy6wENrC+vmJ3P4F2oBjfMn8u3r7PXfMWWJrS4IpzLyAylp7LdYwrBhVBg6gIOjQUmnjm"
        "EA0f8AvTeulN0TV3mMkjZr7+iv7KYPO8H1868uLkwjMniUgVVCG2oVpNiyKHMow99NjQzdfBxbuz"
        "s5NRmjq37l3JSMAMwauKgBKzQaak1uHLEpAqPZ3BRvPPnQRBFAzrWbBEWwaK0fNxJQmlY2OjiFEc"
        "aDulLS3kicH9x5Ot/S8c3/3Sc1u2bOu+8rUwNMKbd+uBm8KZQ7owAeeeRwJR8J40OC2bGneEVlOR"
        "6NIbbUevbS6tjR+PFrKk1CkF7u3PPaCSsdaXvlpNIkLvFdEEFG7B+uj4zuuuODExg+ijage0GgEB"
        "bDtXwqEsiI0pszyp1DipBO9NtcZza2Fh1UbWBx9avhydHL58/8rhMxwCWWwnKL0HD8iiNoqePDbh"
        "nLt871AyuP2lwr00Mdd/5tP7t28dGN4Tbd8fDr5W0i73mQ+GcjlA5KWAaq+94nrecw3GadLZ7048"
        "sfzYfcfGxmZst0u7GojnVxovPfn00fF5VHXNwlpOk6jRcvnaEgqgoWrfpsaZ6bWD+6NNPSFbAOOj"
        "ak28B0SuWF/kQdC50iBi3mpEaYoIfmVdfElppM2SCTmxq6fO9+3fE2/ty05N2CQh9NZg7jBOIvHO"
        "GF7N/UNPn3n4qdMH33DZwV0De2t9k2t8+Ozy0Oi3DnY+umN4uOPAq4lVgTyw+CZf/Aa66o5kdXrt"
        "5NPnTh0fnZ09WZrcdsRcObO2/tLkwrknxiSEdvZfkZKYy9xLq9j7igPbX31V89zUke88ZVQbC0s9"
        "+/csTy4qIAAyGwnB5SWqj+OI2RsiVGRVYGuKxZV8frH/pmvG7/laEkfGxlC40UcO9V93cO38vGQu"
        "Neqdb+UhCQIKbGxijFhTZsXzz469MNLXPTF9MPd7u3qws497O49Pzmw5+7d7cH1HLJF4J2pXZ5Ye"
        "v/ep5589qxXt7G91Ds8srZ9bqh9t1tcHe/S5swaJY0NAzksccVypLs8ub7n5qp2//c65mdn+t11+"
        "1a7Bx/7b57BVkInzZiOKIlcUiBBEiYht1fsS0ZAERaTSlypi4njswSeGh3fufvMtuffIgIaap87B"
        "ytrInTfnKIkBR8YmUdDgVYIE58q8mQEjLax2nmsVN13+7ZQ/Ozv7ldGxI3OLRf+WyS0HH+65/Cu6"
        "/ZyLlmzPPxyduO/5k8c7drjuodG15r0nzn5xbvbxKpU3XV6ZWIemh9iCDwpgLVYqUTNzERu4/bLH"
        "v/nNF+/6nYc/8sdzt2xPBnuqnX3oAQCRDDEDETO39exdkecZkbEAaMhCEPU+9nLoLz5rkC770Tf1"
        "juzIsgzJTH37ma6enqEbrwmhIGNMmnASmcQqavsCrs5DZNe/9mRlRbpueIW7eOhYle8+dfZjjz/3"
        "0Omzayr50K4TnbseNdvm+vfWo9rzs/N3v3jkM6fPHq1wuX9LeuOBtBHCo0dtatE7JQohpDEXLviy"
        "JNGlqeltO0b2XHJg59WXL9UXJbKbdmxbG58OzkkIRAyqoBq8L/PM2IRNhDauqoJNUvElMHMcI4Fz"
        "YXDfnn2XXTK6MJc1muX8Yj1r7rjjZqzPnX12FM8vQ5mpCyABsB1fVqhWyNqeg3ujd71q/fxEsbgW"
        "ZlZkrg7rzZT5qsG+i+Jq3swnpXxucbXpHdRS2tpLm3tsb0dS7Wr98f1+YtZWktQyo5I1rLKaqeMY"
        "M2dfsa37oz+2zXSupTL1F/fTk5MD119+7ivfitCAiMuzEBwiE1GQYG0UgsNqZ6+IIpOEQMxBwRgO"
        "IkklzZtZdctg95aBqLtad77sTu74yAdm5sPTf/IJG1plfT2qVfP6KkmoXXIRVuICwJ8YxeFevXW3"
        "m1vKlhqytI71ZljPIC+BmQlCELBM1QgHu7G/08ZRMtBTfu7x5neOYRwbIktE4iiOE4YIgxdqQlS2"
        "gv3Z6/1r96VjK/C/Xtx27eXnvvbtqOnz9SYiFWUB4sX5NlSHiYnQ5M2GTVKflzaOQNWwASQyiACS"
        "tfKZ2dnluhdPcRw293zl3nt37hoZuuGSxeePUavFtQqtNd16c+XEOb+46OcXQ5aTcrULzeVbrVIZ"
        "W6nG1MixWajzwsSx0dhiR0pdlSSJ4p4Of2ym9cgxjmNGUJFCAMGSWjHxWpalRnsqWrA2nz4rtxx0"
        "T5zbfdXBhZNjrakFx4YAfZlZE5WF1zZATyUEZ5IOw8aqqIqUeUmG0QdgTjs6VHxUraAxSGBsVJZO"
        "ppf1yw+f8Q+abdt6B/oml5aXnz1i2KAxMjWrpScRQ+zLMv/cY/G2N1JfNbYmj6zWci08lh4JNY4w"
        "5qiSMHOUWFgv83ueMNZq+87IlpiRCUBcoxVV09VmlpmI89VkqO+qq2+bOLR48i+/Xi6vGiAU4ogh"
        "CIo3hgMAaBAFQvZFhnFSC+17KLGKikiUJFFsSJxTFmRUVVRkAmay1NNVWVhYl46468DeGGD+yKli"
        "cRlFWRFKp2Wp1hAbO9xd/fBtDjDPS18ECQoqhMSWyRIDxYBRtbL+ia+3nj1tkjg4z5UqIIIoRsZE"
        "USgcs8ldZmuVzt3b7f7t3Vde2rzv/rXHj0Oals0yKIqgD8FQG7KyAVYUCSABmSMARCJRJWIyhhmj"
        "KEZfNp14kTbMxcZRHMdBsWolBFjLSyVIN/d37BhMbryifuzc2gOPSuk1L+OOJIQQVhtbf+RV4R1X"
        "rzWbPlBABSQDRKAESgomMnrfi6tffByTCJERgJNEFFA1iCBzCFrZt33TnbfYM5PlSn36/Pmy2Rhe"
        "ayBQo+XSiEPwQOSclKUIclm6NuBJxDMbg8RITAjqPRlSFTY2KGS5V5VKmoQgXkR9KEMeRUnhfGp8"
        "BOiFWhMzrbmF4Ruv23LDK+1as1hZx0iKsfN+oYFd6dzXntkysjl69XbNS0RFRVImBAxqDCTH5xb+"
        "/mmM22JlUAHRELwCYJJWNvf37dsV7dtZO7j/1DefzI6cjmopAy/ktDn2LuDamhjCyCIpWgZCz5EG"
        "AdU2okWxne1kGxEbIkREG9tGvSnqidkyi6oiSggSJI5jRexJ1Sms5kQRSWScZZuanu5abd+2qz7w"
        "3kMPfmf1wUeKZitfWaOs7P6P/67Y1e2KwigZJABlCXaqvvJ7X87qLUpjUbDdNbN1ICoDJLbj9a+y"
        "s/Uwv5yt1Jvz9VYo4zyYIOIdEYmg8dlABc4vCxJL8MELGybQ4EsAMcyIQITYxr0BIBAaGydpKuqz"
        "Zq6giERMG6A5AVFBQmLTk4BlrefEpBxzmkbMvJ7lTUJ76V5dy63ztd2DaW9HY2ZJEvRvuZR7u9th"
        "2ZQgZLl8/sXm0fF4sIdzb9K0csWenje+bvqz98LSat5Ty144JXMrIBIlSRvL5r0nREIMRRmC1rCM"
        "Yl5tooj3pUOiSq2aN5ttJAoSEDGyiSSoakBkE0VxJXWlC86JAhERk0hog5hVAZkUcFMFRQMSJgY9"
        "8FqhLRcECRjTiIS4WG8CIljm2KALtLev9iu31/o2gYT1taXsrx4359a5txOdg9y5onQVK7VURmei"
        "QFIUNjLAzEg+L3zpObZBAgMxYFANzrvCDfSYILqy5tgwEgXnbRSVWRZCycYaa9HaeANYy8zWMlFe"
        "FESsgqJeN0AUCAiExEQdEXRX0Ak08tDyqGidhhBc2tkRmEPWSiqVwjstS/WizikCZpm95ZLe97wG"
        "DC791T+FfzwuxgAQENrOihKjqIksAjJgUZQQgoliDV4KDwBRFIsEJApFsQHjRlTVWiQivlmQAHjv"
        "LBtmKvMWswEQjJKknYMmIhPFEkLwHpGQSFVE5AJSHZGQNVRj9gJBtXAXkN6g7dC5F0FVZgZC2UA8"
        "AgBqCOg8jvQBE5xe0MgiESqItgGpQEwKoCKEKKIaBIkQQEQAgIlBFZk0iG5IGlRVRWMLolB6xQvI"
        "dCJSFVXBalcnAGj7TxURLwDa9QJEvv15g+QCDP+fg/W/i8O/ABXf6NpG2QEUAUAhMi8Pd2Gelx8S"
        "bLR+ud/LQ8N3W3wP4cZzho2nDfC9/RC/fw/jXn5a8X0h8/2ZBuD7x1Kb/tU+2vk3xn7Q6N8Y+0Gj"
        "/w0x1UGr7tOuowAAAABJRU5ErkJggg=="
    ),
    "app/src/main/res/mipmap-xhdpi/ic_launcher.png": (
        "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"
        "QmCC"
    ),
    "app/src/main/res/mipmap-xxhdpi/ic_launcher.png": (
        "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"
        "Fv8d+NKm4ukpc18AAAAASUVORK5CYII="
    ),
    "app/src/main/res/mipmap-xxxhdpi/ic_launcher.png": (
        "iVBORw0KGgoAAAANSUhEUgAAAMAAAADACAIAAADdvvtQAADeqUlEQVR4nOz9d7Ru11EnilaYc671"
        "hZ1P1jnKWbIkSw6SbDlhME4YkzMGQ5NDkzN0QzfBTbhcN9jdNqmxL2DAYGOcbZwly0q2rGidc3Ry"
        "2vELa605Z1XdP+a3ZQG33xvj+Y833huaQ2No77O/sNaaNat+VfWrKuzPz8FT66n1/+mi/29fwFPr"
        "/7fXUwL01PqS1lMC9NT6ktZTAvTU+pLWUwL01PqS1lMC9NT6ktZTAvTU+pLWUwL01PqS1lMC9NT6"
        "ktZTAvTU+pLWUwL01PqS1lMC9NT6ktZTAvTU+pLWUwL01PqS1lMC9NT6ktZTAvTU+pLWUwL01PqS"
        "1lMC9NT6ktZTAvTU+pLWUwL01PqSFgEA4P/Ll+D/uxc8tf7/fv3vZcCZqv3bvz7xmwGggQEAApZf"
        "4Ul/AzD8d28trzP7t5+FgIa2/akIAIhffBn862uwf/0T4hO/GQCCAYABljc9cVVP+qx/+2n/9u7x"
        "i3f3/7CefGFmBlhua3ZnAIiIYGCgZuWXLz6Q/82Ttid9Z/nYL97Uk+4M/x/e8m8/4cnvRACF/909"
        "zJ7Vv3nECGCzfZv9yZ785yf+xf7N79uv+DffhohoBoj05H+C8uDg328yPfGxZoaoAGQGCIDEAAgE"
        "DkFURcuLrUggGQIQkBgqAAEQEQKYKQIAO0JAU0UmBFDRLDrbFwMEIAIEREQBNWRVBBBEADNEQyQw"
        "BE1gBoCKAKi8fammoIDKRIak8sUbRENA/VePnADNTAmJiAFANJuBEZIZGBkIAiChc5WKikYwAgME"
        "MwQFRUOz8kQNkR2ziJiZqgIAIiGW70RTAjAkRUADU1EwQCLAIkdooF/cIbDyyKKomRGRIYKSmYEl"
        "MjQzA8PyuAh1JikGMyExBFADxNm9gxoiiikA4JO+yLb32swQEUABEJHK9QPY9mu+KBIOgJ4s9+Uj"
        "tt9ffnhCWMuNgZkRli2lcgQByQjLjiYlAANCLOcVDYhMDUAMAIERAdEQURQQgZAIGVAVLIuWoz3b"
        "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"
        "gg=="
    ),
    "app/src/main/res/mipmap-xxxhdpi/ic_launcher_foreground.png": (
        "iVBORw0KGgoAAAANSUhEUgAAAbAAAAGwCAYAAADITjAqAAEAAElEQVR4nOz9d9htyVXei/5GVc05"
        "1/q+b8fu3VGhJaGAMkhICISMEMIggjDRHJN9SCaZfK5xPDgHMNgGzHHgXPuYZKLBJJGFhCQkJHUr"
        "tVqdtDt37/ClteacVTXuH6PmXGvvbtk+z73Pc/xc1atnq/f+wlpzzVlVI73jHVBRUVFRUVFRUVFR"
        "UVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFR"
        "UVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFR"
        "UVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFR"
        "UVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFR"
        "UVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFR"
        "UVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFR"
        "UVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFR"
        "UVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFR"
        "UVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFR"
        "UVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFR"
        "UVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFR"
        "UVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFRUVFR8T8X5P/pC/ifBc45"
        "zTlP/0LkiW+NiCAiqCqoklUR5wDmr00/t/Vb9qd8bfv3FRC0PAk3f91J+XkRRB0K4KFxoEBOmZjn"
        "iwIcaAYHKIgqoiDiy3sr2Y3zFal6BPsszm+uVbN9DhHwwV43J8XZ5YFTnNpF5JyJWR9/k9T+OCeI"
        "KI7N584oqXxqIZBztp93cXPPdLpdiuBRFVQTTtPmnpWfzaooGe/Ku4jbug5F8WQgC+Ackihfsc+p"
        "TvAZnAhZcvns5XPLfCn2XKb31XK/JaOaEQHnAqKCYteaNQNKTvYeOMGTEQ3ld2P5oLY+RATvA04a"
        "YuxJeQQFVUHE42Xz/ok8X4/m6V7oZjer2u94T872s9Mfrvgsbvp0iGx+X7Of74O4dOWatZcnp2yr"
        "2rlyy6c7JQhiz7W8prD5XecckO1bKjgnZCeMYyrXITjnSNj3JQsqHohojjhl3mOKbvaUbtatOCGr"
        "kJH5vtn33HwdOSecc1c+163/qirk6XohadqsDU2PW/L29c0Tnf42vf50nyEDgnP+imcy/Y5snwNk"
        "/huoZzcQ/p++gP95UDafFGPzRD+xtbi3jZWqbozN1s9vDsNpc3PlghWx15Ctv4qU87+8nnN2gEtG"
        "RIjZDF7e2rxmnxRE5w2k5WOo5vIjgqrgxF5bpFgZcXYgTcZbt+6BCuIEcVq+7xB15GK4lc3BOG30"
        "+VYCWRSxn7KDqWzy6Y4kyagrBxue+WzSPP+MyNVHwnQ3HUkVlWKchWJAtg5MdWZIyj2d33vrGUi2"
        "301XHDT2wznrZPvLrRbsdioixQiW99IUEXEEHxAJqGZSTjgR1AmpOBRIRrNuPo06EJ0fpWoq98vh"
        "nLf7mDMp580qctNn2KxV3XrJaTGpKt57UtocuFcemMVJELnS+DlBZ4MgjzN+24fydNDbvdDiREzr"
        "WMuhvjESORfDqBnnBREzhraGNntk/rtTNI9oLg4BkwNZHuhszGS+JrS8d3mGIoJmRWXbIMjjP1NZ"
        "Q5ubZfcdLfup/NzVvu18LpDZNuRXf9/e80pjuX2Pp7u49Qgr/juoBqxAJ696Pjqv/r4+7u/ToZyL"
        "MZuCpskTm6K18sNMm2Zj2Ng6PMrXtyKJyYipKxFQzmQNQJ5/x4xu2doyRXPF8KWMlgPKIgIpB4D9"
        "nF1fMZxu4z2jgveCiF2L95BESLkYK67a9Gx9TvskxYBadGShjHn5QTzixA5VVVw58fK0FMWioclT"
        "Vd0cjFLuo12zzPc4O5gDwWKA7XzzIHl+rfl0vfrZlshQtqO3yYMu/zLjY2tENdln0/mq7GsoKUMT"
        "WpwPSBZSsnWRdRM1Oa92oKorEdb0LpmYRjOcTJ8pkzWhW4e2U9ky8I/7OLPRmNZZCBbpToZs86w2"
        "xuuKtarKln82RyqTo6K65Shpxnyfq6LA+aW2sgnl51GHeIuqUnKzkdmGaAbxJFHIic2mcvY0Lagt"
        "z7k8i/I+030Sp2U9T2to26h85PsmkyPqyvUKFr0xe5lbv3NlBLX575UR3XQvJrjtrA0bY3b1y1f8"
        "t1EN2IzNgSVXL9AtT+1KgzQtVZ1fYsu3R3GbU2byGDEvb44SHKAyH8CKIt6ZZ64bwzVFDjqlj9RN"
        "bzPvIftvOYiyHTK+nLFZFPBbn9a+4cuBgP0KrhgzEVdSLomUMjltorQ8HXqIecaTMS6RgX3NYSeA"
        "lMPe/kQyLkNAiWpRHYAr0ZTOhtmjWRCXLR2Ks1Rc+axZElJ+TzSTszeD5RKadGMYVACPc/YaIo4c"
        "1V5XMpo9qBKKEbSPmItz4shp2/DL1kGfS9qqPN4pak2ZUUd8CCWFFxnH0T7Tlic+fW4RLWnIQM4W"
        "MWwOuljiVxBXHAFAczHGJUU3ORJawrApgs6aGGPGiTNHQhTZ2vLzgUl5rYKUt1JkunXw6maNOV/2"
        "A25OO6uCU4dKueryzDc5AItgnbd7kXDENN0P5jVll+MsOEVm5ypnRbL9rgt+/vmcshm8shl0s0jm"
        "feFwJcIvTgTTfuYKf3UKwGyPTU5Pxskm6zA9u+37yPyqE7at0LaRc+WzZJxzOOfmfTWlOPUJUpQV"
        "T4xqwArm6Gc7189WZDX7vBtroSLlxJPZa9PtxTqlCGD+fionXjkHtn5UrkhFlsxXMVqbd59PkclL"
        "VCleYtk8Zd9pMZwqeQofHhdYTtflETLg3BXnGIqlUHLSOSqY0yV5c1DMxnVKuclWNCdbhl+2UlPl"
        "/aZ/k5PVqACrEYG4rXqXQt46IKZgylJz5uVruec4gXyldzsdLpkEbkpdyhx0ZxEcStMKMVoNZT6w"
        "ZXML7dGXg9hd4dPPh3hOiaSZVlqCb9AMMQ1WL8WWjH3+6Z54nDhLV22vyTnnac9ZphTUvAaFTV1n"
        "OnDt79upqZgn42V3YHI6vHdm3FTIGlHdqpdtLmKOfLedsMlegEUTlh7M5JjL9/L8dcsA2H1xYs89"
        "q5oh3lrPdhtL9FecFQ8WdU3X7yE4cyDytO5UUdJ8nTo5B5vViZb9sol0YjFWsknfbj1HVOf7Pd3P"
        "6TZsY/u8uKJ+VjIik8F/IlxdA/sfTRlemXL86EY1YFdAN4voivXh5u9t0m7bP7A5ILdX4bTn55/d"
        "TtOU37v6tbxzICXaIFvElfOcTpyMwsZ1to2tkjcZsjkvKBuPcjrbtq7NPovDiVg0UU4rO4AtBWOX"
        "5pBSg5vv1FUpVbnyFCiXVmpf3qIcq53lEq3YT5nRdoiW2pATkMZOSMmoc5uDU3Su/7jsyVh6lamm"
        "JFcagCuckezm18RvIj+L5MwIBHF0rSAq9LHU7tz2zSuR1xydxukpzp99uhc5Z8ZxxDWBEBpEYEzj"
        "fDjOhh2ZI0MnzLXO6eC0/5+8Evtp8RlUCKGz7+pYIk4wy72dlsTSmeV7KSW0GLmUIhI6IxRk5uhv"
        "e2Vr3jhL28956/JImgneSCMWhm+nbIuTJOCcJzhHkkjJIM+OzUzmKc5gzop3RvKY6pPi7DVTTpAy"
        "2W1FtBJsPU3rBIuKdco3bq3H6dKnvbydwhDx5f2nf2tZp/OPbL3c1j8ehysN09Up0u3I68paecX/"
        "HXyku//RiOLAC1Oq7SN5OZOhmIrNggPxc91hY8SKwcGRXSy/KRuvFsphPkV2ghMPKrhCbrC6RfEl"
        "xVJZ0+WK5C2juNkMU+pOFYwHsAkfpitrBLxvjCigm3x8H3s0ZbwIuERSUHFXFLevOMgmW1k+1NUL"
        "aru2cvX9DOJmoyYlLZqzA+9KVFTuoRTjpNPrsDnkVew+kBBNZqimxJsDssNLU8phqQRnpZZDiRqn"
        "e+ItKkopMyZmR+BKYk8u90tAkhkOApMBzTrV9SzKcN7TNq2tgTSQYjKDKyUqEEdwDc57YhxJKc6p"
        "OVsqVp/zW8ZZcXgfCN4Tx5EYx/k+z4ZPppSpJ7Qtqplx7OdioYhYqk+VEBq888SYUI1W050Wy/Yj"
        "81LyrFpy0/NTZmIPBteQ80jWOBuD8oY0PkOGpH42lsaSnRy1TVQ/3QPvA0nsnuWY0GT3wTlX9sLW"
        "c5k/lyv/1scR+SyRmK+IdiZjPxFjNlmGDSt1uw44E0ZUS3pzugsbZNWtZ3LluTC9HiLklOaIbT4f"
        "ti5axFuG5fHGrZ7d1AjsI2DaDPav7RTJ9PXpUHNThFBSF6o6/5zzvrDWplTKtFFKOkPVzjI/5e4m"
        "Vle22oA4xAWrD802brOBxfn5IkUcmnN57+mwv5L1NBEFBcE7NzO9cBYdjXEkpTTTmFHZipYo1868"
        "ETfvXTz1q9Kw2ywv+7mrjJlmvDMvWQsb0lJBJX9aDJhO6bMppBWAYtjFoRIQNSfCOTsMUTZpWMk4"
        "8fi2YYyjRYM5X3HAiJjxCr5QyPPmM14ReZb600RGYEroOUtl+sm7ETHTkzLJZXzjca5FXCbFiIol"
        "uqw2o8RxIOVEJs1evqZy2AHqNk5DCA1+Ml5pZPscl/n9y3P2HjST4sB0CM7Pp3ymlBIiDh8CYyxU"
        "dbbcqvlAL3/3hZ063RM2zzRbkQuNGxam7QWrtcZshzbCpjaHHdTit9obcknHZjXnY1oPZd9NKcEN"
        "y7Z8rvl6yx/ZTtMVz1GndTWlWaena8Zjk2m5cr3O69htCEzbdmSKyKZruXrtX+H46VXM3Stwdaam"
        "4iOhGrCCKxfMlawomQ4sNjt7YiupmhcO1gvknN94ayJTpr4cdoU4UDbNRM01Fp8ji9GLxYPmUDxo"
        "wamRAJSSnbkq1NkU00t055h706aD2jlH4+cSefme1Q6y2CGWZ/p6SeXl6bCw69Q89dk8fuM9UaT1"
        "RJtwOwrLZByukEYKwUTUaNWo9XaJkLIgeNRNXqpSePMlaZTmNJuU5yMic9A2Hf6LnR10vSL2/ea+"
        "TWlGFVKUQumePPirLx7mRjsUCvXfnqlOGc45MjC6uJJzAg3mdARP8AGcEvuBPEbyJu6wR+unyM8V"
        "nkaJGMQcF+89MUaLzqdb/AQZKBGH944YY1lnzAZ5rpuV+xBzomkC4hy+rEkVtQgc+7dH5p42MebG"
        "3FKxuT+Z5XJJDg39+mgTwYgQszKmPKd8E8YutIPcm8Vm+5AH1TRHez4EtDhbrhRQ5whGnK3LLcOs"
        "ORlhan7G09ct0nPeeiEnp3O7L0xnUsi0/yfPyTyjK15zfgZXZjmeCFen3p8YExv6v/dqFdWAFUwH"
        "6BTOzwsYIcZCP94cM+h8kG0adrNGq/eUr+VsBywazdvMJXiRXGoICjkhrsEVYkDGgbPUn6iiScnl"
        "IM7T5lYhl7NLvJLFmH/Cho1lNTGhcR4JDhccHmM3Zs3EFK9kmxUjKmGT7sjZyBFWe8iIn6KSrSBs"
        "y3vVrd080fSvrqlckWYBYrQalJcE3mpBwXvmelI5I7KoRSvFE3fO0o8qIKkYd4GU7dB3KRfmJUhW"
        "Yh7oV64wQKdnLsXoWT1i0DgfuOL8lRdaMDkfInbgOgrjMTlUHBGsnlcanCczYXyNTIoJjYprvLVg"
        "OFecoEK20fK+UyrQaeG02LV619rrp7FE1LbOUEW9sAlerTF6WtNTjWWqczq/IdSUdABOMo0ElDiT"
        "Yow8UWq1pR3CgfWllcyAipFBfGHVpTEiTgi+JeeE9w4fhL4fIaXZaMxRlSqQEGH+LNm58p4Zp86c"
        "Q3VoAJI5dFZbc6RCHrKoOAMRyYrkjE6iBJPHKAJlj9m61tk5MINnUaH9WOkfU2t5kGnBqyvPY9tw"
        "X/GX2ZhdseaviuY0X+0kbZyKKUKs+G+jGrCCaVFdkX6gGKo59bfJs2+f4tu/Oy8/EZIWj00mxYj5"
        "ZecirngjbETNaCzNqt6jhcKdoxkmFYuKnIZZ5UFhFgWY2IahKRGNK+QM11JMgDX+aiLGZJ4rj09j"
        "bJsb7yeqNyCTOgPkLMUwbx+Om1eYoo8nTtFcuSknplcShZRwWfHe+pZMzWHjSCjOziDvynsA4nDB"
        "W1oKi1bECZoUL5veMju/M4KjadvJk5gPKFcomFYT2zxHM8DbEaUV9ifjSumV2061qlrfl3OCDw2+"
        "bSDYNeWollZMVrcKTYOnYRj6eX1trnnTxzQZbeeckS/mFF7AeaM1Tm1pohCCKZgMw8CmPrqdUtt6"
        "TtjnTinjxZMkEnOaMuPlHglIQnPGq8e5YAe9d7Yup1R6NnKIrWV73dBMNUIj9Gwrs0zXM6fkpTys"
        "Uif03jIT089bzSmQ0oiqGUNh034gWNVwWok6qYHItJDBiUenuqUqQrTPmIvhMpdjdiI263tyTNzW"
        "2t6qTeoTpAqZ2Iybe769G5AnNlTVeP2PoRqwJ8TGgG3/fUqdiZhjPDHirqj1bC88mXL1hQ111c9Z"
        "HcvNG8t7qwP54MEJMSWrKWm2tI13aJqYe+XQNf4C0jma4AjOFW/RPNgk0HjP7nJBs1zw2GMXWPd9"
        "kV7aMjLzp70yPWmfW/DOzx67D5u0ixaFiP9bd7ds2pwmRt8UpQiND8SUt6JDM5qBTTO25kSeGpmd"
        "qTPoZNAo504I+ELGEZivOcbCwiteuUzesJphEmf9ZE7S5r5sOduofV5Vi0imQ2sbk2qEc56224EA"
        "WSySGJmIH0bOGGNk0S3o2o6+X1/hpU+fRabEpAg5J1Iy9mNmWm8KLjGnUBFSotzbqakbTKHiaqYm"
        "syOSYsIHT+i6kqIs1Hq7gzhJqPd43+CDLz1ygCZSHC1DkDdsXXPGpKjJpK2sBluf0f5oucgpMtEp"
        "5VmcCUtd+vmavfekUmfTnOaIeWo8VrH9MkmM5SktqtnS+nksnKCpz5CiQJKg9LZJEQxQJ9NVPC4F"
        "eIXTweNT6+bnTfv+isCsJgf/f4BqwAqeOJKgyBNNnViyOcyms6NQe+eUQtmjKeu030ybbRaFKC7y"
        "VG8quoK20GVm9WksGnseFD/XgxSrtdnrWp3NqNph401LoasnRck4aUg4QrZ0md+KuqxHpzR0UhiV"
        "TAfQhjofk+Kdt/SUCM6BEwWfzFufawTlNbPV5XIqPUhTUTxPKS/wNPZz3g5o5wLqPGks3r9jcyCX"
        "fjsnYunWcv81WV+XiNVn8harctBoNaQEKh4Rk1VSRiY9w5lYg6VrcZNHPFeycMnPrDGHAy/FeBgd"
        "X0udK2czeq4zhqDV7yJpZV+XxtN2gV4HNFkkIJjCSdO0dOLo+57ZU58OR1E0O1wIxXkxAsnEuPTe"
        "otOpluZQYop45wihRVFyHMnEK81X3vTZOUBTZshrfBNoQkPwgRhHI22I4NRbylNglEzOI2EK+XIu"
        "accpb2rXlr09l9Sn2eBltvotJybnbEkLhb1ssIRAguQy2UVCKA6kKFmc1Yux9591KX1DWaC4nKy+"
        "m/OVTNpZ9mkr5zClF9WuUkt2YIq0zSiGsn2TpXK39tGUbZDJIyvrZxtPVAOz39s2fk9Qf614Qsh/"
        "/0c+OiBzgWcLCld4VW4rPTC7tcyHADDXbBBjWeWSQnQi4EwYV7H8PJRFPKctr4QrdPJpc+Q89fjY"
        "dTgvOAmzpz0hk2apprkytZWGmd+XKzeRRXsyJ/qml4zJDh9fDuUp5WaEFWWIVk9zU65Gi5+fS5rN"
        "bYmiJjs0BDNmMynAq9H61dGvj42lN6XJVK5opBYgFO/AmHuutEnJTMEXJvKJHYBOM8ELOcW550jc"
        "1Dc03btygIpjYnsKbMSUsb4wKevCPlLRLGyKoyMTszAzDiMaS+FTQRpH1y3ICWKMCMZUnXyaibE3"
        "DoOxQXWTCgMsFadKzqUlQ12JRgIheIY8EsdYUnTlfuERb9eaY7Sm5unTJi2pyO21ITjf0DQtIhRp"
        "qxL9paIMIqapKWp9i6mkCuf/6WT6Bd95AsK4Xheyh1x5qIvODs20T7JaZC9lI5kc2iS7VQyuF9sf"
        "akQlTfY7zpvXN5M7JudK9QrRYcWXx25rwZX1n9mI7M5pRxG29asERVM0B0Pz5gHNqULhCiNUkhq2"
        "1R8vIDw/j/lM+R8yYPXspt6EGWbANo27V3xvuk1zVlE2va25EAmmCEOZBWQ3AhjWlCk+WLorJ2P0"
        "TSoa5cW3dURRi0ykULtTStZDVIxECIHQeItyJkd9SjHlOG9KFaVtW2KMW20AV9LcN/fA+tC2DaYp"
        "RCSja2//nPNM9kHVxIU9G+M61YakeOiTF2waj1piPUuZ4gUCtL7Bq2O9PrY0jyiSS08bMteeoERn"
        "Mh2Gmx48nTrlxKG+mXvYXI7AdOiYxJPJK7mtz24faMMetWc9pzlVUUmQnSnykwu13IEH33irr4kw"
        "HB8Tj4/sBjUB37VGisHRdUvEOcZxKI6GRZJOBNdYT9g4juShn5fd9tqYCDKUeEsQmqZDG8c4DGgs"
        "rQiUyFJcSbKacZnvoW4Ml7EbzRCqCGMcixEoqu0wi+5aNFYuTExN3ofGMg/JjKt3zgSaRdFhJMW4"
        "ccZwV6y/iQxi0VMhRGWLCMtHNJR2iylycs5qiCGE4uRkYo7WphDTXGOT6TlOxtMZpd/2cC5SbTJH"
        "csz16pLiL59/2vd277C+QqXUCC2imxmZH9EIbaLPq/+7QTVg/6OoKcQZ846cvzItai2WSK5KDwBM"
        "iqKTEKxqmo3H3Ewp5tU72dQoNuyvLabYpMw+b5jyOkmRDI0PaKFRe+9nsoIr9aykI0kHS3Nh/VPO"
        "OZqmM+IG5jGLFi960nLCUoSKw6kZW0tJRkvdeUfj2uKFZ6P7I5AzqQg8haLnaAY3lNeMVmh3m/um"
        "W4ePFMMm2aNDJgdwU45outcl6lVRJBcP3G3dw+lZiSIuo9ltJK2I1pPkHOq9MTOjzAcpqWhOUoyX"
        "DSqx52dfRdWjzij/Mj2vqQ8oT+oZoDkTkzDuH0LOnHrS9Zx68nNB4cKH7+fwnvssH7xYsB5WLHeX"
        "tL5htYrokMFZ5KzrRG4CvumMzDMO5DiiSTaR5RSVOLFr8GagcsxbosblgC7P1NaYfWOKlLPzeBGa"
        "EMCZgv6Yrd6qQM6JxplzYK0AZT1OEfa0hIsklPMepDESiZoxy9mIH1MrhmX2LG061SCnzu8NucPj"
        "PcRSD3PZbSK/klp0IuSYSRIR52jEDL84j6izcTRokRQ1h2l24DRtjKcAmovTqcWoTxT5EcEcoIwZ"
        "My9CFo8DvGvmmpvVRjOu1OQen86ZkEskuSWzNfVuzufOBrpl8OzeTBmUqpcI1YrPEHHFppRi8NYS"
        "nNNRbLz+fJXnJM7EXzVZ0lxK2iBPxiJs9YfFNBMipncoOa2SOmNOYTixCMQ5RwgeZIveLVqo+VIi"
        "vWz1KJk8c0+R6iXGaJt/MqLTf7X08mB1FNOq8/imIROJqURzU33IWS3EFyWLJOaFSlbmvaxaak32"
        "WURckZMyYooTsbjBKzFlRDxKJjjrkerXPVnTnC6apYS2anIUNYf5mbjpZzbp1JyzpQNL6jNPUbFm"
        "yAmX8xXRq6qCm4gJthbs9+xeiwP1bl4ZkhRJdji7piEdHnHqlht5zXf8ZZ71ulfzpCfdQuc8q0cv"
        "8t7/+vv80j/+Fzx4++00J06iIuzs7CAiHB2tiWNvZILymdR5XOMJLqApMw4DZMUpW9djzoIxWi2N"
        "m9DSiOy2XLJNpJNRvAv4EBBvUVPOlgLMOZqChkJoGou+Y7J0WTEcRSIS8abfKCVta83jGYoDIapo"
        "IeJM7yulqX+q184kkRLJyfwsHD44M6jjuPm6c/NnccVCa8nuNaHB+WCtE+X9UxwZY5wNrX6E086c"
        "q2wN72y1F0xOS/malGvLwfo95yC4wLoMMsRx8xxnosoV72gr1W1Hok9s8rYnJEzP01431bObasBm"
        "fCQDNqcW5OpbJZv/n79X2j1lon9bDUycNZROdZcc40zf3jheagQEyUgxCt57nDfveDI4TjY5ehNf"
        "pXBHsql3i6XHXCEteC9WJ0oJn8scMW9zq8h5qyHWqPvOAgvwDjd7qsXDF8A5vL2RpSe9g5RJw2CR"
        "gZYZTAjTvEQtqUWbb2XUdbtjyV6nbOi2aRCE9fExU5Q2k9ilPBUF1Q2DEihDF2Vj3DANPWuezSSk"
        "1Jpa7IY7nEYkDqBFRLd8TufVWhKSL68zHXwlBeec9dV5b9HFEJEmkA4OufkTXsCX/4d/yplnfwza"
        "rzkYV5yRJU/vznAqnOb+xx7kx7/pO3jTz/0S3ZkzqCpt1+GbltXRIfF4VdKrpQm9PM/QtOAgDiPE"
        "BJOT5Kdot0RI2YZdOuUKWv90h7NiRrFp7fAcEkOyqLNpGxRTCfEKOI+4YMSQYcCrFocFpCk0ep1G"
        "tGScFAG2bE3WWrbFpLGZUVNLMYl5mmCs1pgHe75avl9WRgiWiRjG0RyjiZUogpPSylAa7S3NKBZt"
        "lfSldxYpRtUi35WmZMMT7X0zttN4gRlX/b0YM1GZGvuY6pCImG4n2Gy40qw9GcKr3tHWlvebutdW"
        "dmcWDmAOTh9/NTnWs5tqwLbgVMqCnMc8ZTNJYIurEKivLL6K5cA3/VSyqZe46eC2JuKUSqOz2MGc"
        "YkK1lPzzgHjbfMFZQ684S4nEMkxSEchpM9ZEs3mieZpybD8zeakiQtsuGKPVBbwUI+SdqSokk7Ka"
        "iuRA8WrNGOJLSkU86r2pviOgaZ7I23mbehvHAcWTdBJa2Gy36TCzL203COucShXn6LqOEALHx8cw"
        "Hyjb93qK1qTQ0kvxvRz4RpQpHn8ZQSPiiSlbk6/3hRwX7L7FaH1NIhBt7paFjKbPJ+V+Tp65ZMjO"
        "epOapmVNRHImHR1w7QufwXf9l5/mgRsX3PfQeV66cz1/1J/nSc0pXuGvR1Pm8u6CHbfkJ7/qm3nz"
        "T/08zanTpJxZLBY0IRCHkX61Kmy90iwbQBpH0zTklBhWPZLMF1cvm/Wom7Tu5sCcYy8T0m06XHDG"
        "mBx6e/4iuLbBe8fYj1aLK4ZTCfjWk8YBjSPBBaRtSCg5RSAhTovBDMSkhCJ/hYB6QaOlNlXTJv01"
        "P9Ky0ZJFTLmENDIZRG+EjhStVmmfr/iLkxhAUaBxZZp21oz3jrbtjHdR+tNyicYen4rTmWwlRWFk"
        "08JQSEgz0epq2vxHxiY7s3lG078tfejJQXBFW/JKctjU7vCRE5E1AjPUGljBxnnfiqwctnGmr5mj"
        "ZDGBx1I6CHgtwqwmtwPTOpyYaZaikJJiCEVySp0n5h5yxvpBjfbsXCBnYUyKRtCczFMtaclt+jPl"
        "8ILp73nzGco16cTSKrbDqO2UZudAljSL2oqbcyXlNe2DS54OIN00farVziQ4unZhNa9obMI4Ka9D"
        "8SY3yiVX3vdCfkFJaSS0gdA05GjbePMSyqSWIg68+Lmx102kALdV7y9q8KjSNi1DHM1ABbdR2Q8B"
        "UiSnTBM2ivlKKuzJYkiKUc/ODrKomTz2iIPcD+zcfD1/4d//IB+4vuO2e97Ht173cewsF/zi/vt4"
        "dnOaTzhxEw/1h/ynh2/l4aXjm/7dv+LyYxd472//Af7USY6Pj2jblsViwW6zR98PjGPEu4ALFumi"
        "liaLLhobsKzXibloh+02g9RqkuoE37RzM3GMA3EsShVuYnQ68pjQGMt6UZQIZDS2FgY0Hte2xDQS"
        "84h34EWsHSC05IwRZSbjVQ7rpm2IROKYNoc0ZSgo9kxl65Avq8LS2smYtlIiFaux6sYwzEIBFuPh"
        "QLKtoxgF33TMkQ6bSHRal5PaiN03W/ebFg21vjctm15cEXoerxCAfiI8UTvONubyQE7kovJD2brl"
        "qTLXzwtbctPKU7GNekcKRJzKRH6YCA5Mo+YnxQKYrIhINu9JIU/K3FOEwiZik0K6cLNnp1BmF02p"
        "RS01CHEe8Q0xwdiPRSLHGeVeUqmPeWNniUVGk4eok9yTFBpzqWO0Tcd6vbaoLWD1ijKmQiYWYI7k"
        "LdaWMQVLOqdMNJZcDoIiQWQpHyAlyJlFG3CaGAclNEuG1Bu9eWJ0zZgIJva3zWFi4zGWe7vkMTOs"
        "Vnhvn9GV56GY8RE3yUqV7FHGqNwipuNXjK/maTaVkDTSTz1Nvi11w9IgnDOSsg21xNoG/HRIShk1"
        "4lK5v25OIbkU0cbz+v/8Iyxe/fG85a738B03fBy7zvPD9/0xD633ednyJj73zLN46dlbuBh7/tn9"
        "f8zpMzfwCf1pfuDPfzGPvvcO/M7CaPNNYGfR0YSWFBN9P879ZU48TVMIPykTk/XfkSbxXzFmpNoa"
        "yKpI8DRdhzAN1uzRnAm+wYulQI3k0zCue8aSThSd+gKVTKDdschtGAdyGqwXSx06mLKIaxq6tmW9"
        "Op7XuKrVhJrQ4vGz0ojtIw9i9xP1JQLD0rPmoRVSRVEf8dZPOLP9FEvdYfvQsIlYtExwCG1HaJf2"
        "nJ0wDivSZKRVN8IEOvVf2rDV6TP4Iuxs2pypGJI8K+L/t88TmdODV7INAQTvAiIm6bb5+alf0qLk"
        "ab9cre5hR02NwOAJW8c/SqGmZZiJmKYgJuOUreBveW0b2eE0m6eXM2kSOMxaelHKJtJNlKSqjKPV"
        "m8bYM8ZIP4z064FxsHoB3pTnNWeGsajCY5GPlQ4CIqEYOtmkaZyiXsFZEdo2WlFkF4qnmy0t5Jz1"
        "BFmBwVJBWBFfCtPRlfoWrihTICbnERUdEqwjZYwu6izvr86heLL4UsfzXOmFbiBYA+h8aEyOtHNF"
        "D7Ko7GMkgJTVDusYCS5a87QWKZ8Mkso4FhRfKPLGRBRUPHhvNGgJVp9MzoyuYm+c7WdyKIbLeZrQ"
        "FSMOlrOyHjenHpnYgKLEcc2r/sn3cuq1r+Ct97yXLzz7MZxsAj94x+/wyPFldqJwtF7z9sv38caH"
        "buecb/jGG17CvQ/dw/tPRb7uP/4Yi5vOor1FWxKV43XPMAw0TaDbWSDBIz7gXcswZNbDYOtSfDmg"
        "WxofLFgsRllVaJqWxc4OGVivV/SrtfWkZYeoMwZftrYJp+B8oGk7mnaBb1tc04AzsoX3njFGcox0"
        "4vHZkUZhOsfzmNEsNO0S0+k0h4wxk8bR2J9zVFai/MnYiK1fDWaczOmZHCyKxmdJrXtX5MHM0Dm/"
        "ieDxDgktSgAJ1gqQBsa8wk2iwb41hu5o88R0jOhYaPcpGREpRXIayLknlRrwlEXMmreMjFyxxq/+"
        "uxR32G3VaicFnbmeJlZnvRrWXxnK94oDOTmbU9q1AqgG7CrY4nASNsXXoprB1uKFzcgUYPbk3Fb6"
        "ZJLCERFSjOQ8knK0jTBFbjkzDjbDSiSUdLnVIFzjy+FerkOLzoKUyMF2t0WCTgnOhHsb39J4TxMa"
        "mhCYyShTKnFMMMRyMGCHQwi4tkEbT97aU1NmcqLpay5qFTHbIRDTvJ/G4kkanSQibG1y3dRoRFyR"
        "F5p4jzpXauyeJAhCDs4YhJT7mRM3nlpwZmdh3v9Uayv1BDvU3BWHS3K5/DFlilnJX3Xu/zFD6RAa"
        "EEccRxqB0DZIKPVQJ5u6qFMkBNLhIR//HV/Dc7/hK3nrQ+/hk3av41NO3sS/vueNXMq98T9zZpRM"
        "75S7Dh/jTY/cyTPa03zTDS/lXfd9gPH5N/FlP/YPyj0XM1YqrFZrjo9XiAg7u7u0naXuFMWpZ4zZ"
        "UnJRCS7QLjva3SVh0SBBCIuGZmdBzoWUEQLdzpJub4d2bwe/7NDg5s2/HgbWg6Ut0zgWQpAZhWbR"
        "IF5IcTBfQFxpRgffBGNlaqTvVwC0rdUxnXf40IIUtmjR55zlmxDIMjdwb83fvKJOZe0OiSDQelPe"
        "kMlZm4dgFgagd0hrdTrXNdBOmpoRVXN+QhPKnpreDCQniAMae3KZ/IAKOY6WPg+b3rNyYZsMZkm3"
        "q1CYidPEsbxxzmRam26Wj7s6L7Ft5KaRRjPpSUExR3TzpwKqAZth7EGPL4y/nDfTkI1OOxE1rmwA"
        "lomdoBNDTmch2pJBMGPhTNwVLQu91G9ELLKyolpJv5QR8Do184rinOIddEHZ6YRlKyyDY+EcnbM+"
        "pqKAiCDmrZY+L1dShh7BK0jMSB+hj7hYRuN6QRo/0b+Y6mhzoNIo2ijaUOaXbXmBUnQKxdhfMa5J"
        "uhkaKJQGaWzmVLdY0HaBECyF6n0hugQ/z6/qQkMXWrquwwerYTy8f8T+ekXG+p1SVmMZlnudiwEc"
        "hoF1v2ZYrRnWa4bVap5BBWyM11R0mGp0bUt2wnpYg0C3WGwOvOI5S+NJ+/s85XM/nU/+37+b2y58"
        "gGcMLV944wv42Yffyd2rCwTnLXpkkvRKSHDce3SRP714Ly85eRNfevqZvPHuP+M5n/UZvO6vfxvp"
        "6BCCnw+uvh84Ojhk6HtrWu9CYdYV6bC2QYBh6Dk+PibmROgCi70lzbKzA12M2emdNzJESYt6cezu"
        "7rGzWJqRCDYrbbr/s1qEWIZPyaWXz6IkUWfrTGw8DM6MRBxtNlnTtnO6TBOkWBy6QqkTyn6Z2iS3"
        "WIZz+ZXNoZ5cInuIKFYUTti/RpQBZURShiEiKVvfW8kqqELfr8hpwKE47wiLdvMmYtkLM4z2mYqn"
        "gqiJLlvLwiQxZfWo+QQoxsz+bsxN71uc7xDXIr4zhRnfIOVsmRzgj9TLNRkxayxvZ6d5Sus+UV3t"
        "oxWVxDFhmpUlkNJgaSKMUZizGR3EpvWKbArA3vtClpsm/G4GJeICaDbKdmmGVgl431gKKo043xgT"
        "DDNASR3kiGBRlfMYbbhsbwXGaEzEVJQKVARX8vfRaZECDOz6Bo2JPA52+IgzerQ4mtCACGOORTMR"
        "NKay0ShqFOVdVZmkFwSxyGtiTjkgeLJ39Dmy9A7NkXGLwYmYN5oFfJl7ljPY1OGyIb1DypwsTako"
        "6m8YnRm4vE44VZwmUthsYo9aelUtGtjUDzapHRWL9Jz3kLdqEjN5Rayu4oQcYVwP5FbxwSOlDQEf"
        "0FXP3nOexCf+8P/GffEScf8SX3XzJ3Pb5Xt546W7cD4wxBFIBHF4TaQ8knwHbeCew8e4plnyaWdu"
        "4Y5xnz84/26+5Pu+iwff/X7e8XP/le7sSXLKONeiQ2S1f0iz29G1HRIC4zAWXchEUlOl75oFTdMg"
        "3iSU+vWaNEa7du+Jw4CpwZgxHohoY2unH0cjRlg10agCqWwELE3r8Xix73ovdN6xGjIkNfFl35be"
        "q1SGY3rsEaTpvLbXKuthav0QccXBU6Y25mweHpJdqW+ZJmEuHkqOG4mp8usW/WR7Py20/k2GxIxx"
        "ItIsbK/5doGmntgf40PZC5P5FCFnIcbeDGxWdFRcCGWCQyFAUVIVFnpZpmIrdZ6zzdebpKw2Tu8m"
        "elJs/poWnc+rEeNI0zRAsJluV/xMbWSGasCuwDb9ekLORTrHOZsLpsYHYitVleceE51lpXAWBcUh"
        "ktXNU259Ea5NKSP4eWYTU4ouW/HYFmgqEZXVhcakxGFayJvDgJy48cySJjTc/ehlKIZ3IpKkwoAk"
        "R+t3cR4fhJQUHxqkCRATMhoxwDKcUqSsikxSSWVkVVwT7HhTJZNLawCklOljJjQtjdpncQTSzP5i"
        "/lnxzupu5d5mX0ZtlHEZUSP9MOAyGwWFMg05yWaIKJRUItHSPqK44AkhMPT9VrpINt6vTPJAyiQl"
        "ZTJCJV1sgXJRMC+Hu3eQIm4Z+Pgf+l66J1/Lh+96P19z44s4kBX/6YF30IspMaCxGARPRhlzZtQI"
        "uSGq4z2XH+TEYpevufYF/JPzb+aNj76fr/6hH+Ce2z7Ahbs+zGJvD2KkzxkVxzgqOY90bUO7bInj"
        "yDhG2q7FF+kpzZlxvWYYBnKM+KIf2Sy8UfAnPcPShqFkQtOQiLPSC2pPSmXrkI2UQ9Ru4ZAyfVYj"
        "GOWExDI2xgcjJKSMEs24bAULNr9OZxV71VxqYc5aw7SwKKfGp0KLn5RSUkqEIPiuMcZk2tSnLIVX"
        "GIVThmQK5dyGfj8Oa3zbGe3eWxbEammTMo7MhBgfPGko0m2lX9HSg1MK31xOJpUZKCoeasYmTym/"
        "K6M1y7Zs1m4IjcmszSn4LadL1Zi0W+dTeZmKgppCLHiiNTEtGB9s0em0IUS2TYh9rZAjfMn/yyTZ"
        "pKDOg4ZSq7HUQc5KaFpLw2D1qfV6TT/05ukly8MbR8R6kzJTfS0xKaHbwRzYX2ceOzw24gLFu6Vo"
        "s8mkJWifywrkNgLDicOljMZEaAKtD7Qu0BCQlMnjaONLgHmkS7A/NB6asKF0O8+YM0OMtK1nuVjg"
        "nB3iOZsCybhaE4/XSMyzZzqpm0x9MCGbR61xQ+9HywExHU5P+BAt1edDsJE0V+WkZs0934JvoIyt"
        "mZtSy8+IQLNo6RbdnAoWEXRY84K/9Y085bV/jns//AE+9cRNPH3vLD/54T/h4voAHzOxOB4WOVjj"
        "b3bMqU4ROBx73n/xQRrg6258MR969F5uPznyNf/i79r9jEWCKzjcYoF54Mrxak3KmaZpWCw6FosO"
        "p8r68Iij/QPWqxU5JhyO7IRUAoSsGyJMKr1vcRxArJHaBY9rA64pf4LNWHONL/O+ynoupJ3sAn7R"
        "ErrO5nVFU450obExN0UZfs4hT/sJmdmfbmIcCibKu1UX0ulZln9ojiX6EnzTsNhZsrOznGvPIJOd"
        "m1U9cM4crcLczJpNezIOoBEvQmhasiopCym7MpHbhsXmVAxUqdllik5l6IwM4htjDWO9XD5vSChT"
        "9kVdAN/MqUTnrEXGOZu2rtmcPl+muF999sgVa3LjMG87bx/tqBFYgepEmxUzMCkXBpYttpxTSTFa"
        "o+WUhrIsXqktzGrtxSPNJQ0nlM2WiXmEJLimBe9x2RHTQIwrchpxLuC9FLV6Kw6nnBnXQyGGbFIR"
        "08wvgIMhzw3VWY2SrwJe1FJzYJk6yeBbTNInlSZeAI9mZRwtNeG9p22MRjzGODd6ToZcin2Y69oK"
        "xIzLFvX1q4HFojFGVRyZ+my0SG5NdQY3NXur4CXYfCdK47BOb2IHlGn6GdEhSRlgWQroxXWG4j1P"
        "d2kSH7JrzaiEQteeuo90c9A6MdvTeFwIDGNRd289+eAyt3zFZ/OSb/gqPvTQea71Ha8893R+6r63"
        "8P6LD9G4psxHo8iHlXtHZowj6jsGIl4cjXM8eHyR9xx0vOTUU/iyG17IT9z7p3zJqz6NL/kb38PP"
        "fPf3E86ehbY1B8jbkM9FCHRdg/NCvx44PjwiDmOJFClSS1ZTwsv8ubJQCCDFUXBuZvm1XbdJpQaK"
        "GG07Ey6UqTYUSKr4rmNBsLE4vtRF3UBWJXhPKMNCrYVhipK0eCQ2gZpZzNqXFH0RNJZkEZeKqZBg"
        "6fNpH0RNpJU1KneLjq4JxOOpJmr7Vub0nkISJCY2k4+FOAx0ztZeE1pUhH5Ic15zSnlOKVXbux6R"
        "DiWCjmhp1t5kISiyUMko9j6Y+n8qtT5MBMCc1+mxlGeT7DP7ECClWUX/8QK/ZR887msf3agGrCDn"
        "aeGY6oRzvjQ1jqQ0GY/5yLOiP1OlwDZIjDYMT3xjYqPjWM6RjeSOUvqzFgtEHDn1DMOK7T4TmFQ8"
        "KOu8qAwkRWZKMqhOaQdhanikbDxjUlqmowklKrPTCA0NmgUvkCWXOLwIrGIeYUqRXIx62xgtOU8H"
        "E2q0+vJ2c44/mZFxCDEamaIJTRG71VInYI6gXMnGKDY3yjsjPGwSd4lJEVyEov4x1Qs2EeXVMNHh"
        "qUHUbtYVqUR4wsOBYqSbpkFzwomys7skr3p2PunFfPLf/T7uX+8TV5f46qf8Of50/y5+68Hb6RQG"
        "LOpQIMmm5dTqL4nIyKDWdC3iEQ8fOHyYs37Bp556KncOF/nFO9/MV377V3L+ve/hj3/yZ1lefx2i"
        "QuhaU8pYrzg82KfpOpOg6hYkVZqSht2e85azkrINRG2dzfGS4giEEHBOWB+tIGWLQoqTMjljUtZL"
        "dg4tmYIcBeeUfljDdi9UOZXjEOexJH7RICkU8oyUWWkgTTAK/xhLuk+s5WFuwLc1iG56pjJT4G0L"
        "KI4JdE23bGibhnU/ztds1yJMrNmpXmbX6ciaGIeREAR8oGlacIk0jvYKojN1X0vnv3iPxrWl+dRa"
        "GJh6xLZSs0ZwKb/vyvgXpn7HUs+Tx/d05ZzRwhZ1zpHieFUENkVhRUKr2rAZ1YBNKN67ljSWeFNm"
        "SNkX4VKZjQli3qz92pR/1zkacSEYCy+nciBMTcwm7RSWLYD1fA2Dief6jpQjOStjwhp2S11At5qg"
        "J/1D5yZJmnIdhTkoJYXiG5sB5dvGDnDVMurF/p5LPUokIZjqdizj33POdi0lhRiaEknp5I2DOGNI"
        "DTpaFhXQhGnmiWnfNWUAY9M2s/6hm/JGiqUkxQ4NymBCnRiB2GfMZPNOpajb251jCpymNNIcZZVn"
        "st3mMH9/mj1WojrYNmT23tNztr65gI4D/voTvOoH/xrrM3t8+P738m3Xv5ToV/z6Q7cSU6bxVxZ8"
        "slNrcscyvTlnRjcyEPCaTMlchCEPvOvieU63u3z52RfwwaNH+LWH3s1X/+Df4/z58zzwllvZPXua"
        "mBPrVWIcLDPQ7x+wc0LodndRMuvVMURr7p7Tpmr3yOaOTbUTKc6KFiMtiCo+OFKxHVKiHaN0YhJb"
        "MRNCw9iPli6MY5GzYq5DzWSbbHVRT8eyWdiU6WJERJSmDTbd2+WiTD+l+IxRmtNY0uPl+Yg1PjvB"
        "anVYqj7nSBoGutAhZcq1K5MLcqlLWRofbNglRqRSbwlBl8sgCSnTnWMhgGz2MTKCs/pijmv7ElPt"
        "bDsaKs5P2X8KcxYmZ2tJcCV9qunx5IupxSUOAz4EQmiIY9yKBLdXcbVe26gGrECCNUgy1Y7yWNIy"
        "wepEqmRXIjSdNm8xUIUO7AuLbs6DNyYS6rIx7ELT4L0nJ0fOI3FYmwJGEa0Vb+MtLJ1i/SQqIFlx"
        "zrQBTWrKNveUN5dSw5mNXBmxgQqegEq02pA4kgZGtYGAvoyFcCHbCPpS2B77wcpJbKVK4lhkluyi"
        "vM90XUdeRXJKhHJfivCFFbt9ES5mWx0DEKtJ5MHSshklLFo0O0gYicB72uXSvNhgUj9eymgPY5NY"
        "24BYummyXhPpZmrAnQxWVnBBbCab2lgYdGI5wmwUXcOYMhElZGEk8sq//+2ceumLeNs97+YLzjyL"
        "55+4hv/jgTfx4PrI+vVgVokQUVy2i4llxAbZ5lslH0l4knhcFhpxXB5XvPPSfXzyuWfwzTe9gn96"
        "7xu588yK7/2RH+Z7Xvf57D92EecDSR0+iDkkAscHB8SU2d1bEoLjaP+49EVNxIEpknK2looKhrMc"
        "J14Ci0XLENfE2JOZhpQ6GwpZnr0mwGmphxWhazH1+U1K3da+cwGSMf4EZ6m0tiEdrcwZBJw3Wn8c"
        "x0LNTzbFAauh+daTUyzOlqXvLPVtUYykaWyLPcMxCH4Zyv0vaceSRrfJCdCIKa8M4xoXbcbZOCTa"
        "1pVrCHRNgwTPOEbiuIISKTfelewJtsjMe0PFGcuQsnaK52BamyVKcoIERx4j2SWrfamfVfqnezzf"
        "a81Wo/Mt3nti2qTJZ9ms+f1qLxhUA7ZByszSz5NsjXGIrSQvzhZfGbGgRW5JszX0zqmwPs6MJmMi"
        "NoUpZrc6pUSMa2uSnCbulkOXOJKSzqmeWetQjL7cNMHGjfQjw2AjLlyJAPOWWCpqaaMUM6OOc+Nk"
        "6yE0gsQ1/eBATM6mcTbE0DcNKUdC20AGNykjTNN2i2FSzJMetdTmULLLEx3QIpnG00lbhH1lvoZi"
        "Ygtb082RguDoh5442Dwz9eV1JBBcY2zHYpQUM4BOzYA5b07HbIxE8U2wyE9MDiyrkIlFMLbcp4m5"
        "NlOZC+usNN0O+4c891u/jGd80efytvvex3PCkteeeRK/dfG9vO3RD5PV2Jkxb2obJsNaCAnl/iUP"
        "oyitWD0qap5J49J47l5d5NrDh/j4U0/iq5/0Mn74wbfyvz7zNXzjD/8jfvDLvs7qsBJJgxaVeUVy"
        "Zlgd0ThYLBfkE8rq8BjUJhhMtSPvW3POys3xtuBMNkoSrvMEuisyCg7rQ1oul4j3HB4eoqOjWy7w"
        "WYlNYFj1FpFLYz1pAnlMpnkRIfY94Gi7jtW6LynEQIoJ1zgzWiWzkChyWYrN3opjyTwwt1VkjxGI"
        "hgGcN3mpnK0tzNm+A0rTeelTLExMOpPOkrWp64ASUVR7uuWU0nNMbCRx5mi5ScUlT2zEzc88kSiw"
        "lLXEHO3BNJMvZ2sQd85bnVetPzPP63+i4GdSsqxM0zhSpOztibQ1Gbv/7467/39BNWBbmMaZ2wK0"
        "BStZyaLFAfLlIN54ZOK8KRLoSIrDvLBC8HRNi7iWjJDUJiqnmEBHvBOca+YisfOelAbyVNeahgCK"
        "TfrtFg3BO3IqaZoyroGyYeYoZyuVBcaCc5hE0zqBGwcWXWAnZIY4kHKmj5Y2kjQwtUI7THUhNKFE"
        "dzIX9VUyzaJjjNGapH0wkkWa3lWNdj6x10oKyTs3KxTYD9qG9M5ml8VxZSmpqedAcpHUCox9XybU"
        "TJ6uuegiZVTKxM4sJIX5XghQGF9lImlhrJXDaIoWZUrzlEPm8JCzL38Oz/y+r+WOC/ezOF7zJU9+"
        "Oe9b3c/vP/oBjqbJAkU/cMod2X0yM4Zo6acrbERgyBZxRLEmCacO8cpthw9warnDS3au4zUnb+I/"
        "3vdGvuV1n8s7/+rX8bv//F/TnD1ntZ+kaH9k/lFOHB8eIU5Y7i7xPtCvB4taS6o5ZUWH9SbFPaXB"
        "S6J2sdwhFYq5raty3YW1uNxZMq57skv4RaA/WhMWHYvdJeOqJ0eLxYJgM81Ch4hDY2ZkMHHmRccw"
        "9NZLmaa0e4mWmfaalMb7EnkVB0ecMzV8MQYs3ubiee9JY8JjRipONbmSfp9TqYjparZdESOOxdHS"
        "4kyOuKY1NfyciXGcozgXgrV7aCiz48wpuDo9PcEi8eKUJmvsF/Eb8lPKEKx1Zppc7abaMtPkByN7"
        "TYxZHxpIkMuATtl2wCqqAZsgITCJ4KqbWEDZRtrnDGlEyTbzx0nJoZvmmaaRlEdEwAdP23RWHFZX"
        "DjfzmEWUJhhBJKkRBryUnJqCk4auC+YNmry31bIQ4hgZ+5EQFpis/GjpSooYqDpjRubJAFgc4Jwj"
        "jZlYIhOSDXFsW2HRepxrSoSi5GTNl1PUNZVBAGvKthkXNN3CosRhLEoaxaOWqV5nvWHeO1Jw5NFq"
        "bKqeIKbBmGCOHtUJySm+MbKClGnNlop1+LYhjaMV2RSLgtXeD5Fi9E2qxyjGpddsIsRoKnWgMn9J"
        "t7Qkp/PAuXJyKjr2hBMtz/uBb+fgRODBe+/kq84+n6XL/PLDt3P/4T7eNfQ5k7EBnTFt0qtOxaIE"
        "TSRxRMx6pWwbLjvTDjQr5PHA0Thy24X72b12wWefei63HbyJ37zwbr78O7+V97zxj3no1rtwO0sk"
        "jpa8K+vQO884RJw4uq4hOMd63TOsB1I0dfip5OcmhY2SIYjqClMOxqG3PiyF7ATEE8eIJmiatgyW"
        "DMSciYdH7J46QdM1rMdjxgFca5FYQpHG0Ta7FpVJxC9aFsGXRt+mrE0jPASh9FjGOTVssN7KPFha"
        "VJKbjdosDzWasEBog42jiSbVNsmkgUVEOUdSzGgTcG0HKVgPm1c0ZcSVPi/vadsFQ7/GOaHxjjFB"
        "zh7XtLiUyWlaS/PJ8bizZMrAmE+T5r2dMSMYQmMth2pN325yeMrrSdE9zapo6m0vubaMX+Kq9//o"
        "Ru0DK7Bi+9SkPAlnTs2uzEK43jmCOAQrZsehJ+WREALL5ZLFcgcXGqIKPZkkJnqash2nKUdSmcOV"
        "khKjklIm5dHo9GlkGNb048AwjjiEcYgcH69ZrwdWq9Vc53ncZygRh3NS/us4vdtyas/ReDu4xDki"
        "ytEqc7hWIh3iW7xvadolXRtYdIHd3Y69nZbloqFrrIieRZHW6PnHh4doP5oHXpQbslrTdMomweVk"
        "IpZspUcUclQk2abNkkzlIzhc53GtL0bMepF8CPimoe06QtuU6GmjoWcffBLQcuAaTEHezTKoGW+0"
        "9nI9TsQixDaUXjZvenfBERYLsst8zPd9DYtPfAl3338HL19cwyftXccfXvwgt+4/SnRu7rFSmbil"
        "zBOKJ+UpV1KkCsVo2zE1t7hqQvMA2Qz+fevLvHf/fvZwfNG1H8s7LtzJPcsjvvbv/3X8rkNST/aj"
        "CS67YP2FNOTkODzouXjhEuMY2dnZY/fkSXzXlZSarekpfSpFjYWSOnZNY71xwRsBYiLXKAzDQNu2"
        "9sd5QtsQupaclbYN7O4taFpHIpO8kF0iu0iWZBJhOTMeHZP6xLgeSMOKNAwEcTSTpqfAzu4Obdsy"
        "jS8xBmBJ5/qAel+qbltST86V/q7RlPfbQNc6Gu9Lncp0GC2ayRAjlCnQLjSEbkmMidV6TYyRGFNR"
        "8G9JU69cHoHBci7eF0LTpv1jwra479zXWP63ofdbHS/nZBPNVQvRK5YVUZiKUw297OkUzUkNjamT"
        "bIxdRY3AZsjmv7nUZwR8mDIRSjJ6ETkmG70uQhMCznelTuGsZ0ptIrIP3vQHMXUDCUq7bFAtSuci"
        "rNdF+kZzGbGuTJvUlRRLjJuib0qppNw+sh/mfWF6ZWU9Zq49tWRvKdz36BFp6ssRqynEnBjXPcGb"
        "vh5+YYeuCBBxQQjOmaeqma5pGHvrd7GCtW3SFJORFgr7si09TDmraQOqKTZEJ2XyrhFiXGkAFyc2"
        "bLMECK4wCc0rN1qyD4ExToMuKW0BJQU4HW6SSqZQyE7s7mdnRt/Zc1Sw1HAaka6xxuExIYuGcX3M"
        "k7/0z/PCb/wK3v/oh3hK9nzJdc/hw/ECb714N/tDj/MBm1tQaoNqz9IeaZE4Ku0Emq3JNwmMmvEa"
        "caUfqpVyPWKixtp4bj98mNO+4wUnrudTdm/kN+97J9/08k/nc77nW/nlv/dDdHun0CYjcSD1o9HR"
        "y9LNSTk8WjEm2DtxiqW0jP2w1WjuZsMEWBTkLL3qmhbNsWSwNsoUMUa6rgNg6Hv7jN5IEut+jddI"
        "HiJjVKZpClN9aAyZrnXoOBbWfSKW5w6UPjHrweq9p13umvZkdqXhd2okNicoi5BXxwzrI9iOWHxn"
        "EX1O7Cwb2rZl/2hNH9V6LkuazqmWw19QSSbr1uxC7gsRxRyc0LakFBmGgZ3dBS4lhmiUf8p4pBij"
        "OYRsScg5ywLkFBFS6amzRZ3YKOjkbOnnUm2cCrdXnEVTCnGz7yNNE/DeXXEefLSjGrAC0WmC74a4"
        "Kjo1WRbygW5m94RgKRPnvdUQ5sZNOxwVU6CfR7trousamtYiqq61Q+H46BjUlDKcGgsO35goqaTi"
        "tW1WsoiQshlP8tSZX2phhQ3lXIuThjH39NHz0KXB6k0u0LhAzokkibZpZ7KIkVZs8ETqR+ubygBl"
        "FEvRivQiZA87bQMo6hyN86CJIRdKuyq+axmzNZFaD5Yj50kBvVD5sWm+aCQKc3prihA0C9lL6U8y"
        "oxaaMLcCoFJUJ8onF7F7L5Ra2VQnNDo0QwSnhBOefP21tNffwPDh+2iuOUlz8w2sPnAnp5/+bD79"
        "r387B2PPzvGKv3Tdi2nF8YYLd3Dn6lIhbSSLrEWR8pmyo4x1keliSg3Hfi7nbNGJCImE4EgqeLxp"
        "CDp7rXVW3nXwIK33fMaZp/Pe8w/x63e9g6/9+m/mg7d/kPf+/G/ShAZxStP6jdRQGVzpMkZe0cww"
        "rDdNzkIhUkhpqlXGnEpqV3BiEaLiingx5Xt5HiMyDgOuqLWID6CJvl8bQzAmEJuCkArLLkdFGwht"
        "oF9tGVpN8zWpGJ1Fs879ljEmhMGkxXzA41j3R2hWwqkdzjzlaSxO7ZL6FUcPX+TowUdhyCRpOMo9"
        "4xBpwsLGoXhLgcY4ztMIxAnkTFrHYjY8KSYab6SrMXmabkmfj4nR2iSSi2S11H/bdOSUbB8GX3ri"
        "TF3H+1CYxmPZr8y1XkvnTiQkh/PmdJQmnHm9mpyXUMQY5z2eM8bK3CJMfbSjGrACnabJaqmpfASa"
        "TwiBpmlw4klOGEUJ2Hk5pmjpsZIviHGjkUgW1n3maJXxQUmqhBDY2Vsw9CPjEEujsOLDRCaJCA3e"
        "OaaWZZ10Dbc8NhsSmEptpxAapKgqqPWWTepTKjZiwzKkjhyjERHE9kRar4ir9SztI8imfuYdvukY"
        "hhHtB7suHdHFwjT2UqlZeY8PFi02nQmzmhftZvr6pAFpgyrNcZiMsKnnZ1OgwBNFSR7UBUIbCtHD"
        "BjjGITIWeSVfDNigiXi8QhpPbjDFEwGedgPtc25h/PD93PgFn8fr/+pf4//6xr9MdHDiOc/i+I4P"
        "8aqv/0quve4c773n7bzq9C187Mlz/Oajt/LWy+fJYoNJjR4vps041bK2lMWlTAEQEdZimulJjAwU"
        "RXHYCB3EI5hRcapIYS88mI649eJ5Xn7tM/i8a57HTz70Tj6wfpDv/f6/ybfedRfjk2+g2e85/oO3"
        "oQuHHh7jFzvE4yNcG9hd7LJaHTOOA01rNacptLWpBZQ2BMWk4EGdRT3DMJRT16NYyiqp0ixaxjIJ"
        "2sgNniBGrnGtSSktSkrO6sFGWhh7oWkDaTmNYbGWFJ1JEYWRGqweKIDlmS2VlvpDRhI3veLFvOQr"
        "Pp8bX/x8brzxRtqdln695vjhC1y84zzv+eU38Cc/8yuMMSFNRyNC13XEMRLHweq7E9Fj4twUh2ky"
        "Fqv1ih0RvFNUHYvlLsPQm+aN6wBT3un7nknMGlWkbdAcIEZS1iI911rdvDgQ4Ak+WL03mVOckbnF"
        "YUO8uhob0kYq7SohBOIwfoSf/+hCpbMUBB80FUmbK1CKsc452ra1BlBVYmnkTCnZBpn038pB7VpT"
        "45iip1wYapAIzhpJvXO0zUYoeBgS/agkFTSOOBKnTu0wjMrR0fH2Jc01umnUgtH7bSxL6DrComVc"
        "9wjJVO2lJRrBknHoceJoT+2R1z0uWWTgdpbkoYfRjHlRATQySkpI4+l2d+hXa1zKhQAphEXLanWM"
        "9rapmq5l58SesRRFSl2xpAWjjXwP3nT2lElaypQMJi9VnBKC0IZAdDDGCBLIogSs4O6awPpwxeHl"
        "Q/J6jdvZRZoWFxzdi59Bf+ES13/6K3nB61/HH3zX30ZvOUf78c9k9Rtvwy32uPGFL+KBN72F4Z77"
        "yJcu8Ynf/TW87ju/hT+8951c03i+/uZP4P78GP/u/J9yx+VHLVKWbDVNJ0h2s8JILqkg6xksR5ba"
        "9V8blpx1HV3jacTTisMTaMUTsHEyQUylw1ppTZHk4048mWfv3sSvHN/OW/Yf5Nuf/pm86d1v5V/+"
        "3H/i9Nqx/5t/yIte+Qmc8wt+7Zd+lad83mfSXXeKe3/m11g/dMH65lKmaR0SbK14H+zwnFhylN41"
        "jOK+Wq+My0LASYOSEKfs7i5MizGN7O7ummqECquDA9AR1OFdRybRD0W5Rm0vhFatRSNJ6fXLxGFE"
        "Y1G2cA684H1D2zas17a+xrimOdnxmr/1LXzhN/2veDy33vk+7n3kPi7HYyOgINx87kaef+PTOHjn"
        "h/ixb/o+HrvrXny7QwjeDOosiFuMSWFBziGhik0EzxEPLHeWIC04q132Y0TGSWlFCylDLMoSixKn"
        "3riJGSSiaBzMMd7KjGgoEyqQwsJUmIlPUmpkigudDc1N4ybLgoLDRMLHWM9uagQ2Y2fXVL6NIDGN"
        "K3dzVKBqRkfEPCgzXHFr+FzJ2WMsPx3NU4dCqnC+bFZvDuZa0TxwSCR4R9c2NG2D98owjBZxqSuK"
        "3dvjFrZz49tfn3pEwImH0dhbWUsPmy+N1opR0j14TQzDGqJC62hyYwrcagUmS1+W95mK/Rm0H2fJ"
        "WuecHTxhAbSAIp0nqpCn6c4pGWnCOwjZRshM6UNstIo6M/BSWIoksUjKBbx4xphoPKRgIUQgsj5c"
        "0fcj7txZbnzpixmfeh2t99z/X97AmZe9kEtvew+X/uTdvPPuB0j3P8pw53lWv/tnEBrwjrve8R7C"
        "7i756JCbPv+VfNG3fhNvfOQOjnSfLz/7CcTc83sP38G9+5dxGMGBbE21CSWVvoGpGunEdBoVU3kw"
        "1r89v6SJlB3OKckpqpFQ6n3JmVCzd2YANQujCLcfPMK5do9POfFU3p8P+I8PvpnveOFredcv/xa/"
        "8w/+Cf6aa7jjd9+KPOsWunOnefKrX8F1z/lY7viNN/Csl38yFx6+yLUnz/DAvfeyeugx2iQc9mva"
        "0NC1LTklGmkYxaKBrJnsrbnXhF0iiFHxR+/wXUda5TK+B0sVNp646uk8HB1dIjRLunbBmDLBe7JG"
        "hrHHp0xoOpKW2pBTxBvrUKyZixTNMVguFhzt73PiSdfx2f/if+OVr/tsHj7/AL/87jfy4YNHEFHE"
        "W5N1Ton3PXA3b3nvO3nZCz6e/9ev/b/5kS/+eu59zwfA71mvVWmZsInl05axFDQ4ZGq/kIaURlar"
        "nuVSyGrM5NY3DOPKetUw1ixOitG3PkgzYiVtLaUVxxmFPmfse94jMaI5kksdd5uOkdXq6Y4ecmRS"
        "pEG3DG/OxBypMFQrXrC7u1AzXuC80BZRUluMwjDEDWMwRSNiaMb7wHLnxJw2ct48q5RsbAWqiHek"
        "MuTSh4BOA/68o+k61qsjNCW60KI6EkJmsQhoFhoPlw8HVivz5KbUh+nCwVQktoZJm0zcLvfIOTKO"
        "/dwTlVOi6Xbw3rM6OKJbdIQ2cHxwgCq0ywXSBIb1ukwYUfwUNaqx+RYndiErx5cP7KblTOhaup0l"
        "x/uHTAr4YbejWyxJ64HsZJ53FLxHQiE4OBt+SfFELYbcFs4RlEjbLQghmKOgmWEYGTQRrjvHk7/1"
        "q8gRHvi9N/HiL3g97//V/8Lqw/exetcHyH1PWO7hyAzrY5q9E9AEk0wKjdGtY4LVMWde9hy+4//4"
        "FxwtPT/70Fv5iuufy2tPPo3f2H8/v/jw7Ryue7PDxZFBhLEcPRPjcDJliMlIiZpu3U7oOCkdJ11L"
        "R6ALpu7gxdHgaQkE76wlA3uGoqBOGGLiY5fneN7Jm/iQHvDjF9/FV5x8CS9e3sS3ftkXc/vP/7q9"
        "Z+Pobrye7tQuY5/wQ8/Jp9zIfh75pC/8HJz3PP9jns2P/+S/5ZNf9koeeu/t3PbmP8EdjwxxoF0s"
        "cd5ZinBtIsw29seeuwlWC8E1rI4O2V10hMbGjWiC9eV9uqAMY7Qh3eLQtGnsTbHMLVsucd4zDKPV"
        "oIriBtGGf9otFJrQ4Hcbvvjf/AAves2n8Htv/xPeef+H0CB0jbem5JJuz6om8juOHB8c8+oXfAJf"
        "cPa5fPsrP4cLFy7RtB1psNS+ejaEia2TzxXSBMVZUzVhgsXOjim3ZOYaYB4jrimDV1Oaez/FWWp7"
        "mhM4OX62Xy3FPA2WHcc4LfH5UrTI6bumhTLBfdrbBku/SjG+WiXpgRqBzYipIWvCe2cpNxfo+x4v"
        "CSdWhB7nmT0bIVlfCs2IYxyNHgzG1PLexi0gINlUtFFFvTPyh2a0CIRqTqzXx6gmvIeunRo1p0dU"
        "yryFKt+2LU1ntONhGBiHOLX3mNeXctE63MhUuTKLSbxAExhRpGvwWG9X3/dIylYWMR44MGndBZrQ"
        "MPR9SfkpGmx8u42ZkcLczITg59615IWkEU2Z6ASXbJaYc57kp3qREURyqYc45yzKch7GgZQsMsi7"
        "eyw/+4U89cYb+eDvvJHdc2d49LYPcfwn7+CNv/57sOqh9YTGxqXE1NO1CxZ7J9E24NuG8egYDo9x"
        "e7vc/OLn8NzPfCXPe+0ncd11N/Jj9/wun3jqRj5l72m8f/Uwv3fhDh5bH9GKjYzRUlsEmIYY6jTY"
        "M7vS8G5+s5bUnKoRPCJKA8RStKex7oHsrLFaS41Ks81+8witg/P9Ptf0ezy1XfLK5Q384oV38cKb"
        "buBbfvAf8J+f9QwuvPVWbn/3e+kvHdCqoHkk4rj0vnvAe377H/0EZ2++jg/eeB0uRL7g9V/IPZ9y"
        "Px++ziGPHXH67LWcv/121oeX4bjHXxTInoGS2naChAYfmsKcM6Eo8YJ6b7q7OIaxp+kCXWjpVyMx"
        "GUPS+2ZmNa4Oj1jsLHEOhlQUOdTN6vi2nxzDasXHf/nrec1rP53f+rO38Lb772B3sUC8ki8ecOlD"
        "9xMfPgBRljefo7n5GnZ2WpqTe/zeu/6EW15zA9/4j/8mf++rvwUNrRFO5lQeM7NxHqaapexTW++W"
        "ik+sj4/odnYtulJnkSUDmYR3hUmpoehNMs/JwwLMUjLYuGQ5RdQ1+HZhmZ5SHzcOVplgnnN5v2li"
        "s/3+1MBsvXCyJW/10Y1qwApyKmyrnEt+e2AcxtLvkRiTSeEUx2tmJI5xQI8P5kU1zlbEepGhsOPK"
        "/hBx82GYxrHkyK+6luzQ3ADGgkJdoR7rbBBD082LeUpdOjFDKluK2lNDqAsNIQTWq0OUhAsw9gO5"
        "H3GNs+Znl2jazj4TFnza9WSct2J/HArBxVm+PjTO0o3O2Fcqma5p0TEy5tH8xjxFL5CieZZOmIVN"
        "Z+HV8lms8TkzuobuKTcyqvLU134yo8scpYH9u++jOf8w7/vmv0laDbgknDx9mus+9noefeRR1use"
        "jTaZOMaENg5drVisI+ee9hSe/qkv59mvfzXhY5/EztLzieFJ/MKjd+Cd43NOPgsk8wcXPsR9qxXi"
        "fKFDT9G4N7r/ZMhKLUUlF3IEUNiZxtqfPB37r4pJlOXsUC9EZ5HnMm+awafao3OOdRq54+hhvJ7l"
        "ObrLh7qL/NeLt/HpT3oeL/y2r+Cm5RJ/12O847f/gD/6z7/I/W+/zfqVdvdmavfFO+/jsTs+jLSB"
        "b3jNn6e57jTh1A6nnvssPvM7vpVfedOv8LrnvYr8wD4/8QN/nePHjqzFoWtY7uzhlkty1+Awjc10"
        "eIzThPcZGRKhadBhNCLT0CMSCCGQnZGewKJdFcE5q5E2jbM5WFN9R4Sgnn4YyafgtV/8eRxc2OcP"
        "7nk3y6bFO8fBB+7l0i+/mfie8+R1wjllde4Ezcueye7Ln8PJJ53j9KmT/NTbfpvv/NTX88wXPJ8P"
        "3vZ+uuUJUsq4mK0XTsTSluJMaV7yzBjNqbFxRqKkYWBYrVjuLAjO1Ga6nSVjHMuEZCMWibN+LklF"
        "v9S6qe37ujGaCuhoDqrjSiM0TaMgJ1MGCd5Yh1tx1qR+/xH4ZR+VqAasIMWjEsE4oyOTccEjIRSZ"
        "GrXe19Yz9Imsm3lAJv65GX8yqdPP51yhyad8ZZJsG0YUsdREztbPc/JkIAToUypjz8v7ZWPBadkk"
        "thEsNz8rYM8BlClMNKEpFG+r5QUfGEv/i6gZM5KWyNHmGYFdk2bT7PO+cNM6mxeVNNG0Df26B6Jt"
        "alFUl4xqaSGnbm7iFJF5NHtWSx+Js365JgTyaF/r9xY0155l8fSbefX3fjvv/U+/wn2//zYk9Yzn"
        "H8E1ga5tcIsdVtlxfHRI0zbcfOPN9KuRy5fu5cSJPfwicHjxEqzhlk96Ec/+i5/Ns177qYRzZ7h8"
        "fIm7H7ib15x8Kt055c2Hd/Mle7fwtMVp/vjgXt6+eojeZXxyJGf1OnMHClEnU0go0wNkVoCwwxBE"
        "iywTamlnJzNFOjtHkmzkTjUtxiSlVw1T4XclTfzgsI9T5antSZ6hu9y1eoROE08dhDc88h5e9PSP"
        "4ZXf81W84i9/Ie/51d/j9//tT/PBP30XgrB76iTaGEEjayb3Ge59DE2P8sj7z/Pjf3orXLfk7i85"
        "AWPmhs/4ZP7cn/98fv1Hf4LxsGdx7hTd9ac4DIGTKbC86zz9vQ8g+xcJBz2alK7pcIMzp2gcSdGj"
        "XQDXGcs0KxqzrQfvaULLcR9Zxx51sLOzy/romDyMDMfH3PyqF3Pds5/GL731TayJnAxLjh64wKX/"
        "64/QP7vbCBDepi2M91wgP/oOa3f5nJexd2qP/nCfP758Lx/3+Z/BB2+9DfGmyRh9LAzIEmWVFLab"
        "jFfZNFkF7wJhGUjjQL8eacJI2wZLa7ct3jesVn2ZvWe9X7qV9ktXOKa27yYn1jnd6HrqZOSknAOW"
        "Op8IZTr/qVbriVANWIH6RRlhku2QEqVpWrrlksPDo3IIZ0sRBjGW0pySyBPRiKJSa9/RNC/OnAtd"
        "dkq1Cwhinmq2yMpkbzLOw85OgzihH0aWC89u15Jzpo+RMYF35kGWqy+jJHJJxWiRd7KpvADSBJtI"
        "mxONtIzrNbHvEYUYBzRl2rYtB9BoUZU487JdGTYZzUv0IRT9O0uj5JzNk0VxZVrz0CdcCASROVUi"
        "U+Fbi0K9C4hX9hZL1k5xT7mOYSE8+1u+CrJw54//NL/7rX+T4bELNMdrsnM0J3Zp8SSMsjwke61H"
        "H3uMN7/5Tyw6do6Do33csuVZn/KJfPzXfSnnPvUlXPA9j17Y54YHjvm000/h1niZj1veyB8MD3DK"
        "e1519mnsE/mji3dzaX1MU/rkJtFZwTQopykA89QB7FlOA0YtRYo1bKvO7ErUWJeasQkDOePFBIE3"
        "qiJ5FpL1Xoxx6RwP9Qfs+Y7d5Mj9EYfrA1553VM5vPAwz8p7fOD8h7nYZJ7yl17DN37pa7j3d97O"
        "H/27n+O233szQqbd2y2Rc3k/FQbJ5Psu4B8L/M4//OeMnXD6Y27hfXKSxZnTfNcP/C1+6c9+j8UJ"
        "x803PZ1Lx8c89tZbeWT9xxwfHjMOR0gaSevMan+f5dJaGfYPjm3CQJlO3q97Y1iWmump013ph7Mb"
        "FaP1UOEtdfecT/kEPjRc5AOPnmenaRlEGd5yO/kDD9LtnWBIPS6OJBw0DePBMeF95xle9TzyqV12"
        "mo7zjz3Mx73g6dAs0GAp+9YvrAE/xiKpptauEtWEBxpn0Ri+ZDyStRuIIw49mkcWiwZlxPmGxWLB"
        "cd+TcsQFTxt82X/COLq5R0/EevOC90VvMTHmiDA1LF9pnBTH3Du21bDNR3B+P5pRDViB2+lMNX41"
        "kNMxLivrNCLeERpTPE/GhUdEiblsOqxeNNPZRdFkG2AzesWGC+bthTox1HWqM2XThfPKzl4L4rlw"
        "8YgUrS7n3ciJHc/ZUztcPhwYU5rTFG0IEExwNxTJK2nKmPJZu9F0Gbu9HYL3qCg77Qmr0RT9w6YJ"
        "pJSJcauoLUJUxbtAjokYB9wkFeU92Sm59KR4FUJrh7hXtbd209GumzlKvjUNwTERneMgRM79xdfx"
        "rK/+It73g/+e8//2P5MuHsE9D7OWbPPVGg85Mewf0IuNSbGaUTJShsCQIzkNsH/ETZ/+cj79m/8y"
        "N3/ay3kwjNzz0H08vXe87OwtPPP09bztzg/w7lvfzWue93Le8fCtPDhe5CcefQerfsVtxw8SnU3h"
        "Vinp5ULvR6b+HawJmUnN3IxU1kxAICtZhAiMkhnEEVyiwZfoy14jZasN9k5Ls7GlW3PpVT1OI4fj"
        "mjEn3rZ6FJxykHp+49KH+PKbX8qDd93BNaHjK5//KXzg0v289/77eLAbOPO6l/DFr/tkXvGGt/O7"
        "/+on+cDvv4k2OE6c2MWJcjyMrPqIklj4JXvScnzUc/C2D3LHe+5i8eQb+akf/cf0N+/wN77wK/ma"
        "s8/jh1nxr1eR/be/hdgI5645zRLHsOr58HrNar3m5N4OWSKZQE42E85JJKeixVhUJHwwYezYDxwe"
        "XAKExltz/+KGk7zngbvoJdLJDjJmeOQyO65DF4FmLAooye63SINfJxbBE8dMcp7DYc3RosPttCiZ"
        "HJlrSuKw9CVKTjJrgRIzKfdMwyQF8Fidm7ZlHCPpeE3TNjTBCBlNE3AZ0GT6jMn0RZ0IvmREjKlr"
        "eo/9MNiZgSlClsTifCxIaYB33qS0dCsVqTq1+UzM5IpqwCaIkPqeNPac7DxelOgcmno7gMtBPjGB"
        "hjhYD9DmBcp/FYiIaEkHUtSrH7/gVI3V2DRC0zhOn1iAZPp15vLhISna66ekSI60Ycnxes3l/RVI"
        "KGMacqkh2aiXIa0IKTCpqu8sd4lDNBUGB2TlqF/ju4bFYkm/XqExsVh05JTRONI404LMpbCtWQkO"
        "nAq7i86YlIWxKd7R7CyZFB5c62mC0Cy8iaBKAK9F9DfQjyMyJHRnSXr6zbz4u7+NR37rDRzfcRe3"
        "/bV/yvhnd5CO10gI+NaTsqXfUJur1B+vzRwWTURECFIiiv3L7Jw7zSf91a/lBd/0ZVw61XD7w/fy"
        "ZOn4rNPP4sntDh/af5R/fevv8LO/+gvcsHeK/3T4Hj50+SFaH3jDhdtZrw7nuVh+KlykrcGhRTpI"
        "nNC5MhIjm/MxEWbKbF/QTK+JPiaOJeGJOMXYnaFo+hWnZqpZJikGr7DhjseBEdOXRD059ZzYPcnv"
        "x/OEw4Z3nX8vP/veN/FYq7zq3LP5vOtfyEEeePelh3hHvI/8qc/kiz75n3Hvb/8Jf/iD/5YPv+s2"
        "9vaWRsBwCbIJAg/HK+I4ELqGU13LTSEzvvdtnB6exBs++Kfc/eyGdzshx0d56Zd/JvHymod/9D/g"
        "H7lEkpFrzuzxyKMJ1zQsdlqOjzPJO3LwdCf2SL3tCRdM45LBjIMTB6Elo4U45FmtR477HnXCmAdO"
        "nDhB2NvlUU2MfSKuBygNwCbUNbI4d4brnvU0Ll86YJUH9iVyz2MPITGTiDh1pJwsUlp0ZrzK3mk6"
        "i4zGcUASRdTZmKAJZa3jPJAyKsTjARbQdoHGFfavNBCnqe7WUtGUaCzpNOhTynwznZ/7pqdzcyZA"
        "LFmZUl8uR4tzNhj2I50nH42oBqxAVwN57AmS2GkXVhjSaFJIRS5IVVj3Y6k/MVdYN1w9SuhvHlJK"
        "VhPxpfZh37efndLedgA61mu4kEaaVlmvRsYxY1vc+p+uPbtDjpHHLq2AgG8CXkJxyNR6XUrqMxY5"
        "rOCEXjNxHMsoh4CIMCYhRIf2mXVv6UuXPceHNireuWxEAkepCWR8JyTNjGPCK3ObgPduHrwHEKLn"
        "7HLJOkaOD3us4SwTvCPg4Ppr2Xn+zawWsDh9mvM/84scv+N95AceJDhrAPddY2murCVatGjvcByt"
        "l0yM5SjesbezQ786YkiJl3/lF/Ky7/hq+med445HHuBjHt3jL1z7fJ7a7XHnwcP8+zveyLsevJeH"
        "jvY5XB3wyMOP8Kvv+l0uHe5zw8kztKOliZI3D38UihRTEb+FuY6FcwzO44t6hIcylwwKMbvUAzMe"
        "zyonG21TmGa5L+VJKQ5OslSrprHYNZs0IOYB4dSZpy+R1A88cHCZX3rwQ4y3vpNL507zM+/7Y95+"
        "34d4xU3P5BU3P5NXn3oyHz9ez5su38d7+vs4/ekv4is++Ue566d+i//yz3+U44uPcebkHuKUnZ0F"
        "LCMpN/gmsLdsGYeRy2PmkTsf5q7feRM/88F7Wa4HXqE9157d45H9I647d4qDFz6P5zzvE7nzV3+d"
        "S3/0JrKH0+fOki8nW45T60EwPUycpRLTMJIGa9L1XZgFlh27XH74IjJkkwXTkROLHa5/5Uv5jZ/9"
        "A06cOmNR72gC2Kaco7z4f/lcTn/sc3jn29/JeLSii5mH7r6XvBrwiwWC0oi33kTdiDdNY3dyTjZ1"
        "vDOJtJRSqdXa80rFyrRdQxvsNfrepKIlWD3NBZt+HuNAHzEjC6gvyvTOorM81dSzzUGbmjC2TqMi"
        "8rv9dSE0jsxITSVuUA1YgQ6mCJ2B4zEXr0ptETpogmdMkaLiRvDNTL313jMMq9kz8k5oG18it6nB"
        "2DxsRYsihpCKqnwqdOpehX4toAHXBEjQBMe5M0vGHHl0fw20uGCd/3mqb2GsKTfXxAAR2nZRUpfm"
        "aQYfSp2tpEHjgAs29NBmNSmoHTCucTS+tf6nbAwzdc6auRuPRmfaeKEM6EPxAv0QWR+PNM0uKmXk"
        "Swb1nr4RXv2P/hrXPO0p/OJf+nr6C+9nfOgCNAHnm5ImWRdWY6FXkwltw6lrzrLMCU3GqlQyO3u7"
        "rIc11zzrFj77+76Jc697BR+4cB+Le+/jS697Fs8/eR3nV5f4P+99K3/68Ad5dH2ASCzzseDgrvvY"
        "ffNthCed5YG7HoCutdSrmDK9BsUHR3ZhZpbabCdHDoHsw0TpYHAQGl+M1rZSvk2SNl1BZSzp2sym"
        "UVzFJLAkZRvzIUJI4HOyUT3DiMZsbQnrgWUbuPZpN3P5d97Jpbsfwl9/DcfDivPpkF+/7zbee/E8"
        "L7zxKbzk7NP5tL2n8cLlNbz18n3cxgXOfcNn8z2f/ip+6x/9S/7wF36ebtGwGkBSMu1K72iORlh2"
        "pNbTpYHmvR+me995Vodr3rRaszg4QNYrTnYd3clzvOjVr6E5ew133nYbR8cH+OUSWa0YRqXN2QgJ"
        "DptakJSYEilnhtUIkmAQa/JtPIyR8+94D7uffAt4U8t/9NHH+KzP+Qwu/t5tvOU//wqL5UljliYl"
        "Hx/zjM/7VP78l30pdx4+wH6/wvlAyJGD2z9c9EmVMQ2ICyZMPT01KZmVPkMyhqU4E2OWxpF6zLao"
        "4n2mbUxjMqZsU9VTUd8ZVrStx7UdqjYyJvhcxqfkeR1QojACVuv0DpcCmjds5E0/2lXZnZIJ0SIy"
        "UG2YoRqwAi1q0VmVS0fRGIedY2fH4XLGBUHX2wVXYxQ6sfz2leUtRyIgmOdmHrrR2ykHvSJGrZaM"
        "qpSEQBE29Z6smW6ROHdqSRwilw5HXLtrcVxJO0xl3eQwgdar1zzgsyC+YUxGYx7Wa3KMSGPeYcqJ"
        "IAHvHM3C6gVxzEbY0EjbNsbSgsKes5SdyfQ4Ah7fdozjGlVjKQ7rI06dOsO6DRyvLaI48UkvZFz3"
        "vP3v/ghpSOw+tsK5hoMTuzbnqGx0KR+waRoreA+RqMpyNPJK03a0y4Xp4I1rPulrv5RP+7a/zH27"
        "Ax+853ZevjjHpzzl+RzlyE/d/ce86cJdPDIc02CEir4fODw6KqK/wuo33s51r/o4jrxy8cJ5ZNER"
        "W48LAboG2oD3AfXOhhGWHZMbB741z7uojEgZkZGLmK0F6Rum2eRrK4qfpv8CQjTF/aSQbA3GmMl9"
        "Io8jLiVY9+TjHoYROXeadOetPPZbb4QbzkHwHK4OuObkKbRtuXs44MF738etjz3Ax515Mi8+ezOf"
        "e+ZZPE+P+eX738c7zwU+4yf+Dre89EX8zN/7IY4uXcbv7hgpAscYHW50OPEMjx6QBpu0nA7XrHsl"
        "9iZ1daz7nHrDW/mXb349kYbUjzzjW7+R1776s/jZf/yPefANf0xqG4SGgODHVISQA6FbkmLR9XRC"
        "aBr6YY064cKtd5Dv+DDDLdeyzMLxsOJNd9/Gl/343yDccoZ3/cIbkBGaG8+w8+rnccPnvor92POh"
        "e+5ilUcWviNfPOLgHbcXBZxJnzTjGouGxtVAGnuCd/h2Sds2JmKsphUah548jATn6BYmbpBiIo5l"
        "6EnO1mxcCD7rdcLHTNvYQM/G2xifiDDOE503WRikKLW4MgZIP/KgTKA0SCuTesjjo7aPTsh//0c+"
        "WiBq9GeTf0lZaRo4vRNIaSBG2D/aUGOdczac0pv6xWq1YrIgIh58mPuoJrquOMVJRtTEdMV5HNb7"
        "Y22WzgY15sjCZ06fWjCMiYv7a1JyppW2FXV5F8hlDIm3AVNzrabpOqO6p0y7WNpmQTja3yeP0XpR"
        "vEVji8UOoWlY92vwGY1q4+FTab4Wpd3ZMaWOvqd1Vs9KOZP7yHLZMMSBPiZC5+iahkUTWN9yPWe/"
        "9PN44Cd/mf7u82Qd0f0VoelY7ixxoeHg6BAXrQ8nTQXrnFnu7RJC4PDoiExm7/QpS3G6TB56Tj3l"
        "Rl7/D7+fU5/9idzz4D1ce6x83jXP5MblCd5y4U5+9eHbuG/1GJKVTgLjmFmvVqxXxzz8wMOs73wA"
        "7n4A7nqEps9c+zFP40hHjtZH6LKBpcCyQxcd0nZo46BtQMq4lIApkQdP9mKkBPHY8IJkjEsxgyDZ"
        "ZlDF8twkW6/f1B8I2VoYYhmtExP0EVYDrAfcesQdjuTDnmYEd9SzeuAR9IaT8JwbcE+/npNPuZHr"
        "zt3AqWaXRbNEvBBUaJzjaXvn+MRrnsbHnbuFJJ7fv/gh3rJ+hGc8+Zl0tz3Iv/u27+Ge297Huac+"
        "hSFFDvYPUBH8orUZaa0ZoHHokSHRJkdOI23XsbuzZLV/yKX9Ixyw/Pjn8pq/8m28551/yl2//uss"
        "n/JkDh+9QPrgXfiVTaPudnbpDw9Ix0coYq/fNqwPLlvke3zMyc//RMKXvpKAI7uM6wee9+RbeN5z"
        "nsulBy8ia+DkknG3ZW+Ae+77MO964HbEe1LrSW/4Mw7+1W+SQge6MR8iZchsMk1BQY2cJY6ma3Ft"
        "IA8966NDmgZTns+RoTf2oHN+Jlik1M8GbNp3prbhaJpQxrxYDSxl3RAyypQ6p440xNJk/d+qaZlO"
        "5ET6EnGkuKpnN9WAbVDmkHsXcGLK2U0DXSukZJOHD46GOdLqGs9iGXDOs+4zq9W6vJDpItophzHl"
        "HExDMr2IDTF0mDqGUOjwpaifFe9Hrj3R0feRRy73hNBBENLQFyaVlP6ppgxUBJdlrtMgsDyxRy7p"
        "Pxs6sikyO2fznIwyH9lZLtGcTOQ3hNJQqYxxtAjSO3Z3dli0LXHs8ZLJCUbnCM6x9DbkchV7Uoz0"
        "e3t8/Hd+C/uHF3ns8oNc/KU/JN/7KKlxdK2JlK769aZ+5LwpoTOSo82I8iGwd/IkQ0ys1secvuYs"
        "KUUO7n+IJ730BXzuj//v7D/7Bh667y5e3l3PZ517Fo/EA37r/Lt522N3s8o9Ti196bxnFQfSGIn7"
        "a47ueZh8x8O05/fJF1fIfiQQWB3vc/DQfUBEdwLsdbC7gN2A7HboorVIrHVI45CmQRcNLBqrg2CU"
        "e4JFY0JJ+0yUwmx1HevottqWpmyd8UOEMeJjJh8O6PGAHA1wPMDhAEcDxIamO4GXQF565ExH99Sz"
        "hI+5kfap59i9+Xp2d3doW6Ovtzg6CTQqnGwXPO/am/i4657OzcvruHt9gd987C7ydWd5cTzLz/+d"
        "f8rv/cIvcOrUWS5dvggobtmZ2L7CyXYJAv3hIbJW+tUa8XDtuWtZLndtRtiYufTIBS6u9mmvPYd/"
        "8ln+wr/4Ib78yc/hH/ydv84f/Z8/R9d0nNjZ4Wj/MuujI1SVNrQ0bcvR/mMW6Y+R9oZTnPzuL4Cn"
        "XoOk0Qg1MXN2scMzr3sqJ0+cYcgDx8fH3PnoQ1w42ofW2bDl42Mu/b1fIN16P7LsmKYqOLVoTIEQ"
        "TMPTmut7hqE3J6Jt2VkEgiRSTPT9QIxqjgsTIcvOiVlHDGtKboKba8Migm8Crm1xNKVBnSJDZ46K"
        "jDYU1/D4nKDNb/MzqWjSRsw5E8dqwKAasA225kNKMSYhmMcWY6LrOtbr9ZxCdA7r0wkdKTuGflVy"
        "0w4XGiQ05JSMFCFCDmZpNCtCUSUI3gyZ2mgOBdowcuZEi8ueRy+tGJOAmJp4GnqsY9+bRxaMXOBE"
        "rDBdZmE1y5bGN6bJSDR68NomPQM2y6xbWO+WE9qmYVyvSXGcae9exA7lUoBeOGgbb164V1PIT4oL"
        "ntM7u+Q8cnzztey88hM4fMetXHv6BtKDj3Dxve9nxGSlws6ChWsZVmtWw7rU7sokW+fIkstcKUuO"
        "hrZl99Qp1nFgubfD8dEhL3n9Z/FJf/vbeI+/SHfxMp997TN44c45/uTi3fzK/bfy4PqCRUvJxIyb"
        "6PA96KU1ywdXNA8eEx9akR47Jq1GhjRwtH+JR+57gP2HHoHVEcLIVClRBPEmHislVaiNt17AEoFJ"
        "49Eg8yTjXOp3ImLsT9S0AbP90a3/5hjxY4aUkZzRMaN9RIrgyTRoQ/AQOtzeCZanz3Li1EkWu0uW"
        "OzssT+/Rnd5l99wZ/A0niacXyIkWd7KDnYA0dm0B5Zp2yUvPPJ2XnX0mg4PfuXw3d4Q1n3b22bz9"
        "J36aH/vhH0JXkaZrLeJUJQ4jHQ4fPHG9QgczJsPxIaevv5bdEyfRbFH5OAw8eN997J7Y4cQNp8g3"
        "38gXftEX8Yfv/lM+8Oa38+LnPI/3f+ADDOcfZpHhuO9LX5ojDYP1Z6ky9sec+tyXEL7oZTgTocE5"
        "YSCRi2yaC44cHPjAIllrSOgC42+9m/7f/j5JPH0sDFxxOJ2MwmaOXs7ZyBrYc9ppWwTo+7WNDTK3"
        "1uTXMPHgmWAvqZhGey0nV7XKlIOiCa3Jm5UmaZt5NpKH9dwKM5894gjBoi0nDueLgEG2VpxJrWa9"
        "OqhnN9WAzXBhR23E+zgvqqZ17C09mmzEyeGqjPxAKMqgNI15pnFcF80kh3qPdK151jHhxZG9ztRY"
        "LTlx8SbhJOosgnKRs6dbGoELF1cMtLTtkrZrWPWFIegtokCNFegUvDiSNyZUaBt84xkO16T1SJKE"
        "xFSm4o4WpYlDJKDOsXPyhNHiNREkI0REkwnvYqL2sUxV3u1aYupxovRJOHadjV7JI30beNo/+A7S"
        "Ysm93/9P6B55jGW3R7fcZUwjq2yHQSsNQQKH6xXHq9XMIW53OjJKk4zluYomg3TupptYjz37B5f4"
        "wr/xvTz9r/wF3vHQndwyer7g5ufQ4vndBz7Af330fQxp4IQqoRfc5ZHm4TWLCwPNIz15P+KGSEzR"
        "6P0x0jMypsiFCxe58ODDHO0fEteHDOsjUj8gKRnzICdLMwFTFQugYZOamgzN3M/OlS2osvU9D2zr"
        "NFx1hIFrcKExZ8IHpGkJiwWLdkGzWLJ79gx715xhb2+PRduwCA0+BJahs1RmsDloeqLFnVmi1+7g"
        "rtklnulIS4hp4DndDbz6xudy/e4p3nx0H3+0fy8vvul5HP7Bu/nRv/kDXDr/AE3XETXjncOPycSZ"
        "x5GchEXb0h8csnP2FLt7J8klSjk+PuTwwmOoh+uuv4ZmseC+S5ega7jlU1/OG37ipzl/zz38xW/6"
        "Oo7fdxdDHOn7iE9qCvWKieTmRDjRcuo7Ppv89GushwzFi5ozKOb4qXM2TSFh2oqPHXL5H/4Kcv4S"
        "u4tdemeMwnEcSUMuToY9jBgHFJPCWnQtIom4XoEKzjcc7h8grqFtOtN2jKNFQmoOI2JUnOnaTIlj"
        "ewUYyzGEUFovHOKXcyO8xkyMAzmNszRd27Z03Q5ZtUy90I2Th86syfX6sJ7dVAM2Q8IJ2wV5sLw2"
        "wnLHs7dT1LTDHqse1utjgm9xrp0nvfbHh9bHI0avV+/wbYBo3h1YglAFG7KYEprEpou0Ra0hZU6f"
        "3MEFuHDxkGFMiDp2dvcY0kBc96XfK5QRDbkYWktRuXaX3ZN7rIcVqo5uuUMQzxjXxH4g9gM48+5c"
        "6Z+K0RQEQrdE88DJdqDxiYw1hw6jo0+BKI7g4ZpFQ8prMkKPsroU6U+d5MyXfyb9bXdxdPudpEuX"
        "CQdrds6dpOuVVT8Qc2SxbGmawDiM5OhYj8owrmY6s28dOM8tZ3bwQbj9oX1809Lt7hKWHV/8t7+T"
        "vS96FW/98Pv4zJ0n8ZpzT+fO40f4Lw+8m3ftP8C5feWaB3r8+SPyhQHZz0i/mVbMRFkvygcmt2Uq"
        "/uvjFQeX9+eD7vDwkNXxEX0fGcZEyAO7fs3phWOvEZatp3Fbr5GVIWdSHBHNOPHmmYs9Y2ejvUlZ"
        "aLuWEBypDML0ziFB6JPjqM8cjY7jURikYXCB4BsWbcfu7i7LRYMPQrNc0C0WLLqOrmnxC2Omehdw"
        "zgg2iybQiEPHHh0POTrY55G8ZufZT6V7xcfwSDdwQ3uS1970PF5w8mbe3z/GTz18G8+++bk8+wHh"
        "b33j13P+ne9lsbPDOvW4nGiiI68jYz+wd2LJ6rhn0e1w4uRJLjzyMASbmH18eFgULIRrnnQ9WQNH"
        "qxX53C6vfs2r+bov+XL+9r/5N7znHe9EH7uIPHoBt2zRWCLnbMZMV8ecef3L0L/wUvyiwTmKTmSZ"
        "+FzaKVBwNi6O1U+9kYNffCfdcsdqiuV+OG8pvJgiwzCQh0jTeLpFi3gl9QPDas04RNp2wWK54OBo"
        "VZxFLXu2JPGcL+vWSB9TNLc9mNK0np1lQpwwDqN93ztC6PC+K7JvAykN5BjJRdjbVEFafGiIZfis"
        "cw5RnYkeY00hAtWAzZBuV6duLWtXVvZ2PTsLz9CP+PYkx0cjBweX8L6lXSw4ceIEly9fZujXmxcy"
        "OXUzMrHkgUrhf1Ld1rLpgkvsLkxhom09rum4eHFFyiZJ40Mwttfxvl0jNsGVQpsvk6cQ37B38hRj"
        "3xOjNXk2OzsM/YCTTOMbvARYLBljTz46Mhkp59g5edLmfA2H7DSK80rWQMKRfSCqI2IU4KUX2kaI"
        "UehPLtl79lN4+MJlzv65V7D/q7+L3P0wrm2JyeaMnVguyTlzeLhGc2K5u+DU7g4alQsHBzbZ1lGI"
        "M+DbBUsRXCuws8dxv2L31A5f82P/jEuveAp33fNBvuTc8/i4E9fzJxfv4efP/xl35n32DgfCP38j"
        "py7Cjedu5uTZM2a0gtBrYh2HraHESvbGujQWprHO+nXPkGxWWn98RIg91yzgppMd1+3AiTax1wYI"
        "cLzuWa9HG5YYLSLzRUTZmpGFUTyXjnpSVm44vcdOMJkyXELVo0UqaCIDNe3CGHM5s1bH/qA8thq4"
        "cCxcOBYGdagPZBEWC0/bLkqq2rO7t8Ni0dC6BoY1TY6s9i/x6IMPEByMQ0Si5yjCPfd+mJu/4lWc"
        "/qJP4MLhRc6GHT712o/h5dc+g33N/MfH3svu6Rt48XqXf/7N38kH3/JWdnd2GI6PrRl5SGhWFssl"
        "ZMG5hr2TJzm8eBHx0HSB2A92H3LCLwLd7h4XHr2I947m7B7rFMkDPP07vpanvvJVvO2v/x2O3/Y+"
        "fPBzj5hTyDnSnNrlzHd9Dv2TTtE2nlgyBKpKljCXoXxo4I77ufwDv0i6NOAXLdKYvuY4rPHBE7qW"
        "RdviHWiZGr1er+mPhzIp3PaoD0VpXqx5PqeEiKK40l4jRs/PkZmppVaXNtUN0zRNcSQOI8634Muk"
        "dE3FIAWapkVEy9czkhMpjkUHUXASUG9tOqFMtsjZ2kiGGoEB1YDNcMulipZBlgqiiZ2F0gYY1iND"
        "DqyGjOZICC3NchfvHMMwWEpw4rcXjruUoi3FO0uara5UDlHNGe8iuzsNbWOyM5cOEuNoYzomJWrN"
        "sfSIFB1FVwwYlhcPix26nV1i36PeRGCD9xYVHK0RHdBcIrfgWZw6SYunX69olg1t4/CxpwmOgcDx"
        "oOg4cu50y4m9BecvHrPGxl50jcev1hy1LTf9/W/jRc98Nr/5Dd/PePd9xJxo93ZJ65GoitNMt7Ng"
        "Z9GxPu4t2nNwchmKRqNwvB45Xq1m2SRCgxBwDeCV657+FL77X/8Qd3/sWe6//0P8L9e9kLPNDj9/"
        "/6284ZH3cagjKQg7D6958K/8B9x+z+LkkhMnTrK3u8t1N9zAqZOn2Nvbsx4dlGEcWeVcxBaEYViT"
        "40AXPCf9yBnXc+Ou4+xO4MSiZafwcY6OVwxRSCqk3OO9sHA2l8pU45VHV5n7LxxxzyMHPHgQeejA"
        "CvrXnmi5/uSCm0813HjNkutOnWQZMk6t7pKzkMTWiJZaT8C0ENU19FE5jsKFNTx8HNnXwFodx0Pk"
        "xKJjKY6dxrP/6INcuniZyxf3URxDUvoxc7QeWR2vWY8jxweP8fxv+Byu/fJPYXW4j/qAxMwnXPNU"
        "PuOmFxEa4eceew/H3Qle297Cj/xv38dbfu23uf7kSeIYkQQxRtqmYxwSOQvOe44uXrDMhZgIsQC+"
        "bZGgNF3HcJzwXeDMqVM89MgjDOsV7TOfyou//7s4vniZW3/ox3CNkh58FJ9Mhsp5RxpGzr7m+fCX"
        "XoHLGZsCan10WS2N6ESQPrH6kV/j+I/vIDRLUo5FPX63NARnmuBNyzRGi7py5vBgjXONyaipzhMo"
        "tPRtaUxImcQs3oNMfVsJ56VMq3B4EXNAsCzMqOUgyQkdFbylO524ko6Zxqj4kpbczJDTnMip1EgF"
        "XAgslws0K+vVyljS6+N6dlMN2Azf7qkZm1wWXmYvDARnmmtDEo6ipQ2keGoChNCRRS3U15JSmMgJ"
        "vsWHYD1TKRGngnK2TX7yZMOitcbm/cNEVL9JFRQWoxEAMjkP+AA5OUSFrNDtnaDtGg4P9kl9b+rW"
        "pa51fHBohq8MpKQQLqRryWNisWg5c23HtYvA8dGAtJ4Rz6pX1sPAsoHgPYdRcL41tmOOtK94PnLj"
        "Oegzj7z57XQPXmLv5An2L15Ch1jYUiBeiMM4N2XGZAP9rj+3R9s5iwqkJSPEbGzBIZqu4WocuOZJ"
        "N/K3fvonuffJHe+89za+7ckvZce1/Pt7/pTffvh2tDWdyd5nTlwc2f+rP0N++BANjv8Pe38ardlV"
        "lvvDv9ms7ul2V32lUukT0hACCYQ+QOhBQEUQVNCj6BEFPAIitoh61BexPaIHFRUQBURC6ANIAhIg"
        "IaSttFVJ9c3un241s3s/zLV34vd3/Mf/HdZkZCSjqOzsevZac877vq/rd3nTIn2ANMuYm51jYesW"
        "tm7fyuzcPFmvEw8059gxP+CyMwZs0TXSG7SvsZN1jG2o6xpjHSoraKoSnKWTqdgKtYqlScXB5SlH"
        "VkqOr045NQmUNlbFUsbDOA7623av92iZsNAVbOtrdsx22DXfY+dswaCn0DLiypoQbQy2blAhkCWa"
        "JMso+vOEog+dPvnMVm65fR+fvf5zyJCS6ITheMqkaphUDWXVUFUVTd1ENmWL8ipHIy560wuZ+5Gr"
        "aCZlbFMhMCZw2fxuXnrmZcylOR9fup91KXjpwuX85VvewU3/8i/MbdmKc5ZqWjHTm2U0GpMkGd5a"
        "JutLsQrR8b3w1iGUIu916fR6CDTWO5IsZfHkicjRDB5SjZifY9dLn8sL3/bL/OeH/o4HPvZxQtWg"
        "pUJYjw+Gs37zx1heUGQCrIgRNNJFNqBNNO7z32fywa9EGoZTJKkgTTUq7RDTAAw4Hy+jdYOQgZm5"
        "LnVlmY5LtFCkRUHtXPRJBh5VCLbjz80MMJoYeAs4G6unEAI+2JZtqiIvrPXVyRDRY87FSCKRRNN0"
        "2PQI+hhVs6EiDn4TUgDxwqu03oQKSwK2Ot1ChNNG5scsh7fxAUOKSAkXAi3AKxG5hMGTJpJEtXON"
        "Vo4+taDSLFZdpsG5lkLfDmitkaRZSpFnUfFkDUUBeR5wXjAtBS4odKpwxkR8kfAt3NW3XpOoCUEp"
        "dJrRyQpCgNHaOsFG+p6zjqLbAdvGoLRkASlUrN5cNGiiNCZNGZYhptV6ST9JGRSama7m4OI6Iw8S"
        "TZ4mOAGT4HDzM+x62uPxJ9c48cEPk+kcI2AqBN1Oh2GzjinLyIhUgg3QWwQia5IkoQmBRCmcdFST"
        "MZ1OQZ5GIn+/12HYVOTbtvCzH/lLbjkTThzbx8/vfjIBeN+Bm7h57SBaxfgKF8Im0WLjLhbp7dEK"
        "4EXANhUnjh/l5NEjCK0oioLB7Ayd/jwXn7mNH37hD7LnjB3YxjIajTBNxdrKEtpWhLVFVDlEac/s"
        "tgWq2nF0eczDh0oeWZlydHnC2qTBkCB1QZFAPwMv9OZ8TMo05ku1Ym4bJEMXWF113L88Ijmwzlw3"
        "Z1s/Z/dcxs4tXbZumWF+PiNYiw8xgqQzmCPRBXPbdlI3FbYZcfZ8j+HQsTRaoy5LyrLCupgkoFvM"
        "VZJsyPvDowq5EPmS1jucFSAUIlXcvn6E6f6Ka3ddwg8Pzue61fv49NLtvPpPf5tyOuSW67/AoD8b"
        "/1wqVg1KSqz36DRFC43UMc05URrrHEFLkiSjmlSMJxMWtm2hk3eYTqaIIkXoDDFtOHnjzdy241/Z"
        "/vgncuB7t6LHY8qlVeSkwo8N65/9Ltv/16s4snyELEljdl+I8TxhcUh1w+3gHUVWkGUZIGmsZTod"
        "RzWhbyWdPgCK4DyTUUW3l2JraKqGUApUJ4/ZXr4NVg0BH2IKg9Y6tjkdGOMio5MNcYXcbAuDBQeR"
        "ty/YqEkFbfBpbfEiILRuezaCIAOOqDJExzalJ6Bbg7M1UYClpESJ/yoC+u+8Th9g7ZpPWywMHusD"
        "xsUqp2oEtfU0QqNkgneRDCGISbs+QJqkbe6RRxcdQgBrLFiDDw7vDNXEIoQk7yTMzSZoHZmH42kA"
        "WZBmiiRLMUq1Sjkbk4idbZVwgYAi7eR0+n2qaUW1PozCEK2jQlFHb5g1hjRJMSL+WnAeEQKmNigh"
        "kVmCkpLptKIU0dBcBc3IehJlcC1jMUlTvAz0zj+P1/zim/jqvlu4/2/+he5axdyW7ayvLONdYFJV"
        "MBtbdcN6NcJMdUKaZ9GkqnUM8POOsmxYH67H2ygeLxVZGqG4k9EayZYtvOmDf8qJc2dYOXwfP7bz"
        "Mk75Cf+w/1b2rR0mFYoGG6XorfIsziiiUdu3rRvZHp5SSKSOAOYAVHVJeWJKdeg45viDfLQ5QDHo"
        "sWvPuTzj2hcQhGb3eY8jK7rU5ZjxcJ1HDh/l+m/fyYFTQxaHDcbFSB2pC4qZnLw9FzQBVIIMctOv"
        "p5SI/xx8jKAJkCjVev8SAoI1r5gOBUeGE7rHKha6y8zKhmdceRmXXHwRjkAznbL//vs4+OB9PPzg"
        "Q6wtH6dJuxw9doLF0lJojZaBVCZRndeKDHwL3dy4rgsRc+OMtTTORsOIAuECmVbsLxdZfPhmfuDs"
        "J/Ly7Y/jxsX7+cpwH2/84J9gXldy+5e/xvzcFpSIWLEkTanKMkaiiNh2U0KRDzo4b5hOSxpjqcsS"
        "hKCcTOjPzuEQeBUVtEEr/NqE2//yg5Bn9K+6mF/9+39k8YH7+cB73o09tczq/iOccXhMes4u6vV1"
        "hJAIZXDdLsU39zMZVaiZgkGnwNSWtfEU4za0oJF0IVp6DsGCFDS1R8ia7qALVBgbUCHm5dVlhVaQ"
        "pTnOWbSKHq+6rnDuMcAC4mxMKIXwIdI5hECKLM67QuSvBN/+FB47RjAbHjDYbIYJwEQmpRQxrXsD"
        "eeW9jw2VxxDj/ruv0wdYuyaVQSlINWQikCfRvm+VxEuJFgobBE0j8V6itYx5VypBeE9dT7HOIKVC"
        "yAStM3Qnx4cYQeJNg9aCQU+Qp4LJxLO21rT4ngl53qG0LmYLJYpE58g00ubxLrYVlSTr9KgnU+rJ"
        "BJ3KGO2BRAqHznMaa6IhWQpCqvFlwDVlhMIKiU8UWVYggo+kbusIUlC6KF3vDnqU1RSd5VhvmDrL"
        "7qddxpVPfSo3ff4zbHGCceNYq4bxQusckqjky+fnmd2+tVVtRXGEM456UkaOn3OtX1u0enLFaGop"
        "G+gMcppuyhv/P+9hfOkujh56gJ/f9RSOhRF/8cBNHJmsopCYFoQqN9WE0XDdyllimOiG5F3EeWIk"
        "5fuWCRmFNGkaSDPNtGlYPXyY44cPcnj/fQQEnW7B7jPO5qzzziMZ7ODjX72L9VIQ8nnmEk/d1DRN"
        "g3UBG+KfSckI/VVC4YMjhNYHhkOKyM40IRrV2yk+RZ6ipScXEJopyjfYpubEesVdS2uMJhX1cIXD"
        "j+xnMl5nMpnSKQrwjiQYkjR6FVMtUNK3B6cniNZETUx/DsRNUxE/CxM8lXc0waGFQom2be48UkmW"
        "mwnXPfI9xLlX8oyF81hcvItb9EHe9Tf/l3e/8lWsHD3BeDKOQa9Bgos+K6RA6IB3luFoSNHpEaxH"
        "aUWqFAGoy5pud4ZMp0wmI4K2BCMJqSKVCd5YJvc+wHV/81dc+8OvYfCS53Lqy9+kKFLu++xNzP/C"
        "qxguOLSxeJkyN1KMbn4AmXeRKmXqPLUziEQjg4up6KFtrOiMRCdRkdiGSsbUBklvkLCytIqZlgxm"
        "Z0iUwNkG7y3eGqb1hgIwVnCilcJHH3OssmT7OUqZgNbReGyiGjGa2jcuyWzUY+1jGgHgIWJcCC7m"
        "9kmlCSK28oWQkbrjo9n/9IrrdB91c8kQbatRgKFl3BgyBWmqEUrSALWBaWlivpCU0dflDC16u+Vs"
        "CpTOUGkM0CNYugV0CokUgeHYM54YQlAgPFJI8qIDqca1gZKuHeLKlnKtlEL3OiipmKyvwQbU1nsI"
        "AZUkJHlGNZ7Eu3eLMgqmVUIGTxCCotcj63TxuOjFJTAuS4JKCBoaayONX8G4m/KUd76Ze2+9lfHD"
        "B+kuTdFLEUVVTstN2bZSGxWWxQZPkqWE2jIeDePm4WM7TygV5dGbH7kEpdpcMcsb3/9bnPv6l/Pt"
        "/Xfz4zsfj0gE73/gBg4Ml0iFonSPzraCj1BVqwL9ocX8+vVwfBJp9Rs3XBnbQFVVRVFimsTZCQJj"
        "A+cupDzjvD7WRa9TJkEliqqpwUOeJRweKm64d43tO3YxNztgfm6e3twMaIW1UDU1VT3FWdNChkWb"
        "8rJhlo0zUa00SguEteRKoNyU0foSnSLDe8WkrKmNZTKtmVaW9UnFlmzKiy7dgvQGpbJ4ODvPWeec"
        "w/FDB3B5j3/8+iOsmUAqJCpEHLVovweExIVI1heBKDoqS85447NJX3ox1hiSJG0vXaIN1pTtIeeY"
        "T7q89qwnsbXT59+W7qdY2MtFi5rff83rWXz4GDMzc9i6wdc1pqmo6ypWOi23rz8zR1nW5FkWs7Rc"
        "TOkezPZIkoSlxaW4aUsR/xIelWX052eQuYdz9zDeuZ3HvfBl9Kzgux/9CDPPewr88LNYWjnKlpl5"
        "/J98kpWP34iwAcqKUJcRzSRizEmiNVoptFR4odrZlsXYBusMAkgC5EUOIVBXDSIEmmqKtS4qZNvH"
        "9bEH2EYSRWQUtp3JEKNdhNCQpDEyZ8PHFSWvm36v+By3B6EgXvps8xhjs2xl9vH3a62RScxLc95i"
        "T4s4gNMV2KNrI1WZ+DA2Lv41ISDLhjSRFKkiTxT5IKFpAo1xNMaAVPFi3frHVJKjdIa1jmCnLMx2"
        "mR8UTKopy2s1VdWSARKBQBMCVHWNsgahJUW/R/BgrItVTN1ACGjnKEeTKAzpdggueo9MU0Oe0XgX"
        "/WdBxMPCRnhqaKu0pMjIOgUiBIrUs21uhm6WsD6tWZlUDJsGHRIyrWnO38a2q59INZwi7jrA4Ngy"
        "QSuQmiyVFFmBtWBNgyMwXFmLQ28lCL0OWZ4zs2WBuqyQzmPxNC6qNTe8SlJL8n6XyXTKS/7nT3PJ"
        "61/OLQ/fw2u3Po48T/ije7/CgZVTFEIxDU10/7RzHO8D0nkSFzZDEoP3m+Ka+N+JUS8XX3QBa8N1"
        "TpxaRGqFDGCswTuFVBHWDMSgigABiUpE9GshaJqSI0ce5uAjcTzR6RTMzs0xN7dAf9BjZtAnm5ul"
        "MZaqaagb06Zfe7p5Qa+jkBjK9TUGRcGJI4ej9HwSWB42NNYyHk+ZTKeU9bT1+8DCQkqmU5wJLZkB"
        "yqZiOp2QpAnWesJ/aRH6eA60h2f8Y4kNbWx8Dnw0yDbWEJxDCIdSMZxzQ+8jQhT8nLRjPnHw+7z6"
        "nKt51fbL+cTiPu7fdQ4/9Ye/yx++/k0E7yinE1SrulUIgo9VZ9rJybKknZMlNMYiZEAJT92UZFlG"
        "kqY0Zfmo8ldotFBIG+gKjTuyzMo9h5nsupBXvfUdLBrLA9/8Jmec6jF3/vOQN3+XpW/eiezmqNK3"
        "OKcW3itjHl+qUoLzmLrBmhrXGHzTbLZYhRDknS51bVASsixjbTkerFIolNIo3V4snWtl9HLT++WC"
        "byustrBWGm890lmETPFIgozutRiSmTy654QAQhJar6hQSYvsj5fXCPyWBGvbrLKYcq70Y77Gf/N1"
        "+gDbWFIjnGtH7XG1ua+4AGXjKRvQwlKkiiJP6PUivd2FjMoFnK0QKDySxjQkwjLY0kcrzfKwZDgs"
        "MTbORjagn759+AWRDJ/JDGfA1lX0lQiN6mV0ig7lJFIiVJIjvMZWE6SOpmWVJUxWJ+BB65RUJXgk"
        "qiOojUHqhGKmC0Q1SGgcTeOxzmC9JzhDPRxR9AdMZlPO+skfJvEJd/zSe5ibX0AIhSkrnHXxIHKB"
        "TCcYY/ECkk6USgfvWuO0Ic0zlJKMR+voNCXNC5IsJck1OlEorRmurvOEFzybl779F/jGgX08fbCX"
        "bf0B77vvBvYtHaQgo2SDeLDxchNRTM5HX4xxmyQMqWjnDSCkYLi0wnt/4wOsrI/4sTf+Txa2bwFj"
        "2DIzQIiaUVkTXEO/V+BCDLEUQeCdwLiAMTWSGKfjdEABTVNx8vhRjh47hpaSRCcU/S5F0aE/6DPo"
        "z9LvZMwOZnDjU/SdZGl5jbXVMZOiz9LI8cjJU5SNYVpGq4NoD9xMx3ZTYyNuLHp643brW2/F+vIS"
        "Unh80EilkK5thwmJCoHGO+ra0s9zXLDIFo220WZ13kaqhImtx8iWiS3AIGOStHAxQPFYPeXzR+/i"
        "lWdfzsu3XcwnFvex8OxLefU73szHfuX3SHpdvIgKU6RoUxEkuKgSTRKB9TFVm418t5AgUGRZHgM1"
        "Vfze4tUh6n+qxrG2ug5pzkOfvZ7ffXg/889/Hnvf/DY6gxkurgc8PLuL9PU/yuqXb2By9wGSTkEX"
        "hTcVvs3aqspxJNLUNmKqnGttLq1a0htKJuRpznQ8ZctCh263R1WVWGPwTY01TVQXtgZ12ktDVNvq"
        "NsfNIVSC1JLgKoLzSB0PyNBWa0GGTZYqELsFvp2ntyGaQiVRyOHjoRetJTHJOnj7GPjv6QWnD7DN"
        "JUUaw+I2UU0Qj7AIXA0txNMGGNWOcW1JU0038UhRonVBp8iRSuGCw3kokgxUYDSeYJqYvKyUxodI"
        "u/eetm8usMGTdrroLGU6HqMI0SjrA92sjzM1VTklSXMGMzOsr65hTQ1NQFlLR/YZzM7RmAYQ1NYQ"
        "gkNqiU4y0iSBumo3Ck/jA48cOYpXCl10kFIwO+hjLz2Hc37qhzj0z59jdOs9zBQ9NIqmrmgmUyC+"
        "v1oEyrIk787E27yEYraPrRtMWUVMTtPQm50h789QV2UL13U0NTTWU43XmDljJz/4nl/lmycf5FzZ"
        "46ote3nfg1/k+8sHyVEYbHuNYJND6byLMAbvCT5gg4+bp3y0qxLaGRkhfo55mrVdXsVoMuTTH/og"
        "+269iXr9MEWRsO/Wb5AmHay3WFqFW0uSkgQEUQizQdhAynamFO0Fq8vLLPlTUTiCpNst6CjHGdsX"
        "yPoLnFhcZzSuGE1O0lhLpDQoUhXbqBt/PhkkQgkcjqaq4kxECTbie7SK3kOdRM+fMxZnA0lRUDWG"
        "pqro9bs86bLH8/0774weKS/YSK8PQkSkmXOEIFoqPrhgcV6gYiOxNXoLRCK4vzzBDcc1LzvzCq6d"
        "P5PPHruXq3/hNRz6/j1893NfYWZ+ntHqKt57JPEwraspaiLIi9j20jKGweIUThic96RphqkbgDbu"
        "pH3nQqAubfSddRRi6shmOqRPeyJ+fgev1h1+xineecG5fPtxZ3H+S67hyLt/j+Wv30qdKFxZ4ZoG"
        "b01soXsihoVW1BEAXCuGCLiqxoooolpdX4tRSmlKluVMW+CwaCX0sfISrelZxbLYh/ggKB1b5W1H"
        "xju/icfaoNVvVrk8Og+NauFYddH+/6j2Wrsh0ooYEoTzp2dgj1mnD7B2hfaBFIkmtInGcRamcHWN"
        "802rYmrfM6moG8e2ImehIzmwPGHNltGYqBUzczNM6wpBEyu2IolAVaVQaNaHE4xxeC8xwZHq2Kcf"
        "r67FKkbFPnva7aCUZry+3rpKBKP1NUJwFL1u9JZZx3RlnaAkabcg73aQjYiHsov8OB1iYIvHoxTk"
        "nYR+0qVxIdI9kpQ13/D4H38l4xPr1Lfdy5zKYrvS+Pj3PG5GTWPJEgEuUE9HFN0ujYXKO7KiQAqB"
        "mdb4EJiMx8xu245INNV0grFNjOpQMX/pJ/78PRyZh+xIyasuuJK/O/hNbjz5AAqFlbEtGP8XKReb"
        "B5MH6TyENrBTbaQmKzbnkS330YfYWqOtrq11bF2Yo1dknH/e09i7Zxffv+mrpLNRQRrl+UTF2MZ/"
        "c+PnDpu0cdFuXp4QTbKteScEyXBckmSWR45YhmYZ1QpKpAzkuSQ4UNKjRMAGsWlgrqclla0pBjOc"
        "d+6ZZIVmOi5RKqKU0KoVyDhWJmvs3rENsTJmZWmZSy+9hN//zXexe/dOTpxa5cWv+kFmBjOPUkhE"
        "nI2GEAUb3m9UE7SJw3ET1STxE5eS4CN5/XunDpFIzSt2X85zB3v41ugor/nDd3Hojns5+cjDrccx"
        "tG9I/Jph4zOUgmAbjJnihMILqEtFp9ePwgYR9Tbexbig0ajEq4DSaTxyygmDpuRMO+Ho4iEOdrfx"
        "zWKOh1eXmIYhO3fOMti5laXxmDKRhMYgfIQjA7GyJBqFEQGhYwaXECB0pLw3ePK8oFldI08TvPAk"
        "OmUwM8NoNNzEjkWXzUbSBC1iKgpBgvQxUwyP0DH8ckPgErsDajMO6dEPKP5cBLIFsTz67G7Me73c"
        "+BwTkCB97PacXqcPsM0lhUOpQKqiaz/yOhUChZMSkWTxwXER2CmROAIqTWlE7E0nJFGFlHepbMpw"
        "ZRWBI00kWoNMYhikkpJUK4o0iSkuXpFmBZX1dJyMMn4CKomctvFwBWcdUmqsi8PwvMiRKolzB0FM"
        "pw0+UhFGI1wrpe9kKeAIwaKKAuNju6Z0McpBaY1KFWbHFp54zdU89JF/xxxdYa43gylLpqMhmZIk"
        "0tLPYuuvqhSmacjzgjyDaWPI0g6YaFxOiyKSBIwhhMB0PKToFJhIIibr5pTTCc952xtQV1/IgQfv"
        "4V0XPZcvHL+bTx68PdoVNjbDli/p26ro0R5M3EGcN+AMWsWcreBVe2Nu42WEinOKqPyA4BFBUBpD"
        "1TSMp2NsUzNaG8aqKE1RyYayToOOBPrH6p02btOiVbfFFID2Nk28JggpyFONcQ6t0+gnbMUluLhB"
        "lVWNdZ5Bv0cIMJ2WPPXJV3D1067mxm/czHWf+Rh/+Ss/yXDxIJXIkTLQ63awFmqv+am3voOrn/dy"
        "RuMJr/vJn+PkyVNc+7xn8alPX88vv/O3GHR60VPYznoEsRBrjAVnKWRs67n249yoUTa4kfiIvwpB"
        "IJXmW8ceYl72ed7uS1hem/LgHLz+Pb/CH/7wjzMYdHBaxGdNJviQoLMU4x0SDaho7pbR41uXDb2+"
        "JskSxpNJrGQCCC2QTtIO8Ai1RBaSxZtuoZelzD3nGey/4FI+JqZ0mmW2PnQ/+973Vda+cBNyywA/"
        "mrY/r1ZYEftzERElNDqRUS0covDIK0EQMRXAh0BaFFSTIVme4pxBa0WvP2A8Gm9ecr3wYByPBliE"
        "KEbaeMTCRjtVbgKHg/NtRSbjMy2IlXFoAcYQZ7mt7y8EH39dtdQdIQiuLaPlY/uQ/73X6QOsXd4H"
        "Ui3QSXxpo2lQMDVt1KRUhDZjPCBw3iBVzpF1j7U1Ik3RMt7qiqJDWTYInaBkitYJTWNRUjOtSpyr"
        "UUIgW5WcFIFEN6Qp5ImmUAlZnjHoDxgO1+hLRe0kxoK1HqOiXNqYBh+i9D4IRdHvtxlgDpWkNKbm"
        "jK09HAmND9SBCBFOMrQSBOuo65rluuaKN/4Aw+8/yOjuR5AElFSMhiPMdIrLErbOz9EYS1nXLUVA"
        "szJqkDqm6TamIkly6qZBKU3eLShL2JgVSKnYsXMnJnimoyF7n/p4nvsLb+CGA3fy5jOewv7JKT7w"
        "8M34IBC2vZUDTkScTgBcu6nKNhGgwWOcjYGPQeDwSGFagVhLVWkl/eoxLSAfHDIErMypjCDvz/Py"
        "n/g5Lrzk8dx4w+d48JZvIPOiZc41jIYjuv0eeZbhnNs8wGzw7Y08FjkbpHMR4uYU498FbPqyaL8H"
        "SWUtF1x4PuectZevfv1G0jRlUo549nOezhte9zpuvPEm0kSxMlyju/UMLnj80zh25AAnD96Ls443"
        "/eof4TvbeeY1z+fnf/5N/PEfvoc3/+LbmU5Lfus9/5sTi8sMZmOFQ4s12/g5NOWU8foS22a2xs/S"
        "OyL+b6Od6BEhtkg3RSJCIrTmS8fv5szBPM8ZnMlH1h+g//In8so3v4Fvf+hD7Nwyg3NQC81ilTCu"
        "HXW5zmB2C6h4OdDy0VBWV0/o5jrOxKSIBnUhCFoS0gRXJJgkfsDOBR781JfgazciLz6HZPscbnEZ"
        "+8giz3vmC+n87P/k+i9+jvTYIrp0SAvOWoIzBGvAOhKRoLWgqh2mLBEiwXsJOrY4rTEkaYKYauqq"
        "QamoMk7zgk6ny2Qyib4urTZHChBbvkGp/7KfSKFAS7yNLXAhZczjg/9i+do8An0ktUipwJnHfH0V"
        "2aqI2M8Oj0rxT6/TB9ijK0mwQuJrQZBthISXNLWBIHC+Af9fw+eyJGaFKR39Gs57srSI/g07JsuS"
        "zegGoaLxs6lrVBLFFL59GPvdjEQ5htOG0kf1WqJqTi2NEMGTJBH42sk1WqZYIeOBZBusAdMoZJIj"
        "hWQ4Gcd4e2LbL3iBUrBtYYZT63G4rbzEAcYF/JnbeMILr2bxS99g7Y7740vmLDrRzHUS1qymtnB8"
        "dRxRVR6ENyilEUphgydYT1M31LXHBodyjjRLUUk0MUfsTmQGuklJGRp+6rffxcOTJZ5Z7KDTzXnv"
        "rddTNzUahfUx0Ti2ckPbwostIOkC0gaM99ErM6nxx1cRJv47tEDdNsIwHmAhkCoZM0ZDq/gSUHvB"
        "/sNL/ORPPw3SLquLx/mV3/8T/vqP/4CvfOZfGfgOswvbeOmLH8d99z/AwYNHmJmbo2l9djqJbSLh"
        "w6a1bePSr5TE2honWnJ5W3354EmUYry2wpvf9F6e9pSr+PRnP8vClrjJO+sZrQ3BB1bXx1x09fN5"
        "xatfT5oNyIqcv/qT36Ce1HS3ncMrXvEqVN7hxImTXHDuOZx79lmsra1TNpa814kVCKIVg8Q2rBQC"
        "NxxTHj7OmkiY27It5pABiZL4IKKqPbRepY3NUgVSFE54PnXk+/zg2ZJrim18ae0YV//6mzn0nW8z"
        "PPQQnbzAOYtKCzKlCb4mTWP7NNM5STur1BK08KRKM5P1Mc5RBUfQkdai8gyjLKGsI4g3SWm2zBJ6"
        "OXY4xlcGUTWIRLPj0ot4yrUv5YbVE1Q33Uy+buh4RV3Gy2IiOlSjMTQ1iUxIi4SQBfKkw9qojLDp"
        "toUq04w8K6hNnH2V5RTnA73eLE1jMKZCOIHMIkIOBMLFd4CWXC+FwBuLJL4jAYdwoeUdsjmeCCFC"
        "QEOUjiITHedgdiO6EkLjCBviJVq3ARs8/tPr9AHWrkwJtI5hdT6IOFQNFp1A8AmqBa5uzGCUTkBI"
        "jJ0S79cyKqsGKdV0QjOetJVK/Pp5r9cSNhxSt7+ooj7Mi4iS6nR7IMA0BryichYB1LXDVw6BJRGQ"
        "Zoq8SOhkCUk3aSGggsZa0tZwbX1AqJQ1A3jF4qlR5OHp6IXBB4bLq1zyP17CngvOY99f/3s0dOYF"
        "w9VVVqfTVmnZxzsRE6dDINGaoBRpopECxrVhMppCkOjc0+l1Y6ozMTepMTVVWUYKh2mQwI/+6i+R"
        "X34eq/ffymsvehZ/fO8NHBmu0klihaOEwuBbQUT8ewhEZVyIXijnLGY6RZxcQhxeii2njRl9+3Pa"
        "EAYcfOQwL3juNa0U/bGYJ00IgkMHj/KCF/0As2nND77mtbz713+ff//c15ib3cE//v2HCUpjjOHt"
        "v/Jb/O0//DNnnLkLM51y4uhxkl6Xfr+P8LZtXcq2jwRaKiwK78JjKrP42eMFpqkZj0aICJqMn6+M"
        "0R/WBzrdLi9+1Wv4m7/4A+763q387C/9Ns+89jXcduv36PcHfPRfP8b2rdu56867eN0bfo66qZFJ"
        "RDixMT8J8cmM4oDoEktqgzi6xDoKoxLmF+ZRyNgKlY/WBZ44l2tNZYggUDLh+GTM9Ye/z7P2nMPV"
        "YoF7uoZr3/UOPvA/3sxCVmDadm+aCJKZmdi+CxGu67zHVrENLttqOAhFZaMasuh2YsSPX2FbX1MK"
        "AVaSKhgqQSU0RipkN4c8RZQNH/37/8u3x6v852+/ny/f9CV+81d/g2ZxiBmNcaZGScnsYAajoggm"
        "FQpUpNdoEej1ejR1TVNX2Loi6QzoZj288zSNi+DrJCNJEpxr2EjWFloQrCdUDSJNAQUudmyEbXC2"
        "QWiFyBI2sGqtTyNeaKxHOB9/jxCb1TI6bf2DtK3UtuoKHv9oIX96cfoA21yZEmhlERh8aCGbIhCS"
        "lKaOhkfVIqMixibeltJcgooPltIaL8FOSrJOjhOyBanGsEnnA0kRK6Ug4lDX15ZxKfFAkkBjGpxx"
        "KOEoBr3WCO1bw2Skq9XBMR1WmKaiW2TkaSSCqETTyzOkiDRs4z0+lGQ6R+mESWlwImCspS4ku37u"
        "FRy8+Vbued+HkV4wmJ8lWIOpKhAKO6qRypEXHbrdDiHEcD7nLYlWTCdjpJcURUaaK7JUIYXHminS"
        "OwZpwsQHhia+lPVowpnPuIJr3/QGPrX/2/zInifx5cV93HLqAB2VxJacFC2iq624Qrx7ynhtjQdX"
        "cJiqQpxYJTxyAj1s2ioi0iiiQkxA8KRFl898/ou845fezA+/4mV84l8+zmB+gXPOPpMvf+Ur5HnG"
        "g/sPcPTYGLFnB3/w/n/guS/6EZ7x/Jfy9Kufwhe/dAOv/tGf4Ed+/HV86AN/wXe/+x2uftrV/OSP"
        "vY5bbrmF2+68l4/+y7/R6xeRgek9EUoRN/6NuYcjtohabRkQ9zKlNXhBSxyKh6uPib1ZkvA7f/zn"
        "fPQfP0ZpPCfMn/HH7/9jFrbv4OChw/z8L/0qd9xxN2fu3s5Fl1zCdDyK1PK2KowEFwjY2Jprb1O2"
        "rFC1x59cYZpmJKmiM7c1mnxDwIrI+hR4krZ62/h+BfG5PTJc49PH7+BHtj6NS+pZDj//SVz9ildx"
        "w8f+ldnBHEVPkijHuKxZWZ8gvaDTKdi2bStKSB45eBiQCB29eFoqvI/RLzO9Pk1pWTxZ4ZXCYyGp"
        "qdsWrvM5oWpIB31CE5CTEatfvoE/N5LewgJmax8zHqFCgTQprq6YNBW9fp/ReESqBNJ60hDIihw7"
        "LjHORDVogNoZ8qyIIbLxYWI6HdPp9IEo7GrqBuk1QUlkmrbeOxfb3CKakINvjffVhuLRb0r48SBV"
        "K7G3pg25pT3AFIgYvyIThUDHw8020M4zvT9dg8HpA2xzCWkIOOKdv6VOB4FzkrIsoc3NFa1iCBV5"
        "ghtKIYQizXKaqqIpK1SWbqrVnHGPPqDEAXmSpGgtaAQIPHmiMbbBGRODCosOjbeU5RThJSFYiiyQ"
        "pSmVUzReIXTO1GumU4FWjhBqlIA0UWgtyDJJnkjmB5DnnsWlCq8VVVljnvV0Zq95Isc+eQM0Fp9q"
        "bGXIlCbPOzSNie0PISjrGu8CpqmxxqBFYDDTY9BJUVKQZBm1i5zDIEGiUFLiXRSoZFmKIdBIz1t+"
        "493cMT7O4+QMqUr5t4O3IaSkEm3lwqNy+UelxgEpolLO+RAzuFZHcPgUcm2CHzswLoJ8RdQaBgLO"
        "W7rdLjff+j3+95/+OR//2Ie47nU/zJln7mXH9m1UZQlCcvGlF1IMukxMgwmCO+/fx1OvfjLbd+2m"
        "Px7xy29/O//+mc/yyU/+O+96+9v44g038JSrruC8c89mcflvo3EVsXk7Dj5WjN67GGWTxMNDbsip"
        "g2/xQZF8gfebVXHMfPJkScracMLHPv0FVkWf4WSNbbt3M1xb48ZvfIvfePc7cdZx8UXnc92/fZR/"
        "/eSnue76z7G4tIq1sQoIYSOCB0SILVUpA348wS7V5GlOtbbOeDlnZmaOTtbBe4/aUCfKWAkiYuUY"
        "C8VoEvZCMZkkfFHcw2/teSkn61M85V0/xwO3fI9yMqHopXTShIW5HufKLaxPLScWlzly8iS7tm/l"
        "oosv5PDhI6yPxmRJSqYV40mNsYa8yUk7M6wsGnQKKkvBewoUTeNpxg1MDN5I0qCpl0asLN/PP979"
        "MPRyXvaLP8cTFnbxB7/7+4jlEVIpqumI3GYkRYe6nLKlNyBMx9jg6LZp4NPSoBMFSZy3ylQTrCeR"
        "kS8agifNcuqqRCUS5y1CJgTVwqJEhBx77/EyKm1jJAt4F5Peo6y/hSFrQUChpMA3G2nvRIGIav1f"
        "rk1vJwqS4gEmOd1EjOv0AdYuKQw+CILPYvtNKCB6bh4dtW50ADwqRAqG9z7yzmSC6EnctNr09IT2"
        "Ji4gfj2xefdGKUk9LdvWTqzopPNkiaDodOLm3Vi0EAQdEEGwvadJEsViqamnFUmniyoKtBTUkxF1"
        "7ZHAtHYgPFJDUmSsNp4iV2iZEcoGzlhgey/lyLv/jF1CMJ7tU09ryuGICRKpIoHAeMdGtIy3NYNu"
        "RqI6JDLibJq6ipt249FZh/F4ggk2qiJtjLpQUqGzhHo84rlvfiNbr76cr971Jd563vP54IEbWasa"
        "BAorInh3A/Xjg4tzAaK6y4dI8/AAk4qwuEYyneAbg1uvUGQYFQfe3jsEEicdIhh6SY9f//Xf4567"
        "7uWtv/AmHtq/n7qumJ+fZ3l1hZ3btvG7v/Nr/Oqvv5dtW7bxkmufx5e++FXm5hYw1vDqH3o573z7"
        "W+kWKQ8fPMJtt9/Fysoql17xDIbDMTODHs7Yx+gUWym+96RKYbyLgojNn35UVjrfUpQkUTgUfBt4"
        "Gm0CWZbSLbo8fN9D5IM+7/pfb+Wzn/8qf/V//pofePlL+O43vkhZ1fzTP3+c3/jt32d+fp4XvvSH"
        "qKo6esnCBu9PxorQhwjuHVYEM6RJMrJORr28zqnZJXbsOoNMgnCidQtGta1EEFzAtgkJG6QO5R3H"
        "R+t8c/l+rl14HJ/eCy/5hZ/hg+96D8M6pakaBp2E+V7BQr9g29k7uP/YKvvvP8C2PTt4/OMv5JGH"
        "j7MyHlFWEZKbdbrUtiHvz7LrrF3Mdy21EdRWgIKVUUm9PAKpaFYnpL0eWaeHHU/IBjM0O+cgSXj3"
        "C15OFeB97/410pAgTMJoPGJuYR5RNoxHU3qJwvmGqjb0ex3qekRozSrONCRJQtW0/gPANBVZp4fz"
        "Bts0iOAQFoRO8ErGtqIM0cL16MYCCUgrcG37WHgLVhKsjKGbXhB8qzAUoQWDm1ZwGwU0Pji2bd9G"
        "ZaJi9vSK6/QB1i7rYzaVcwrro1JMComxUTYfVzsPCEQw7eavS5JeF0LM/NJagxCR/N6iYsxj1GtC"
        "SITwOBfQWmK82zQ2J0kas7LgMbH30fBc+xTrNOV4RHCGNJ8jzRNs3VDbBpHqONtRms5Mn9I2NFLR"
        "WMv60CNdie0nnHPVk7jvy1+nWB6jlGS+kzPYuY3J2pBpZSmrKIVunIDg6Bc5eZZEqXdZMSwNigRv"
        "RFRaeU+vI5FZSigtspWeexdp80FIunu38cq3/AzXP/Jdnr31fO4fH+WG5XtJhMYAVrazGh9QErQD"
        "G40KINiMqAlNQ1hZJ1kr0Y2nXB2jxg5BtkntDgikh2gQt+QzGbPFgI/+/Uf46N//MyDZc/ZekkRy"
        "xRWX838+8H957rOexsP3fQ+tNXNzM/zZX36A9773t6nLMW/4sdexc89lXHrZefQHszz+4os4fuIU"
        "a8N1ut1epChIufk4bJieU51gfXRDCwRCyngoqKiSkDImASBDJDiYhssvvxRjXFtxJ3z4Qx/kY//8"
        "UX7iDT+ObRzvf/9fovMOr3j167js4otYHY7Yd9+DDPozjCZjwjig2/lOEAHLfzXSAigvYakiFCNc"
        "J6fb6zE9foJht8+WmdlNJUpEJdlWEfqomlK2Su7of4LPL93NC7dczLbSUb/ymez5wF4O7NvH3K7t"
        "zO/eTtbLoZ/R3zrH1VcVPHjvIU4+cpCjx09SDBKKRjNabUjznDRLsMGyPhqyMNuj1+3i1sZYISmt"
        "w/gYEqqRKDzN+jppUSC6GjMeIQ5bPvu+P+fFDz1MMjOAbXM04wlKWsREYm0gKzpMVhfp5R10njIZ"
        "TRlVDRHzJEi0xpYxdihYh/MOIRRN0yDTmiTvIIWimo4RbeoAm5eF0HoOxeb7K8RjbRgBaDs31hCc"
        "jRcELEK0Sc7OQpAxzoUNBiPUtkbnmq07tnDq2OL/z/fA/39cpw+wdk2mEN1X0bmvkxShUwgCuZEv"
        "RRRBeOdjZhDxNhqEJu92aEZjNnKXgnWIGCr0GDp6rODSJMFaR6fbxQuPt3HT90bQ2MhcUyr6ReTG"
        "gJeEVZcRqobGgtRFzH6qAk1ZRdWSFHghUVlGbWO9kgtJp9snSxTds7ZgZrscveE7qLGgchmra1OC"
        "G9E5scKgKJjrF8x1coz3GCdoTPSlrY1qjLHoNEcmGc4YdBLht4bIoev0+kS1ocAGhxUWITTNeJ0X"
        "vfXNdM7ZTdj3ME/beTa/dM8nEYq4wRNDPEM74I7zL9+qEH3LBgyExuBW11FrIxLjqBbXkCtT5Fg8"
        "huRAq+BypFLSrNdc9KPncOHLzmZx3yLH7zzFqbtWOPXwMsJJvvjVr/Gp665n1/bt/PT/eANbtszz"
        "r5+4jocfOcIf/NEf842vfYn1v/57/v5v/55nPOuZfOKT17Fz65Y4AxVtQIcAiYxKyXZYLwHnPMYL"
        "pEzalmab8QYgBMeOHeXss/eyc/sOHnnwAV79utfykhc+n+/echuDmT6TquLU4kne9r9+if+46Ru8"
        "/R2/xqQpybMetjbcfOvtJFoz19tCwCC1Ai/xxFlcTBGJ7a3Y6hYI73HOIyz4xREUmjAzQ6/XYf34"
        "cQqdMpN2YxuszTHziM20YFpDr3cehUQrybKb8qmTd/Gy3U/gn+U+Xvh7v8Dqvfu56KonsmvrdrbM"
        "z5EWXUyIlgjhBCvLy9y//0FOHdjPoW/fif3mLaysrKDzCIgOpmZluWG81pCpDKkyBrM9XC6orIM0"
        "wdka1TiYlFDXWDdBpFOSXsGNH78O9mzhrX/6pwwPPMI//sHvIcxaBDsjSPIULyUmBJKiQzUtIUiU"
        "lqRZhq8tzjoSrTG1RcjYTjdVhZYpRbeHJ0SWow8kScuSbD9naEUZgZhvqXVUwbrQXn5F+/v8Jsgj"
        "BI/3Cq2TmKUWwiZyDgSmjob9cfSnnF6cPsA2l7M1m3MuYlsviAjO3KBry0SRJil1VSPQmxWDTnMk"
        "ElM1iMccWKEVI2zMImjjzyMpwsdDC+jmXeq6xvqaIAUq12gdIb9xmCLii68V1niUTlA6xdtA7Rqk"
        "VnQ6faRScRiNB2fYs2uO/kyX1bWaU6NFdl15JeOlkvLgcYr+AB8C3cEAEWapJxNOrk5ZXZ8yN9eh"
        "29FoAo33LC9XiLRDolNE0GjvEUoQmaKBYD11ZUgzTVVONnTkEUxoHdnuBZ73Y6/jtkP38fIdj+e7"
        "S4d4cLpEKhVWuDikbz1IwUdkkmlzkISIN31HoBlPEUvL6LKhPHoccXKIXy/xNiMkbbUqPV5GuboI"
        "AhcsInX09ijSZJ6LXrAHhOTYzctc92s3oU2HYkuH0bTiPe/9Q/CetCiYnZ3j3n3384KXvJK/+NM/"
        "4A2vfzXOeb75HzeRZAl5JyeS19sIk1b1GFqUlJSx+pFSbl4uZAx3Ai/oFgWf//yX+M1feyff+Nrn"
        "OHjwII9//GVcd91nOXTsBPfe/wCv+KHX8Z//+W3yrMtwOqLb7VBkOU2Yku9I6JbzVNMGJyy2NrFC"
        "yASykWRZRiD63QRiszoIXiBQyKCgEfhTIya9Uwxm+shEcWLpGOn2M8mkJhK61KOVZQiw+Wx7hJbI"
        "IKAsuVXfzwVzW9k1atj77Kdx4YtfRYeM0BimTYVt3dJSCpIs5cK9W7j63EsYYzj8+mUeuWMfX/7o"
        "J/j2F7+KNz4GqXqHkJGMY+qa0bKl9h5RN9jKoJRAO3DjMUIqVJZGW0dtyFWKdZL9jzzE8573AtKP"
        "/B3V8eUYL9PUdLTCkmAVyEwgygYfIuqqbppYfTkXW+mhZSgicTZQTifoVMcEiXZs5YxBprrlaHqU"
        "FKQ6RSgVZ8dtBybN42y8qZso5CBeOITYqLbiu6C0wjZNDLElwq+b0tCU5jEDjdPr9AHWLinjzCsS"
        "5SVKp5iqwlm7KYFNdRfXmNg2aCGdQYHq5pHbRlTpBaIewYdAcJGfJ6VoNzpBZRoEgvEoBlLq2VmK"
        "okfZuk29d1TTMs4bhIyOfinjDKixBOtxQpB2OuSJjgQA4dAqkKaS2oFtAmXZ0OtlrE1P8pbf/GXu"
        "OHKUW77wJfLZOZq6QhMDBruDWUg0nWwWbyyLq0Ogy3wvIx9o8jTn2KkhlXUEbegUWTR2E5OitRJM"
        "yxFaSTozc0xGa3FyohRuusZTf/x1cOYWpvce4ewtl/In+79CkiQEY+LNPmzoituRW+x5tR66gAmC"
        "ppwSVlbo1o7y2DIsTwlrFZQOnbatTGfjz4QQ1V1eQIjfR7Po+JefvYHBbJ+dV8wzu6UbDxoRCM6R"
        "Joqt27bEyiMEjLMURZdbb/s+z7zmhZy550zWh0NOHD7GnrP28tCDD0XF5Eabl1Z52HqngvcIHbmD"
        "MYdMtEKK6EXrFDn77nuIV//oG3n7297MZNrwQ6/+SW78xjfIihwhBSe/eQv9/gzOBebmZxECylHD"
        "mU+d4cXvfDYf/Z+fpz5RIzuC+Ys6XPnaKxnsSTn07UPc+k+H0TbFK7dZ2W5o+bO0QI6jsk1UFrE0"
        "Znz0FN08ZZKPWe4sc8ZgK4lVWGk3rSMhGuni/UsoGlOhZeCcrdt54cJF7LKSiwdnU46n7Du6j+PT"
        "ddaqktJGuo1UCikUqdbkScog77AjH7Cnv4Xzn/FsnvjUJ/O1L9/AR37rjzj4vbtQ8wvINNDp53R7"
        "ffJEkZqGuqpJQ3zHmmlJnqa4EBFhwgqkcjSTKcXiiM/9+V/zlY9/Eld59Bk7sSurdFyHZliyNKoo"
        "ul1UrhnMJzRlFf2M6+PWVKxJ+sWjxmMRTfnO1ozX1+j2+wityLOM0WiEq02MPVFqM6JnI4wWF314"
        "jRRIpaL6sYqRLvCoYRw2flQKKR/dnr2P4a2yRUy50xoO4PQBtrnSoh9vfFF5gC6yOMdy6ebv0Tql"
        "Kid4bxFBEoJB5zkKYkR6ojcRRkppEhn9QwBBtVbEdmP2NoZUJlrijcOZBm8sporRKSIRJGkWlWNC"
        "xVgFAkFqHAapJGkCWjuKRDIzU9C4wLhssCaQZ128kkykYMflF3FgbZn7v/19BrPzaAvrpkHqBGEi"
        "ELYpK4wQ9Po9snSBU8urVLVn+0KHuW6C3DHg0KlR/HNp3QY1SpyP0STdLGEyGZIN5ii6fZq6iWq6"
        "c3fxQz/zkzxw6hDX7riIry7ez4FmkZ5IqTcv9PGCEHzYpORs+OdCiEnSfnVEt7G4lSF+bQzrE0Jj"
        "EdaT9Qt8i5mSG9w/aG+1UYaQJQm+8Ry9eZHDN59A5yn9mR71dBIJ7AEEGp1qlIrqwGRektpZzNBy"
        "6OgJlFbM7dzFpz79Wb7whS+RZfmjXMTN+YfctPpIIWlsAzqKNh6j4cFZR6874HNf/BrXffrzYCxo"
        "yfyZ80irCAaymSwmVwuPq6PFwk4dej7gF2rOe9l27DHPiUPL/PD7n8fSoRVEgGve+DT2f+vzLN89"
        "IlNZhBO3TsWo8lZ0ezNMhqvITOJXp4SVMW6wxpaZDovrSwyTgl7ew20cxsRKWBBQQtJMa7y0XL73"
        "fH5w75Wcqed4ePkIXz/5PY6OVnHeo5VGqAQtEtAghEdgCa6K6sZyiVudpSMSLuxt57LdZ/GiF7+I"
        "My+/kI+8+w/5xqe+RJoPqCYOV0/Rc7NI7+gWGk/K8vFTqCTB6E0mRpyhhtiatk1FtuioTi5x7a+9"
        "jTc/86W85e1v4eh3bgEV8WSYhhTBdDIlyTR51kfkMYW5qZpIEMkKbF1HAUYrk7emYTIaIpTGJQnd"
        "bo/R6gpBSlSaxjmhkvgQIstQqvaiBsYYvJQkiUbIgDHNppFaqYSk6GCdjeODtiEeQvQ+ev4rtPq/"
        "+zp9gLWrnq5B27suujO4xkRlWZv9I9vhqspTlEjRPjL2sk4RadZl1cZR0H6NfpTF+0i1kMgYMqkV"
        "rjLYKiKZnA0o6dA6wZk6MvVkBPtGM3B88YNvW1QtVymCQgNOKEgVk9IzrWqqugEZwym1Tjha1rzp"
        "TW/nox/8OzixQlGkuLFBeoVtDAhJECFmHnnHZH1CkSfMzs+ytjqkqVfZs2uWmV7G3tDj+ErNpK5R"
        "SmGqhsYZQiKZyxP6nZRpXZEVbYzK2hrPfu0b2bXnHO556GbOmd/O+/Z/iVTI+DLKdp7SFmCCOFfU"
        "KBxRum2cw5UTdFmjastkaYgcljCtobZknQ61lyQ+or82yCfxBPMoIWLS8JznVX/+HI7dcYrF24ec"
        "uGeR4aEh57x4N5e85AJ87bjtU/ezeM8qeM3o5Jhr3/4UZnf0+ez/+k+KIgcnor+q5Rj6DTxV2+rd"
        "aHlaEcMKq+kYT8C3G2wM89zwY0maqqTTSeif32XXFQuc+ZTtnH3xWXzq17/Oyu0jnHIYWZNoRT6T"
        "csbjtkFmuPonn8CkHnHNT1/F7f+yjzOetpXV1TX+5e1fZH77PL35Div718nTDBdc2xOPOnghFc55"
        "PJosG1BO1hBawuKI6SCnN5xhJp9hcbJGkqWIdj7pnUf6SNSobEmWKJ6wey8/sPdSRFXx0Ue+wiNr"
        "S6gQyJOcVCc4EdWVHotybXSIErhNvmUgKMkwWL6++hA3rz3ElbN7ufDs83nb3/xvzrrkEj7+x39N"
        "kaZU05Lja+tsn+shRcS5ibZ6xkdRTJYklGVNqCw6UeRCEnSCU5p93/kOJ5/3ErY85SoOf/c2kpkC"
        "1Q9oB8I4mArK6QRCC9xWGlUkdLpdRG+G4coStizxrcBCSY01jlx7cBahEvI8o6qq9lITK38pRRwL"
        "CIn0ISpSZRQ+1c6gswSlMryJRJ8iL6Khupq2O1Pcf7TWKMDahtPn16Pr9AHWrg3nu5QKrSXj4fpm"
        "GmpcrYIwSSJPLtQxKVlrxqNhbB2KSI6WUqOUonZNZKsJgZIqVizWUZdNDBYM8eDKsgxjDc4RAxnl"
        "xm3Sk2WeTAmsV4xKi3MmDoO9xYnYoVhdm2JDhLLmRUbSVcheQp0KLn/1D/CZj3+K6t6jKKmY1hWh"
        "NjjrIgXAB7xqZ38yvixlVWOsYm5hgeH6KvsPr7J35wyDTs72OceJ9TFlI1G6oNcZoLMEgse1Vdl4"
        "NKaTpuhtA1746h9m39IjPGFhL99YepD9ZoW+SGlCgwgttDXEMERa/xYBtI+sQds0hHFJ5jzT5VXk"
        "egkrY2gCKRmimMFUHp2CbckOYpPf9eiPzpaOyWTEOdfs4oqfuIjDXzvJTX/3bV78O89kZXUJs+R5"
        "yR88hdFSzdHvLvPwTYeYuahAIeLMUyh0obF1DDXUaRpnFy1FI4JeoxRaSoXHkBcJ1oFp2ZobcRlC"
        "CszUc8Yz5rnyJy5k+wVbSOZShieHHLzzEGbNYa1h95NneMobryLdFr1Hs1tmufWf78L6QOoyPv62"
        "L3D41mVe/YHn0D+v4Gf++YcQOjA60HDj++5g/cA6pAnCt9VXWwI6a6nqKlbTNsPUBsYNcnnK6okl"
        "ds3OUteWcVXSTwucbyM8vMQ0JUkn4VnnXczzt5/Ftw7ewfcP7UerDoXuogQYPD60qcghoImeyihw"
        "inJ416KRRIjk/1RpRkz4wok7uXP5YZ57wRN5/TvezPzsDH/5zt+hPzuLVYph3aCzHJ0X9BcWWD+1"
        "GJMWfHwn8lQzndYkZORS4wNoEk5963Z+7ud+mqf/z59i9kXPZu2e++jNzyCHYyb7HqE7mGG8FlWu"
        "zjqssSgpmEyndAcziCJH+YCbTjeEyCilaGpLVY3Iu12SPKZmG+PakbfYfKc2kGYb6dc432KmJDrN"
        "4uwSgXeOpik3D0CIKDIv5Oal1nkD4XQPEU4fYI8uESnmOu9Q2xrvDRtyDtGqi5SKEeWuVcoledbO"
        "QNr+eCtC0FnSRkTIyEXcaB0SPU60bSclJWmSEQKYpiZLM9IsRjkIqVEeukmD1iEeXqbZnBcJmaBV"
        "ivcOnUG/kzMpm0ijSHIaAWMMIZeMHniEbhAYD0pI0m4H6yWj9RG2RfpA1EW50A6urWM6GTM/O8Pq"
        "2hqHjg/ZvVUwO1uQZIrh1EMyoCwbxusjGt/gRSDt9OMt0jZc9NLnMXfuGdx68Du8aucT+dsTXyeR"
        "keMYtfE+CgxaccDmcLo9f6zzmGmFrhv8uMQtj2B5iKwMorLQncM5SSIVStKGPEajsHcBKWLrzAeL"
        "KwNf/qXvoNDsuHwBVOCC551DXdV89hf+k1P3rvLkN17CU999BUtHV7nkZeewcMGA6WLJq/7qadz+"
        "jw/zyK0n2Lp3lmpoGa2OyJJujGkKYvMZcd6BiM067yx17RBZt42FCShkPMBMxZbz97Lzym187x/u"
        "4ci3llncv85kqSZ3mp3PnONH/vT5LB1dZfGRk+y6ajtmarjv80ephw3X/K+nMj5mSOucm/7sDi55"
        "+VmxBdqVXPLSs1i4NOfEvWv0M9HS+MWm8cy07D4fLKgMWRts5mFpjJ3vMFpdZ0u3z/JojO4KtJQE"
        "FyirMTaUXLb9PB63dTtfPngH33joLrqyS0coZBMwSqOlRvmIT9JCRVNvG4mzodTztIkBIbZvbYsb"
        "zrOc46bkU/d+iyeXQ17xM69Fl4b/88d/wdb5OWpv8DKjDp75HdsRHurpFJ1qfBtdkrUKQyUVwgVq"
        "W6HrGnv0LpYv+jaffP9f88u/92vcc3Q/nTzB3XsAIwSd2Xkma8sRyt0q/+raoCZTUp1S2jGJ0ggV"
        "51BJouNltimxTUWnmKFuGvJO0Va7ktrUeGMJxI6IbP9doSRaR7EWMloonLXxwuZFNG8LtSnkitFh"
        "rSJaxpTw0+v0Aba5it4AZx06zTGmQqV5zHrakMIKj9YpzntMExOOVVpQT6ICSug24DC0INKyii+n"
        "dRAEjYssQec9iFglKKUiTsoZcIGk0JGaIBU6zcFWkVoPuNDO0EIEr0rZtiRqg5GGsrE0tQMUlROk"
        "58zy2t98J599/wfQyxMyrdla6KjoMx5TZFSjacTWtAMnSTRMOhxJlpBmBevjEfNzA4bjCccWR1jv"
        "2TqXo7twcjRibVKhk4xOt0ead1FJirGOSdnwgte8mqV6jSJJeWC0xEPlCTKRxs1KRMjpRgSFJyrK"
        "kAqLpxYC4wOhduR4quEQsThCrEyRlSXVOUZlNI2haTwD8kdVcq34JUrwISiP1pL+rg4r+8bs/8IJ"
        "qjDlnOefwdqxEeP9FVu6O7nrkw9z7sv3kmcZ1//613jJ3HPo78ko8i4LZ82w58lbefyrz8fWgYe+"
        "dIibPngHTDsoJXDKsyHgVz5mbek0o9OLAahy090anycZBN547Jrj5v+7j8lRR2dOM7ejSzmteM5b"
        "n8yBW4/ymbffyHS54tm/8QQe/wMX4VzkOSrh8NZjQ8PWM3Zz5HvLPPC1B3jC6y7h0mdfwKn71sgT"
        "iWgTmUO7CQoHqmow0xJkCqlGJSm6CghR45dWWT/VZXZhjlk6TMZDOnkXZ6GqS87c0eOsvOA/Hvwu"
        "dx85ivSSCoMzjlpospCSSU0iCwQar9q2aSvrR4YYI8Kjwgbv2UwcwAdSEsah4gv3foO1epWffsvP"
        "s3ZqjY9/4t/IhGJ98SSJbLBqB91Oj2pagQv0ez1GwyHWGoLOMZOaSgTGTYk0HqkVR79/G5//+g2s"
        "rE5x6yNcAN3t0IxrEqHJZmYJZYNUMQol1RkQSJRmbGuCDyiZ4q3BNmVMmg4RcdZMpzG4s5rSKfqb"
        "c8Ak19F60+4PwUdvnpLx4iqFoiknsQskJDotQLRGdAKpligZvZARtiA5veI6fYC1q5qMkSqW965p"
        "UFoj0xiISIjeDZ0kGOsQwpFmGcoGmmkZw/jaKiYoGT1MpqHb70YzrfGUkyq2E4jGxIih8lgXWxZB"
        "aRrrEApSnbbmSYFPZOvdce33stE6iEZYIWHQ72Ktw4eGtOhQKotemOHEQ4cQqxVYWB+PqMeKPMtp"
        "KoP1UBuDVmlMxfVRHZcmCcZa0jSL3EQPtQkMugWlNhxfnmCtZfeOWRY6DkcHk+aEEJiWJW48xUzG"
        "bH3G43jiVVfxlZN3ccFgD7edfBDrHKncyFeOdI0NpxFEUknwUWFpcNhySheLdpawViKWJ7jS4CYN"
        "Js0QayO2JZonLswycQl3DafoTUFGiBu9lDCBzmzGqz94LcsPjzh+zzL7v/IIi/et8bhrzqO7O6Xc"
        "P8YmjunahK7sUJ1wVGNLuqb5xBu/yLbzFvihD13D/d8/wIkbl7n27U+j2JLyuXd/h67qtvL5luLe"
        "0jUQAW8cgoQYzNH6xqD1F4LQjvOfvYPB7lnOfOo8ve4cX//wt5jZ3uXLf3gjYpJRpDmjg2XMygoC"
        "YQKNsOy8cp7eQsE5z9/D+S/YzfToE9FFxg1/9i3W9o0osg7WGdTGpikVplznTRfsZku+lf84tcQD"
        "w4oTYyj9FGYUHA2wZcjiiVPsOOdMJlXNxEXRwmBGcd7CHKPxInccO4T3GUooLA1pkNjg8HhsUCQe"
        "hEhIREJDNHJLH6sihG+bxT6KLXxgA5Pk8HgRqHzDOhWfffDb7Bps5Zff/st89ctf45H9D5Hj2dJP"
        "cZMRuphDFznT4RpJmmKdiyAAX7J84hjp7AwasDbOs0d3PcT73/u7XPO+P2D4rx9lfMcdhDQB2dA0"
        "NYlOSdKcLM/wvqGejGkmE8h7FP0ZJmtLOBNaj2ZKkkZsmmkE48mELMuRAZqqQica5z151sEK21ae"
        "MSYl0QnB0+4DLkbJoKP1RMV9QvooCtpIBNea2JmwDsPpBacPsM0VvCPNC4y1YA3OGZrgESLOs4SI"
        "IN00zeODmyVU03hrUnJDOu9Jk4RgLcLHSHghZeQKyujlMMbGPriSLZjUR9AqEl9WIAJNWSNVQtHv"
        "MbYK7y01ASEdQamIH1IxzjzJdPRzdVLyXo6Tiu5Z5/DCd7+bf/nld6JOrdJUNcFayLqMR0OEh7zX"
        "ZX7LVkbrQ6y1UTUlJUmSIZVCJ4rJNIYDjmuDVBndjiBNJCeXRwQR2Ll9hgXvObw6pHIxcFNlKUJL"
        "nvlDLyVPU5Ymq1zY38n3Tj5IGjKs85tx6b5VxSGiHw4ZWXshCIKx5FVDx1gWDx+HQ6fg1BoLleL8"
        "wVau3LWTJ83Pc1GRce5Ml/d99z6+OR6yY3bQKkQdzhnyjuChTz/M4j0r7HjCFnY8aZ7LfvA8LnzK"
        "2Xzsbdfx9Ddcxot+/+l8/j3/ybat8+y6YDuL96yhk+jXy3TCoDvH5HjF5HDJ7r07+PbNd/Bv7/gi"
        "L3/nC9h+4b0s3duguy394r8+VfHGviE/j7/S/pkFprF4bXnhbz8F4QQn9q9z5/UPUCQFThsmyxWh"
        "SagYsuOyi/EmtqWr0qI6khf97pN56PqTfOnXv8GJ712Al3DoG0dZfnhEJ+8SfIOQChniM+acxTcV"
        "V/UzXnTGLK/dO8ek9hycVOwblnx3ss73yimPHFxjpBN8J6WYnWVtuE5eKOb7Axoz5uGTi5gmkEiP"
        "F26TMGIF1IBxFkVAiYSEFCViUoMSGi0kXlhoTepWxGgcZBSLWBwuOGoXKzYbLB+758s87rln8/Zf"
        "+SV+8U1vRuQ5x1fXyJSkR0I3z8B0KasKTyAtujhnCMFGgZVz8ZLkNUqCOHycZ6U9fvit7+AXfvoN"
        "6CzHZ4YQHI2tsMZRNiO6nQ55nqGDp5pGGHA1Wsc5gxQJSZaTZxqlLGlm0WXGdFojkFgsUhbkeYHz"
        "gbKOaKqkKPDBx0ujtfGyo+K7EISMczPCoxE9WoJSVHWNQqJUFMKcXnGdPsDapZMMFwTWetKsA97h"
        "mxqw2FYKb4G6qsm6fZQQlHWJ1jHKXgmB0BqFph5P8M5gonszHgxpNDCGViqrdGxx4do2Ja7d4yQS"
        "Bd5RhIpMJlglkTJD9LpU05J6MgUBUjmyQreGaIFMNVXlufwF17J26ChyrUQlKWnjyYoCU9dU4wnC"
        "BcrxmKxT0B/MYJoGV9agFMY4kjQemr6VERsBw7Jhay+n29EIqVhcXCEIwe6tA/aIlKPrDTLpYJxB"
        "75rl2he9hLuXHma20+f+pUMcq0cMkgIjWsJ8iISHjSVDQIV4sBlnsHUJ0yGTg8d40mLNU2fO4KnX"
        "XM5lvRn2SMiDxxhLbRp8XfG03Qu8eG3MbSvrTJQmSxMSIqbJTj0nvrPI4f88hdAVvR1d5vcuUB83"
        "fOHXvs3L/vAZ/PTHX4ppJE2vab1hgiQAGppmjK8Un/+db/DK33weP/vF13Dn9Q9w3e98geERG+kR"
        "zhKExAvQQeCI6riN2VhLYooKRB/nPT54hNd84y/v4OC3lxidqBgdrTj/ZTtIC8UlLz+fu//1Pi5/"
        "0aWc96IzMZUh7yUcv3mV7/zJfdTjiiO3LME45ba/vzeKIZKMXt5vAzsVZV1h65rcG/Yk8NqL9/DU"
        "M+ZZq8eoIDgj1ZydFrxwRw8pd7CWdLjHN3xFG764MuV+FMEE6q5kWBn2V5JhrchEsllB4x1O+mhH"
        "gNbP50iEw5qGZIMDGhRCeuwm1l5gg8e1SeKeFqftgRCrVSVTTk2H/N0t/8a7Xv56nnr1U9m37176"
        "/XlMOaFuGkajdVSa471A6QIhNcY4tFII60lSDYkAlUCSYOqSGz/2Ea76gR8g3bYbGxYjf3BdkjiP"
        "qGpc0zAZlWg8IjisMVRNRdbrM11fIRCoywnOZ2SpQitNmsWqs64t1lZU5RjnHUV3QGfQwVtHPR5u"
        "+uoItBl7AickUsa7nYh//HhpdtFErbTEuYB1G5zW0wtOH2CbS0oRo8aVwDmDs4ZIfG6VRFK26sKU"
        "TlFQVSW0L7AI8VCCQDUdxtReLZFCt2DcqEBsmgolNVK3KcVC40LTRtLDxnzEe48UnkQqciWorMA1"
        "loDH1Q1BBvJEkwYX5xsusD6pqYwhueAsTtUjvvfXH8QPp5gAwRgmkym+iWZrVEQK1ZMp3W6PJEmw"
        "0xoA62sK3cOYOtI/2rmJR7DeWAY6Je/kLGyd49TJVVzj2b2zx67ZguPrDY1xnHv1ZZy59yy+fvdX"
        "uGDrmXzh5G3IRNNgYlt0o5UWHnOTDDEJ2DhHaSY8br3knfVOLj7zfC7cBjOTKZQlNCWlN3gTIFEk"
        "KscQeMpMwdwZff69XuNb4yFHy4SJFPg0JdU5SV9SBIWwOfWi5dixFfJuj6PfPc6HX/cZzr7mTMpR"
        "ze7LF5jtzQCe+tCY7c/fy5Pf+gSO3nqci68+l8/9wVeZ3znH1e+4gjMu2s6/v/Um6pORkgIhUtuJ"
        "G5S1NkaRtJsR7UyOEMnjQim8Udx9/cNMD3mKhYLdl+xg5cAah+44yRN//kKe+LrzoYF7P3eA5qjD"
        "rNa4RnDXP+wH51FaorqCQvQJPlB6y7ga421DN9RcIAWX9VMun+nwxEGP87fO0JcKlw5wfkqRCpJ0"
        "gBOKR7zhofUxoyC41BouOyX5wPopvrbQ5bXnPZ+ZrMf1D3+bqVtCZjMoGRW2XvjY5PKxBRhCG/3j"
        "PXWryFEEBHqTZB82dulNNWI06tvgUSFCnINoKxGVcuuxh7lleD+v/PFX8q3/8U0WzjgDoXOUT1nY"
        "Mse4HGNNTZ5G31ve7RCEiOZmD9hAsIYgJcnMLDd+7Usc2ruVp/7iW7jxC58hHD2GuG8/cloTEJiq"
        "JhDbfkWa0826+KZBdzIYSrTSMdqnbvA+iZ7D4NBKkxUFidPUVYWpS6yxdAYDTNnmjeWRGCKF3swA"
        "i2krgSB8RI5JGQ9gQrsvxA6ODO2B+v/Irvj//nX6AGuXc1F1GER0zyslSZIUKbPWfCywgrjZ4ykn"
        "o00PikDENpyMAE6dJK2EVm2I7/EeBBLv48scQsBYH3N92uwqREBHPhNa50xNwnoZw/9INFoEgrMk"
        "WVQzDScWXwbSXhdRdPFpw+Pe8mMsfes2RnffH1mO0yZ+nyamv4qN9Nc0oeh2Ma1kWMgo4U0yhU4V"
        "ZR1QRb5Jx3DOUjZR/dhNoN/v4T0sL65iXWD3rgHb+oKHT0249DnP4ISbUCnDyNUcmCyRbRiwHwUO"
        "bH42AiDEm3ltDVjDnoPHuebmfcxdeC7pjm00WY5XClFKKKdIZQk+tqqSLKcelpwhPT+9dys/aiwP"
        "T0ruGhnunlTcPx1zaigZKonMOmRpQlpIhBfknQ7NouPOf3oEjefQl46gBwmzvQG3/9shOrsHPOP1"
        "l/L1tZL0DM1L3vscPvy66xiPhvzo37yC8593Jrf+3QN0ZjsIuwFujW3CJNUEYzeVZEJs5ITF6luJ"
        "WM2e9ewdzOyYY/czFth79pn8+8/ewA2/8h2ueP35oDMe+PKDnLp9HREUWZGglCedUQQvMSbQ1I7S"
        "TsE0bMVwvtZcPJPypP4cF/RTdnQ69DJB6iShqhlIDVsGDM2Au5qae9am3DsckicpW4Jih51QVEN6"
        "28/gvGSW3S98Gedu245w8O7tP8H//fanGPuStWoKGaRt8jdttRm96RFSvaHOpU16jj4620rLo2/S"
        "ExAuPpcRIAxe+khRISK4LPDZB2/mjc+8lq1zA5YP7SdJC+qmpBjMINIcHzxKmngxVAqPQgtH1dR4"
        "0yYrJFHZJ3dvQ27v8aJLroCZPvfc9X2WG0N5/0N0ugWpsyTegfO4xmKamtA0ZN0ZVJJim5rNprAV"
        "6CxHpRlaSqw1EajdiZ6uxjgm62vkeQZJgkMiUg229ddFKesmR1UoGSuz9gKZJhotBaWJlXtyuoO4"
        "uU4fYO2KFVcMrcyLDlorvA801sVcK2LnJ9WappoSvEVnOVLFRGTnXWwheVAyjTcrH9rbeETD6ERh"
        "jME0zeavRR22RXiP1BlplsfBLp7xpMJah1SQqySquAIoJJNpjbUutv0STQiGbS9/Fv2927nr925G"
        "5R1cW1UJlaDThETr9pAVuLqhnkzbA1VF2beNxso4A8vJlYpR9N5jjMCahqZpqCuHUAXbti5grWN9"
        "dUh3LWV+0GVhz1aufPLTOL56CtVPuGX9kbixoAihNf6ygVRqA/5ClHjb4BB4qC1mPGXx+GEWD+1H"
        "9fvM7NjBYM8eii0LyG1b4wWhnOKHQ8S4JEklC72MsoRtacpZecoz5h0jFzhZNTwwLtk3abi3HHP/"
        "0LMiFF5pdJqSJSl5nsQ5hAvYoYUEzKLhS7/xLW75+7txI8k9n32EV/z+8/jFL7+R6XSE9ZbR8SGJ"
        "Slqcl2hnXLGCiIqOplXexZkPQiHRrV7Rkm3RPP+9T8dNJWsPLHH7v93JZG2KXQp864/vBB9BsP1O"
        "Eaud9lmrJwZrGpQ37Mgk56SSqwcFV83Ms7vQDJQmEwGZCDIt0J0CtW0ry3mXL6xUfOt791NJyVyi"
        "uaif8+KZGearMXplke8vn+LQL72R+mlPZyuOmxcf5Eu3fwubOp60cCGvedLzCEHQNBUfvueLjFxN"
        "RtLKMtpsrOBx0iNRcSYpaNuqIeZnhXhRdC1bUbaKpE0sl2wBxBteQSW5/8QxRhdanvW8p/Nv//QR"
        "RJqQpJpqMowbmdQYG0jSDdEKqCyh380pm5qmnkaGY7eD3zbPcPdOrswK3nruZfzmuXv4p2qZlVOn"
        "8MfXUELTTCpMVRKaGojPqQgCnWXUTY1KE3RRkGUZSaJiRya0dhRTopJAN9FkPqWuPKZpyLIsam+l"
        "xsl4ubHOIIn+QImMykbYnKd65yI6ygk8kkacrr821ukDrF2dwQIEixIB6wzjUYnSKS48OpYP3uFt"
        "SpZ1qOsGH+LsxhoDUrSCRR9RUxuqxPBo+wgCaarxXmGtAeEJPrIOtdYkWYZpGmhp9d47lI7XMOtt"
        "vOXqqFZUWYLuJLENJeODXR5b5M7f/2vc6hQZBEmSkeYaqXQUR9Q1dVnGjbBuometZTdKKfEO8q5m"
        "PBxTTSqSNI0vaRIPtQ3QrkxyVtZLOnnK9h3zjKYVjQs0pmb+8ZdyyVkX8J3VuxkJy+HpcsygEiGS"
        "BER7qMeSNBIZ2tundBEMzLikmTQknRxdB0w5Zf3Bhyj370d3+2Rzc2QLM3R27UEvbEVt1TCZoPMC"
        "jh3CDIdI6dBCk6SwNZFc2tU8Jyk4nOfcITx3lJb7jyxydHXMaDxmGBRKJWRpitYxwkUmgoQOk/1V"
        "VIN5xyfefD1nPecsdl4wz6n7Vzh80yJ5N2ul0fFZES0BxFQN1jtUrhB4vKuJdnMdW8rLlgeuO8gD"
        "Nxzg1L2L1CcMoRLoriTNNHleROxYCNTG0DQ1eEMmPFs6ij27Bpy7dZ7z5nvsUI4dtWP3xDFblvS1"
        "YNDrMO70OJoWfGdiuGci2XfwGPPdGS7opDynV7B3OiZbOsJ4NGG5rnh4ZZ2brtjLTY/LOfXAZ8m9"
        "JwgYdDpoBAfWDvHA8gG8Vzzn3CdxybZz+fpDt5LM9GOrNDhq186fgsAEhxQ6HkQb7XhoAbaxIpNS"
        "4rzH+hhFJITEeoMSGhAtnNkxqir2rx3nymufwXWfug6UxJZVbMuWNaLogk6x3hM8aBnb8c4G0jQl"
        "63QYmxJLIO0OaILirlCx3QiODU9AJyMf9JgeXiTUFTJ4VKIjLUMKlIMiy2iKAlM3pHmGymJ+YDAx"
        "+aFV6JDlCiliZpgWiizPKac55WRMwKPTBC01QkelomtbibQeORkEGoHFYRy4VsChVWwn1v/PbY3/"
        "r16nD7B2hRBoqhrvms35lA8BpdWjMFQl4s0rSRjMzlJNS6xpWhGGJDgD3tM42zrwowtftZEoG39p"
        "KVtDo8OY+LWFjKrEQLxxG2OjMTMQZ1/ekRQF/bl5AsSKT0tCohDe033hMzjvdS/jO7/4XpI8R6PI"
        "vSQ0VRw2ty0UU0+RQiGkihp8IVBC4XykeOhE0axXkXdXlWAaVJrS6XQiUktKEiWorOLE6pg927fS"
        "63WRSaD2ljOuuIhu0WVxbcLQNNRVFfFY7RxIQPuytrfkdlYSnEc6j6gNrI1xlYtEEqFIExVpIVLg"
        "TUl5fMz48EEW776HvN9jsH0HxVlnkZ+5l84552LXVnGjNeziKYpTS6wox8EdW1jr9hhnOTMKrqo8"
        "j9u9hfXplBMrI46ujDixOmFxNGQ4FqA0ItNkiSYtdPQykVP4hCOfO8KhzxxFJzqqD4OPvi5iBEzU"
        "5EGRSVwdW4ZyIygyxKSATifnwFcOc+91+wlek6SKJMlJZywhCIyzlI3Dmgp8QzeVnDmTs2vLHLsX"
        "Bmyb6zPbzSkSBSEwcZ77epr9c4GL0w5zw4p7xlO+fWLCWNecOdvnCgQ/du4ettkx2YmS4YFDTG3F"
        "mpBU1rNkHQ+Oam7FMFo9yZwXaKnxhLhhCk8wjr4q8Mpy+6l9jA4OaaYNrlvTeMtM6LCru4XFcgja"
        "MxDRShKExChJqSz9oBBoVt0UIaFsahZEhy3FDMerNUzq2aJnKH3DCEMvpPTSDkeqintPHuQZO7YT"
        "RCAvOlTjMj5DdUOadyKVXiRYW9E0DWmWEZyPhuQsiwperUjXK8TNt/G+KvDlPWczOn6Q5bu/T9aU"
        "5JkkmemiuwXeNAjvsZUBa7F1Q5YVTJIJdVVDWW9SfFyakqQZLnhUiPDdQGjfYYfONLLSWBNVwZWt"
        "o08sjRfRDaiA2IjAaT2NseUcMwSlatFZpxdw+gDbXE05BiBJMoRMNudezrczKNj8tcl4SJrmpElC"
        "miStITPelGnVcdYYAq7FxsQBdvslUMqjpMJ7gVRNlNNbUEmMFDHOxoddRuhrEAKdJBSdHqZpKKfT"
        "uEXqiJvxWOTyKg98+HpSEw9OWVuCpx0yx/gTmSRIYxAhvsTBxsiRWBHBYK5D0wRCkAQZ2iG7IEtS"
        "ZGu+hAhBlRKMCUzLmk6m0SFQJoLzrngClW9Yo6Ge1Dgf0EJHwjwgfWybOh9FKd61Q2sbQz/ltIHF"
        "dWhtbyLElGklRatajOGPIo1VZT0csTZcY3X/Q5DlZLPzdHfupLNrJ9mW7bjHKdZmu6xPV7HDEXIy"
        "RtQlnVSS6ISeLjhjpssVe7YxraYsT2uOrpYcWFnn8HLJaDhlKjUyych1htaSYiZvU6JbEhZAcCjh"
        "ESIgg2znOg4ZRPQXCdqZTmjVpgblJf1uh4CnJlYuo9IgTU3feXZksHVbl13bdrB76yyznZxEg0KQ"
        "JZqAo65KesWAfNBnbnaBfG6Ohb17OfLAIVZu+R4v37WdC0JgZriOWz7M+OCYobF4KUCDFAU4i3GO"
        "U+OSu3sF57zk+YzQ1KGiMp5EKVLhGbuGGdnjbVe8ljsWD3DT4Vu5Zu8T+PgtX2J9NOapCxfxvuf9"
        "PGcW2zjmRnz1vu/wysuvQZho6D1Zr/O66/43v37Nj3LJwjm89nP/m6PVGq/ZfTW/9vTXMqt6nHDr"
        "/OYXP8SvPPPH+OPb/51jw5P87Qveyp9991P80+pxTqwsUc/totPt4pqGLM+pp1EtjG1QooOUMfao"
        "rKaUdYXSGiUFwRnyXocgYHLgKExr1haXuOL5L+XHL76SWz7yz4g6Vj9m2lBNJ9iqIjQmztCsY+hX"
        "2HrGbooiZzJdQakkCneCZ1pWyMowM6NItSMEgRAp3gtME5jWZXxOVKwy01TTNBWuNOR5F+kdzroY"
        "bipkVEa7sIlGcza+j49SoU+v0wdYu2QasVBeCEKb3aMTvZm87Fs/TxvbQ11OqUJsf4iWbya1QkpJ"
        "d2aA9ZZmXEa0EK2UGkA8GsERZcjRexV87JHrNME0DUJLsiInT5J4A/OB4eo6QXrQKnLSulG2v/VZ"
        "V7P7mqu57Xf+kgxJojTNpKQyFp0kEGKrTrrog5YqtnM8McIzuAatIEu6TMcNvd4A5xpsk8RWjpIE"
        "59FSboJ3IdLWhYBOrjHWY+f7bD/zLE7WqzTSM63LSJiXm3QogojtoCA21FUO5ePw2juHGI5h2mCd"
        "w4qAjnfPqFUTniAELgiCbYGuWkdsEALR1Lijh1k58ggraYJEkbzkVTRnP45tK0tsu+oMVg4/xGh5"
        "ifFoneHqMlXVoKVHJJJu1qc/0+Wc7Y5nD2fJT65jFtc5PKn5fllx33TCqSAxUiHTlCRNSaVGBU8Q"
        "rm39xPwv6yxFN6MJNZOmIVEKcDwK/RU46SitwdQOYUrmcJxTJFw50+GyPGVPV6Fnewx7KWsahli8"
        "ylBZESXz3Q6z81vJakexZZY9F1+BH04YHT5GsXiYV0lL8tA+qmrCkgOrVDToZwpcTDb2BCrvqbzn"
        "3tGU6Vt+kPLyPUwPP0SRp1w+ez73j45wolpit5zjp578So4unuKGr32R5W1w8Za9vPgJT+HjN36B"
        "n7nmB9gjB7z0V3+Gx112PvetHOST13+cf/7lP+P6b36FD9767+zZu4enbXkcO3SXJ285j1sP3cf7"
        "n/Mm/u4Ln+Bf/+PfeelTn8vSI4eYf37BOWaGX33mK/n+vrv519u/Qrq9y+p0yHqvpL9lhpWjS+hE"
        "UcuAFHG+7KwjLQq0krFLEcJm6nUUYgjSMkX0O9TVFHVqhZu+8nkeWDxBSArK4RAxmRKqCuVD5BWK"
        "KHISWuEbw3h1lbmtWynXxlGERfyZZklCt5OQaosPisYIjLE0xmBMzBPbGCU4J8i6PaRzeGeom5Is"
        "y/A+Wg/ipgFJnsdECxELL2ckUVZ5esHpA2xzuRAPqY3U2VQnOGNaD48g0VHoYIzZNKIqGWNTghRY"
        "77HGIHzA1A3dbo98ZkBZllRlCUS1kSBSPeQGby1EJWLYkM4maYxRkJEe5yXYqqScTmN7RGu8EoRE"
        "I1ONA3ZfeRG9TkrazQnjivH6MJYHxqJ0EuM9QmjjMOKQuZdljGqL0BLroT+b0jQN5bQhSSVCBmSq"
        "SWRC2i0ox1N8y/HbUF2maUqiJDoI6iagdm1l284zOFmv4WRgWjd4Nmgb7SEeHMFHY6kP0fUmiLdb"
        "UVf4lXWUkHhrN/OzNjomUsQD1Lceorb0aecrEaRMliBJojS7thz97n9yaP/36W7Zxvry+Vxw5ZX0"
        "tu5mdekU51xaMFxbZn15jXLpOGLlJLPDKXPTCTNlg3Y1Zj7Dz+X8kBM8XFUcWq+5u2y4qx5xdAhD"
        "oah0ipaaJE1JVOT+aRuwzraDfbXZfm28o6xratPQdTVnCDi/U3D5XJ9Lc8HZ/QEziUT7BkkgryYU"
        "voGOY+RnuS1YDhQpey9+ApddcRXN6gqT44dZeuA+9j/0CdZPHqeejAFBr7HMNw0uyZAqkLUqN+dj"
        "ukHwARs8TQiMasexJGF/3zM58QjSeAaN5hlXPQV5rIN5oOHHnvqDrJxa4UPXf5jxgiTtbuFrR+7h"
        "omI7Smg+8vVP88wfvZiP/P5f8A/f/iyfWb2Tlckx1s2YfXaJW9bv44NX/CRf/843OHD4ED967bNw"
        "i+sMywm/+s2/p5p33HTLhzhjZifCW37z2tdxeGWRn/3cn+Eu6JIiccEzCSWzCwtgJMZZunMzsWsQ"
        "Yju6LMc4Z0mzlLKsEN6jlaeTJqxPhtRViR73COMCd3KR8tAxnvQjr+GiM8/gy4ffhyotTWnxTY03"
        "5tEkiAAIRTka0h8M2LZjO66JOXjRChADVBsrESEGY5ZVGUcE7eRvk/jZCo+ligxH7wNVVdHpdKjq"
        "KNwwJgLDZYviilEuio3wy9Pr9AH26PJt9AbR6e6dwzWmvb0JpNZIEZORvYtEcilluzH7CJcgytNt"
        "YxitDSl6Bd1+H7SinERToxRiM6jONFFIAYAQZHmBynNUqhFIgrNMhyNMVaGyNKZGiIBOM2oRh9tz"
        "l11IQ+C2D3yYGZ1RJwEjG5QgMg+bBto4Bt8OzAGMrRFJFHBopekVBatrU7RSeG9a5aWDRGEbjbMW"
        "paNvpSpLfG3Jex2cjYzHlbUJZ110NjO9ASdHK0xdQ9WKPlxbadKGV6oQq6/AxnwxhkBSVjCZQoBm"
        "Om03jIANIc4GfKv6CIGNcOP4c9MtomtDcCNQUiCzFEeNHTZMVlZYuvsOlu64HScEvdkBdstW9lx2"
        "FWdefS0cegh5wxeZrY8jp1Oa4DFKUQlBEwJ9EbisyLm4KLg2wNh7jtaWfZOSO9an3F+VnCxhIhOM"
        "ThFSMofGBInB09QTRNXQCTXnSbi8m/GEwTyXdVK2ZYIiBHKpSYsOoqnQeYLqdGiSjHusZ5/Q7Ds1"
        "xPiE+TrnBc/exombb+D4HXeQSIGdTlhbXSTrFdGIHhKk9W1gqIsHfxCx3eXbNmaIuVmV9Yy9Yzpq"
        "qO48THrhTmwKR27fz4ePfogrfvD5vORJz2d5bZmPfvqfmG7LmD1jKxPXkGaau757K9oobj32IC/4"
        "jZ/mmnMu489/+b3YRPJHn/8gedZB6oxuup0XnP0k6m1Tzj3zHC7ceQ6fGDqSPOWay5/Ml47fyTPP"
        "exLjtVVCovnwFz/Fs570FH7yua/krx78AkURZ1xVPWW8NqYcTbHBYr0nL/oMV1ZwTY3O0gjfFn06"
        "3YKVxRP0ioTBbB+ShPXhFDeZkuUJWEnjJlwVMp5/5TP5j4W/xRw4hXAR3yZETJkIzgCBLE/ppDmp"
        "jHldjZVMpyWNNVhLZB6GQKfbJe91UEWGbwzVpNysvgOQpCmICPiN7u/Yfq7rmqLoUk4nrc+spNuN"
        "vszgHapFlJ1ecZ0+wNoVWiWhFLG9Zp1FpRrb1AgvIqNN6k11oTV1/GchSNpBtw8Bb200dQrPdDTG"
        "Okcx6JEnKcZarHckMrY7opk3ej6U0hS9LlJIrHVU9RRno1Raphqpo6TdOAtNg+73MVh2veDpLJx3"
        "CUf+7nqMsZTWRO+KdciWeK2Uiv4SaNNcHQ6FQOFMRa+TgUyQSU6qA401LbdPkmYZTVlSVxVZllNX"
        "FVJqZha2kBcZQkwx1lJ5z7bzz0ZYhw2BqmziLA9N8JbYx4w0k42MKU3ACY/HRXPztCJ3htoFzLQk"
        "hLR96eVmzlf0GBEVmYR40G8ouDZ+lsETQqxuN27NQgu6uqA8tp+kN2B99Rhr997OoVv/k+KMM7nI"
        "KPYkAi65HJ0VqNEq2cnjJCdP0KytY1wFGjyxXdwRsCNPePwg4ZXbeqw2lmNW8NC04ba1KXdPa1ZP"
        "TCDNmTMVZyeCqxYKntDvc36mmM81PaHj5YdAohxZp0PS7XI8zHLbcMKDw4bD0rJkA0/ctYsXnANn"
        "iQaGU+784F8yFQ2pt7i8IMk65CpFBonzgeDj3EYGGVmDbcW1AbsKbSVmnY/JAz5QSEn49B3Usz3U"
        "sy5AX7CTe2++n+IzKU98ztP57BeuZzyrmNmzjcoaOklC871DrN91EHfWFn7nB36WZ174JG67927W"
        "JyPuO3w/iUjY3p2lLke8/MKnsi0f8DN/+0eYYcVfveU9PG73BXzkM5/kk695D3ctHuL8+Z38/D/8"
        "Ab005+P33Mjn7/4mH3v7+zkwPsFXlu9mJslZXxly/MAjGOPJ8ozGWCQJc/NzLC8ttt4qwXg4Yi4v"
        "mN+ylfFondXRlLn5LXT7s6wMV7HDMaQpshJ84p/+jtsu/S7N0ioigbRfYKZjQvAkWpLlBUWqSQQ4"
        "HxiPx5TTEmtiqxIVOY8hCLx31FVDY2zMDMwKZhY6TMcTgnV4wLUHZJIkyEThXfTRCTxN06B0zB8E"
        "T2OqyFt0gaYuyYvT2/bGOv1JtCt411LRW89WlqETTbAG5yyCpK0W2mpAKzZ04NbG0EDRBirGPVOh"
        "NDRlifAtQV6r+JcQpElCkiSb4XYhBGxjMNZE3FNwyDSFRLVfsLX9qmj+DASK7fOsH3yQxeu/hnKO"
        "ykSm4UbkS5Kkm4cXPsSKz3l0oiI0tDWPdrsp40nFpKzRSdygE60RWlEUHSo/BqUQUlIkisHcAkXR"
        "wdYTtFdMJyWim7N1zxnUpsZZgxk1yDY2RWxOwCJxYSNcETxtDYsJnjCe0lUpVTXGVJFwsDE6jN3C"
        "FsGzYX7eMMO2JmEhBJssoxDFJiFEs2hDnJn9f9n7z3DLsrM8F75HmmmFHStXd3WUWo1CqxUQEpKQ"
        "QCRjgk20DRgwyYCwDecQjAnCgG1ykkWwjQEhRJJIklBAQgKJVqu7pc45VK7aea8ww0jnx5hrV59z"
        "ff8+H1/2uWro6la3VFV7r7XnGu8Y7/s89yOVocxyGhuwRuJ9x/Sxh7m8O0PZiBg8wODQCuXRo8ij"
        "x8hvvoXMddity8QLFxG724S6JTiJU4EMSYnk8EDw/Oj5rJhhrxkxjZpzDiad53AhuMYYhiHQdRak"
        "IhdQZgY1rOjKIY/FyN1e8N6Hz7B06gSYiluOnOBr11Y5Nt9msLGJO71N0zZMPORDgy8Vwit8F9DR"
        "kUWIPqKVOEhhXlDQo6c3Cqcbf4gBH8CHpHYTITAwkuW9js0HL8BnP49oJKufcQsP3/cUp9/+NPMT"
        "AwbXHCX4RBLJTYWKGWFlwHh1yE/87i/y+Td9BtccPcKXvf+t/L0/S7U85Nv+649z3/5pxsWQf/qW"
        "f8s7L/w9wUc2f+37qUYV7733Y3zo8Y/z/KPX8/ELj/GJ7Sd549t+lnNLlkcevZdv/u0fJ1vWZDbi"
        "i8DO+Q18YxFZhlKG1aXlxCAUsH74ENY6lEppD8ooimJAVhbMpxO2NrYolobkfeAqeY6qSp7+6w/x"
        "9MOPUSJxbUsABqtjshAZKIFrGupZw+60IUqDEhLrFUj6yCSSzaTfI0Ig2TEiNHWDQFCNxuzv7vTP"
        "awpgzfIcIrRth3UdIoY0lvAJ+hsitE2DEJKiyMhzA1c5HAfragF71loEz2ktUUbRNR1KGpAqGTRF"
        "n8gbBUGog6K1yFtKmKReFh8FzneUVYUxGfV8RjtrECq18EQfcSFSgzzVKK0xw4rB8oj57k5iMYoc"
        "oWWazYWYMFAS3GyPE1/yj7j+VS/mU3/5JqIQ1POG6AJaCoqiBAFdm9A4wqYbWGYMiJS/FBBIJZFS"
        "MZslyrxzFiklTjpMkWONo7MumXIj5HkGIjJvZnS72+hc0naK7PAS5dHDdLam7hrmTXKqhOD6GUAS"
        "YciQuI0RldSQvUAjeItsLURDnNTYmceX6UPue71HorzLZ//AUixFUMQY0m2u92AlsohMFBF6n1lM"
        "3ZfOdXRtl+qcFClU1GQpT8zOmZzeZ++JJ1Eqw6yvMTh+jPzYYbJbn4/JK+J0Qti4RNi4jN/fRdoW"
        "VZQYYyiiR2Wao1nOTVqTBveC6AK+6RiFCFozyTT3CM2dTctd0zlNzDmG5jUvvJUXLw95jojIrUs0"
        "9z3ObLbPZhBEbVBC45VPr8mlZyIRXjxKJOKLFCL5zmL/12LmH+WVA0HgAOclYpJtD6ViICy78xZt"
        "PT5XiCwyePG1OGsZj8o0v801JhoEilkeyI+NMcsDNirHW87/DfG0ozy0wvjQEXCet2/cSTYcItyU"
        "4D3HnnMKEeHjuxcI08D4tuv5i61HeOej95KPB1Q3LPFH5z/GoCpZfu5J3rb5CbJ5SVHm5FIxf+YC"
        "waZgy9Djusoyp2sapISu6YjBp7RXKZBZxnC8zGw/4aZ8dCytLLO2vs7W3i7COnS1xtf9zE9z5qnH"
        "+eCP/DjDJomzXFMznc2JDnQxIjaiV8VCl/wv/aEwwbed63rAt6Ft6vR+IZhNZzCWFEtD6skMpUxK"
        "fu6T0oQUab7tHJnJ6GJEBI/SJj0/MVkBtFYpQ4zuf8KO+L/+ulrA+iVNngQOIanhbF1DFChjyPr2"
        "X7+HE/ublujRN6kQLZRySfQRQyTPByitado2/Z7MJGm4T8ioECI+uETilgCCdjYjGIPKC9y8Xjze"
        "BO/Thi3TzYgIs/uf4PTmBEnG3nzWUwwCwQvqdkY5GKCNxtYpv4zg0i2G1Cr13jIY5kitEdqQKYMP"
        "NhkruxZT5NR1jbVdmgvGSNd1eBcxZUHXtgzWV9je3kQtHWe8skrXWayUzG2LF/RzxQW/NtEpFnlI"
        "IopeSNBLzgXMuxm0NW5mscUi9HAh2IAr4aB9YRAQROzzpERKQ+48oW3I80QdkUonaDIJFtt2Ns0D"
        "+75kAoIsKPESoQ1GGQQBv7/B/tYFwqckjIaUa2sUR48zOHEN+pbno0Mgzqawdxk32UXUdWL9SZVo"
        "LRIQGWJU0KqMj84sTxaKj56+SNc13Lx0iM8fL/GSkWF1uks+vcz0/GNszWZEkeZ76JR1FmNqt9L/"
        "c8qxDmk26zt0nuGJeCUQXqD8YlaSbq3pH0U/A+uf3X5OKYSkUHA4E+x88jSzP7ub8mU34A3EQ2MY"
        "aJxPxnd/ehvpYOvyk2xf2mB80zVIrRgUFeND631+XUwKPaM4NDyOD4m8rkRSQHohGK+tImPAecf6"
        "8SMI2QtMIhw6cgQXPD46xuvrEAOdb6miZP+pSwwGI3RRgE43Kdt0IEWC3lqXbBiIFBwZIrWesH5o"
        "nUvnzzPd2cNZx9rhQxxfW6cRgm1n8RKOP+8WRJnj51OUSzNjVQ0gBDSSstQ0tcW50JNkrhyqyqrE"
        "WsV0OkmpKHlGsBGtkhAjWIeUmmowYD6ZJ6tNLxJLz2FIit/oCcGmuCXXJStOLwSx1qVb/NUFXC1g"
        "V5YQvbonQAj9LAycT3ERWiq8dQglD+ZggtQ2IEZib8yNpNaBKTRKamzTIUgSdNHfBJTWGJPo9MEt"
        "QL6k02KQKbtISoTWSZ1nNNLoJIFWCoxEHF6h297j9Ic/iRERGSRIRQSyKOmiJYae8h2aAwVk7M3E"
        "oSdHlEXGbFqjpEpSb2kIMbUbsyyj7br0NQFIfh5CxLt06tQmILEUR8YcqZbYn80QWtKGJCtP4paY"
        "RINR9I28BBOOvn/PAsSe3O+Ch9YSWo/tDeS+NzyH4Hu+pEhm7P5n4EX6vUIm4YofLaNedDOThx5i"
        "Mpsx6QSFUShjiEamGx0qvQ7R01MOolAWDc9IFCoN8fOMSEQ2Lc3Z08yeeZodpchXD5Nfew3F9ddj"
        "bnxBumFOdjH7e6h6Bm3H0/OWC8Jwx9kN7jy/xdKhdV68tsy3nrqG9f1d1ua7xMmE5uld9lwvxZcS"
        "sizhpw4KazIDp8wxmzxlQqJlehdsiExnExrnsVJR5DoduEJPeKffJ1PXtcc0ib7BK8mEZCwl64Wi"
        "nnsuv+0TTN51P1u5ZPRFtzF89Y1Q5Ew/9gRn/vjvkqT82BLF7TcSytSqFkoQvcP1X0zodMsOB5s0"
        "CdZLfy9dkF1k4hOKIBAxJRTbvtWZlKfJT6e0IuxOOP/AU9gA9e4EMyjJTI53Dp0ZYt+W65qO4JIt"
        "JgiomzlKZSwtL9O1c8ZLQ/AtxmQIkzOyU/7oTT9EVq2hpilk0pSS2Dlc09FMa2xdY5sWXQx6BWFq"
        "JSIS8aOZ1XSuI9OJXJNlBqVkarm6ZFtobMNoOGZpecxsNr1iSdE6eUC7Duc6pABlNCGCd1dahrr/"
        "dZ292kaEqwXsWSux01ASFbODYkSM+K5LOCWte1J8+jB6awmLAtMXNiUUSgms67BNA4h+DtV7saTC"
        "9AGQbrFphhSrIHTCNYUeLSONJlp/IFKwwZEphW46Vl73Wk5+4ev42Nf8IMEmsnlqm4B1HdF5bNtR"
        "DAdEQUJXkTYvjcAFyDKDD4HZpEap9NqiAoRM7Yz+tZqyRGqD6yn9XiTDd2ECwvc07dURGM2+b5jJ"
        "liY6RE8XF1GQiTSk9v3tK1E46N3AC1agJjgBTaALif4Q+w0IBEEluKvoY0tUTCo7RbpNEMDEyKyd"
        "cdN3fRdm7TjFXX8PDz/A5kP3MLn4DKFryPMqmUmlQSnRn3ahLx/ICKEHMS/wUFIIhNLIoBEqUdfb"
        "rQ2azcvsf/IuKEo4fAw1HJIfP0W3cpi33/0pHriwz3VH17hxeYVvW1/jFi3Ql8/TPbVD28645CJR"
        "qj5uXhN9ag/iAyIkiG2QsbcbJAWbUwals3SjbNuU1Gsqiutu5fqXfjpquMzlOz5Gd8dH+kBElep1"
        "upakw1Z/85QxoZ2UEJRKs6I9dQbRRfKdlm0ROPP2O1h+8BkYGPbObeLHBWZ9ifLUIbLlAVpppBII"
        "1Qe7Cg7mk8jFbDJJwaUQyN7HFGN41oGkv2X0893Qf/ZkD0d20VFomH78abafuQRZhtIyEeirETlF"
        "/9pSQTZ5RhvS/Nl36ca63+1w8tQJXCjwIXk/Iwo7r6mOrMB4Cak086pgNtujaTx2f07XWGLXgQ+p"
        "aBmFCxEpM7ytUxHWGhs82bAE55EBbN2mDLZwZUZu0MxnU5aWlshykywvMZJlJWVV0bqG4NL7YzJD"
        "URSJXNPP3kPwdN3V9uFiXS1g/Vqo89IcKx2MpBDJkwR01qJNBqR014UxWRVZT63vAyq9xduEQFK5"
        "vvJnO4dUCpMZQrAJFdUPJ6ICJwJZr0gMQkK0Kc4k08l06j1kBishGw+YPLPBAz/7O0lWqyWqb6HF"
        "GJL0Xyls15KLitF4lLxoQiWJvvUo7ykGBRbIigJrHZ6I7gfSSqnUPmwTOkvnGSYzZEWG0jmDQYmf"
        "ThOCyzvGSyMQkpbA3Hb46Ah4JCkm3QmBCgK9aF0B9OZwCemm2X//WEfnPS4kInfshR706bSSpDqT"
        "JPGBEP1Jn0jUmsHeLuff/Bae+5b/ytHjX8m1X2Tp9ibsPP04Fz51JxcfuoeNZ56k2dxCCoeRSYaP"
        "7AtEb7JOxRKSXCdtzEkYkmZ3Qqs0b4vg25bu6cdwQcLjT3G3rnjQ1nzvrTdyvYyY3YvMNjaw0zn7"
        "MqJNidQqEVmiB9KsUIpIJN0So4iJxdm3rqUUaB8wTYN3LXZ9nbVPez4rt38Gh257KUvX34gcriAC"
        "3PKPvoazv/Afmf3hW8kGOv05/W04qTSTiTkIiDIidaT0giUhaaVHKpHifAh4G9h58CLyyBBxdI3s"
        "2Bg5KsjWlzBVjtSpVRdFjyfrb1yBhWk7fcbS+7m4Bl6xPCw6GkEmn6IKPQ2mb9FLwAXL8iRj4yNP"
        "MBgNcTp9neACqQuvsF2XQNiLorlQrcZIUZasrq8kIHVw5IMRMQp2d/aZ+zmh9HzjN/4Ur7/91Xzt"
        "l3wW9rGLZJVOikAhiEYStUyBtjGJqaRSZIMxEpmEUwjmO3uEkFiQ6RaWYV135bNO+t729/dZWlnB"
        "Wk87ndG1LUIpxivLdN6hhURFgYvuwOeYHkBNYXLm+1v/o7a+/63X1QLWr8U8q/8XIAnaZE/biP38"
        "pygKjDGpndVHHkTvaFuLtRZlNHleYHROYxuc9xhtkELg+3gJYsoTkiZlKDXeEn3yS9F365RMrROk"
        "RITkL8lkant1h0Y8///4eh79kbdgUMgiI3YJ2xS8x7uIkikuxLcdokiQ4KwqAWi6jugc5UBT1x6J"
        "ohpW2B4YG2LE+yS1yIocSD6YrrYIEYm6w+Qlbj5DDof4GBisryBipHENEzulcxbTA10RaX4me89X"
        "P8ZiYe2EHtxO+v5xoc+WSjcqLdKMRgqBDCC8BxkWcP4DMLDs5XZ6NGL+sQ9w/vd+i9Wv+ufM9vfR"
        "RcHabS/j5Etfie0appfOcvneT3Lxvju58NCDdPc+hBSWMCiSOOKA3yhZUPPTs7GgkifTeyTikUiV"
        "kSuJD2B8y4rKWLEW9cB9TAh0QqbDUJ6hRdJe+n4jFwfPXw91lck0K2NAx/T6fDunDoKwukJ22+3c"
        "/BmvZPUlr2B86mYo08nd1i1ydxcfAyEvuPZf/hsee+Ae9KMPIoqyR52lrxVCMpIvbsSKFNMxVAqr"
        "k7RfRIHwgJZIH8gLRagkZmUJtVSgRyWySsb7ePBnL14LV25hC9OZiAem+gXz78DYC31duyI7FTES"
        "ZHr9SzEnfOISlx+6mG5One0DL1MuV1GVOOsPAAC263olcVL+DsfDg1lSpjPqSZLBIwRaKOrJjDvP"
        "PcasULjdfcrKsLZcoXKPDJ62MdRWILOcXCd487xpEdGRCclkOk+pD0pjYzq0KSH7zsezi3Z6fSEE"
        "5rM5S0tLTJRCG9OPDRS5lnRNk5TRvkvvqZR4txB+XTUyL9bVAtavGOP/TeEWxcKX0bc+pKQqcowx"
        "SdAhBc7a9IB61w/V02xGScVsNsHHiNYaZy1aGiAkQUSvBpMiJS8bFD5GnPV478iLPA3ZPYBEGAEh"
        "4NqWfFSh5pbH3/IHNOc2wEPXzlCQ2pmkG2QXk+jDW48pBUYbCIGmmUEUmNwwyA3t1CE0zOdzhJQo"
        "k2F6agSkD5pzKQJeqgSOzbOMPMsYDookVtA5K0cOEWJg4mdMXYuNkKERMRyoLUO/iUkBMgSiCEQp"
        "8DbBfIUAvE85ojEQCamwCciIqB4NxOLX9T83hOwpKhy02YZZzsXf+GUGr/hMilM3pSTcbo+pFAht"
        "KA4d57rPP8WNn/PFtNNd2oc+xdZv/Brurr9DjiukTy0fqUTCXvWtUCVIvEPovX9pfhNDCuuU6XyC"
        "Cg7vBU2m0q8JAS9Seg4EQuhnrjG1B+mZij721AUESE3oHE0+QL74ZYxe/mqKV7yS8rpTmHIZb1ta"
        "28DePsJ7opIErfHRopqWuLLM8qs/h8n992DK6lmm8b4wEwgxoqOgCAILWCUolcQRsQF0708KPuI2"
        "55QrOYSOfHmNmGukTLffdPMKB7drIQSqZz8mJajvOwRX2rIH4oXFv/tekNOLTpRIbX3dWA5d1jz8"
        "/gcpB8PEHfWq39ghBo+WkrKsmEymeN9SVCXLq6t0zYysyJFKYlufUsmdJQSPtY6YGaISKFfwybf/"
        "MZ+0HWK3phqPyHVEFxItMpRW0EjqrmF3tk9sWhCgFWiTMR4M2ZvMkFpR5UNsD/l2zvVzcd0X6/Qe"
        "KSnxdUOrJKPxiHnd0LUtbpZajlEENJHlMu87O562TRFKeVb8v7UN/m+3rhawxYrPKmILCnS80i4s"
        "igKjdeKteY8ixYMIpQlCJJJ8TOou51JbK1OiH7omBFWIHtf5g/iUrnPJ7KtVkpPLVPAWEmehelp8"
        "nmNUOs05IRjd/kK6x5+BS3vYpkGoFNfgREeeZSAVtrPJVO0j9WSe5NU+0cWdtayMBoiQ1GJK9GQA"
        "mQbOYkHu8DHN/oSisYkkEKJnmJcI2zIeZUybpDqsVpbwPlATaK1NxTMu6CaBGET6q5d3y5jEK6FX"
        "XwlIr7c/pfrocYRe2NLf0HrSRkoBvnJjjn3TdyHCkAiCVgw2t7j4Mz/NtT/57ylWDqFFgXUNrq17"
        "0kfi5ClTULzydRz7tBfw1Pd8N/KOj1AupfdH9DeJxH1MqbsL8YiIi1tf+pdFDLyIAWc75rMpejDA"
        "O4cXSTPo+5yq1Ek70Lf3NxMB0hMjBC1hNkG++nM5+X0/QlhagqpANoFgO5rdTbxIqb6yKjFZTtbM"
        "abo5mVJ4F+kiyGuuwypNFgOy936FA+Vsoj8gQCPJBGRSkOuAjREvJFqkgxBK0TWBbKNhsLqPOryK"
        "HFU4EQhSXmkZ9i3BZFtIN+NUulJeVgz+oMNx0EruZ2DpWeh/psEStCLOatYmcOk9DxImNaOBwnqJ"
        "9RqlFTs7O0TbYa1lPBqjBVTjJcqywLcNuTZEodjbTAgpFwNiWKLLDHo1n1KKGB1jJObYEbYvbzM7"
        "s0+5tIT1Q6aTKc28QQbIpUR1DqkFmQTnI/vzDpElKf/+3j5ZnqEzg2ttf3NyB+MJIa+8dqkV87ru"
        "RS6Btp0itCaapDZ2XWAy7cjzjNYmEYhSmgNF6dV1tYAtVmIgLvbPmBRyMSkStcmQStHajrZu+htA"
        "+uArKRFagg+91LWX1caAs72SSiuElsT2ClnaOUuW5WRVnnw4QuBFf0aLoIRMRuqYnPnRWmgavFxB"
        "f8FrER+5h71PPZZUV317YiEkSVHmLTFGjE4tj7mbJy9VkBRKspRnbM9aslFJ9AHnPfhI1odeNk2D"
        "UoLWpg1bIlNbUao0Z2jnBOO4uLVH1IZsacy0q5m4mplt6HV8+BjTrIrFjS61Ej0LzBTImL6CUP1p"
        "Pqbfl9Rzop9BgZPp3/vBRl9dFkWt71j1B5EQI2ZY0XziAzz6tQ9TvvjFDG5/BcPn3kZx3fWYtZWU"
        "iNu0WFsTtzvkYJlr3/STPPMt34C8fCZBc3vwcJKa9xlmLGqWPPg2RN/+iiHZHqKzrCyNCDFt64u2"
        "4EH7R4S+kPSJAAuPlkg3vhAiQktmTz3C0vYl8sOHsRt7OJ3aTHIwIDcFeI+7+BS7n/gEux/+APOz"
        "ZzjxQ2/CXH8rMgRkdP37y0HVTSZZevVr387r+7EiQN4HmfoAanGoEBJpNLPLE7Le5hEyhTyykj4n"
        "aYh4pdXat4RBHBT5K4eB9IaJvgm8+I/olU6L2Zmf16zteeZ/+zT1Mxc5dmRABC5c2GMy6SjHFcPR"
        "kK5tyQYlWVFSVAOIInEEgyVGxV5rqSdz0BGRG0SZDmuo1AFBaMLKEj/8A/+e0XUn+Jff9U24M/dR"
        "z1rsrIEQGGlJDBYtA6pMM0UjDRqPdIG6meGdYzgaUtdz4kJFSJ82zeL5uNIyXShO26ZhvDTAi5LW"
        "u3Q7Dulg2VmXxF4hPRPGyIN52tV1tYBdWT70Q+O+L78oImVOliXQrXMuRR3ENGiXcjHYd4Rg04c3"
        "KKKXeNv1Bug0zynLCu988qiIpABzLhCFI4RIUVQki0zCRzlrIVOcvOkmjt90I9nqEk7GFLnx13fx"
        "+J//FbQtK6trNF2bhsBAbV267TmXCN1di6UlRTek0QABAABJREFUep+8WM6ztp7TtlO2tmaU4zEm"
        "12ijU6uQyHw+T7J7oQ9I9EpFjDYInTEsCioaNncaJjMHA0NLYIOO/eBoXIcmEEREHZAxetFLvDJc"
        "j9FBEL0UOZ3cnU/y/igELkT0wjzeD/8D9K3dZB6PIRJi2gqliP05YnGi95gsQ1y+SP3OP2f+p+9k"
        "Y/kQ6sYbqF78Usa3vZTBzc/DHD5EdI52PqE6fi1Hvu7r2fmpH6YqciLJl+NxEFOuV6RXuy1u6uli"
        "1r+u1NcSPrA/2cMdGvWk/QUSS/Q3/IgXqb3mevRRJCUVRwHBBbxRmNOP8th3fhs3/PTPUb3ktciu"
        "w/uO5snH2L/rY9Sf/ATtg/fTnb+EjoF2b5vm8aeonnMbMQrajYvpprGYUREPCn3K/+0Vf1IgY0RJ"
        "MEFilSdXCtklkrsgoJTBA9uXdlnJNRmOKAP50XVcjKi4eCNS+zWG2ItuDnSF9EeRPtUg3ciFPChh"
        "/WFB4OuW0YU59q6LXPzUMyxXQ6Z1YHeyz2zSYEyV2vpVxXh5mSAhdJ75vMa6jqZrGBeScWaoyiXs"
        "wOHqCUSFaCzexxQzBKmgK80Tcc7o4llU4xmtrzI7c4nQOo6uj/HzOa4/cIUoiVEyrTsCnkwKhqZk"
        "2lmctRRFSdM0IFOBCskzwLMFK4u18IG105ZqUOD9HOcidB2+S2Z7H5LZQWUGlMT3lpOr62oBO1hR"
        "pkh0+k1FaU1ZFASSeKPrugMxB5EUWujT0XJRvIQQmDxDK02W5/gIvkshlw5Fpg1B9WRyIek6R9u2"
        "GKOBdLuhi7jJPjd+5kv58u/+Dl7+eW9Aj8Zs0rAbGqz1qJ05T33B6/nIH/wxj//VRym0YeZcSltW"
        "6oDOsPioLFo10XuicHhVoktNntfUTUvTNSglybJUoPI8w1pH2/RDbq3pXCDYhtW1klw4nOvY2G1B"
        "F0AgekcdO2bBE1EHNyVJL+IIsTckxyubaVT9P7t0A17ccmKaGzgh+g9+PyCK8qBR6PuZV+iLW6qB"
        "si8EfUNRSKKLSKUx4ywV8dk+4d67mdxzNzv5b6GOrDF+7u0c/pZvw5y6nnbWUH3W57L9W7+J2ziD"
        "zCqkFOkVpW5oWqJv+fVFKao0szxQpxrNaGj6tnJSL6r+mrOY48W+XRqFTKzK3swO6fStrKQrB1Q7"
        "5zj9776PE//6+3F7u0w+9Nc0D3wKN92g6A8ApZPUEvLXfzYrL/l0mrpjmEnm9z9wIAxcrIUyUMZk"
        "FI+9XF0g0msVkKGIQqNFgthGGfuNOAXc7JzfYalzVESCB3VijagScDl1EQIi+MXQr7919fflIHrh"
        "ShKSENKhUUiBthGxN8VcmtH+7TOc/+RpxoePsDttme/soXPD+tHD5FlOY7uUGOECc9fQdZau69Jn"
        "QGuCUigVyUPD0tKI7WZGbF0Pqk4HClMNiJkhTDt++73vpH7gMdQDp4lFRgzpwNrEQBCaKGQKhgVE"
        "DORG4WP6+buQDkuubxUqrQg20VEWohYpxcHPN30w+5BboLWOMIsM85zd6Q54UGg87uD3e9cR0g/h"
        "f8ie9/+FdbWALVaMSJn68MVgQKYS1qVr6vRQKtnHKnDQQlRKorXC2jSfEkhsa7HYRJCQSUbrrGM+"
        "mx3cMhBJ9osUlEXWS9cjvu1oouXbf+Yn+NLv/jYuiRkfe+oBnnzwLHtNjRSKQTlkNB6zcvspvvJ1"
        "P8bjH/oEH3zTm5k/+DgiM+D8gfk1taT6zbzvuQev2J8GdK5ZXRuzsTMDlWjzs0kHYkae5xjdm1OB"
        "tm1THpo2FLlExRmbe5YuxBQJIx1GSQgWK/rX/uz3dpG87F0/wO8/xM+aH6VJVj9HIvmJOikhplth"
        "6GXRCVYJyEXLTfavURzMVp79dSXpxqO6FnfoKHY0JJx5BuPmSOvILrS4Rx7hYt1w3c/+EnNvqdaO"
        "kN36QvR7nkJmKaJD97NRL+h9bKS2YN/2WryUBd1DK0nTWqQpkCGgenTY4tJG6A3svaghEPrvNV3x"
        "pEgiHx0VuhLkWxe4/IPfnUQ+QpIph2oVfjDCn7yO7NNewNFXvpbh7S/GGYMUntnFM9T3fIJxUaS5"
        "Y39wCqKfGfZU+tiLBaWSKCI6BlyIZFL2Rdelb1ql50opTcCwuzmHBzZY6cDtzhEn1hBLFUEmRWU6"
        "ryTj8mLPTq89vYmRiIwm8QQjxLml254iH9tg76PP0F2cg9TsbFymHI04cvx4UvkWOW3b4Jvkmdzf"
        "3kCVGTrP0NokPyWSNgicEBhbIwwMl0ZM9idoKYlKEITE97f95c+4jc982ev5+7ufZOo9ze4+rvPk"
        "VUGUBUFbhAhEm+JRXJdsLoFkgyirgug8MqZYFGUMUkekByUVLiwK0bNOEiR1bgSElngEQmiGgwGT"
        "/VnvaUuiMOd9wtkEz9UCdmVdLWD9kjiCTy7+LM+YT6bYOs1y0kyrxx/1bQBdFKkXLSTItKtGIfDO"
        "pQ+mSg8eUhKk6IkYKfNL9G0nY5KrPoZAFzw2WH7+v/wmn/6VX8avfuKPuePM/eyHGUEIBBoR0mnP"
        "K8koy7ll9QTXf/bLeN31P8Zf/JPvZeu+JxBVkU6+QvRfKxVeqTR5nhNjZDabsbkrOLq2zMpyxuXt"
        "nXQSVCa1tgK081TIhoMBbS/prYYlK5WibRq2Zh3SFAnZUxToIqcjMg+eQkiUkiwExOrggxt6hZmE"
        "PiI9SkGUCXDsAS81UqYQThdS8fUitR5F7MkMJFl7Egb0FBTSrUwebAr9z0umdp/1DnH0CM//2V9l"
        "/6kzTD/5MfY/9jHs44+gZ3PEzkWi7RLhwxiKU6doERQ63eJc37Ls0bipyB4UI9K0rt9XFiV6HjyY"
        "DNorxtMDpWR/qZRIlEhqS/yVmR4RggiIXikodEYpwEedSObXfhrVa17P0steSn7j8xBLq4gY6eqa"
        "zloGqyUXfu1tZJcvIFbGyH5ukhwHIlkApDi4Ucb+NaleEGOBoMTiGwZUOsQpiTQGgcRLwe6kpnno"
        "PKtbM/KLu2RrS9jDA7qlHKFz0BKtU2v+ynuTDgPBB6JtYWIJezXuwhx1dkLz4EXmFxMaLcsyBgYG"
        "VYmsSmbTGfvTKXXd4NqW5UNrZFWJdQ4hFTF6YtsRlcbpkkZkDE1ERsvSYIgLAoGHvtBZ5+gmuzzn"
        "Fa/gn776C3nwj95BLArquib6gNSK6d4UYwxlZvqECIvIDPN5DT7xCZ1N3ZQYkxrYOsdgPEztW5sO"
        "ayH4xcQ2HU6MSRFFIqVFe+eY1jWjqmBpWbO3uwt9xtniuXj236+uqwXsYHmfPCRFUWKbLkUdFEWK"
        "SghJ5p1m0CL5wLyl7dqD+JVnK6uElKlgeZ9OvjKd9PKiRGuNbSzWdnTRYYwhCkE32eGHf+HnecVX"
        "fjHf9Zc/z+P1eUxpqFSR2jYubfQxgnCWuW35xIUneexDGzz/xS/lC97yI/zZV/0fNPszdJFOg0Km"
        "dqV3Dtt2TPf3exQWdPOWLTXn8PoKq23LbF6nVkhM7T6kQhrJ9u4W0QayIuPIUobCsjnpKEbLdNbR"
        "NS1ZVZCh0SLDOovplVaLc2LXj+ul1MRorwyh+xagQKTNVAqEEqCS/K8LaZNNTNYFrSE+a4YWDg4U"
        "9Bu9RNPfOZOhtf91+SCjvvdONt73Po5//bcweslLOfK130p79jT1PZ8gu+YU5DmiTidripJOghS+"
        "3+x7Nd2BXL+nc8QFGsunA4wIvWJRYJRmPpuxLq7MhtL3/v9sI15ZgcV8KiZiRe8bBA7gx3Z/zvqX"
        "/mMO/fNvZ761jUcQp7tJMBMM47UV9j/8Xvb/6G0MR0USGInF1xWEXjSyeF3RpwLac06QKJRMB4cD"
        "s53oKRtaIQrTS9gNwmka67lwbodya8JoeJlybUy+NiIulbRlhq0KkOm5Ct7hvEfaiJs0MGkopxF2"
        "LeFyS9jvULri2HVLdPMaQiB0ab4brKWuG+rphMJolJE421GUJd3ObrrVut48r5PMfuIEbdQoLERP"
        "OV5mXk/ARZRWxEKDgnPPPMlvv+vtnP3UvciuZlSUFEuCZl5TDUfM53Pa+T7DwRCtFM08JSi7Nu0V"
        "ziZfaDOb94coQb0/oxxWhD6NWWkFQqQbrA/EkEDZAVLWHRGiZzrZp6oqVleX2d7eufJZEhKlDVpr"
        "mnr2P2zv+995XS1gByumbB4lcfU8za36zUVKgejp84vNydoExg09DkfKZ8m6YzgIvdTG4EMSUMQY"
        "U+GyHUppTJZEAvVki5e+7jV8znd/Hd/5F7/IE/MNBtUwFbbdGjY2YLdlah1mfUh2ZBlR5kgFu3tb"
        "PPTxj/OqN3wer/i+b+K9b/xJfFWmD0166vuWV0gn6N5EqojMJnts4ziyuszqqEom6QBdjEStEEox"
        "Go8wMTLOIqUW7NeWfDhidXWVznY4Z7E6UrpAKQzRBaxIwoq06cV+hB978UUSYATSzUiqJDtftAIT"
        "2FiBiEyjTTMmUhtR9lQUBKgYD4zAxPRnEcH3rauFViIuvm5QVCrj0m/8IqMXvwRO3YR0HebU9eTP"
        "eS7etnRNm3xeMSDbGtO32Yik/15I5fvXdhDtIns9XYwHBI0YAt5FrEtZUYtyHhZXL/pWZN/Ciot5"
        "HunnEw9u+4lvGWRMNzQfyQcFl37jFxHHTzL8jFdhpzUqy8iKAqEVs795L+d//N9ReYuQhiAC0adi"
        "m6j+qTCqEDE+0E+5SFAXiQ0CFennNzLNapREaJGeiyzrxSySIH2Pf1LMHcy3a/Ruiz6zg6kyQpHh"
        "M43Ic4SEYnWZpfGYyYNnkds1YuLpaguhjxsqDd4F6vmM4APTyRQZAj5YRmPF2tKYLjdgGzqfDMOd"
        "dRB8n+Id8dYigyA0+8SqwhpDjBpPi0EyXl5F+UDTNvhcwU0n2PEN737LryIvbWNEpLYBHQNlluHb"
        "lsGwYrbv2N/eYVBWSYkbPNpInIV53ZEPM0yW4TtL3vMzUYl+I206+DZdixAxoajoDw1iIXoB6xJM"
        "oG0blpeWGI1H7O/tI6VCZQUQsfYqzHexrlq6+yWlxGQZne36U3WaQyi4Mq+QffRHCJgsI8vLJLGX"
        "C1pDOGgfSq2SAZYrPqfoXUpV1SplBYWIRmDGI77w+76F33jg/Ty4c5ZhluNjoD29SfzgI7S/9TEm"
        "v/1RDl1W6A8+wex3PkQ8czlBbPOMzf0d7vrUXax/yWey9txT+Mkc6NVVYXHaF0nO3xfalO4smM5q"
        "GmWYiYyZMPisIBsukVdLqGzIcDRmdZARupp5a3nm/Abb27tMd/fY392ji4LdjRm675IJkUgEgV5N"
        "J3xqFaqIlQtZPT3kNxX72Bf4ZAVQCWIcrwg1hAQh+wGYCEjVD23qKYQOGSUypOtCODBZLcQKvSIx"
        "enyWYTY2OPvrv0qhFSEKwqzF7+zCbIaOMSGvrMM++hgYhYgKS5LlJ4J+P7ILqVh5BF4I/KLT1ssS"
        "gw901mGDJ3jXU9ZT4JyEfk7Yq9RE/xeL5ip9EUu3lgVsOPRG4aAV5e4mT//oDzD71CfJD68S/Zzp"
        "xz7IhR/6V5z/we+k2t9EZKmlhk8qwigjUnhkV6NtgxOGJsswIfnBFgbtKJIqcsH8BJGoM0qCTLiz"
        "rCiRRQaFgkohCoksNXJQ4TJDE2Ays8x3G9q9mlE+Yjxc5kWf+wa+8Ju+hfjMlObpXZrNKfW8PVAl"
        "NtOava1tNi9dThSbvEBpQ2c9tmsxWqPLIWowhLIkSknbNUilcJ1N32c/b4zBE22HSicbZBB4a5nM"
        "a7oqh+URYZzzOV/9ZbzrB36a5z7vVoJz2P2G+f6M3f0JdVeTIWk2d1BSk5Ul+/MZosgolkYUZUlR"
        "lYzGI4iC5dVVhuMxeaYpihxvLUoKXNfS1HMUAhlSECdK49oO17QE24IPCXggUqdld3cPBAxG6TDr"
        "pcRGj49XC9hiXb2B9UvojNj3pm0/s9EoIqE3+0rwiWkYdXrAvHdIqZIgI0oinrwoE8oHiEqm3nyk"
        "l6X38zPVzzFCILqaoy9/LvvPP85f3/V+BlWJF5Hu0h7hbx6i/chjGFWgTUG+tEr95AUm77sbNWsx"
        "X/ta7KERJs84c+YMxdEjrL/mNrbufwwpy9Rfj4mmobQmquQViz7grDvgN7rOIcoqmTWFwCCRQaJE"
        "S+lbNjcuMRovc3ZrHysUudZc3NhgtLLU30Y9Td0xcXVvBr+CFjp4f/vkLwRp7gVo77G9DB76G4lR"
        "CJN+T+0CFJqFJCTNhATCO3w1wN/8HNpHnyBvG/I8T4rFdB0ghiSkWHz1KJJSshxX1B98N5f/7I84"
        "8jVfB3VN089NiJFibZm9d/0ps4//LdWgTFDlXgKd6BkLRV8yU0Pv2YoSJ0GFcIAfk1ricBB1Oin2"
        "vcewELKIxfcX+stnHx1Dzy3po+NlTH9+RCzAjPjRmOH+ec7+8Pew+vrPZ3LPXYSH7iNzc4aDJZzJ"
        "WPAOBQJjPfVkglIZ7uS1uN1tqttfij66zu7v/S7ZaBnvun52GBE+IBTYRTyQlqAV0UAwAZFJiJKg"
        "UuZZiiEiDdl8akUiQBqdZpiDHGk0zmRc2t2j3d6DEDB5QZalZIbNzY1EBpGazBjatqUYDGm6Di0N"
        "s8ZjxoKms9g2ea5m8xkyz4jCpO/fWWRm/m8yB9vOwXuiTAcSF1qmpUGNl5HL8FkvfiknB0ts1xOE"
        "SockEQRISdO2aAzDomLeNoTcMF5eZjKZICJURUFnO9rJjLzM6Zqarmuop3OU1ikEtioTL7UwxBho"
        "Zw3RW/KiSMpN2as3Fx0fbQg29S329yYsLS9RVTmzpk6tUa0J/moRg6sF7GAJpXDeEboUSJcAvBak"
        "7LFK6fSmjEZpie06RJ+mHPoTbIpp92R5nniDsABy9zObJLWXUuF9OoXN9zY4cuuNPBNmtE2DyZIi"
        "MJzZwd1zhunGLirLUYfX2ZtO2XvmPOQD9u58itXnX4P47BcStSLMLBvbGyy/+CakySirKkW4CEnb"
        "trRdl1Rn3qNkCsVLlGuo65qlpRLTOeZNgvBqDeu5pdnZZTAaMLPQRI0cZuhhhRQDVFUynU4RuWCz"
        "meBti0wZgr24MEnnZS92UCTKOz1nMfmQwAaPMT1wVidoKlIz98nMTAigZG/wFmAt3amjXPfTv0p7"
        "9jRnfuan0I8+iA0O23kKDWo0SoxEpekBF2gSV7LKYPeXf4L2gXsYvuglDF7wIvTxa9BCsPu+d3P2"
        "P76JYXR4cqLwqSAuIMSR5OdKU5kDL1pctILEQvoZaNoWVRXIHp+V/v9kel+k8l5hUaRDzkGqL+mh"
        "EaIv/TJJ7UM/KyR4dDYi27xA/d9+HZNnyKJAUvYt64AMFoQG27E/XuXQt347l//8z1n9/C/gwof+"
        "FqkrivE6woceXC0QMinnJKmYLlq2aAlGg+79SFomYdGBNYL0c/U9FozeWqBSBpyoUmzJyvI6soPR"
        "6iphWjOr5+zt7DIYDpAiteW8d6ggcE1HOUgjQNvPmfanU4ajZTb29ri8tUNRlVRlQcg03lm6rsY6"
        "Bz7Bs5G9Wbz3sgWffp7GW2TwhGnDz/3hf+e3/vIdbN11P0ujMZPpFkIL8Km9O29qVJ4CS9vWEgOs"
        "jMbs7e3hQvozi0HFoKjY2t6iHFSYssR1FoXAhYAsc0yeM5vupZ+5T7/P9IU6POv+rnWOMEWy6gRP"
        "UzeURU5lIk3Xpd741QVcLWAHK9MaZzuECGiZ4RE9hUH06b69sk9JbNummVgUCY2z2ISExLYNeZYn"
        "BWIvXV5Iw+EKiSOGwGw6gRgISwMev/AMLiSvUJg1uL0atzNLxS54TFVw/Hk3sf/BO0Epom3pHjlP"
        "9toX4FWkVYH59jbjQ2OKwyuIKJnOaoLzZMakTKF+zOSdQxcZMko8DtslBVfjHIqI72pGJnBkWDAx"
        "Ix7fcOzYiBoMcNHhpILM0OUZg0PL7J4/x/belBVpWHBvF/EYhDS6SYzitLEpRPLQRYWK4GIPRqYn"
        "b2SKaBSNUEQp+9/bw2X7gqGLAZc+9H527vx7rvuO7+CJ7/xO1r/q61j5B1/K+f/6G/DBd6FHQ7r9"
        "/RSiOEqePhEjSEPZtth3vI3L7/gD7PI6xakbiDHgH7qfZTfDZTk++h6F1QtD+gPIgZ4u9G1mqfB4"
        "Qow4ATpGslywvL4CoUMpnxJ2Zc85FM+KgBGL9+tKerQQqYDIkG6fkaS0PFCP9LMsRASTo5fzdLuN"
        "jkhKD48h0AyOoLp9XNOy8s3fiV9aIdo5Sg659o3fx+jwIc79/m8hdOifX4HslZxJnKRwSiGiRRpP"
        "1IKoNFLniEwjVEhHELG4cUfw7qBAI5NqERHJqwKfZSyvrTE/s8lkdxfXONq2IwZB1/okcOq6JDwK"
        "kmAdvrVkRUY7r0FAO28ZjALl8ggXPZ23zDemSCnRWUZVVZhxRRc6AimWJ4g001VCIKwltB1SCax2"
        "vPwLPo9ifZkP/+7bKGub8vm8O1DTxAA+OKbNHGk0MkREG2mCZ7SyzN7Fy+AC6ydPsHlpk4ig7Sx5"
        "XqQui/fQteSZoZ7VZFnBvHVIBN46sqJAuRSdlH60VwhAMUS8d1hn8RGGoxFRarq6IQFDr66rBaxf"
        "bd1CjCgtEUaS5xXOepxPw50IjAZDatcCqX0ohGIRfwhXFGU++H5Y39+46KnrUSIwOOfRxqQ8Jwfz"
        "esZkb6c/WQesjKiVitYnIbpUiu7SJg/82tuxm1uJGdgJVMiQWcnMNwQl8E3HxEVcXyDL4QDbJaho"
        "PiiT4EQlErpCUGV5ApoKEBjqqGgJZFIzb+dMmo7Tszl7rqCoBun0FwNdroiHB4xPnaSta2669TV8"
        "7Ru+jHfFMwSj0LE/Ty48b/FKoOXCjkBIeVcxBFRM77CIERtT3hXBY7sOYmqDLhRyvfc3vSZbs/db"
        "v0vzmtdTfP4XcujLvpyn3v0XnPjnX8+lyxeZ3f1x5KtfhfOCeM9djCpN6x1GGdAaMxiQE7DzLew9"
        "59FSMshLYl4ie89WXFgl/n+thbKPvrjEeABf1wimsxm+TKzMKOipIfHAw3aQgRV7tNbBQWfx51+5"
        "nx1AjBfP2cIm4SICS113uM6RiYysFEx1wXN/8Zc4+59/nvbjd7D2yldy8d3vw2/uIwoI55/k4kP3"
        "o6oS5QuIC0J9L3oRfeyKS9+X7QuRkIaoE6sxqiw92WqBJ4EY+wghmb4/VHqm8/GImYRJDvPdPWZb"
        "u4wOreOtwxOwzpLnFQvUiSDNCa3tqMoxnWyRRuBCR9M0ZKZEZlNc69FVQXSWrpnT1jNUXjBYXaEa"
        "jZFdiwa6mFBtRqdDlssywijjV7/rB5hrwWf/xXtQ2xeZ70+RuUHYQOhs75WLWBJLMnpHKQzYiJs3"
        "LK+s0DlHPZ8T8WSFSRipzFApRXAONGR5RiYjUoIZL+G9o5nXB5l7tmkJ/awzGc9j8sZ5hzAKrwWT"
        "tqMwGuMVvv7/c8P7/8i6WsD6tVCEeRdwtGjhKasBoUkkaKUNnXd9cUozHSklwbsDtd/i77JPyrUu"
        "EcpTIUs3NCUFvsdW6SIjWIVvWwghKad8RFQF5vYb4Poj7N//DCjJyRfcysqhde47c4F8aUTjPEde"
        "/kKmx45gTz+FloIuOPbPbeCmNQ6JKMqEUhIpyiUGnxiD3uNssgEIBPlgmGZ+WYboTbIrRcFERC7N"
        "C0xVsGf3YHkI4yXyQyv88Ld8J1/6itfzg3/837n/7/+OYSsYVyWZ0njbLPazJNjgShp09BGCQEZB"
        "CI4YFa33iS7feJbrCS8ewItfdJJXO0G9XR+wJeNBM9bjQ0d+862U//gfM7z2Wib3rjB95D72fvSn"
        "0DuXqD7vc5hmOc//qZ+n29vh3NvfxuRtv4W47lrqzW2y6QQzKlFOoXVGHGTEGHGxV/HL1AZMxbN3"
        "r/XzqwQp7kknsRd4qAWnMRUxZQNVTLd0QfrZLlo/sSdQLGaiCWpMEtqkqkiIqfDHvvgLwC/sCZE0"
        "I5vM06EkK5CveB0n/tFXEtyM8z/yo2RHr6XODcULX0b9gQ/y6L/7Qa7/vh9EtRPaWc3sAx9ESY84"
        "chylAjZ2xJ7ZJxd/ix2fvqpYJmdbCy55y55xND3YWCmDkCHdLHtRSjKj91xLpRJmK3jGy2P22gk7"
        "qqPZ3iZaj/cBnWVJUdq3iU2WpVtOFDgrcZ1HSo3UGpliCnBthzIFg2rIfr/xyyyjKBPX09qGZrpP"
        "xEEMZKYg1xlOCzrfgRHEQU6oMt7857/PmceeJpzZREtDWZQ4l9BwKsvwwqXDls77Q4Ohdh1ZFITJ"
        "jOHRI2Ra0c5mLK0sp88Z4J1HK03rHK5uUEiKvGL78mUQgbIaIKWg7uX43vs0N1Wyt4ekQ5rofXch"
        "QLAtbZviha6utK6qEPsVZToF+z7vKVhLM59SDYcopYkh0rkOKSRZUVAUSdIaezTE4mYQETR1kwIW"
        "+/lYOnFLnLV07ZyumdO1NTE6BIr5+S10P3eILrJiKvR1J7nme/4JUkdiVzNYWqEoKmRuaCa7HLr+"
        "Gt7wzf+CKE1SpymJC57u8XPExvXm3TRPcL0PrJ032HkNbjHX6TtRCoSJOOkQEkZVpFo2PNm0tFXJ"
        "fD7npte8kv/6++/gi3/wB/DespYVvP9TH+WBB+/m9N138ytv+RmUUkDEi3RqD72kfSELjwh09FgC"
        "e3gmtsG2E26up3zl3i4/oxx/UHj+89GC7ziluK7omHeWTEgiBhscPlpiniHOnGZ+/33c8j0/wMZH"
        "/4bd9/4p2doR5POP4y9eQh06zurrX8sTv/wfuffrvorjn/eF1IePcfw7v5+b3/YXyM/8POJkRq1h"
        "vrNPaJqDn6eXAru4+8gkqZAxPGv2kG4r4kBi3899YkSHNJ+KMc0bW+9TtlmvQhTEnszRtzNjMnMv"
        "WoOJB7gIVU3KQE8kINGzGcIFovB0WYH5kq9Gf/FXstc6Tnz1V3Pxk3ehx6uYV3w6vPC5TC7vM3rJ"
        "S3HHDjE+cQ3z7U3s008z/8THUc2M9pN3M33fe1BFhrAWlCMXis5HnmwCZ0PH9ZXgc8cZX1VmfLuA"
        "r41zXt/u8Nx2iokdDnAafKZgUCJGFQwK5KBIpvpBgRpXlKOKNgefSbrpjHw0BAHWO1wMB35LY0zq"
        "PBuRoLl4OmuRSqckB5ESE3zwKJVRDCrKwYCyKOnajs6lrLpqNKLpWqwP1E1DPZvgugZdZKiVAerG"
        "Q9zyulfz3/70D3j/n/wJtI69yewA4JvibGTvh8z623E6cCijCQKst8z2Z3Szhsn2PrPplL2dXfZ3"
        "dpnu7tLVNc1shp3P6abzxJvsbTWz6QQlJcqolGt2ELcSD3ynQggwBh8EsQ2p/ekcIV7dthfr6g2s"
        "X0prhEq5XCLSJyODs5Y8y2jqmtwktZSzDh9cahMubl4HRmZPnme44Ps5QjJJh5huXvhkdI3WY12T"
        "5LL3PcH6+ZfCckJBWWu5rjOsf/areOFv/Azv/ZGf5dE7/o6QZyjhWTqyxit+6l8zOzJm84GzSS4t"
        "I2LSEO8/R/Q+DeZ1UrQ55+k6n7ozMsnbUQJkoopbCVHBysoIQWRtWWFXKl79eV/KGeu476/+hrUb"
        "n4MfFjz1ibvhmYv82Jt+EFNmFA5OZWNmZ85yYfsCrYhEL1LSb69nCL0twftA7QPrruVFreMlreMN"
        "dc0LQsMhNyWPe8wGmrZumQrBYKlga+h5bKPlSCUppcD4lNSbz2Zs/uKPc/HNP0cRHYOmYeOvP8Bz"
        "3/JWyuUlzrz1raAURmeI+59m9ugDVLe9CDtreOK//Bo3fPWX8uRDD3Pd138drIw5++Zfobx0gThQ"
        "iLZBCtPPbzhoFRJjIruL9Pr0AZg43cJkfxMXojdoS5nag84TFxxEkrE9HR3jgUq0f4hIjCoWV/kE"
        "Nw7QTHbw11yDsC3q4hZH3vRDuKMnKZbG7D72IPbyFrN3vJXtYGFlmfVPfxUxWjAF6tNeiLn2JPVH"
        "P8zuh99HFT1OSkIhyTpPFJoWx5lp4IGm4YL36Epw83rGeiXRRDLlkQg+LUSim+BdxyR0PK4zHpIV"
        "j5nIM0EQsxxyk+gxSoESlGWOHg4IckRRjdk8u0Gwjq5N7fgYQkp1kBKlJU3XEmxHlqXWtVKSvFrC"
        "mgyjBNYloZSRkun+FtZairyAHvdWjCqapsPVAaeTgicSkRrymOGWDD/yHd/Dt7/0s3n5zhs58+Qm"
        "smvxPuC6DpxLP8OmBeuSdSDTiBCxdd8t6SNk5k3NUlngvEN6jdam/7x7nHOUZcV87um8o3Mu3baa"
        "OdEo6qYhzwuU1hAjbd2hEMkzKnrPnRSYKBGFRkR9MJa4utK6WsD6ZZsWKWU6FclesiwlddtQ5gVC"
        "SZxzOGuTt6ZXoGltiIsTuRQ9scOjeuWiALKyYD6tU6mTqdGygCqqPMPsdszvehz5uc8n+kDdNcwv"
        "XuDU8CTHvuQNmFuPsf/QaaopDI8fJX/RjTwpW9798b/Cd3MoNAioTu+w9+Bp0Gkg3NZzpNZonSU+"
        "nEoGYdHLy2WWI/KSKAM7XY1YGTCSjjAUHHrJy/mV7/4P/Nh73sZ9734/d73/g9zxV++BS9tUSoN2"
        "5K0gusBeY2mmU/L9XexQYmrQQhIUCJ/oFZ3zHA6eb66GfPEUbnBTxk0NXUO0jhZBWwzR2pJlFWY6"
        "x5qGnVbz1+f2ubztuCbLuL0quWkIpVGsZis0Ps3SyIbM3vlWLu3sUB5ao3nH76Nueh7Hv+ffsr85"
        "YemFL2XzAx+kXB9z7DWfhVlawwxywvKIaWe57nv/D879h5/E7J2lO3EzcW+PbDZPqkHboLTBCYmM"
        "i5CQeHAqh15dGEEJRVwAiEl4rLCgdSx+fYx9eGOanwY8Spik1oyRICN2d4KNAT0YMq895T/5Fo5/"
        "07dhLz7BI9/xL1g3OU/+6R9x3cteRvDQyoC48YUs3/ZCzv/le5AeHn7jN7B06gaytuHi+95DVIJ8"
        "uIzVEhMi2gUutIJ75w1PtS2zTHJsXfHK1YJjI0WpI0KJlAknUyK2E5EsQq4ihZnwBiuwbptpdpgH"
        "brmFn542PFbPEJnBSAVasrq6hhmUSFVRMWD3sdO44BHWEZxPsnEhU2CoSlvS4cPHqfKK6d6EpqkT"
        "YMB6mr0JtqfHr60fYjheYn93F+c9OjMQNTrP8POGrCrTYa0njqiqTBSSQ2tsYPmdj76fC/c/QqYM"
        "Qriki5CJzCEjeNI8yjuLCB6lFEr1uXZ+ka4eaJs5w+GItm2gP6DookBLTVEWEB3OedqmoSwKxJ5M"
        "+DEpaNuGQshEAGrbdBvLczQRpSHXCSTdtC6FnRL71IirC64WsIMVY5p1CS8IMvXwVUraIvSyZOcc"
        "QglkkMSokCoho5Qy+JCKm1KJJBBjSJlEQuKjx1vLIk7DmCzNwWLEmBzrPO37PsnSy27ALuXoAE/O"
        "92kf+wQvme8wWjvEqS/8HFaqVfZnM57ZvcSDj9/Nxt5ldJ7TqUjeeeQ9T9Nt7yN7eCt9G0+o1LoI"
        "Jp1wyVQia4c0T8J7jrzipXzLt30XH7jzwzzyp7/D5P6H+Yr/9P3c/d4PMphGCA1iZ5tgW+Yx0Gzv"
        "s2M0o/EYMpXQPBOLWTZoIITEzxBRYEm31m+Zw7/1BikMNmbUfj/NfaRG6gRHhhwlAsOyom4kR1c7"
        "/tmrD/PQxRl3nZ3x1t09BruS5+Q5L6gKjpWOkRL42DLMK+z738nUCwZLQ+yj93L5936b573xXzK9"
        "7x7ah+7HRUEcDbFPn6N79FNIXbL5pn+D+Zpv5NAXfBFn3/LzfNof/zobf/wnTP7zz6IOHcKdPIU6"
        "c4FMemR0eK2SsrFHSaX+aMpJU0JipUf2aQB+IfCgL3LpYUuyaSHQCBSBEB0qZlg65jPB6Gu/FX3t"
        "Mbb/0y9gXngLq5/zWdz1T7+EW3/ghzGf/lrayxu8+N/+eyYf+yCzB++jPHk9t/zkT7Lx334Td9fH"
        "uPDUwxzWBfbsWYIPFGvL6Ag+BLbmkgfmNU/NLftZ5Miy5uWHxpwcSVZN7D1cEWUkSuvez6RAKkSw"
        "iNihFJiswKweojp8PYPrnstnjMbc8fBjPGobdJ6jpCRowdp4iSZa/HjAZHvOzmNPpWdfacygIisq"
        "pMpQIWCMwiiF947NrUs00zmu7ZKnrmtSwKwUzCe76TYTBdpkpG6bTkrRKNOBc9EI9hBNjgA6A7e+"
        "+tX89w+9i+l7Poa8PIWmQ7iAyEzqUHSC0LYEt/AypoLlXIJ6k/fqUOuS6rjMyLOyT24XtF0C/rZd"
        "m27uIWC7FuE91aBEF2UfRJtu8PV0hlCG4dIS0dfofp4ancd2jsYFnEtCMEmCYl9daV0tYAerD/kj"
        "DZ0JLj2QKrU0jDaYqkqtguDTttOrDlN8uCN4i9ZJQt+2FoHAlDnOOhatxkReSKe7qhqgsow2WsLF"
        "HeLfPUz2D19CG1u0kpy2u5x74hMcurDE8mCZlsh2u8/mfB+rJEVuCCJiBIzO7DC581Gi0EQpUDpD"
        "ao0yGVIoPDFFvQwy2gx8nnPk9uczUDnPfOIubr7tRRw6dIzNs+epplPM7oSH7jvHus+YzS3tfNKr"
        "CRUKjW3mNLMGESX5sET6yGC3pbx+iU4kT7F1oe+UBYIOXHPhaaaTjnDsENX6Gma8Rmh2UZMd/MyS"
        "i0jIIHYk5VapWRVLjPOGI+PAZ15n2JoqHtvueGSz5p2b+8RNx8ky57Yi45rKM1paRhOxHlQxxn7o"
        "L3jqox9A4hlFw+yOj3D+43dy07/4VrJDR9AIGI2xu7tUN1+Deu7zmM/m6ONHaIRn9TWfx7Vv/F52"
        "/vrP2f6Fn0OO1yhmU3CWIFLUjET0/umQFKC9x6vtWihylIhYEfDxisE3TbUUnbU09Zw4GKDdBNE4"
        "xt/x3QxvfwlitEL42n8GEXbf9Sfkf38fszOPId0cMzDc/eM/yo1veD3LN9zMxtt+h27rEt29d1Jm"
        "Jfb8RYLOkVkDUTKv4cG64bF5YDN0DIeCm2/K+LSVjLWhouwFIgvTnlQp8VhovdB/ImWL0BK9ei3V"
        "sWvRp25ExJLZxbNc+uTfMrASMVyCXBGNJChFUIGq1GzaOcMjpzA7NUpojlx3HVEphLO4rqOb7jEc"
        "jrC2ZW9/j851iCDJdJYsKYA2BhETmNo5i2tadKFxSjDZ3SPLMkxmKIZDpDYpPkcEggSVG6yG13/F"
        "l/HWN/57vuY//wR/M2uRTYtvmvS1BhnkOSoPiLJI4F5nid6nXLM+DkWEgNYmUe1DxBQVe5ubdHVL"
        "VVVX2IhC0HUdxvRp58HR1g35sKKzLaoXbZgi5e4VRqGzium8Znc6J6KSoVqo1FIkFS6lM5xt/qft"
        "jP8rr6sFrF9K6T7gTvQKrOSlCTEJMVrXkZcjqrJkf2ebGNNAOcsLvLdIJVBC4VyLc13ygcQspak+"
        "SxwdYiR26UFs2hbZ2CQgCYHdP/84q7dfB9csE62nkgqXRS7YHZ7Z3UpAWwQq08kUHDxaSrJ9C3c9"
        "Q3N5n8GhIwgZUqilAB8jVkWESh/0bmSQN1/Dieuv5yP/7pf4wMVH+f5f+zne+3tv411/9A6y8+d4"
        "1WHDpg0MKZM0eWeL4BIOKUXE5L0SDmybstIIkfzcDisvP87pYCnoIzUAfERHSTPfY/7YQ8yezNkb"
        "DxldewPVqevh6K0I57E7Z1HzTVScpqwwn9q4qpRkrcZbGI8czzlU8Lobh1yaNTx4qeZTZ1v+bGsK"
        "e3BCG144zLllkFFKTzEYEILEI/EBdv7g9xgouPzHbyVmhs7WPOdnfpPy6Jgn3/RDHP7cf4itHerY"
        "NZjlo5hDy2x+8u/Zfv/7ieOSI9/5r9l+8y9TSqDI4fxZpEqEhShjb3gOSBkpcoNf+MYWAo3+RqYi"
        "xK4jnLyOw9/wbYxe/FIu/uFb2XnXuzj60pfw6Dd/I/rGWzjyT7+OsLOTNsE3vIjhc1/E+f/+WzQn"
        "r6F8/F4u3v0RsiCYvv/dCC0w1RAXFGQwDY6nd+HBac352JEPFDedMrxmfYlrhpKhUmgdMcok1p5M"
        "eWyBlE0WpcIHm9qHw1XKE6fQh48hRuu0O5vUjzxMff5pmtkEESRyaYkgByAz0BGf4IoYrZjVc46t"
        "nCC7bxdlHV3omE1n2Pksjf76lOi8LBJ8OcuQUaUkAOHTwRFJ03QoHfDW4oqWQZURi5KZmNC1LV3b"
        "UC2voLShdS6NErUmmox4bJnuhpN84JlHOHv/w+QmRxUOR6QUhlyn5HUXWqKC6EGYHGn6LSEkVWoQ"
        "ibnomobJvCavAsOlZfbcFtZ1ZFmOd3OkVD2YRKDzPLWHQyCrNFmRUeYZmUmFNkbH3u4+LsBgaYlq"
        "nFHP5+kWuMjKI9lO/NVE5oN1tYAtluiRUNBTfmRPSg9olSgIbT1DK8F4eQlrO5q6A5FgncF5lNBI"
        "Y3DOJgNyFPiuJS9LHBZvLWiJQvUmTYdXCZYqpcbvd7Tv/RT5N3w2nQQIiAiZVBipCVL0+UO990hF"
        "8JFqo6b+5FnMaIw06eTshMR5S2YUoiqwRIbXHecr/8U3Ut9ykg/80Tv4lXe+lb+99062/uqjFLOG"
        "qqhYxqNjZDa31F2GdBHfdQckdKwnqHDQFnN1jck1uY6Ex57hJK/gtE9btYiR6PvcqdZiUSAMLljc"
        "zjZ2Z5vtRx5ALS0zuvEW8sNHyE7cSJzv4KYbiM2LyHqGaTWhVLgyvd7gA1nbcjIzHBtVvPLknIu1"
        "56GtyINnG/5qa86792quKw0vzgtuqAQDLbDKMYwKKyXdPZ8gV4YLv/QfGbzs01F7u7R33cXg67+J"
        "vSef5PDtt7H/qs/k3G++hZt+4T8jXnwbl+79OOXKUfbrGdlnvYHRqWuZ/tx/QK2t9CrE/tkBVE9e"
        "tyEiTEAH2fu6+19kFHY6YfzK15KtrPDAz72J53zDtzDd28Q+cxH3xCZr/+B5xMkOl//sT3j+r7yZ"
        "5c9+A+ff/AtUe9vs/PEfIKNAe0+rQS0PUMAkwMXO8cTWlKdaT8wCJ9c1n3d8xHNWM8Z5jhR98rKS"
        "aA1KJ3uHIkJwCOGT/L0okOs3oo5ch1pap5tPaC5vM7v3buz+bhKtSIHUBcF7rLcpr0oLkAIvYWgy"
        "CqVxQnJq9QRnP/ER9s+cRS4tU5YVVicxROJ0qpQD11q0NuSZRmggSDwBqU1qixOICup2TuEH+BAo"
        "xwOaukZKhXUteZVjo0cYTRc86tojHPusV3Dn393BXW9/J/LCFtSWtunw8wZTKKJtCJ1lNtlLto4Y"
        "02cTidY9fSVEHEllqpUmOGjmNcPxEqO1ZWbTKdpk6YBDikGKEpQwKClxPqClQGtFdI7JfErXNoQo"
        "0CYHKZlPpxR5wWi0RNc1zGezdAvuSTBX15V1tYD1S6qCiCdG33svExVc0EeYEADLbLqP1ppyNKIy"
        "GW3TobTBtw4bLcrkmLyk6Sxa6STB71VTtUttSS96QsHC6KwUWVXihGP/Iw9x5KU3k992ksa5BInt"
        "fTaLwMdAiroopWTFVFSnz7N1dgunJNE1FNUyZlDQzfZpDXB4BPs1t774Nv7VF30F3/dLP82l93yY"
        "n3vfR6FtkNv7dNbjpzOW1zOaJqCCJjqHMTnrR4+yv71NN5uTFSXBOkLTYHLJ2sqYTMFsvsP2gw9x"
        "e1OgZYbyFhGS5wzrCK2lCSHBdkNMVAStiW1HuHCOvUtn0eMVZkeOMrrhJrK1a5CHn4Of7xM3LiF2"
        "n0G2KTnaO4dUyfOjPehcMSharh06XnMiZ6uJPLnZ8qkLDX+ytU+2HTiZF9xSaa4bKAZKUJQVNgTM"
        "/oT2L96JQTBYGnHxF3+O9q67mP/DL2PwnOew/MrX8+R73sXNX/XP2Pr4JxAicMsv/neEkUw+/D4y"
        "oXoF/JWdZQHNCCFBjQP08GT6QK6+FSUEzjmmn7qD7i/fSfcFX0l37hKjf/JCDv3YD3PodZ/JMz/7"
        "02SPP8bD3/YNYB1iYwNR5Ogg6FREZposRi7WkftmlnunU3a05OR6yWuPBJ63KlnKDQqJ1AqVKYxR"
        "aCV65V9EqYheUFOGA9TqCvrwKRiu4pVmcuki9aMfIuztYawjCocWGuQCnOvT3TJGbA8shqTUHJqC"
        "2jtiVrIcNHc//DiD4ycIUpOPKlSVJwFVBNHnY1XVoA/Y7BmSaLTOKbKS6LpF2mei4SiRntOioPNp"
        "BjXvWlaOrFItVZiqZHPrMl/2FV/Bv/uG7+DLf/L7ePzDd1J1gdC06D7Us5nNWV5awYXAYDCgbeok"
        "1CWxQ1vnUCJ5tFxwSGkQKqMcVcnbaRsGZZUES02L6cUoIfhEmfeO1geCtWkOpnNmuzv44CD23i8p"
        "UFrjvaVta2gb8qKgqgbUs1kaP4Qro46r62oBO1hpMBpQPVxT9/DdGJLqR2uN8FeCEye7+4xWVhgM"
        "h7jW4XWCnxIh+KRYElKh++Fy19kDOkWMHq0NSmp8dEQpyYqM2HqaWcvkz+9gdMM6caASEYKeg0cE"
        "BSEKMiUpg+RwY3jmQ5/ESlKqa66YxoauAXP8EF/1r/4l3dEV3v4TP8snPvBhXvXYP6K5tMnQQdyZ"
        "0jRTQgjEecdyIShVyTPnd6mWDyN9YDbfh65heX2NeVkx3dqGtqWq4MihJdaWq57hOGS2v4s9t0VR"
        "lmTOIUOfVG0dOJfwQIKethAQISRenZJIFZHNjPmTj9KceYJ8tEZ56nrKIycR1z0Xwk2I3Yt0WxcR"
        "u5dQtkOZFFlhrMKbErxFOcuospxa0rzm+orLc8/9l1vuu9Dwrs0aveu5Nst4/qji1AAGWhOXxvjg"
        "kG1APfIY2aFl6o9/jL1P3oE59Vxu/YZ/g1AaJns4Auf+4De54Yu/Bm00M+HJF6Gm4UrIpRKSXOr0"
        "XGXpsCLTcCmd6kNEEtDes2stq1/2zxDtHvZv3sfZk8dY+6w38OSbfxl1/z2YpQH+0oXUeqwKZIgE"
        "BZ3TPDBpuXNacyZG3Cjn6C0nuH1twOFKYjLBVLYM88CSDmRapk1SaoQWyYTsPF4I4nAVdfQa9OEj"
        "RFPRbm4yf/Qh6kuXcfUuUUq0VHRSIH0y+Eohr9y0e/9a6xzIkFqSSpHlGbu+oRyvsnnxHM888SBm"
        "mHHs0Ami1uycP09b7yOEoFAGTbKbhBAIekG4STOlajgkLFBuWvVG+EhRFgid8raEEHQiUA80cWXE"
        "PFfEw4an51v89sffw5l770eLjMbuEVyHDoJcaVz0tHV9kPUnIIG4SR0SZDrC5lXBuCxJiQOglabr"
        "arr5jPn+Hl3TJQuOd0m16TpiAGE0PgZwjrau0VkOSpKZvC9yiUsavcd3NkXLaMVkkjLIjDE42/WV"
        "62r5WqyrBaxfwbWpuPiekCCTRD4EDyKm06vpT50RgrPMp+lGkmUFOZG2mQOpPy969VYIKXcoOI9U"
        "oheGKMo8I0RwNoJMJukoBbLImNz3DPlHHkL8g9sQ3tP1irUFrkhKQRUky2bI7C8fYPP+J1ErS0St"
        "cD5gB5LDn/5y4uqIL//8f8QH7v14KjrCUJ++jLGWdjrBTesU3REEvm5ZXh0ybxwXdhpuHDns/h46"
        "L4nacPnMBcZLAw4NBSuHR2RFgOiYzWomrWN/7pjsn+PGBx5h8Kp13GQHIxRdCGnDbTsIqjcG9544"
        "xBUmYIQgJVolrl6zu0G7fYlpbtCrRxhccwNy5QjZyVvh+E2E/cv4zYvIZoIkIBWUFIRgCdalAX5w"
        "nCgjx5cLXntdweU5PLDd8MDphj/fnlDuCE4Uhltyww2lYGTAZYCNZMyhge6eO3jsjd/GsBogLz9N"
        "d+YReP/72D90jOzk9YnUEUmqzn5+JBeiB99Xs14ej5ApRiYuYl4kXVNz6tu/i/mj93L237+J5eGI"
        "2Z/8IXtv+11MYRBVQfQNWW4QQrDnA09NPffMOp6OgWZQsnTzEW4/MmS1qsh04vUhYJrlPKM1O5lg"
        "WTsOqTlrumM5tGghieUYcfgEZvUYwRR0+9vsP/YA3c4Ocm8G3hGkRElDJBAWohwRkTHJ3kMfwRJ6"
        "pFaaz6QDlxGKqirogmVQDRlGxbHn38SyVzz2qfsZ6xIbOgKWFEpWAdBZl9IBjEZlBi0iwbdY3yZC"
        "R2NROhm8WwTVYJD8ZqMBs3lDLA1dhLgy5NYXvJCXv+71/O47fp87f/LHkZfmZM6jokiJ352jCz7x"
        "QStFWVbUs/0+S05TVhW5yVik9Hjn6eoUYtm1bSLdaIGt64P3QApJMRgwm07J8hQuG6VMYwUhqGcz"
        "lgYlQmt8l2bmqWfrKcoSIRLsW2iFFJJ6NsdoTfAtkNqPV8dgaV0tYIu1wPrESAwu5T0tUFCQTlQq"
        "gUuFUpgsI3bg2hadZ5hM4zpomxQPaHRqf7RNgpCm+VpqtxCh7hpcDChtyIuCum2THFhrYmvZ+4uP"
        "s/7C65lev0KUfYwIqdWQCY33Ef/EBmff87eItRVEkRNiQK+P+bof/EFe/flfxPf/+A/x5d/7rYSN"
        "DYqpxdUdsWkSDqttUS6ghMDOGnR0LFeac9MZVmZ416Jcx2RrzuqRdY6tjKjknCNHRgg82/s1W/st"
        "u7M5nVDIvCD6jI1PPcDoVZ/L2cYxKDRT78AFsA4nIlGmGVZC3nkWFHekSrldIfSzFQlKJtr35fPY"
        "ixfQWY5aXUUeOUl54nqymw4Tg8XubCD3tpGzCSKoFF2DIHhHsBZcICrNyTxwYqx57YmMjWngwY2G"
        "B861/MVOg96F64qc51cZ1xSSUktkTJH2+WSTsHuRIivY+6U3UwZH++SjhK0tTJ4R8L1ajJ6+7wkE"
        "nIzEqBA+ebuUOAAGEoJGq5zm6Qe5+OafYfe976OYbiNMhSoUcmQwUSFEpHYlD++1fGrmeThYujJj"
        "9cQqt5xY4tjykNJIAholkv9QCEVp8gMTthnm7HSwGXJGoxVuf+41rMoaRI5t5+ydf4Zu+zxh4zLB"
        "eYRJmS2ib3MnZW76wxbsvv5/PFDixt6jFPq5mJCCLEs3Iusio5VVTj/8JC++/XZ+940/ylf9yBv5"
        "q/e8m+J1L0I+8hTmzA7D0RK5UIT1NYJLXEBPSOq7zhE95FXJfDpNNpEQcW1DGxxSGHRZJcRVqXEq"
        "zYD/z3/8z3nRkev44Ic/yJONI+xPCU1Ad47YOVyXRCplNULrjPlklorW0goCTTvdxzVzuq47MEw3"
        "dY1SSUhl25phtYzvPNIHvHD4rkUUBXleUs+mfX5dQAtNJjVt2xGcpywGNNajEisaoJfqq9R+b7vU"
        "aieQqchgXKCkwBjNuY3J/7St8X/ldbWAPXvFBVFDJBUifeBgrx6KwR0oCgWJQm5tRzOZYEqDHlWg"
        "Dd10hussTvhe6xAIQaQ9WSicc0hj0Fn6CyXIs4ViEcSwotueMn/P3Yg3fgEhLto1vT5dpM310vvv"
        "opvPiStD3OoYjMEsDXnlLZ/Gr//ST7P58bvIQ8Tt7hDnHdF6Mh/SfMZ63HyOD5EoFOtHlhHCsTd3"
        "iHxI8JZrDhW040CVNWgBIggm04ZZ1Jy90NF1AVWWFEVOENAVhosPPc4t3RfxaAyMIkiXsDhYj+23"
        "IxF9v7cmubmUArkgsy/2xthHckgISqYUW9cSLp8hXjqNe+iTyMPHMIdOMLr+ucijNxDaKfHCWcJ0"
        "D9VMMEIRVIppMb5LiQIhQ1jFicJxclzwqlOenbnlif3A/Rcb3r3ZIHcDp7TmeYOMk8PIICvQ3tDi"
        "UlxKXhDu+CidBFNWKTgRyZUJe3p2yiLHuxZpJCKEnm4PKgpicIQC5KMP095zD1VZYIsMER0Zgs4r"
        "TjeRe6cd9893aQ2sHR7wwhPHWFs7zLjMyHRJriJBQlSJdp/mNAppFFJEQvCYouTIjddy/PbXoldO"
        "Mt04S37fe7BP38F0YwPbzem1FBiZpXy2noouRYqxSbU3HpBHJOBETuc6lOgAgYhZapP2t8xcKoKN"
        "NFmGzwwPvPmtbD/xDF9w5gIXuglvfOvvE05ew2/+h3+H/ZMP0EznBKXpbENmcnRRMFgaE3C41mKy"
        "DCUURTVAKEnnOnzwyQvpPU7AYGXMTh4Qz7uGwXDMr3/oz9CZ5tLf3cV45gl5gcoEWRxi25ZoHVpl"
        "PQc1qYPbeU3MI6PhMlvTObGrEUIQnCMaT1bmOGtT3pwXtHVDlpXU8ylGSlwMdF3LaDjEdx0u2sQ4"
        "ZEF0CdimoxoOqacToouE6NA6KUFzDUYn4ZZWCQAMAdK5GtdezQJbrKsFrF9JQZY4iPFZrLEYBVmW"
        "91LxRXRKwHcdMsvRRtG1Dd53CK0ZDIYYoZjN532acErnVUanE2WPmBIIvPM4Lci0TrQDE3HeY51F"
        "Lo/Y/9STrHzyNOEzbybYgNeCrG+1DZ7ZZP/0FvHYIY694FZ+6vt+mA88fA+/859+lm/6hq8Hb9Mp"
        "fO5g1iGsxTdN2sRl+toiLyDPyYaG1YFla29OU1vyskNLWDaOYAChmNSRS5tT9mqHwzAar6FyS2sb"
        "fAgpIt1otk6fQ5/bwYwqXJdmDD4kOq2LESUlGnpSSVzoGRAxAKnFGGJMfMBe9eVFQBMT/V/kPbTf"
        "4s+fpjt/FvvYg5QnrkEePUp2/BqUuB5Rz7E7lwi725iuSREtPqkig9GpxVg4hl2gLAzHVyKfcU3B"
        "+SbyyKWWh8/X/OnWBLMjOJl13DoacmNhGGqPFxaVJXadJaCQxD4PTiz4klISOodXETRI3/cSY8IE"
        "dYRE59caM85AWIKXbNjA/fOWh+aOqfIcGgteeyrnOYcKToxyRCaZqT12VUWtwGUlQVdkMhKjI0aL"
        "iym3bnTkFMdvej7loMJpOHv6aTY/dReP3/M3vKE+w8hOESonl4YoU2egNz6k4hXFATU/bbwJyQQS"
        "LySd1DgFwrcEEXDRI+lpLz6QS8O0c3THj1A/fo75Q0+ifeRjf/znyOOrfOyv3sXR215ANjT4TzuF"
        "nzm273oUP5szMxpaS14VyCxjY/M8xaBiNFxiZ3MTnRlUlaMHJXJQYmJk3rW0lWTlhc/h93/s53jP"
        "3Xfxc//lVzlqSuQzF7E7E4xKiuFZ65Of0zqmXd3DChyiF3XYpmU4GDJaWmb70hwpExqsbhpG4yVc"
        "ZxNoWUps05KNSnSmMFGQZYbOe5quY7iywvbWVr91+JSRJwXe1ShyqiKiconSOUYrVNLrI/r3u3OC"
        "tnE4G5Ba03SOzl6NUlmsqwWsX0LJKzzDRahgTJBNASmrKKYARtGH7oXGpVaCTLeqYC3TzjNYHlNQ"
        "UE/2U2KzzsiKEtd0+CwNvpUxEAPepmgKLwUoiFqDSbxCqSX1X9/H6LW3s10FpAdrDCt1YPOODydu"
        "23DEN3/v/8nK4XXu+a2/R4SAqmeEzhG1AxuI85quafBtjRAaMxySrVR4leFFx9HCMqZDVAU3akWW"
        "C0xwtF2kDZLdacvl/Y4gMnQ1xs1nzOo9VtYOwywmkoA2kClE57l89wMsfdmLaM8+wzgv2WtqfAjY"
        "1iZrQj/Pi73CMqn4FtDcK0lHz25JxZDk533TsVdvpoNHbPeYPLmDf/JeymqMPnyM6sZbEMdvQl2n"
        "sHt7iL1LiP1tdDND6CzhhYLD2IQKCj6gfOBU1nJtUfLq4znbE8f9m3MeutTxvr09/mo3cFwbXjIs"
        "uWEQqTSYAD4GLAvSRi9OkSKBpKJHR0kbU3iYixERPCIGcgmt1mw1noemHQ9NZlwWkfVlzYtuKbnl"
        "cMGJMlLoCBKUkeQaDpuAyhoaGia+5HKYsUdOKJYo10+xds11jI5eRz3dZ+PyRc49cJ7Lpx+ja+Ys"
        "rR8ia2sigahluuGmKAaiiD0Sqzf5iX4e3OOvoog9oFmgfMSEeS9MSkU5aImVSfRgRFJmzl3N4PAh"
        "2vfeQbczwawtJwzTxoQ7f+XXYbkCozj+2s/kq37853nHj30vT//m28EMKceGTid5/2B1FURAFxqZ"
        "K6zrCC2gFWp5AIMcVy1RXneCI9eeQu/P+eTff5Tqwh7t1hkMkaZuqOdNytxrfT+PDHR1cxCbIyCN"
        "B0JkNp8zGI/hEn1oadob8FBVQzrbJjOzcLjQoI1mujvp03cETdOyvLZOVZW09YzcCIpMU5gMlStE"
        "mLO2NMC5xFfsrGM+t7RdTJ0RBDb4fmYq0ZgUZ8Ocq0KOtK4WsMWK4QpsPPaBfr2cXsn0UIsYk0JI"
        "JhyUCy55u0g+Lui9P50lLyp822JdQGjTExoCqsgRSuJj2vCkD4mvaAxGS6RRKJ3wU6IqqGcNg799"
        "kvE/fQ37s31GxRjxd/fT6JLq1puoL17mN379F/mJzS38M+cQtsPPa2RUGJXh25boHcF2SS3mPN3u"
        "FCRkWnJy3XCMCNExygJGw9R2zDvJ7r5lc68hqhKZjdBKUg0qjNG0tmF3e4uqKigGFU3TMl5eo93d"
        "5dyH72T1H7+cqfOsFQXTELHe0fVFaJHFGEm3LdULN+j/f7GgQoi+tUjKlopxsaHSQ3UhiABCI2LA"
        "hICbT3FPPIQ9/RRxtApHjjG6/rno61+IkBaxs4vYOAvTLYTtiBKyTBERZD4QfYG3Ad11lAPP8bWK"
        "197cst0EnrhkuefcnD/Y3MFsC05qwwvGA24eSkZKIPG90lKgAmRZlpKBfRrvyyDJdbppXp5F7msc"
        "TzZTtkJHNlRce33O5xwtuHGtYKAlUliUysl0RGmDyAyZkkkgFCNZcCyZGcfLjJ31Q9gbPgO19hxc"
        "PeOROz/M+acfp+sanBDY6Q55ltNub1HKpOaPMaSbo+gl6QcyhF7yHyNhIatMx4u+vSvwAgI2UV9I"
        "sz8hDQ4FETKlESEQc81Rs8Tm/c8kkUfT4ds2cUSNIezuoUpNc9eD/OkPfQ9bj9zPc7/xy1m/7WXc"
        "9Yu/Trc7SVlnzqGlYm1tDT1M3EAvFQFPR6DJPde+6uW871t/lJ/8wDv5hz/+vYiHzyA3Zyk2SEgG"
        "WcXe3KKlJGSyD7CFrMgJPmXoeeeSUEpI5rMpw+VlqtGAejYl0xmIlFFWZgO6pkkQ4F6oVVUDkBGl"
        "BEWRYQSU1AyqCEWWYlBEwDmL7xK6ajptqOuUmA6CGEUKPFWmP0PEg7GG95HMJB6jv3oJA64WsIMV"
        "gz8w50qpUSqJAZz3KRq+l9JnxhB88vLoTCdVIaq390SkTHlFg9EK+dIysa4JNqCFoAuB2DbovEiU"
        "D5I4JLXFHa2TCKdgXCEHBQxL4pElNp56kpMXPwf1vM9AnTvDxuOP8cqv+GqOrh3nHb/0U1x46DHo"
        "HKYJxLklIsmUJrQWa9PpLjYpmNNkUBWS5UKzUhkK0xG8TRLomedy49ltArM5WA+iGKN0lvwv3rO7"
        "u5csAKrAyIj1gsHKCmtVgRCR2cY2k/uf4ujZXVyegQuUKqOJiQwuejmXiyEJHsQVGvtiLkakp7uL"
        "KzNJJCL6g0SwQPqgR0SKNUEcsCaDlPjg6bYvELcu0j75EKZaorzuevIT11Lc+hJiUxN3LxE2zhFm"
        "uygbIdMph6uELFbEPoYms4ZBFTk+crzs2pIzs5ZHLnnuuzjj9za3GW0aThUZLxnl3DwOjITEyxbR"
        "KQwRoVvyaJgQeXxPcMdkyhlnGVSKm68p+Mzjy1wzFgyNwfSIMC0D0mdoI8nyDJHpJAYQyVwfqjFy"
        "vAYrx9HFkEPNPmfOP8EDj57n/KN30073MH3KdlZUGCVRzic7QCTJ+X1qEabi03cfYkh5ZSH2t94+"
        "Da2PeEka0v5n0FtCfD+TdUHQdQ5MYGgMPnr0ocMUT22wdef95DpDS00sU3HDaFReoDPN5P6n2P7I"
        "XVBIpsdOcvKaQ5hT60ybGcFk6C4BhW2ZEUcD0AZdGeLxVeynXc8//6IvY33tMH/y5L3Mzl2guryP"
        "nzXUbYdw0NqO8WhMnlXgmr44B1S6XKYoINFn1BHRWuLaFld3VEurNHWHEAobPE0zw0WPUZIYoCgM"
        "UmiMCSyvFkgZiSKkzdXOCS5gXWTmwEdB5wJBQLmkmc0D0Yp+Rp5mvSEAIoXeOnswOUMJh/cRpXO8"
        "n/9P2BX/119XC1i/kr0iXcECvWKdmAQIMSnnbHRondqJrbWJWu8C0ah0q/KuVzJ6pvvbFIOKpaVl"
        "gksnO72cKB123iaDb99KEwKEcgQU0QuE82AkPteMn3Mjy5/3Sk4eOsnt8nqeWB1y+p99Fz4a3v8n"
        "b0c0SUHo92tC3YHzCO8JIuK61NYU0bO0PCYrcpYKz9hYjO8QokN4mNvA1o5jb2aZBwGmQuoKYdI7"
        "E2JCDEU8Ugqc77A2DfiV0DTTGdroNCNRAr87wX/sfoovfB57p8+hVZY2zH7zjKTTbly87304aOwD"
        "JHlWO/dKOyseJBGnX5sECv/PZImDSHaSb8l2NXa/xTdz6q1LiPvvplxfZ3T9rWRrh+G624i2xu5e"
        "RMz3ic0uJmii0gjfkRkFLie4QNd2RC25MVfcuBz53JtKLu9a7t9sefDinD/aaVBbcF1e8LJRgRxm"
        "TOaeB6YFd0wanm47XAU3HJd81eExN64OWR4pMqPR0hCNQvcneCVFMvdKidQaYSKhKImjVdTqCURe"
        "EYSiuXie6cUHURun2bAl5/RRrJ2h+4gO7y1NPSHP0yFL9s+1EDKBpkVIwqCo0uEhDcLSAeFAhRj7"
        "7kRKPRBSgLfptiCzvsXrCXhcsMgQUTHSaMmh5TH7f/L37D91FjUosZ3FlAMKk4HUSKmYbG7jnUUt"
        "L4PznPvDD3DuI3ej1wa85N98G8srx7jjj/6A9onTuDJDyDG5EohBzurzn8cvv/EHGY4G/NLfvJuf"
        "ec9fcOLcLv7sBqFuEW3HfF6nrLE8YzgcsHd5gogB4QM6yxEKpBRoIRlWObu7+3itkAL2N7YYra2g"
        "lUL6lmEuyMqSzEiMkngXe9Scxfp0+yx0En7ZKICc1rU0XcCTnn8XHb6zqHlNPqxo9/YxUiXfmZAo"
        "bYgieQa1Mcm4T/q5Oe/JjPl/dS/832ldLWCLJUT/8CQD8kJSr41GRZUynWKk61q8d5g8TxuxSqnM"
        "QuqD24XWBtu2CTaqDTrPkVkGyiCFQIWImyfcVBQiZXnJ/rbR/xmhbjn++a/ked/6lbgj1/Il6ga+"
        "MSg+Pj7KT4zH7IVtrr/xWu59x7uIpOFvjB7hkjzY+payKFgar5BXFSp6clejuwliPiVKmDrYnTgs"
        "GqlHrB0pWJWC3VnNrE5x6og+XibGhHHqAx7po0BsW6OMopnsI0UvDslytv/2Pla/5OWc9o5lqUBn"
        "PYpUpvgTuRAG9MOWkDbOnlHRG4LT10gFzxN6K1wKu0l6UCkkUiiIgRgWOCcJ7Zxa5ojbvgBTlszv"
        "+AC5TEqu+uIluksXiTqjWj9KefRaimuuhcM34v0Eu7eDmO6i2l7Mo0H7AFqgSkN0Afo56HUDx7WH"
        "BnzezStcmnfcv1lz77k5797e59zulK5pebiSHD+s+fyTyzx3PWM5By0i2hjyvEJpjTYKcaAd6tWo"
        "0eF0iVhfQ68fR68cwVuYnn+Syel7ELubKbPKxTSMC+BpgWQYT26ERKuQJoMgoWdCOtGnhEfSDV0s"
        "3uvF54GDn0/o/3dBglinjJLEB5Qi4deiSMzPlCAssTEwNgVHp4L7/+auNCM1aQNv6hnNfHbwGVKZ"
        "IRtUKCFwBjKjcLMOO5myede9fPq/+QImK5oH/vDPaGYz4toKcw+DrMSNKrY2LvKOD97Dn/7ubzFs"
        "JG46RzmPazvKIqOt52R5yvSriv+Lvf+MtvQ6y3Tha6Y3rLRj5ZJUJcmSbEmWLWxjY4INGGNjcs5g"
        "2oTmoznd4I9uuqG7MaeJzYGGJic30ORgGxuMjROOsnLOUpUq7l07rfSGmb4f81271Of73WecHl3T"
        "Q0MeQ7t27b3Wu+acz/Pc93WXycjt3T6bUBlFCJEmWJBQ9jIaaykzQ64ceZhw/GCP2KS2qRQB5wWV"
        "9SmoFoMthuAc0XnqmcM2lsa26Exj8pLZfBdIPq7F0NfOJwwHB7BGE2wXYElA69QJWKQ6B+/3hTRp"
        "Hvk/Zwv8X3FdOcC6ZfISKbvkYO+7WzzELrhOaElwqfHsu2A6oTQUJd62uDYhpQgC1zqkUggZU8R4"
        "U2E0qfR3AV0W6TbVtkR8Ovw65BCi63k7z5HrTiCF4uE776A8OuOGAzfx9/Ul7j3zIKvrfa6/7mq0"
        "DYTxnDCeEq2j0BlZr0ev18NoQ9NaZrvbHO5LQjMj1FNGq0NOn9/j3G6DNCPyThYc6z16Zc6hUYHr"
        "C3b25kzqhiiypM4MIvmzCEkpJQQqyzBFD6UE9WQKNiDygvET5zh2booa9Gi3xyAVLkYCIVVqQqaL"
        "QgzJshB9ZwBm4XjrCA/sV8aXK7bFREbs/7MgQUil8dM9qutfyvIXfx/6xleje31Y+mUm7/glesMe"
        "Qhp8V13Pz53Gnj/L5Il7kasr9K9+IebgYdTx6/CTLdTWReJsj9B2JPbYdpt+BJ8wQcF6vG85MTSc"
        "PDzk9Td4LlUN48ajpWGpzFnrl0glu8MgqcwSFUMRs+5iQ5LXt1ISeyP0+nHKw9dhA1TzMfXDD1Gf"
        "fYJqZzMBkqVEoYmqC0EMARFTq3txWVBKJ2uCV/uvq+wOoPRzSKIXRHU5nHXhVaNTVS5+ViHc8zbQ"
        "JNlXUuB8skVoqTGdT1IFRaYz7DPbjB8/jxoMkDpVashUAUYSlsk1HtGKFNkiQASTjLyZ5pl3f4Bf"
        "ue9ebv/mb+brf+Bf8JeP3MVnveglbO3t8ZVHbuGOez7Gm3/mR2HSoi5OmW6PiYVhWRsaG4jaU2iN"
        "rWsCkVmuyft9pru7idoxn2HyAqMEmRTkKlD2DFr0EKRLk7UNtcjwsQAKbJSEoPC+xdVTvLf01/vs"
        "bu8S6hqhi6Q4FNDWNVneT0pmW6GUSb97jDhvsbWl7A2Y7u0kFqS36X0UAh8cShhA4Pwi0SJ0eYRX"
        "Flw5wPaXa9tu5pJaWQvqReympVLKtDE4x8IS452jtengUlkkWEue97GdVD2tTrjgAtKQHPUhHZAh"
        "BorlFYRRRCUR+ISbIUBuePBv388bTtzIZxw6wOkw5w+l4jGlOD5aoX/6PB/5ld/Cb+3R14ZibY0s"
        "yxNUtaqYjCe0tSX6lhPLmjipaJuKwbDHg09vU8WSpdU1LILtnd3OACvwjWA8nZPpyKCXMxoN2Z3O"
        "mc0aohSIAIvomRAjpjMQCaCtKsCTD/pIC+1HH2b1TTdw6cIWUmhakazL+wnGnfglBMfiaBKACG7/"
        "lXv+zEXECD4glLzcgowRjwWS2rOajxGv/gYOft2PYIslmnqGm1WMvvwt1NunmH/0XWRZCmuMUoNO"
        "bbFQzXCnp7Snz5CNBvSPn0BefS3h4PWJZj65ALsXEPUc2YF7g/cQuzmKb1BdW05hucYLZNdyQ0m8"
        "TjzC7sFJar6QKkuJA5HR9kfo1UPo4SFEb4l6ssf2kw9QPf04YbpNaGskCikDKNVFy4eO8pE6BB08"
        "MM21YkzZWgv/VkyWhMTT7JSD3ez2+daR/cNLdADnGLvWrCCKDq8kUqZc8B29ntQ2jFKihcYC4fhx"
        "Nv7kk9Q7e+hhD+8CELtLoUyHVAfQ3lcAC0FUApWVnRI3I84dD/79P/DgdJtbvu6r+Lm1l3LoGPzb"
        "+jwf2j6NiTlxvIdvGmSM2HkLSwVlWTKbTBkMh2xOEktwtjPm0No6ZIHcGApVkGmJVhKpNG0gWVmC"
        "xpI8cNY7lM6g0DSTKfPdbaILeN/sX6iyacGgP2SvmneVKp3JO9LOp/SWl2i3XafCTXmBRE89nTBc"
        "W0dogwjpPQzRIxAoAUIpMpVTz93lz90VCsf+unKAdUt0+JsFBWIxJ1jchqJI8FOlFN456nqeeuF5"
        "njZyVVA7l+gaWYbrKg0hFQFB6EysQimUVGRKofoBVRY0dEF5WqOMQvRL4sEBUsLf/OzPMzh+iP6X"
        "vIH39Y9T3XMH4YP/SP3ROxm6wMr11xD2prTjGZONHey0BhsSXzBaTqz3UW3FvKk5sDLi4We3mfic"
        "o8dWCdYyn4zTh1HE1MYSgaAF8+AgSEZZSZl7pJRMq4rgfTrUpYTg0WWfLM+x1QTvLMPVFbKioBYV"
        "W594gGNfcjsXTUZsW8iKFDGBJAp1+fUWAqJcNEj2q1+ga22JRH8I6fhLoo+04YUourkY1OMx8ZVf"
        "ydq3vo3GekI1RShDDB7XGNa/4ofYufpG9MUzjO98N8MwATJ8BCWzJMDB0UzHtI/di3r6cdRgifzY"
        "Naj1Q2SHXwTK45sK9jbJgkufoMYhbYtDJKZjEAQfiCR4cVKoSrywyBiJlOl1dBavc+RoBbN+kmww"
        "pJ3NmJ8+xezZD1Ffuoi0TWJVSUNUGhUUDpnI8QIUAo/tRC16kbzRnWNpe1VSIkMgStLWGuLz4NDJ"
        "95iK3Lh40VPl1fnCYieJXxiUI0mxK4XsrAMC7QXBg+3mP9nqGn0x4KkP3o3ITffnklhEKJ3UjfvC"
        "m+77ExKqTSqC0ZAbYj+Dfkar4MXLhxBnt5kt1TylMz6ycZrxqefIGkd0LnnZtMI1NbVz9IYDdie7"
        "6Exz8MhBhG8pdaCvpqhVg0PgUPigqaXBI2lax3zeUtc1wVnwKYzWZDnrVx2lja5rZwtk0SNaSwyO"
        "ye42y6uHyMsBbdt0vx8IoWhtS+kDmclo6y7nq1N2OtumCJYip55V6Cxb9GLS69kmPmNiIdrnN3mv"
        "LK4cYM9bCcjqRVK/sT/S7iLkBfjgEVKiswTWDN4jlSb6QNQJvwPdBmw0QhcdfkogVCLIS5MSnGUI"
        "+Lamnk1RgwJVGGKZ4TKJjQ0/+v3/jte8/FV80Td9OdM7HqadwSs/83U89OFPs/Wef+LQoXW0FGQB"
        "TJ7DSOJ6fdyyw9UOW1csmwbZzqlmE44cXOGps3uMa1g7mOLPnYsgNL2ySDgkCfPJnBg9edljaWWV"
        "+byhrS0hVBxbGRC9pbEBF0HqnGwwRBcFe/WY/vIo0UmaBgHsPvEsR+96lt7JFSbnzxJlho+p2hJS"
        "EpwlxHT7jSQSstapNRM6ansgkToCyVBLd5lIkuO4zxhkuoe/8bNZ/7ofYda06Bihm3UkxqVHlENW"
        "PvebUEWZqt2P/BFyUCCIuOghpOiMDpmCDw67fZFm8zw+H1AePEr/qpNkhw6jD17DA89scPrMDi+5"
        "qs+x1RW0bKHxOOu6LLmk4Vs8TyFqXLDJ6zdYRQ4OkhVLOC8YP/c4zYVPMDl7hjifgrcIlYQOiORD"
        "0t1gK4+SgMPOKhweY3KkbGjmntA/kNBEwS9GVempjJGkbZE0IeCwnTAmJS6AS9xPSJViV/eGThXa"
        "NRIRaAIBKQoyJN63WGfxKolOQNIK6F99De0nHmf80FOIXp7M7FIhtU6vh3f7qdTpH4gy/czCh9Su"
        "zRXtSFK+/IXkVx3je97wlfzNYw/zhr/5LY684GY++8QtHL/1VXzw0WegXyKbhthURCWZV1NMr+DY"
        "2jJSCtRgCeU80lf4akLrBJWXNEGi8wE7m5s08ykxLDiV6YBGKbyPtK1LQO4iQxcF7WyeVLRa41pP"
        "DI66mlOUfaz1RJlMy0nJ6ZiNJ5TDIc5ZlFLJP9p5IfGePCtoq5YQLK6t/odjqnE2mfhVRpqE+f3O"
        "0P/u68oB1q0YU49ZJJnWfjyGlAvhdmew7ViGWqeYlND5kWK34SqVMo20MWnO87xZgo8WG2qSNzFd"
        "k6WSuOCxwhNHgvLYVbBxjk88ehf3PHgPpglw4hhhmNGfjMkUDI+to9rIhaeexQArSyP6ZY880xSZ"
        "Qq8uIZuKQbWJqyV+tMy5zTmbE0cxGiFMzvbOLvgEZVVaIE36LfOioG0bRksj5tMpQmqaqkISmYQ5"
        "RtGpzsDhKLTAV2OKzNBEQVPXtE13A20t59/zEY7+yNfymDyLWGyCQaBRuI4Rl9BFadN3JCXnAuG1"
        "aMEmSYHsDjDZuckiUUiUnTNfO8HaN/wobT5CuIYQQhqAmxznIwqLixBqC7KPPvICJkDRBZM+f0m6"
        "yo5Eyo8GdGgJF55levEUviwZHD5OFAd5/FLNQ5casIEXHlK8/MY1Dq8sQ71DqOouTFMQhUKUJWJ0"
        "CNlbAguzzYvsPn0H84tnUbMtQiDFxWhJ1BrtRXdAdy22mIzdMnrakFF85Vugt0r1j39AOxhw6IWv"
        "4ZGPfpzgpghEYjB2ESdKJchvRsWR2DBwHt8Zk4kLEUbyP4mu1Rg6sUGMEmJ3qAmJwBLdlMqWNMN1"
        "wokX0Lv0OEWsabUmri6TD5bZ/ujfYjIN/ZLQBDxJORpJTEypO6+l6MgrwiCzlALtbUurPTd/67fy"
        "+d/wXXzsfe/m3/38TzA/v00zq9g7eR/VwWMcv+o4N77idtgec+qhRxnsTPF7U/RsBs0M7wK7DQzW"
        "+6gIrlWMdz1tY/Fd3M/SaolWGfPWkQ/7yePpXDosokArDVJQ1zXSSHSe4ao6JTUrg1IG76Gpp0n0"
        "lRmijRAC2qgUvdKpbMt+P11uvO8EYen1WFpdJzcZ1awFqVLVLFUSyXTvf4wSRMR7h/PV/+Qd8X+N"
        "deUA61bc3yQSsFRI2SmwOibfwqvUzcgi6euUDBiT0TQ1hID3ligUcV6Db9PsANGptTpauVRJFKIl"
        "XgkyY7BHV/jqN38XP/BV386/+E//hg/+9tvBlJilFaxrUbHiy1ePMltb56M7uzSVQ0tNqFounbvE"
        "hgtJei08xmQcW84Y6AZlPHOXMbYZg6WcbGkZnfdYlXlKWW4srvO+xODxPqUY5yZnZ2/CYDBMxlVg"
        "VvskqVeppSc1ZLOKenuT0coadUjGV2Oy1JrKM3afOcuxS3NYW8XvjJFookiHlZQq3Sw7YUOMi9bU"
        "/lHXzUZS29XHxevZRZMsBBytw9xwG/rqF1JNKkyWs3nnO6CZsXbdragDJ0EXgCczOV4JGK4TY7Y/"
        "k1CCNJ/rDki6MWgSVpBanFKmjbaaMX3yMY71T/OdR4dM5QqP1z0en2k+9J7nuPpAxmefGPCioyvk"
        "WtCagmywAjqn2t5i+vhd1GdP0exsED0oGUH2ktIsOvAkiOsC4QSdhTh9YOvaUnzF9zB44/cTnKB3"
        "6+djW0vv6DX0H3uS6TM7iLzA41AqhV6uUrEuHYdpGcgKH9PBms7FgFhQOEgUCB/F/swzXRgkBIe3"
        "Fa3MCesn8Ne/kvbEbailw+Tv/zXc3hPYpQHFiavJN2s2PnUfTguM85RlidAKFxzBpxTk0HkBhZKg"
        "QKosobfcjKMvfTmf88++jbvOPsMn//TP2LzzLtqHH6HZmqC9RM1mnKru45SC7/jht/Iv3vJVfOev"
        "/gSTx57CPvJEisaRORSGphnTi6C05uLOLq625F0CtUQwm+5y4NBhnABnG1rvybOMGAK2tYTg8VVL"
        "qGrK5QERgc5y2rrpjMudnN47qtmMYjgiU7J7PwOts/jOU5jmvc+fj6fWaTObUfRHRPoJdB0jITiC"
        "9/uMRiU1TVuxmIVdWVcOsP0lOgRO7EQCqd2fKgQWOB3Sg7WYl0XSwWdjACkxvYIQBNFagkvRKkJl"
        "ySQpI1JrjE6qMaEUlBlmNGR69YjDX/G5fMGXvpH33/0hzp19lvX1wzTO46KnUIY2L/ilj/4NF/bO"
        "UCyt4P0u7d4uw6IgWsVksps8Pa5FZ4beSjr4kIoLm3NmbYpWlz4y395CSY3WEt0zKJKvRCtFDBEz"
        "6DHd3sMoTVM3KJOh8ESXDjgQBO8pl0eJRuBh+9IlWhRapcgIIUEZQ1u3bP79J1n55lfj1SmEzgiu"
        "7QjuaT4TYmJQIpK2MESJFH7fmJwOsaTcEouqQCTaf4yBWJbU93yAjd/4V6x+xVuJ+RFUW2EvPcP5"
        "yRYrLzb0r74F2+5Sbz9NfvhFZIeuww+WyNoxaE0CFjkWRZ8UaZCeLi9xHy1GEAipiQZs29Ke28Rw"
        "kc8oM16+ukZ11TEenyjueM7ywSc3+bzbT3DrgYK9+x9ivnGaaryBnzdJVq4MKInq8qBiZxBYtPBC"
        "B9USpCpFSkU7G8NL38DSa99MvTtNzMJyFYpI07aYwWGm/hFyIVnCcVi0HFA1y3FGHiwOgxfq8ow3"
        "LhrlyQuVLmbpwJQiUUWindBEjSoO0V57K+7Ei+Hwi5gWfdy8Io5nFG1FJiXmmmtYOnic6Z/fRXVx"
        "AzHo09QNTd0g84ysV6IG/fQidxaUhYfMx4a1617IwWuOcfCq49xw4kb+9Jf/C3LecGz9EM3ZSzCr"
        "cUon71ZdIVeH/PEf/yGUGW/80jfxRxd/k3opo/AFu1VLrywx4zk2NMzGM4bDPntVlRSCbUv0AR8q"
        "2npE0S+pZoHlpRGz8Zj53phg/eU5uAw08wohFFIZEI4gFFJGTFGisjwBv21N8IG66fyei/0FsS9a"
        "Yf+dTUizpq7IBgOE0czHewSfUi0WykOIyEyl8FzXckVLn9aVA2yx4mLqtS/k6gbil5OQJXG/lYPv"
        "0pFlmq8UeY6zDb5picGRZQY9XEbnKUuITsAhdHqAWwXltUcJN13D937V17KlLD/6+z/L/O7HOXB2"
        "ilSaDE3UCulhGuCVL30lj8mMO++5h76JrKwv0ZMFSmr6vZzpeIqdzjiwOqRtA0IFkCXb8zkBgRE6"
        "pSETsc2MeubBRxSyu+VF8mGfUa9gXs1ZXl7uNm+NbbtqVJkUJuhbdCbTfy80e9tjdH+YyP0xtWaU"
        "t0QEOx+9n+NvuA1bJGZkDB13T6a2lZBJWCDFwsDczV4W8kMsPlhUZzFIIg/ffa0mBChCzeSOd9B8"
        "5pcxOHQCkeeooo9SoLzFlzn+no9z8X1/yDX/8teRx29g8PnfSvWu/8LAJGI9Uqb3nE7Ft39T7i4u"
        "QqRDMyxk5aTqAc2siXD6HCae40VFn888dpBfvNfxrj9+lMM3K2bjXYxSyUuWl/tiiBRAJ5MmJnqg"
        "C1JNP0V3YHskEtG22KO3cOCrfojKSRQtXutEto+QIbnts7+Q+OSHORLPsaYkfVuBSOzFWmTsz7a6"
        "iwCkzoOMAjzdpSESY4trBEFo7NoLsde/Anf1bbjREdCayd6E82efZG8y5fZbbkJEcFKTHzjM6p7i"
        "4rs+vK/EFZlOqkmtaGRE55ogRVKAti1ezODqYywfOsYP/9ufoGlq/sO3fgsf/uP/jnAZo+GAObvk"
        "wlD2EwFfVE3qcgBN2/L2X/xFXvzGL+Qt3/H9vPOP/4RPv/tdFFcdT7/rpIasYHfzFAcOH8XkfXxT"
        "pdBM7yAEJpM9lg8coJ54di5tYpsmpTHjU6fAKKIPBNvlAyqNUIpApCzLhJCzLa5pusNHpedJLp7p"
        "hf1AgUgVb5rjAlISgkuS/sEQoRSS7mcTKlkdok8m5tzgvd1/7/53X1cOsMWKYV9pFfyiXSg6UzOd"
        "Ui6p31IbyyNVBqkpRrAWV9cURqH7y8QsI2YZQZH8PiSJtQ2pjejKjEkp6F97iDe8+g38xQf+kt1/"
        "+DTmzJRz4ylxVieA59IA0TM4W/G6lWs5ckPg/p7m+NoysanYOr+NbQQmy1lbX2UcAqY/YHd7g8MH"
        "+lyYtEhVQkjm67qq0AKkT6QOApheTm/Yp7EtUivmO7sI59nb3kFrjZQSkxvIc5yLRNeSZRkyjUTY"
        "ay0iy/DdTVUIgRIdT1Iqqt0p59/5cW5/7Um8c4jYZX4FCB3do/s8L+rcribosElIpHDJhxZlt6l3"
        "sTIytd2iysgCECowEqMN6BwyTRQSIwK7d/8dZnY+GdJtYOlzvo7Nu/4et/EYIuuhOnRSWt2mw8IH"
        "xb7oga7VnCr09NVSRKLO8REaW+HOnmVnM3CkzJDOQr5EEA6w+8P9NN4Q+xsUi6qoc3SLEPY7ASJK"
        "WpGx+jU/iFg9iZztEZRKwhMhUMLSNIoDN7+M17zu65i94z9jtKaVicihxeXjOHJ5trZoRgUZUUEi"
        "fQoDnfdWCCdeir/mxdiDL6DuLzOf18w3Ntnbm/LY009RlBlZlqO1QSqZMEcVhE8/yKXHHkMOe2lu"
        "qQTkBbJvEL0SuzICLaB2mOEq3/mW76ZZG3HPIw/wyz/5NrYfeBR5fg+DxJc5Ck1zYZe6qlg5dpSB"
        "EoSmIi4NcAjMoESqHve954McUCPy225i9aAm1pbZPQ8zuu4q7KmLxLbFRc9obZXt8+fJhyOMVKAi"
        "WWaoJpMUyNll+RHbZP4WYl99mxlDFOCDIy8NTdNg6xpbz/H77cHOGrA4ZER6ohHpdd/vJCyeLyGJ"
        "SJpqTrG0RFZkNFXKmIt01T+C4C3BiaTk9VfaiHDlANtfKeV+QRwgbVJSEMRiE0u7dfqaiJI6Kb28"
        "TQdS8IyWBgz6IxoBdQxI1d3aZdqkkhxcIsscfesJvuCbvolHmk2+4Ue+jerhp5BPXsI1FuEjuDRY"
        "BwEyI+w1vP39f8UeLf78LnsoBkozWlpJqkPnmO/usLy+juoNcNMZlVlhGvZAN6jugyhEwLlIO6tZ"
        "eN1mkwk9McRLKIqc0mS4eZO+Z9Mk0YpR6KxgeWWdve1N+oNB8ty0lrryZP2ym/UJvE+2gND56ERm"
        "GH/kYfIXHiYWhjiepdspshsBdJtpCJ1RupN1C4GUDolL0nFBgvt2XxZjSF6iDrgsvMPPxggUfrJB"
        "fc/7yI6dQF77Kphconn2QUSuUh6ZazEHr2b02m+i/sMfx+RxPz4kxs4mACxmFFJ1F5d4WdW3SFYO"
        "ISCE7NBWYv9PxSjQIiR+RbSIEC9jsAQdGQNY+IIAhO+M2em7pEuAxs72kJ/1NWQ3vQY3r9BFuc+T"
        "DFtPMn7ok6y99pvwVtJ/xevZ+tDbYb6FkAoVFZFFFNDlo9l3GlsZI7FpcTLHrl+LP/ky7PFbaZeO"
        "M28iVTNj65mnefKpp6mtAyHZ3dvl2Og4uSnApwPeCjhYZ3zsHe9P1CmdKi+RaWKvRF59gHjTMY6c"
        "vB5LoH3sGdZvuopjL7mdT/zVO3nwt34LdqskegrQeo/WliwIptMZsalpd8Z4EZlNdlHaEJSELU3M"
        "FKZX8P6/+At4+bX8+r96G7qxfK/8FY5vaS7tzFE3XkeelyipWOVoAgJXNfP5GNdoonVdO1umHLso"
        "yLIMp5MQw423sc2crDekreZEp5Ba0dTVPs1e6QwlNb67EMcQOkVt93HrLmzPty0kgK9KEUFNQ38w"
        "oJ7P07v0PHGZFElgr/OCdn4lEwyuHGD7K4TFJiJAqER06OYestvMovdEv3igFEoFTCaTesoYTNmn"
        "EpLWt7SuRQaFMVmKJxekTSsz1AbKTPKlr30Dm3/4mzzy4U+SzVNic8gMfloRnUf2iyRNtp4sL3jv"
        "B97D4PgRKpFzdmMHVbWY4OkZjbAtoWrRKzl7swq9tMbERlZXDtDvzWnmLd6n9p1t2/S7BtJG3GGz"
        "lFQMh0P2tndo2pbYbdq5ztJr5B3z6S7IVLVRV8ycJ+/304DeWlw3dNZCsyippFL4qmXzY48gb9JJ"
        "IBBACtsd7JeVnqnCkfuikqZ2qOjJtETmRfoaEfExdDOwBegUZIjEyS4hCGhbsifvwm08if6cb8Fe"
        "PAXbpzFHryciyHDsfvAP8GceImYKvMNL1bXPIuD3D6tU8MVO7v08sFInLw8xoLtb935brnuurE98"
        "xxhcwjrFbp6R9NMIcdnwikjtXaIiogiiQ0pZix0e5NAXfjs+apQc05w/i/eG4fU3s/1Pn8Q/ehf6"
        "9W/BX3iMM3/y04jxDsJolHdpjkW87Lfq/F1eBowAK3o0x27DXfcymmMvgd4qE+e5dO4sW1tbPHPq"
        "NEFANa8peyn3ClKbOLU9E+i56PUZv/9Opo88SjYcYLWCTEGmyQ6OqG+5hn/xlu/lXx9/OX8Qt/it"
        "d/4hT/3BX/If//x90EZ0XkLuia0lkroEOoCfz7H1HCEF1fYllFLJoB3SayuCI/i0+RdS0WyMeecj"
        "d/DNL/18vukLvoJ/+OM/QfZ7uIlmeukSeV5CgHo6TpVTXeOUot/v00znyKhwVYPwMcELgkeWObIs"
        "CW2Dj54sz6nnU5Q3LC45xpTJkKxVOmyMRFpPbJPnL3i7b6m4zPBctAIVIjrm4z2KQ0PyrMA2NUqZ"
        "yypnIj4E9P7l6sq6coB1SyuDdTY5XZROw3QRuzTmxCLLtcCUPaSUtG2DVBl5rwcmJyBoY0yYHK3T"
        "xhAC0+ksJcmWRVJeSc/hV34mK696Cd/9r95CfOYcYqJRuUqH3HiG6KqjPM9QOhmnq3rGt97+Ofyz"
        "b3kLb3zyW5hfGhMttPOWua/oxcCwzLEhMJ9MWTuwwvmnnyEzmn6vYNjrIXSf4bCfFFGtxzWWtq5p"
        "mpqmqTiwdpS2qtnbuESW5Z0wpQ8h0tiGvMiYTycMVpdAgA2WqrH0RgOiFGR5TqLWO5xrCdanOJoY"
        "QMJsY4K/dpik4EKwj/ONIcFVF6ZWPESLGx1n5XXfgjB99v7pL5Gn7sQohY6klmUncpCIlMEVAlRz"
        "fKgpr30ZewdOIsbPEaPE7m6gO9oKUiBczeRd/5V840nMYJhuGAvNn7jc/hEs2jjp70ldzEX8i788"
        "u2Mh6hHImNrFMfquEvMIUqXIgkGY9KhAN1+Li8ZTeh2I3e+jFXVT0fu8b0QffzHN5mn27v9Hqp0N"
        "iiM3snzjTVSPfpIQGoTJqR+8A3/fBxmMRunZFZEQ04a5oP6nFZMXMUI7Osj81d/GJTWgnozZPfc4"
        "bTPj7vseZLQ6Ync2ZmVlnczExV6dDt2YINeNbSm9JU4qnr7rLtT6gZQSLQIMc8T6gHL1IN/2xV/H"
        "wcEKtdbc9fgDPPnAveioCVt75AjavSmhbhKdREiESNlZEoUQEu8tQpHeT+eILJ6ZzgoiJfb8Jnm/"
        "5D3veBdnTl/gq657KT/2JV/Hr26+nY3nnqWQEIKnLHs0Y4nJss5U7rHWUoxGNHVDPuohvU3RRNYR"
        "sxZhclReEpqG4Fq0yfC2ZWE/UKagdk3KGctl0i9rg5QGokY1Al+3qfXeZcdFFmpTQCicbannc3qD"
        "Ibt1lT5HYaFWTE9kO79Col+sKwdYt5TSOJ88Xj4mn4ZWktIo8rJM5sMo8RIcaYjrA8zaiAwt0hiS"
        "RSpJ5EWeQ9uCkPT6/WRUzhXb2xu84LNexrWv+iwe+sO/Yo2MKstotndx4zm0FqRE9QqCdQmOqpMf"
        "ZGbn+PkM45LhU0qZosqdRQswXS5XbjRtbakmNZVr2Y0BnSny0RL9QY+yLOiNeomTl1KdaJ0HFHVV"
        "k/V7+KrFVxUxL8iLkihTi0xlhrLXQ3jPbF7hg2C6u0dwDlPkSKXQmaHIS3Q/wymJa20SdQxGqDyD"
        "NkVx0LXshIhdg7WbLaJom5bRq7+U0Re9BVeNyV70mZz/+e9CuzFV1iOef5pca0xu8CGhuAIBW28h"
        "ak9242egrnsxdvco/RtuZ+O9v0WsZqkSCZIYKjKlMUU/CXVi2I+0SEpTLovAFlixGFDoffn54rQT"
        "cd/uzgKrpaSmbSqC7CjvsZuTkcjusmshJSNxCvIUQRBUupoHQvJKOUvsH6T/yq9NzMH5mHZnk0JL"
        "VGYI0wnVmUcZHL0utWxdRZ5nyWfYVShA8nsRLrc4Y0AIRQwWj8BiKETkI5/+FBe3tjlx4gTOWYzO"
        "u/ZWxImQqCKq8zX5kGZGQiBDILSOnVziBwX5yoDi8Ao/8cP/nuHykH/xoz/MXR/4IO96+m5+Y3WJ"
        "5x55GPnEBn53Qi4ksg4U2jCrJ92G7lGlSblc4ymDvIePydCrlEJISWuTZ1BJRdO0eCz5qMfQwuFn"
        "pjz2wF/zy8c/ysO/9HZKU/Ijl/4D+XOX2NjaTgdOntM6j8gNMQSapqEoNCbvmI5aEeoWGRyhqiDL"
        "idogTJm6KtGhsozoHdFHMAqVFYS2RVY1OsvwShKETJcX17VihOzahmK/Ko4LQ34UVNMxy+sHEUrh"
        "bfu8XUruv3dXVlpXDrBu9VaGlHGQVHIupk1VCXKtQChaF2m8SzJqlbiIcqEi6tqPNkZoPXjJQqWQ"
        "lYagItoI/HLJjW/4Rp589HE+8Tt/hNoeU2c5hVT01tbxQ0s7mdJO5mlTaS0uBLJeSZkNeO/HPsx7"
        "Nh+jnu6SmxxfePw8YILHGI3qDdjb2mb1wEH2Lm0RrUX3emlWYD3OCbbOXCLKmCLZpUBpg+kPyIoM"
        "qT3DpRHD/oBqNsPVDXVVY136wNTjGSuHD3QJ1DOquUNoTWwtRVaghKJtbToMhSTSMDpyiP7BY2zX"
        "c8QQpHIEsTDGdmbkRcIl4Hwg0ynYzw/XqXee5Yn/+iPc9gO/wOAz30i7dZqj3/Tj7N37ISYf+gPs"
        "Mw+iJYQ2kb7d+dMQx+j+YTLdRx5ZI5oRg+tewvxFn53iPpTGN45g6/QzRNXdb33i/UWFxz1v1pUk"
        "7IlT59A20dwvS07SEl1V6buuaPCeGDrgsIj7c72kskxtU9kZiffrvwBRpe+dIZlVM8qXfzbFsaNU"
        "zQwnI8JI0IooBXbnLHL3AurkLUQZiXb2PEByJxaJgShTzteimhFS4lyKFCF4tIRWZTSB9EwYk64T"
        "IaScKjr1ZXeYe58qlqXREqP+AC0UOyFy25d8Md/8gs/gU8/cj1WC+848y9lPnaE5fZa7Hn8WNRzi"
        "Dcg2kDeenlfEsFDADslCYmouCDeTzQ2890iVhDnJMxcJgHMW5y2mKFg+dBgfWoT0ZE3FzqOP46dz"
        "tk6f4iVv/U7W+ssQHJuxQWtFVVeMhkPqugIUyqQAybYJlGWBNBrhPabMEK2grSr8bNoh38xioIWP"
        "tht4Bmw1R/SKRHpxHudsqg4R+FlDcK6T03cKxO5iky5M6QmQUmHbGu89vcGQyc7/v2F5AVm4sq4c"
        "YPtr9+JFtEqYJ1WUmKzAe0/tQ0IeBbDtPMnQBdT1PD2cJiPr9UEmo6RQEpnp9KAaSdCgez302gB7"
        "2wv4prf9LH/5X36eM6ffQT4YUV/cprWB0Hp0bsgKw/DwOgiJI2C9J6p0Y1M7FYeyIeG6k2xutejW"
        "42PEKEE5GO6LTLLcMN3Zwwz6qH6JIsWe68zQuD1MUZD3R1hrmbctqh4TokcqgclzirIkLwrKQR/T"
        "6+1zD5v5nHLQR0nBdNYQ2oCg6YyoAhscUcS0+UVPW7fsnD1DPp4StGTiIs3JDBE8UiX01uKjLDqk"
        "kOyGhT46dIDMCeTjn2Tro39DuX6QemcLNVhhdPvns3z76zj1f303ceMZ/Npx5JkHCY98gnM/+x0s"
        "feHX4Os9UI4gGsRNn8vaF55i872/i5QK5xPDLqUABET0HRw39cgWs7WUAJ04+cn7FyB0KjKx8PY8"
        "T98XE3LMOk2mM6R0+4d1WBBEhEgG6k5hpqDLXFOodF7iRcQBKi/wp5/k1O+8jWNf/6/xaFRoaZ99"
        "mmLtBGGyQVaPkSYx9EJbd2kKXQxN9z8ZJFHLxIW0U7yP9A6dxE53CL7Zb3dK2ak/u987NxqtVKo4"
        "QqRtW7SUrC+vcO2Ja9jZ2eWhhx7gVaZkSuT6W27m5iPX8fu//RtsPnuaj7kWGotRBi0l2s/I8xwp"
        "JLnIaGZ77G1tEVqHkppelhMDNE3ibmbakGemu0dEmqYmxITnCtERgsQsGUIzYZCnfL6Np8/gBeT9"
        "EsYN5z98JxeWe1zz2ldz1Vd+BXf//K+gmgbrLIP1VWa7uynqqOvUOedx1iNwuLZBhZQBFlybPFh2"
        "YedgP5MugZlBNhZZaJzKkEYnRuZk2l181WXhEtAxXwA6AtAiY8Ez3d1msLzSwa4XApzLqkaunGHA"
        "lQNsf8UY8THiW0ue5/jg8T5QVxOCtSnYkk7y2gUupvaXRBmdlIjO01QVKIHpFUiVqhJ6OcVLb+bb"
        "v/rree/v/hb3//4fkfcHiMpR5gWD9SHTvRmuqpjujBHBI4whG/QoBn3UcEAsMqZK8lvf9la2ty/x"
        "XQ//ENnEUSHQWpMvLTGZTBmMlqgmc6QyZKMhs70djFQpukVFeivL2KalGs9ACLI8Q3XZXDFEsIG9"
        "aQoY1FKhMoPJM4w29NaX0DrNZ0zeo9dPWBuhNAGB9zUpBsLjrE0C+ADt7lYCIMcBLo4wErzwaNiX"
        "z+8rjmUnkBESqSW1cBQvfT07TzyCfeZTjG57LQTHI7/yrzjxZd/L0hd+Mxc/9Oe86Id/lWf/8/fB"
        "bAO5e4G9X/s3RGHJj9zE7O73Ud7yamxbJTCtjPj5HGrXbYypOolBdTOWznzaiVsEMglDumqKbptJ"
        "XZ/n+cW6jTX6RJqXklT9dKrK5CWE/Rt4TCw834Ws7NdzixZRlEid4U4/QJzsEmnIjWTvzg/gnrmP"
        "/NbPw12cUVeWvsrQ3hPms6TQhP2/UFlwzImtYiZ69G/5InqHjtA+cxdqvpcOr46DKLqYnBhAoMh0"
        "qoTqeVIHroxGXHP8KKEjvz/5zLMMshuwtkK0jt//pV/il85P4MIWaJXmej7ibIOSkkZJYp7TK3ts"
        "T8bUe2NEiIgQCc4zribkJiPXGVEvKPjsvx/CSGQUZFpTzwPD1RWKGMhtxbTyTOcebXJMplMEUJTE"
        "cYUSgmJlldd80/fjzm5w/6//Nk3T0O8PGK6ssLO7i/ERHX26sAQIQWDyDDevsdNZwnFJvd82RUSE"
        "TMntwkics3hrITNIYZI3blolvqIUlyt6ugc/is4nFvY5lHRq57aZ4d2AvD+kmu6hZLKz0LWhXXtF"
        "hQhXDrD9ZUwBUqUoECLz8R7R246Jlh7Ahf8ruevTDEIZw3QyQWQalefJs2M0QUvIFLos2JORw0eO"
        "85aXfgH3vfeDiLqiGC7hbc2o10MqQdHTNJiUhEwajrfzOfPxGNnrMzh2kHK9z7s//kHKLEustNyA"
        "FBhlUJlhPpty+KqruXRhA13ktHWdOG4xUgz6tFUNUqCKDOkjdVMnIYHQRB8J3hOaROA22qSN1Xvc"
        "rGLqZph+jh7kVJMZu1t7CKmRWlGUJTrLCWGE9ykmphTgbUMznxKCTHJgIVGqoC/m1DHJuFO8WIDn"
        "CRr84lYaQTQBc91LeMFX/nNOv/uXqJ9+KjHiUNS7lyiP3JCG62IJp3JWP+dbGN7+ap79qX9Gb+0g"
        "82eeYO///FaGL34FMjh08HhhgRaaXYLy+Kg7QDCI/ViRBQWja/l1t+BFZIkXMYF/Fwdw97NHkeap"
        "Sc1ou9gUQQiKhYUMkS5LC4VjQHaCBNF938VsLOHMlDHITKJ8IOgcZlvo5SXkwWtQ5RL5K76EuReg"
        "DaFKm3VApLwyXDIwl4cRh6/l2Ne8FX3sBopixIXf/AHcE3eiDh7ExxQdgu8qzm7u1dpAkeUcXF9n"
        "dXWNnZ0tHnroUUbLq3zhy27hxuJmepeewO6e5dLMIB4+g2pBBXA2pA3bekRrAYHMNNFFdrf28PZy"
        "mzZ2rUkRoZlXNDJgMk1Z9vfbbLEjtmitaNs2JR/oiHKO3d2K2kpMUSRRkA8Y0uw4+IBoHE/+1Xv4"
        "W1OgZEDkJR5BXc/I+n2WVpepdsZgFyPPDq8mk+1FuRZvOyuEEjjXdM+JSlBvKVGqmzXGgDCCOKuI"
        "Ps3t9rsNYjG/Su9+7FSplweukXSL8sxnYwYrqzjXEF2S+AfvrszAnreuHGDdMr0+eVkQfGS6s4Gz"
        "bTe/T+zDlEosugwjCSiyIg1zTacw7BDWKQK+0JhRST4aMl1b4qWveBX//KN/yj1nHmX10EHi7gzv"
        "LfPZFI1IgXu+izsUEWE0RZEOROsC040tVvolv/AL/5nrbnkhuReIXs7S+ipl01JXdcLU5IbWNTSz"
        "OUJqfNumWHI8Uqv9jSAqSd7vE7ynmlbEDmeEkGR5DoA2mrJf4uY1AcjKnGhbZtt7aXMSHuUck6oB"
        "o8nyHN9ahBBkWU5RFORljneO6d6UF97yQu5sPKPxhBtHMDCR1kecD0kZuGipdOq2emeHteGQnQ/8"
        "CeOXvIbekVuZPfsU3glu+O6fIwwG1I9+DOkjDS3CW2w7QetV3HCd9Tf/NCFGZnf8HeN3/AZ5u0OQ"
        "cO6nvp1i9SBaKILsdIZBktKGO2zT4ngRdAN3Lm+kAVTW2R68R3UtxkUECSKm6BKRoMChs2dI0fmx"
        "uqpuEUvCgr8IQNw/TPdHZhJiPcfO5+SHTqJv/FzC9inyoy8kLh2hd+3t1HtbxGpCuHQKER2hdfj+"
        "CrZpWH7j96IPHWHv4bsYXHWSB9/+Nm74uh9G5kOid4mh2bE/AZra4X3L8uoyB1YPMOj1mM3nsLvL"
        "wbU1rlsxXOW2KT/86/jN05yZzLh/1mO+fIyrh577z2x2AZkxVaM+Eq1Lr521hCKlDatuA48xfd1+"
        "J1akeaCzDmdsZ7lI1RDB0zYN/eGIstDouuLSpEKVI5Rw+LYlmkWdLAgi0MsLpvMaOZnx1B/9Cb52"
        "kGe0wiOjQrqUMtFfWmJ6cRMVA0pJ8GlaGSWYwQAxr3FNQ0ptMZ2MP12+QuiqbiUJ8xrR+o6kIbvH"
        "KKYYG9GJNYjIBfaFLl+8a/sKwCiD8CB8xOiMedX5wq70Dv+HdeUA61aMntneNq51aKXQZb9DzaSH"
        "2dl237sRY5oVISQuOozJKYyisRapZep15wYz6FGfXGPlRTfwyN4ZnvvYJ1mZW2rfYn2bsoAaDyEB"
        "g5VK7YhOoJZyupRCZ0lV1kSHnlsm0zmtkWRVi+mVmCJnfGmH4doqTd3Q1ilkU2qN9w7b2sQylIlK"
        "jo8pAmPh5u9kulorhE5puFqlRF1vHc1sysqBNSQe1zbUdYMyfRCQG5NeoyKnbec0dY0AmtmMSQjJ"
        "UmA00TlWB33c8WPc6Xp85Nx5rlMTXrZsOdLvEbzb58bFEDFSMn7gI6y96es49KXfh+6t4C6dQ9qU"
        "SLt9+mEOXP9STr/3r1DVOPEmlUFEgRc2zeBcQBYlq2/8LuSRq9j8lbfSe+HLsZtncU/djTEClEbI"
        "HBOTrysE14kJu1tzjPvYH5FMbWnTijJVVGqhWkwJxUKAxwEZ1oPMDPvooKi6Sl52ZuxFFlb3XJFI"
        "HFKpfV/iAmEVmgpX7SLzPuULX872B59AFyXRTXF7FxCPf4JzP/GV2HPPENZPYoPk+Pf/LBff9Tvo"
        "Q1cjeoOUdTaZg50RqkvsPXoHfZ3jYnecBofJDIfX1unlBYPjQ545fYre0jIvueEkh9yY9c17CU9+"
        "itnFczxUK870DvJcu8rKieNcfWyd8pmL4DxZmWPrKmWKSUnMTXoFQ2ceiBBcCmlMpHZ/WXiSxOXE"
        "CNW8SqnVMVLVNb3BgLX1A0gZiLZmt6ppg6CMgaLQ1DMLBKy3hBjJewXWuq6VXZEv92mM4M3f8f1c"
        "tXaAt/3CT2HGlrZx5FJTLvWZbm6Ti6y7sKTnMSDoLy1hZ/PEUAwBpU2qxGJACJ1EPt5jspzgPEop"
        "ooSgOsKKC6lVGxdq0O6Qj5cvK5kxKbVcKpwNzPfG6CJHmwJn6/229pWV1pUDrFvNfIa3DcbkqKxI"
        "Xq+mwRMxyoD3ONcCKdhSd3MvpTXW2n1auNKJ86YKg1sqGdzyAv7bd/4I57Z3+K5//BDl1hh8BA86"
        "KrxMTDwRAt65FC0hQHVRCrJrAUqVJLYOwQ//mx/nwvnz/N5P/wwyOOjlWO85uLrCmaeeTWgfrfDz"
        "ht5wRHCWZj7HW493CcZLIEm+hSDxRUWnjYsUhUlSZWA6GSNUoBgYgnc0k4pkxAxokYbYXkm0FMQg"
        "0HmBVIroHHYyg2DTTKxt8SGQGUfW8+Q3nOD0NPLA+Q2Obm7yyhXJiT70taK1Dp/liGfuZONdb+fw"
        "l30fFCvM73knsZmgpGD7jr9l9chxsmGJm6UsM6GTf08KhRCCohyw+fG/4dxzj3Hj9/4CZ47+Noe+"
        "4OvJrrqW7Z99M+LItTRnT5FNz1OHhtz0ulj7NJMRpIor5VYtqjK6qJfQtZbpLsXheWIOuhacxFqL"
        "EOljFlkAglXXSgr7m9cCY5bmbSThx8LgTCTamthUZJnGDtYI812mn/hzdu7+KPKxTxKkIk4nZC/+"
        "Ag5/zT/nyT/4WfLVq2m8SUKEYkCIHj06wIve/NNEN8X0+4SLjuB8qvoEjJaGnDp9DjkpeMmtt3DV"
        "wVUOTJ9j9PA7yc49zsZ4wpOV5JQ8yl5/hf76IY4UER0bJnsTWuugafAKlEjhkoGAynOUVOlAq1NL"
        "bJHwsDDphvB8AYlAS4m1jiAjWZ6zur5GbzgkuJbxziWmkzlBGYyWNPMZOssohiXOunQ5E4qIpK0b"
        "pBJkTmIv7hEODtmtx/zgF38nv/nOP2fz8SdRUuIqhyl6ZP2GtqrQOscIg1HJrtJWFUhJVuT7TM8s"
        "K7FtTRRpdhYjeJ+CahEC52tEdzEkFyjvCW1DdG2X29w9Lwi07kzRymBVRPhA09ZEo9B5gXfNlcPr"
        "/7auHGDdWl5fp3WWelonIQap3Nc6p7V2P9JAyq4iIkWNiyiJImKbNqnxhEANekiTgZTofo+NaDnd"
        "zvCzhounNjDWYyxoaZA6pLC/EDs6hkfKmJRqPuKaBlVmaea7N0Moxb3PPsHyyhpeSbKywAZPOewT"
        "Y2S6s0PZ7+Oblno6R8dIb9BHGZ3UaYCPkdB24YVK4WxDdIE8y9FZmhnECPVshm9alg8upU3Fe+q6"
        "QSqNEQIlBW3wyNJg2yaheIJH5jm+bsl6He6oq/TaYJk3lugjRnmOr5dcc+xGNiYnecfZTczT53jJ"
        "qOa2ZcXBUtIXgum7f4NTn34fcv0E7um7Mdfegh4UmNkYu3mB4bW3snPxyVQVq7QBJKO0wuHIr7oJ"
        "W89xSjE4dJQwt0jVp85GXPcdP8n4sXu48Fc/R/+a26ie/DhmtochErIeSmQp+gWHjBonQKXTBsVi"
        "ZpaI+sQk7Y4izXEEkTwznVKuk0ov1GqLP7hY3UElooTQZXSRpoJCpFgOZWeEvQ3qx+5gevc7yTee"
        "4eyv/zDaQzEYceiHfpfJqXuZb1xELR3GOod3KmXOCdEJSgzC1Zz6u9/j5Bu+haWXfC7jxz6O1orN"
        "zU3e/akHuOqqq7j5phu59Vif5c274IlPUZ17nMc2Gi4MjrEhjyOOHKU/KFnRlrapaOuAFYq+Sd4z"
        "IkQbcW2NsMl8LLMSP6sS6DakoWE6/LvqtlOhJhaAwLtAPuzTG0gyrVhZWsYRiLFhe2uL8dYYk2dk"
        "QhKcQ4nUJfHeJhtAJ3V3zmFMlkRJShGnDq8r/uIv/4KPfPoObGvJVlfAj2nnNUYZ+ksjnFYEF8hU"
        "QkONd3aQwaNNF2ArI1F4pNRJbDSbdsr6CMGBUlhAFAWIgBOASP41qQWiFcTO56mExHuP924fRya0"
        "RARPJGDblqwsMVlO29RcaSVeXlcOsG5Ndncw/QG90QjX1jSzOchI9A3R2sttJClRyqCVxiiDB4II"
        "hJh4iCIk/AxRoCRcePppvuW//RTZJFJemhGygmpvi6pq0NYjREAqjZIapQ1aG3xI86zMFFjhUkuB"
        "CG3LcHnIn/3e71C84ATl0YP0L425dOo0B1dXmeyOidYlBWDjOmm/Spur8wjZsd18IEaL0RqpFK0R"
        "BBfR0RAJKGNwzqNUav+VZZFUmNbRWE+WlajYzYgkGKWwNrXeQtvi2pSJJjOJ2kdxRba2trHtKnlW"
        "orSmaR3RjlktDSvXr2KvO86nzm7wqZ1LHNnY4SXLmhcPPSuXTrF39iEKFPNn7+PU238cefZhqo1n"
        "Gd10Kxsf/WtoaxoDsm0JXhOjRM1njG58GaNbP4/Z6cdonrkX9covJbpAO7mU2reDEWH9Wq75od/h"
        "6V/9XtonH0SM1nBn7iGr5yiVobIcD6h42fslYyJzxE7Awb7IJ1kBJEnZZ30ghk6k0RHoI36/Wttv"
        "UXZzNtnNTFJVkmZEQSqyvGD6x/+JrWqMICBf/DqOvOJN+OkeZ97xKxw7ei3h8TuJ8zE2pu+BUUSd"
        "pfTrkPx3br7JuY//DSe+4OtpZ3MkkUYW6GLAy198Cy8aNPSf/RT5e++n3tvm8Znh0bDCxaV1Rmur"
        "rPQMeEtoJ9QtICVSaiIRHz1t04KzycjPYkMX/+N+G1IlSoB9B9SCfCIE3jmGKysMhj2Em9HLJNub"
        "F5BFn8HKGg4NWQqZxAeilPiuLacQRO9oO6EVSpIXBUFGQgiYQmFnFXIvZ/P0c5y46QbGw5Lt8Zii"
        "0PuG4qauEcFjY0O/N0SiUMROoZq6MBGBDxGpTKq4u//mnUM0DaKbYcfO6C7wSO8Itul8ixJjdOpO"
        "+E4sJkTyxbVc9gzaFisERVZg24WI48oBBlcOsMsrRPy8Ri3l5KMReV6keIR6Tu1suhlKg84KoojU"
        "dQ06JfYKBUIpMt3FLoSICekZfM3nvBHZRt73W79Hb2NOlIJytIRVc9rpDFvV0FSI4EGAyfuUwx5t"
        "k5z8qE6yHSJBBgpA781YGY04esvNPPeJu/DPncX0epx9+ixI1QVyCvrLy5jMsEg4FjJViq61HRnA"
        "dy1Eud+yREqUEigZEXmBnTtyk3xT9bzCk76XDB0M1ijwgcwYirLED3oJIYXosp4szqfqdV456rZN"
        "fjuRkqiFlDQ2IJwnY4dbT67SZMd4bmPOX2xc4u9OneHze5Fbl9bpZR5V7zF7568jtGTn/W8nbr8S"
        "t/kM44c+wZEvfyv1dIyPFcSWUJbs3PlewqXzHPzcL8OjiKFF9UeY276IoHtdNQVEkDHD3PYFHP2G"
        "H+apH/tyRNmjnuwhLjxLkUXI+gD7G66XnTpVLBSF3YYaSPLtrgMYfOyEGpqII0q/P6yPgsvU8pgu"
        "Q8mblggfMkZCWyOUwBcHUCqn/8bvYu2134ita6Iu0Xe/DzfehoPXUywdA9+9rx1IOhKRXiTSvFrl"
        "Bd/5NgKenfs+xDDvEepdjmzezdGzjxCfvJ/tJvJ4W3JxcA27S0NGy6vcVAqmzQzbtEDKCUvRQF23"
        "IEJtLVXTgHUQLaaX41uIjUP4iCwKaBVChi7TKvnSFmxJSVLxrRw+SJYbRDVmmGecPb9JFSXMHPMG"
        "Rmvr9HoDxps7KfPOpMo3hnRISW06oorAB7DWp4uha8BGTCaI85pQSl568838+Fd/O9//Sz/J/R/6"
        "JGG3RghDUZQ083kCFPgGVUrs2KNEd2npxF3E9L4rqZOiV6YZpiCiYqRVEeEEwjtwFu8sdB0JXRRJ"
        "5WjyzhvoeX6H8HK70Kf4F6XJsiIlMrv6f+Jm+L/OunKAdcs5iwqR6CzSZAiVBBCD0Sp5OUyBczpD"
        "aEXrkrIvdEVIks5GvEuSYzrquCgMJz/jMxlf3EY4R3QOdudE59AIVK9PZnJC65Kgo+0iGTrvi4+p"
        "okOnuAXlFG67ovYVn3PjS/ixL/82vvb0W5ksP0kbI9b7BBz1lsFoxGBlidl4TNu2+0KNxdwBlVKW"
        "Y/SIxnbznBYtFWhNr6ep2zlZrsGnLbW2HqOL9EurlFKtpaGeVcmALJNSzItk2syMJB8U2HnF3LY4"
        "54lCY90cZRYy4jTMFxFabXDzKWJe8YKlgpOjA1T2EJ+8tM09F89yxO3yktUBx/slvczTnnuI6ekH"
        "WUFy7o9+miP/7D8xuvEVzO75a9jbSEKW3XNc/Ng7OfLV38/Sba/B1xV+cJhr3/wfcaKHeOZu0CrF"
        "5hiBjA4herR6xNqbvpvy+pczf+Dj7Lz398nP3oHJ+vteMEJSp+7rB2NSHy4ECPPaMzIKiUzgX5G8"
        "XyJK2JdTLwj3KTZGRw0kfqSKkZnukR26nrquuPatv8Hpv/vvZAevYvzAHZx639u5/Z//NBqDaxxr"
        "r3oDMUC7fTZVcd7S1C0+KxGTLWQMmIOH6c8ucep3f5zs/COocsSw2mD3Q2/n2dbwsFtlpxxhl1c4"
        "OOyxHjwizBlPE5RZyO53Ic16ojb7VaQPpFaZyfBVgyy6PmFIScdap9kyOiPr9VKi+aJj4D3BWkaH"
        "DpCbHFdNKfOCZ85sElRO3i+J3lFXO8zO7DEarXD46qtw1ZyNrQ2Cs6nb0F0IUkhmUrY6azHGEEIk"
        "to7hcIlaQTuveeCRhzjYG/L5n/+FfPque+nPHE2V4oLq7W2idbRVxXB5OVkjBEQki9y0xHgWyQvq"
        "PbpjK9qmRfiAHvRweITzSZ0sJa5qkUVOMJ1JWaT5rVY5MXiE75SqUnaf17CvHl7MpruJxv/268oB"
        "1q3gu6jzrQ1YWgcpKMuC4CLOBXwQNDbdoiIRlXXQ3w4zFGJIve1MdzdfST8vyaqGD/3xf0dujJGu"
        "M0F7AV10Q6aAMoOioLV5EnF4j1CamLp/iJCqpBQx0VDGPo89/iAffOIuJpc26A17TDamaWgiJThJ"
        "3htQV3Pq+TyFM8bUzkm5RKQE5K6BI4RCkD4ojRX4piY4QYyW0dIA51qkAusFg/4IZytcDClyPkYI"
        "XbIy0DY2qTddxbypyUY9TJal/n9esrK6xqXNBhtj2gj9ojUrkDGkuBnANS2EQCnhpquGVAdvZm9s"
        "+YMzz7F+aZsXZA23r/Y5OlRJzXbuMc7+9LdRnngRbJ3BiIAKkdHnfj3ixEsIVqIyDUoSp5s8/Tf/"
        "heNv+r5Ex4gd9R2VlHAiokXyL6F6jG55NYMXfgZnfv67EBuPo0wKhpTEJAdX6Wf2xCTg6VqAKtM0"
        "tr7s8EnDr4SX2pdXpxZhjAEV5th6Qqv76HKA3TnH8E3fzsHP/Qoe+bV/h+ytJ/yrjfjBgPVXvI76"
        "/HO0Zx4kX1pi5+PvZLxxjpOv+Spk0glx6HXfwfpVR3ni1/41au8iZ/7r9zD99IcZ+h3MYIkLs4YH"
        "2x6b5XHG5QpqMGLZgI6OZj4DOlWtFB0tZKGeSz+zDC61Q1XG1sRiWw9Fljb3qiaKzhRct7hOSi8Q"
        "RJ08hFGIzrsVUUYxWBpQbW+xsjLg1DNnkKJMkGjvsK5FaIlBMN3bppnPWFtf59jJE2xeuEgznaIE"
        "CNXNGZMbO/FCYyQvS3zwtPOaBo8Y9nji/of4jB/5boZrI3p5htNgXYPWBpPlNI1N1bYLCC2JHSaN"
        "roJWOjFCdZHTzOed4Ts9T/iA6JBt+54/51LlqiTROWQErTXKaJSUeGtp7CyNIQBEJASSJ69Js/kr"
        "6/K6coB1K8uTgdi2NfPxDnnZZ+4d/eEydjbDRY/RGdG2hLDwtDikkkgkyhiETjlAMlOIPEMvjzh1"
        "/mmaM2eRe3P26hbROrQXZBKkoXPopxujVhq0oJ3PcIGO8qFS3pLw2LZG5iWqDmzeeR8/t32ezbNn"
        "uXp1lXoO20YjQiDTfRyC8dZOgsR2dPRASAABIZF07Z80wGHhv4oqBeYJQhc0KYi0tA14F2hti7Ue"
        "5xx5nqW+v0qgV6EMWqR05+QFM3gZqSZjlNbc/9Qplj4muOGaQ6z2OmK/dUnRFwQ2RFBgdGpjBgEg"
        "qKsGKSIHVjLWDl7D1vgq7j2/xyfOb3JgfoFXHJCcXF5iRVji03eBUdRScfo338rolW9k6ebPhb3z"
        "zE89RO/a25F2TvOpv4XP+mqi1vs6diFUV010d/e8hz33CI/9wY9z87/77yy/6k3s/cXPUOR5qrr3"
        "RWQB38nu5SJpmUBwDQ667DO/H5uyb/kSApxHuQapBZVegttexqHP/hqyq27izB/8BCEbEXSfQNsR"
        "MyJ2PmH1ZW9i5cbb8Tsb5MdvwGKonn0UsXMe8j5i7xz1k59m5YZXcuodv0pz30cYKBDPPsiol3Eq"
        "Dji1M+TU8GZ2MsWJI2usxpZop9hGYBc/X0fvd127bOElkTIitaa1jrNnt3n8wg6PPPsce5PkBA5S"
        "IQf9NKaazpEWcKGbBaUD3ttEbTFFjs4zTG5QoWH1wBIXNreRuseg6NF6j3M+tcadQAtBqRStrdnZ"
        "20ZPZyyNRsSyZLy3S9VUKKXJTY6NCdNlrSW2AR89UgvQEuYNZtjj/KNPcugrvpj8yJjx6W2Cgta3"
        "lKMBbV0RiTStpSxy7HSeuJYhSeNTWkXEO0vZHzKbjlMVtWgnt20CcwuBnc2AgCp6aJkUxgEYLS2B"
        "FEx294ghIFVKLvcLm8G+1WJBA7qsXvzffV05wLolVHoplBEEZ2nbhjJbom1bBsMRO7s7iBhwMaRc"
        "p32fUNqEReeSD1XEC8Gsrfjsoyf4tmtfwl2DP8OPhvTyFM/gpg1VPSNWDilBa4NSSTiRy65iaVO+"
        "kWu6G2qISTjhoala1NaY0Ms4cvIkx66+hsfe93GO33gdmTDEyjKbzjDqKLaqsK0l+IC0NrVrgk2i"
        "gu4wE3R+S5lEGRJNa2eMRj1mszlLywU7u7NOPu4wKhm5VWbwTYtSKin/JKl6jEmMICSpbSoUaMHW"
        "eMbf/OM9lL2cG645zI1XrXPt8QMsDzNkhNDaJMt3qjtMFh/Y9Fq3rSc2gSXZcugFq9jr1zlz8Tjv"
        "OL3BiVnNyaHihiXHiqjp1zXtQx/l0sMfZnzoJBQF8tQj5G/6/6BGa6j+CMWixFXEIIgiVVNCSILy"
        "hGDRywfpXf9yopWo5XUQCcy7oDjuiy46UUfSH6bv4SN4KdOL6z1RxP1LQaAlVFPabI3smquIzz5A"
        "duvncPz7f5npmSfRq9ew+vIvZnzpUvqbOoGIigKKgskTd3Dh/b/Pjd/3i2RHroNmhip60F9C+Qo5"
        "3uH8b/5bfJYTN8+zVihmxRLPxpKHaslzbpne4XXWljOWXYNtd/ABZBBdVErqcgrZpTPsexUTOm2v"
        "ann27EXuf/wUp85u0QYBJkuqPO/Tz2vTJhytSw/HwpWN785CgYwKbwPGeAYysnvxIssHDjNaPs6E"
        "Xeb1BCU1QqWYGiVTxe2jYLSyQus8k91dqsmYwbDPaHmJ0g8Z7+ygSNBl79Jzheq4lZFkEnYBMbdg"
        "FK/5jM/h5Gu+mv/j3jdT1oamnWN0TtkfohAomVP2C/aqGts2SUQqVSLQS5N8dDGQFwXV3NHFRaQ5"
        "VsKzUBQDhJHoIqff66O0pm4qWtfQTmd4lz6fCQ6e8vnCPkprUfk+fzZ2ZV05wLoVY1ISCiXJZIEX"
        "SSnWNg1lTzIaDXHWIrNkYI7O4YNPoyWtkvdJAKqLaTDp4VuOGW5nymR3lxKJBkxpMPkQFRN70ceA"
        "dQ5rLVlWMJvPkEqiuyykYFP2UVYWxCigbbFCIvo9/s9v+wFuuuZa3vjph2j3NqCpcE1L7EjYeVHQ"
        "G/RTm0ImX1LbtARrsdYlP4tNg3TfVQnWejLh0gEnkyihqR0RaKs6bdRGkvWL/aBHqQQihpTGHBO0"
        "1tsEPg7dB1lJTSwkFsXDp7a579HzHFwpuOHkAW6+/hgn1lfpZ5629njrCVIiSdWnEBKtFlDXnLqu"
        "kQJOHMi5/qoX8sTTT3PvfM4TvuCQMpyUJUcHGevCIvfO0FwSoAwbf/1/UT7xmQg7IfZzdDsk2DkB"
        "h60T8iqSoMjee8zKEV7wzf+Gyikmj3yKTMYkriCZmRGJwpEoCl1FHTsRh1LoTOJE6PYwCdET8IR6"
        "jjt+O1e/+T+RnXgR597+H4izMTJWPPhff5AXvfknsdGjYpvaYnR/r5RomdFeeo56bwfhK9q9c+he"
        "joyBycMf44n//CByPsbEiKgl46Vl7gwDnm00Z7zA+YLjR9fIckk9niBE8i9CwMsO8RWTZSQKQRQC"
        "ZRSzuuHS1ownT2/w5LMX2NwaE0KyYigpCG3qTNB5G2PT7tNJQieM3JfNd/9fSIW3jthEos3BC+Z7"
        "FaKXs7K6xuZGS93Mu6ot4l2DNpr+8jLepjRxYzRSwnw2YzqdUvRzltZWCUEmQG89p27aNN+UErxE"
        "6dQGjLMWWWR8/AMfoHz96ylPHiHe9zS2aqhUoCh7tNOavMgIwGB5mXo8TjPvLkF8Pp8nq4OUaG0Y"
        "LK127MIkorGtgzKjHPRpbYuMkbZpsOMx9XyGiAlPF0NqPWbakGXJBhBERjVv0pjCX/bNRTxX1pUD"
        "bH9Z0WUyxYh1HoRjvrcNUtM0c7KiQEpFUSQJePSWQNc+CBClxCiJUyFtPNOaj993F19nf4Z5O6c3"
        "7BFnDdW4wrcNInq0ECDSxqEk5HlSI3nn8DZg6wYhk6pxuLSMbxx5X9PM5uRoXO244+H7OHnoKGVp"
        "2PEVm2fPYXfHiKgwUafZlkibjMkMWmu0NmT9glwkdSNe4GKXrus9TdUwKnPq6YzBsGQ8qUDrBPf1"
        "ERdskmb7FCmpOyGDC2myLOg2rC7RmcXAWSQRiclLICVeb+zN2Lh7l08/eIpjB5d5yQ1XceM1Bzi6"
        "UtK0Dg9YZzE6UeyVTHEgsYsjmTctWZhiYsQqQ+3hqSB4BslQlJw0nqv1nDVZMfAN+TN3Uj95J728"
        "x/Y7fgWzdgB75knmT93L2uu+lfnuJdp2lsCupqDePMVz//TnnHzTW3D1jDyNENMhJeloGUmZttiY"
        "VUxBqDFEsugJHeE9/aEA0dL0DnHdW36Gnekeg51NDrzy9Zz9wF/QOs/KS17LcOUA5/76F1i+4WV4"
        "pVN1HxwxtrhqTvniz+OmF72KnXs/RHjibi794U8yeeohsu2zmKgQWcFZXfKUyzk973HJSTyeTBhM"
        "dFjXIESBRKeLh0tV1qJfFTsFIzHQBM0DT5zmvkdOcX5nipvb9PtIhdEqHVahM3qLCE4mG0MncIpS"
        "dtVc7LrWqrOlhGQRiZ6l/ojxeEJ/NGRnPCfOLW2vx3AwxBcZ471dfJc5NxgOaduWtq4xnU0ESDFH"
        "ROp5AhwfOHwVo9ESCJhMp7RVRV1VNG1NW9f7Xs18nnHHHf/EzmFFtj6i6rLWvIuYzNDKGucqojQU"
        "yjC1DhtSJl+hNf1+P32+TN7RVQSEgHe2C8kNOBcY7yxIP6KL2vEYmToMl3PaEhElGepDmsuSctck"
        "XezPFRvY/rpygHVLdnOg4BKTzbqUomvKHCEErm5wzqGlYLZXpaRho9PsS6pubpRacoXMsTUIq/nl"
        "H/gPvPtv/5y//ZXfZFAMIbfgLbapsW2LcwHbVNjGUpQlgkCvVxJjwPtE51AmBe4FBHVdEVuHbz3V"
        "0+f48D9+kH/49MewoqLuA4VBZhkqJGq3kjINz0PA1y2Nq7qWV0zILCFBKRACYzQ6MywPSzJpyYYB"
        "rRW6GLI+6ievm/dE70FEqumsM18Lous+UaHz/viYukX77Y4uO01KhEw9fuE9QhhUVmJj5Olzezz9"
        "3CUOLPV52c0nefHLX8iKbRkgcXhcCHggQybo7fOylRZVkJCQR4WViqmU3BsMD88N6/mII37OAVly"
        "TeFYFpbmk39JrTRLoeXc23+MI9/5NpY+43X4U3cQxucReYGe77H7j7+Hfc03sPpZX8He3e8l7/7W"
        "JODRnZwjTb78IklZxuSFI4lJfOcRgkSiKF76GahjL2Djx76C9pqTtJXDGI0IOS/4mn+JqyZw7gnk"
        "rZ8DweP664iiZL6zyVBHlBaM/+kv2X7Xb9Kb7CLv+geWdclW7xD3i4zzuuT82DGjT4wBLRxSGKJM"
        "z7qIOildQ8rainRnawQlJDbC6WbGLpq7/+FTnBnXhCZQDFfIe4IY0zPVTOcE7zpfFKk7EUlpzFJ0"
        "37MTbvj9D1t6z4QmRE9mFMpAroYENNZ6ermhme1Rz6HolSwtLxMDuOiZT2d4QjKux2QqFnSYLgGa"
        "NMcdb21w6cIZyrJH2evRHwwZLa9Qt5ammVG1DU0M2MkMuSU4Uq5w++d/MX/1sQfJ+3183WCdoz/o"
        "MxuPMS5QK0fe65EjkiozeozJsM4iu46KtS3e+XS5Cb4DQSeyiBIS73zyY7qW1jbkmd5vQyulaLvu"
        "DiJ09p30GfYiXDm4/m/rygHWLRETULTbYgCB7kL9ROd9MkW+b7QUSIJLpX/geXlWRrE2GqAHOZOt"
        "PT5xz6fYaOe42ZyqjsQ6kKeuOpkuKHqKGPu4tsHonLZtkUhk9CjlaSJoIXBtQ9brU9UVRa9PM54x"
        "qWbsLW9z6oGz3Pr6z2Xt2hu4/+8+xJAcP50jfGrpxYVPJaY2ZOhkxrLbsLxtcS5FswTfMigNZaZZ"
        "GuTMJjXTuSTLZUoINpqsKNG5oSxKvLe0bUs1m+Nah4jJfxSDR6GQQnY5Yak6kUojBARvuw94xMu0"
        "4UtlIBo2Zy1/97H7OHfLEcqh5uozY64ZDLhqWGK0oPYt0afwy4SyEsmT16YZlGORcOzSbELAxUZx"
        "XiyRU7Dc1LxKjbl5pHDe03hBOHUv53/mO+hffxtx+zS6GmNyTX78RRz5hn9Pky8RsxyhNQtSfeyi"
        "LYSQXdXVEcNJh4DJDNZXKCS+e80XqQaqN0K0NXmeM9vaJV8+gM1Koptz+p/ey8nXfT3ZC15JnO+i"
        "Dpzk1h/6NfzFZ7CPfZpL43PYP/lP5FvnWC16xNzw3EzxZNPnsdGQs3XG2qhPy4RMpnQAv58AIogy"
        "yfh9cB2BPiJ0oujPW8czu9vcM95i46bjFOdmnD+7Sb62hlkd4OuU0BBai5KS4eoKs51dvLNIqTqL"
        "U6o2g09zrlRdPF94kIJDQUHw9IcFGMmwv8bmxiWMyQmk16nIc2zdUM9rev0BWkuytRXauma8tQ3e"
        "pvdeqKQa9Q6MpBgtQ0ht8Pl8yt7eNibPOXzVNUynMySCXq+PiR56Gbt7e4idms/+4tfyl2u/gdEZ"
        "Ra+HsSkp2uiMejzuzMppT/DWEXxLPZ8ndFXsRhGhm3V2h7kWaf6XkqZTm9D5gNY5MSRPqckNtmnJ"
        "yl7C0YUOLSUkRa6pOwGNEILQYeeurCsH2OXlXSd1TjlgSsp0ww+dyi4GjOlhfdqklEi+mEBMEPqu"
        "pVYUJfPxmOlOjTl0gN/+o99ieOIYrZEwnePqmkkdMUohfTJeKiMxRUbWCTo6gTZFZjBFwlhpnaGl"
        "pp41jNZXqcdjBoMhk3Nb2GqPL/vcL+Ytr349Nz/yDczP3UMuE5YIkRBG+6q5mGYpxCR7FzKFGCol"
        "08yjhUxKMilQyrAz3aO2kmo+63LDQPeGjJZHzPfGmEyh84yV9VWctcwmU5qqTm2obtNctKWC9+Sm"
        "TLdT39EERIqfgMuQUqUVymmeeM8drH7PF/HJrQ2GO1NOXIq8uL/MC5eXGRQZzneSfdLcxcdFyyUJ"
        "KgIRpZI/B+Ex3WGzq1f5tWcCt2ZTXnkocn0pWR0aqmYXd88/IHNDXxm2/v53GH7m17D6stcTe0PG"
        "px4g0gIZCzFCUoml91EISQyOxKcH29R4lV4EGdnfyAVJweecg1u+gBu+5p+zfd8/cenj70YFx95d"
        "7yW8+k0s3f557L739xl+5r3YnQ3O/un/RX+2Tfb0Dj1TMsmHPOAUT84HPKsPM81a/LzCGIcJkTZ4"
        "nAIZZdd2vSznj5HUkNIaF2B3e8KDu1s8Pt7lnGuJ1xzkUOyx8/47k2dpNkfpjGYyxc7ngMJKsE3L"
        "YGWJ6c4uvrWgZHptYuI9in0hQ9xXMEIXCEpAKxiMCoTJmc1nNE1NUQ7QUVKHZGFRKvEpG2tpp3P8"
        "fM41t93Mi7/sCzhwy/Vcc/W1ZEIzH0/YfvI5Hv3YJ7n3k58gzOYUSytorREk39rm+bOMVlfYOHse"
        "pEIYzejYEdZPnuST993J3c0O2VVHGXGJMJkTbM1kPEZYTzOfpgPKhw66vTi02E+rFkIiu8/U5Ty5"
        "Ra5Z3H8JnHMobYhCIpVGSkWW5XjvKcqiq+A6EWg3Wws+kBmNlIHx5MoBBlcOsP1V9noQwTtH26as"
        "H+dcJzlPpHHV1fnGGDoTT2q9iJSwi9Bk5ZDxeIsyz6nGY24rl/mNH/xZvvPs9/HI33+YrN8D2SID"
        "Xc6Px7lALiU7ly6ijUEbgzAK61LlZPIiCTiEYKRShTOfTlhdXefS+fOooeT3//C/EVEcP3KYMweW"
        "cHGMn9aENiJFui1qk0yyi587/TuFMMogwHtkDGRGkeea8WROHUBnBnzq0zuf+vZ2XmOrGjuP+Bgw"
        "eUY56LG0vIIbOoILOOdwwSM7kG80ySPXzFKaNSxUkIsXMlU0IQSiyWmf22b0ocdYec1N7Dz2LA/M"
        "Gx7YPM/xM+e4dWWJF62vcriXoZQh0sWWdIrF0FE+TJZRVRUyaoQUeCHAWW697RpiVvKXpy7SO3+J"
        "69UOrziacXypT6ChCRHx6Xezc+ffE45fT2/9anj6TopMdwbZmKI4RHdRiMnkKqQghTYHhqMeYj5d"
        "4AFZeIekTIIUlUm48BDTx+5GNjXOt4i8xLRTmrMPYaSAUw9x+ie/kdhUjHSgLpd5stI8tit5yuUs"
        "X32MpeMjrtdw9sI5diqNEDq1njOD9S7FuISYfIsiImQkyzKa1vLE9iYPX7jIU3sTZsMescjQh1ZZ"
        "uuoY7Xvvo97dQymF9R7f61MOBtim2Tc1x+CZTaasrK2xu7WNc7a7NMVujiP2L1LEDl8bJdIYvG0Y"
        "9nMKk+GkZm9ni7ZpujSCLCU+qIhzFqkSL7Ascr7hh7+fF3/bl9OePMYqQw6SIYjM8YwoOEDk/o99"
        "gl99209xx3s/gF4aJCGKSIDuuqpZO3SIrQsXEUaxt7lJNjL0Xng1/8frv4a/qP+ah+56gMHEEeYN"
        "bVWTaUneK6ln85Su/Pzsl+5fizmWlAkBJhDJRuBTVSY6ua/qZPKubcnznPm8TRCEPImTRIAiy4gR"
        "6rbqwM+eTEYy5QjxSpjlYl05wLrlrO826FTimywD0mfPW0eeZUTnU3tASEyWY51FCZlIGT6Q9wa4"
        "NklhhVYUvuDpex/gdx/4AOeHOikbu7mUCKldGbWgV/TTjK1tsbYFYhJAKMXSYInJzh5SKYYHVxmO"
        "ltjduIDRGt+0NOM9+v11dh5+gp/91V9g/cgBZr2cLM/JdY6oG4T1xNamWYpPVgDRUTmUTAZto3Jw"
        "FkTixUUpGM9qAqKTRSe8EUqhC0Mzq9AmSwdFjHjrmOxMsK0niBQLoU2WLuRGgxCJsWhtN8iP2LYl"
        "NLZr06YBv6RrcRFResCljz7EkRuPM736AP7cNnJ5wPnxnDPPXeRT5za4ZmnE7VcdYakOtM4hVGrf"
        "IQTSQwyKvBgwm03JVQoCdb5FuIaj6z0O33qMzclh7nlum/subHOs3eKVB+EFQ0U5KsmtwD/3OPHs"
        "E+giB6n3W0VKapRQ+LCgaSQFItEjRMF4d8yyTMP+IASyu4GncGdP1Bq7vZ3YgLnBtGP8fJN8us2F"
        "X/2XhFlLmfXIpWPX5Lx/UvLAVDPpHeDgVYc50pMUscXPLlKLJC83MiGZ6OwMTW3Rg5IYu4PFwxjB"
        "o8+c4rGLG5yr57jCoI6vo8oeXnn00VX0ExfZfOh0UteGdPw616KEQiwCO0OqjoIP7O3sMlxeYryb"
        "xBaIRcaV6Nqs3VYfPEVvAJmh9Q0rK0tENLtbe9TziiLLiVHgvCM2nn5RIKSmqiuOv+o2vvkn/798"
        "3ss+k/vOP81T993D/eMpe9WUOlpUplnrDzmxfoyrP+Mafuw9f8Rf//tf5Hd/+ufQwz6Z1uQ6Z7yz"
        "w4FDR+n1h8ybObLQuKalnVV8602v4OlHH+PB7G+RCqJMjE/bIdD6SyP2Nne6LDOxj6+CNL+CTi0Z"
        "Q4IPxETrCF1HQqlFJSZS27WXY/IC71xigwao2hblU0fEJVwOQihMqREydPP66v+5zfH/xevKAdat"
        "st9LD141R8lsP4gwep8G33mGd7GLnk/KvehA6GRYJAbyXDOZTJAi4huLyjPqC1v8+fvezc+9+Qf5"
        "4+Eh3vff/hTtkvJI+xRHorOM6WSKzFIwntYGFxz9folvaryt8FYwueTp9Xq4CIPRMpOLGxDAqBzh"
        "AnFvzIHPezWv/bw38If/+ReptsZIazFC0h8MiNaSR1C2TdBfZ7GtRShJMegz3bjIynKOlhJ8Qkch"
        "NN5apJBEIdCZSTicENAiKaVSy0SiTE70KXDQdU6pKEEbxWA4ZDadooSh6JWILCVBh7qhmkxo6gZC"
        "UjUKn5A7UQu89Wz9/adZ/e7Xc3FaQWPJ10ZYYHt7j+29be7bvcRN5YCb1w+wjGIJi2stLZADLlyO"
        "JokxdggwgbORtq1YVvDKm49Qy6s5c26HPztzAXFmk1evRm5carh6tIQILh2QQiafG3I/mbuzTSFi"
        "EhBEAjJCbnIIib4vu02r+zFgOidScs33/iy9suT8X/0SPHUXz/z0dyMunUFLj1clZ7zhE1uaJ1mm"
        "d+Ao/YOKq4YK30xh5mlJM9IoBT6kmacyBqTEuYCQCiMTaHbbBSZoHru4zWMbZ2BQwoEVspUliuUB"
        "s8ah13sMVc74E3ckAYHSyWjeVczpd46wQBqFgBJgbcNk19Hvj5hNp3jnkYKOF5iqU6JIpPheTjWd"
        "sb66DEIyayPjyRSjEgRbRknohB61bZmPx1z9+S/ni3/vP1Ibw698+K+458wT7NopVkaCkhg6nb4U"
        "lM/kHFhe52UnX8j3v+1tjHojfvHHf5S4fgBCpMxyxjtjlg+tUW+kaBclItV4j2/8rZ/m3NOnKFSB"
        "s52xuDuMm6ahLHvkgx5tNcdIiWPROhT7B9PCsuW9X/TQ99vji68RQuAINK2lP1immk2IISQhl+hi"
        "eJSkzHsdtkqAd1RN0x2UVw4wuHKA7a/ZbIKMqTUgFkNXkkJPZYZIOmxCCOjcYKProirABZ+I194T"
        "vCUzGc5FmtkUlUvi3U9w9VvWOPjKl8DfvQ+5XWHrimChn2UpLFMLBCZBP7sZST8vubS1gVAJmNsb"
        "DgjB0VsaImJgvrtLf/0AUmqqqqXGs3tugzd997/ljk/dwRPv+ntEYVBIJtUM6QM6SlzrUCT1GRLK"
        "vMd0Z4/oGkblACVgUjt81GRZho+C4C3eekwvxznPgq5NZ4TuemMp2kKqlHYM+OBSBLtNUTWIOokZ"
        "tMBkJb2yoL+8ROZanPXpltqlWgciLmS0z24R7nyG1S+6me0HH8c6MKvLaYZXFoR5y8OzGafOnuF4"
        "b8gN6yMOlj2KumE2q/AEFJrgSQZlHzoBSCSgcFEQZlMQcO3BnKvXTzBtT/DpM9t8emeb63a2uXmg"
        "uHE5UsqAdYLgZUpd7jxhEpFEC1IihEGIgPUtRfCoEPCRTi0HWmfsPvpxyvv+AVMOeeyvf5H8sU/T"
        "NwrdThgHyaenI+6tCi7oHoMDaxwZDhhkDmcrmonfn5lEbxEqIwpwIeKDoAoRIwJeSqLO2QmBU1XN"
        "41tbbDQNToI8uILoF4RBj2x1icZb1EqJObwMn3gGtzsjH42IrSfqVG35NgF6kaqbnyZVXWhbpFCE"
        "EKmaipWDa4y3d2nrtqOQkMy8MVBkQ2Z7ewyGPWSW0wTBZDpDSp3CVpOqBBkUTkWqasboBcd49a//"
        "KJWO3H/3J3j4/DMIIymGfQolkT4QUUQjuooncna6wXP3XGC2O+Wn/s1beeSBO3nvX/wVvZV1tFY0"
        "ztK2NctrB9jevAA2EHfHvGCwxKC3zMZ0igwW7/3ltGofqeuKwWjApfkc7+NikrBPy9if48pUdfkY"
        "gS6otpuDQbrwZUoTXBcSO50yWFom6/eZbm8naHAMzJoJC4mi9zbFLv0Pgpj/vdeVA6xbwbqUtEra"
        "YBY9D6ENZaeEMlkaBmN0ahOKJPpAQF6UzOZVlw0lcD4R7JlUbD/6NK/7mX/Jm771Ozj46lex8YGP"
        "oIpBSuVVitmlSVIX+SQy8N7RHw6oqgrfzXKUyRgsLTGtpuRKM9naJR8N6C+NmFdzZPQUNuPp932Y"
        "H7j0zexsbONNIJQZmY000wQXjY0HGxAxIIInKzLQEl83jPo5RqfKYlI7opC0db0v5dVaoHJD3dRI"
        "lTBA3sb9tqgqElpHKplmgt0HNisLXG3RUhFlSEF+AWxdsTOfdR41hehiOdou8C+lLEvU0oCd993N"
        "VZ93G+2N1zF99Fl0aSjlCvOdPaJOiQCzWcVjO5d4bHODqw4c5MRwwEGdce36EvONCx3JxON8pG5t"
        "OlRiOjCjkBBhXqXonB6e265bwelDnLs05h83J/ztY2d52VLg9tWaw31JiB7bWlxUKJkkEj6kOZhe"
        "VFukmVMM4nIVKDVqvs2Tv/GvGLRzloRFDoZsNIL7txSPtOuc6xWcfMERrpWeXESCq7FtREhDluep"
        "bRUS3DUKsLYl+oiWEj0oCSgubu0xRvHgk89yqZml0MqyRPRzxLBADHsMVpaQSlE3FnF8mcF2y95H"
        "H0lzu3lD9D5ZADoDclb0yIzBBgeLHDufzLV5UeCsY15V9FdG9NpAU9fU86oD0UrquibLI3lfYZ1F"
        "izLl7cWIChGhO4SYT1xJmpaX/uA30h5Z5q73f5DpeJteXuCyRDcJz27iLu6CjchBjrr6AG61h9AK"
        "7QN/89CHGAwGfN9P/Dgffe/7qWxFnhcUhaaaTTlw5BizagQWVC04dPVJds5fws4m6JiSHfTihhYi"
        "bd1glKbIC+azOZlR/4PAclGJSdElfJPy2MTC6N7NyZxzaJEESyE4TJGk+NraRPowmqapkgCJdKnW"
        "2iB0+v7WNv8P7Yz/715XDrBu7buJVIKXxhjxwZOjmE8S3UKZLjLeNiiZGHquaegPh2me5T3I1DqQ"
        "QhCFItqA3JoQ734S+SVTvut7vod7b76Ff3jfeymfOYe7sJUQPjHhdEXXQizynFkzoTfqEwIUwz7C"
        "aDKfI6yjdi2jA0eYTsdUexOyUWrL9UPOxiOP88Iveg1v+q638Lt/+kdsP/YMejTCTyuwFYlunTw6"
        "Whu8d8ToGJQF0Se6SGN9kvN2HisRBV75BL71DqEMPkR8sETnsRHyQa97MWPnfYmpmhKKpp2ilOzk"
        "0YAUKWrdSfCCumqBJvX7EYm/5xx0B0KsKjZ+8+858F9+gGZa4XZ3yc0AHT12TMIEZRKR58TK8tze"
        "Ns9tb9Ively9NeDk0hJHB0PKegJdNpToxB4ASot9paZSmhACVVMRZjOuHvWJK0N2Dq9y9+aYj529"
        "xAuzKbcPW65b0gxUpLYeh1jwtAhBkGUa5WV6shYe3xiIMWCygsOxxUvDo9Menzxn4NDVzA4OMcsF"
        "N7qaWO+lP6N0BzsWCN/5j5RK0nyfsH5KKGwM2GzAE5t7PLO1y4XJlGmIiRRT9JCFIRQ5cZDhhznl"
        "0pBi0GMyn8GRZZb6I/yffYR6a4pUhhiSqlDqHGTCPukso51NiDZ0WKf0PmtjIIJWOs2BW5voHlLQ"
        "Hw4S9cV7hHCsra3Sek+uSnZ2xgwGA4zRzCZz5k2F6NS4srH0bj5J/tqX8OD993Jh6zxlYZKoaa9m"
        "/E8P0HziCczY0dY1FIr8+Br5a19EfPFVBKPo9/r88R1/z7Vv+i4+/1u+lnf919+Gw72UnhACs+mM"
        "9YOHsblCLq9x/+mn+dRjD1L2hohJlWZVwafX2ybA9EzMKbIcXal9Ekmqvtzl5z+Ckjq1dZ1LEUSL"
        "KgySUEkmNJZzjizvM9nbwRiFUoK6mRNDl3Gm9L5HzFqL91cUiIt15QBbrECSXcdO8k1EaIUpDPP5"
        "HG0kvhM+xM7rIjrlUVmWzGZTrG2ROs0KpJTovAQlcQQ4s8u7/v3PcPu//nHe+rXfxp1nn2Y+nzBo"
        "I7ZqCePJvtx2tLyMCw4vUjyJioL+0ojZZExZFoy3dzG9HrhIszvpqilJvT2m5yJZ/wBrBw/yH1//"
        "VTy7cZ4/e/I36S31sHR+HNWCS/MpZTJcY1EEijwxDava0fqIzhXR2dTPdxFTmgQdDp1bzsaOcg9Z"
        "vyDIFLFiQ0i8QB8RhcE6BzFF1kQf9mcEMUlEEJKO+9ZFjDzPrClJSvvQ7zG7/wkOfuRhjr7+8zjz"
        "nvfghaS3tsJUgp/XCCOJJvmAVKugDcyc55HNTR69tMN6v+DqzHByNOJ4ZlAmR1qHjQ5BirYQpMrK"
        "C93NyyKz1hL8jJ4x3Hh8RDixxoXtOe8ZT5g+/CwvHwZuXpIcX0r4n7Z1KQpHSoSTaSbqIybCSAmc"
        "yTg9C9x5SXP/2LB01TUsvXAVXUYORkdVTbCxQYsUxSIFiZYRBEpmSJ+gy6nNHblUWZ44d4ELTcOG"
        "n3Bqe5yMsLlG9vNEUc80oSwQeQaDjDjIyJcGtDbgBiXDF12H+YcH2bznaeRwlGJ8CEnmnRmis0Qn"
        "8DL5kERIJl28AynQWYFrLUW/nyAAMXbJ5umzYPIS4yT9QUaUCkPBZFzRNhYXPGW/z2h1DV3NqKsJ"
        "wQWoW0Yvvo5dX3Hx2WfJtMKJiJzX1O+/n8l77yFzEiczlNe0ey27557k/8fef0fdep3lvfBvtqes"
        "td62q7pkFVs2rrEdMBhiOoRDSEJIQg4JCZBwKAFCDZAEEsBJyCEBJ8GJgRiHYoPBgDEYbGNc5Cbb"
        "cpdkSVbd2tr1bas8Zbbvj3uuV+L7zvj++QZnHL7sOcYelrd2WVrrWXPO+76v63dtXV7QOIN+xjUo"
        "1xCU53UPvJeX/rXPx/3Sr6N8JFmN1Zpx6JjkGbuHHS9++kv4ra//dr7gU/dyT91QLQdyDhhjqOqK"
        "XNWknLFG5ovVpKVbLIpk/snq6ujxLf8ghvsy/yo/XFVhlGIcRoaxZzJTNG1LyoqqahiHQQ49Jcrh"
        "lCIhgK0sKiiCH/9ctsG/aOvKAVaW1hpXNaSYJDI8J+rpBB98gcqKmgolKi+TFTEm2smEDPTDIDfO"
        "LAehEDQEFxNjwGlLffaA//JzP8udn/wUb/qGf8qPu1fz5od+nbZuCJNA6nqqyuHqmr0LB3gf8ENg"
        "5/hxIBP6HpqasR+YbG0zLpfEvqPd2sRaufn6ZYe6sMcdv/cHfPbjT/DYpYtw+jiLi3ugE0onjEpk"
        "Mk3dyA3TR6wuxYPSLDuPcTXNZEIXY6mCoG4afBgwSpA2OQRilBmXbsQTt/bD5CLRd7WTG2gGr+TQ"
        "JAkISg2RnL3kh5UbqioDc6UEKpu1qPZUBlU3nH31G3n6l38Bx1/w2Vz68B1sNDNm29vMzaEgi7SX"
        "sEETQAf0WLBXPnJxueDiXuTu/TnXu4Z7zl/k9muv5qadLSqtGdNAzokxSqVoTHGTxSxS9Aw5JkJY"
        "cvW2Jexss7jmL/OBRy7ywb09Tl1ecPus43nHIzu6oV8usFrCQ6faMY+Oj+/D+w8dj8WK4zc+jeue"
        "VbNpM3G5YFhEvLGSYo2VG3tac0Y0VitRoaWMzTUPdys+cvYJ7nn8HJcGj66Ebk5dY2xFqjS5diSt"
        "UJMa1bbkpkJPHM3mBCrHyvdsfPbzmK5GLv3hBwk5YlBEpwQzpSScMQ2+QKw1tqoZ+gUUObe1jVQI"
        "zv6ZWfHaMpAzjKs5x7Yd1k4JMTP0HfP5grqtyRmWiyWH830q1zDb2EGpxDwmptee4NL5swTfky0Y"
        "NMND5xnvehgTIDsjbe8xEUNk85rThMsr/F2fwd18CuUS06rh3IUneOyGY2zddj37Dz3OGCI5Z2az"
        "Fo8n1Zn7L634rte9nkfufZRWacy0pVKGvBzQyOEdvVhEnJMkBuccMXq0+bNm7bVxX4m+nnx0OZNL"
        "6tD3xOil3WzlojLZ2BQ9mAuYbkX0A9oKkzLGIKi2kDHWEq4o6YErB9jRUpVFo3Bao5IYl23tGFc9"
        "KmehuGtpbSlEEp3JtG3LarUil+pJa5HOWiOMQ6s1aYyo3hNj5vDBs9yx/ENedWyLr/iq/40X/aUX"
        "8m9/4uXEBwecc2y0E1arpcyBEljnmG7P2Dt/ntl0KjMpq/HjiB96lNF4P2CCYmdrStSWvvPohy/y"
        "8fN/xPO+8st484/8W/7l7/8673rjGzGX5oyXD6EfsUZDiIx9z06tcVozxMwwJOykljmfMWgnqCTb"
        "OvpDSQfGKHRtUOGpSCeOvsMpJ7JVgsbpepkXarEG6Awq5iLP1qXlEiUhWpevvdKokuMkIwiFtg3x"
        "kUuc+dlf4MZ/9b3sPfYQw94FZtOGVmcGZYi2IxuFqgK59+QV6FGDU+hgoIZuSNzXddy3d5F3PP4E"
        "zz51is+++Uau3p6yZSJxjKQciFGJb0elkmiNzOSUIWQIo2eqep799FPAKR46t+JN5y7y4cf3ePFm"
        "JDiHipon4oy7LmQeccc5W21y+rZNnr+pUETG7pBh0KSs0BisUpJmncVDlZKoXisLrbH0Gh7cX3D3"
        "5cf46KWLHHYBtEVNZmRbFInWEGsDjUXVDlVbaCrJnasc9cYUtyFJA+a602zdcAMH/+YXGc7uo6wm"
        "+RVQkbQtH6gMC9M4MBwuqKcT9KwIO2KkaiakmBnGFePKF+NygRcrEW+c2K7RFkLW5ACHB/tUdSMW"
        "OiVtNZ0ge898bxdXVVRty4mnXct9iz2yysSsCTkymffkyws2ZtuE7GkmDSkpWGr8MDDMF6hHL9Do"
        "NXIMcj9wKS6pjm/hnthFW0s3dDTTKatKkU6c5Ngzn8f7zpzHrXpC8HTLgbjsMWMAvyKmhHMO7z0a"
        "SSKoqoq+C9KOzn9WkZiLXUR4mVkM1caJl7QWUotxpiC9MovFASlFpjvbNJMJy4OBEMbyGUhrOqRA"
        "8FdaiOt15QArK2bQYqknp0wzaYWSUYmhMsc1kmf9v4GmalDWoEfNtJ7KXAdpFejiDYsh0LRt8Q9l"
        "4mLBYuz4pVe+kn/59Ft53jOew/Tm6zkYOsa9OYtQJPk7W+Q+0G5uEGIk+JHpxmnOnjlLO5mKemkY"
        "xHztA0PfiRLMWCprUFnhzJTh4JATkykvfe7zec89H2FSX6ZxNXHRofaXdKsVaeipNyvQGZUUQ8rU"
        "xhBDj7WiOKuqCu8DWkl8fApRjNFOZNYRkflmyq07puKlUxCelK6vpew5yg1YGZkRCbI8F8QQyH9Y"
        "RBePVc6KREBPa/Z/+51MX/wcrnrJ8zj71jfjTaSeTYTIYSEbC2Mgux6MInUePCibJd5eJSGSuw3G"
        "rPjwwR53fXCXG2ZTnn/9cW4/fowTrVgTJDG3UOeVtDlTuag4ZYgYUZtquOVkwy2nrmM1XsMnFwMH"
        "9QM8enHFVdUtHDxtg62Z5XRa4MeBMM+gNCnVZISbt74GJKPXNDMqa9AKVgnuubTHXefOcf/lQ3yO"
        "UNXoaUuZqkBdkZyF2oLVqNqimxpqQ6wdalIJBmw2weMJteH0i5/H8u13cfDmu8BV5XJijwzhKiWi"
        "96hUKgHvyTHix0FwZNaQo1Rnzrkjz1gMEasVOXpmswnawnKZme3UXLp0mXRE5YhFwRmx2mKM2BBS"
        "lADHvcN9urApne+cic4xueo03lmWqwUhR5bLBe1kilGa5UpmaKppUG1DLHMpnTLDYkFKkW7VU29M"
        "OX78JJHAIiuu++Iv4Ve//R/zure9hZ//gznOR/IYST4e+RM1ShLbVWbol0ynm9IEt6YkqVNmXHKQ"
        "aWOwxhZav0HAPkKgyUkuxd1qJSpkA9aUSmvomcxmdPM56QiQnZ7aWb+yyrpygK1XKttAll62QtGt"
        "ernBKYVBS7mvDSiLcjCdThn6juXeHiiNtqXF4hyVakhaE1MixHikGKu0JUVFuLzgJ77n+1EndlDz"
        "Q37sh36YrY0ZP/7v/j2Lz/Q4a0l5YOPUCfYfO8tka4NlDJhmwmxjg9VqifWh0CsAFMtVIBFoW4Nx"
        "Fp01j37sPj7ve76F+tbr+cov/Are8o63sTq3y0TXtJsVzjXsx0g1MWirCWPCtjVN0zD04ci4XVcN"
        "hwcHQtTwYmCNiL8n5USlK/BJKgBkg9+YzRj9iK0qhuCLV0pebYrpaGZQNBsiw8/rlOiynavytc0Z"
        "lFAlYlY88R//Jze86p+z8YzPYvXA/WxWjulsg6WCoDXRatAlu81VMBjy6KWFGRQqrmd4GUNDUolH"
        "lh2P3Psw76qe4FknjvHsq05x7UbDZoHdxpRJuhjQs1QgVjhiZG3wIRKjx1nFDSdbPmoVZ1aJ6uRp"
        "Tvk5h/MD5kmM1hld4lUSIY3l5xSpzFdrY8gJzncDn97b55Pndzm7XBKdAWfRSrxe2WgwiIilNuS6"
        "kn9fO1TjoLLkymKaCt04bDtBmcTYrdh8/l/C9APdL/0eaggkU1qWAWk3G1FmqhDL+2gKsisSi5XC"
        "DwOxH6VCdhWzrW2GoReKRvTUTnF8q+H85SWT2Qb9aoEPAe1cebbKhp8KnqnE82CkYp9f2MXctEFS"
        "hhQDVdty6sU3c9H9Pv6gx0xa8uhZzg/Z2tzCNQ1+f2D2ec9B7WyQd/eIBfRysLtHDpGN2Yz5Yona"
        "3iHXNWjNs26+madrxWOPfFp4kZ0njgO2vDY5lLIc3CrjXC2EeO1oGs0w9mgjUG9j1nNPsWrkmOh6"
        "aU+n4OUStJ4hysONyRptLaAZliuMMkw3tljO9+TXHm1UT7ngXVlXDrD1mtQNCfF0OWsJSeJFtDKo"
        "lI/Ap7psrO10A2Udw/4+xoq5N2aJhshJMY69QGWt+GN0lsFrMBplanSyzA464mFPnwY+fffd/MA3"
        "fys3veB5fHx/n2G+ot3YwTUVIQwcv/Y69g6WpAQHh3OM1tRtK5WAc0W6Lsm5gUjOGt916Ow4f/f9"
        "POeW2/itr/pG/vW1T+Nf3/2j+MM5i8M5Ngds5Zi2NVWlGBcDo/c0fqCuW0zbMMw7UIbN7W350pWb"
        "ZgyB5IW6UE9alvM5Whu0NRhjWM4PGPqBqpkKyQTIJXMshEQq85315UHrLHy+bMqnosjakHMkm6JO"
        "jBkzm5HPHrL4zXdy+499Lx+9cJlxmNO6isl0Sq8Ng+7lsLEJqkSqFXS6eOoUhEj2nhyCkPSTyP+z"
        "atiLmfc8cYH3nzvP9bMNnn/NSW47vsO10wadM6FU4RJfb+T9iAmtNFpbYox4L8/OvOvp57tYklA7"
        "VCSqjEr5qM0UUiKpjEXh0KyAxxYLPvn4Re7Z3eNA/NLQuqJu1TIX1BpqKyINB8kaqB26rtCzBlU7"
        "opU5mLIW7Sy6sozDEn319Ry/9elcfvl/I93/BJtbU7FF5ETwgRAzKQrXMMdINpqMx9atzC+VE+l3"
        "khlfjgGjYbWY48dRBAhEdra22T1Y0EwnoCO+zJ60Nhi0zEBDEHAtBlIS2wGRFCPjfWepn3MVQ2OJ"
        "GMwQOHHLDTzj730FH375L4qy0YrQYfAj4+4uW5/9TLb+xudBpVhevCTWFqVIF/ZZPX6R6XRGdhrV"
        "1hwcdmSnuf8D7+Pr9y9z1zveQdo7xM+X4KV9l0KQkEkFurJowFqL95564qi0ESFVATVH7wkJxrEn"
        "lgigXIJwUxIA+HpCppUuiDfJBBQbjVyerYKN7WN0y6VEF5WuxZXD68l15QAr6/DgQCCy5fDSxjCZ"
        "bBwNXWMMkpkUJdm1bhu65YpxGNHa4ionLUi7brd5lJIBbSZLmqwqWbQpMS6WTCvLdGuLlim/+cu/"
        "zm/87hvhqm1+4v/8D1TLFa960xu49OG72Th5HF05+uWSRkk6bdctGRZLuZAZaW9NNzZkmF4Z2sqV"
        "Vl+mbqfc+5G7+MbffTXdckFeHtCPc3SlCb2C0ePqBtM0DAxEFKtuANMzs5r9/T2wDms0RokAQwL8"
        "DNYK33DselTKhY+XOVwcEIcRpQ3daiFf1wzaCry0blpQiqFbkXIg6/yUJkk6ovsDxVguhtCAwmgH"
        "O9tc/oM7OP03/zeuev5LeOL9f4RzQiUB8c0GrUgmgkuiNUejbISQwXvyqMBrso/SXkwZosTpKCeI"
        "qIeXPQ/f9win2sd5/tUnecGp41w9m1LrjI9eYnWUBG9SBCrOSsxHCJGcDCmLIIQkxu6spApLQEJy"
        "4SyGy2PPx/cP+fSlAx5ZrOhjhMqhKlOqAMjGSMWlFVRWNu/KyA9rUG0NbY1qKrIzYLXE6xhNVTmB"
        "DCvDDZ/9BfTv+zD+TR9EtTVDHAvjz9A0DmPN0eEaQyaGKBLu1YrISi5LPstM2ChSElTY0PWYrMh+"
        "5KprTjBf9UBF6AZCSlTtjNpLLI8nomIWLqTRpZugSFmRk0AElvecob54G+q6HbR1dH3PZx55mP/j"
        "X/0gf+3GF/IL/+lnOffQI3IozFqe9Q1fxdXf+3fZ24b5Aw8K5zMrvFIM959ldX4XduDkDddxaf8A"
        "v1rytC/7PK7Rirf/2m8y6wPVGBiUJnhJczY5Fa5muaiOgaEfUdriome+6lgd7MuFIkmwjtIVrrJy"
        "+Jk11DhijMC6QS5McnBnVquF0GyqilgAwAmJdTLWUdetHF7lO7E43P2/ZV/8f/q6coAdrVyCJCWs"
        "T+TdFlfXmMLyq2sBbGpnURb8YkRbi8ow9h0hCmE69CNKaerp5OiylFLJRyrGVhT0B3NWyyWTjU22"
        "nWO4tKBfLLjr3XfwE9/67Xzm8ce483AkpcTDZx5lGL1QEUaZianKopW0KXEVGc1qNcf0WQI3jUab"
        "GvoRVkv+50/8FKjIi7/+G9CTmjtf97s0+54x9MS2Irc10SpM06DQGKvw4wiVwWiRmUcfyGFAIG0F"
        "RZKf0ubLpTJQoJx8OSXgDyGVhAQhMGaJnlFGNk0JOBQ3Hql0/NW6YaIKmXsd61sQX/OOh1/+izzv"
        "ta9g/7pb6M88gqoNrq3xKpOtRvtUPo9CMPARFSOMmlzaf5gIIUFIZBWOYnWUUqXCMlyIibc8dJb3"
        "nrnAzdsTXnT6NLft7HCyrgipJyLVi0xLCoWhmFVjzAQlMy+0I6VEpYL44pTh4sHAJ3cvcd/eHpcG"
        "L6/LOnRlSyKyqNrEWK8kPsQZsjOoqpKZl7Po2pJrJz+czMFM5TDWUTmZL63mHc2znwWHB+z+598i"
        "LgPV1IjC0Spi8oSgiEGLmVkrrLFSQa0FOiHSjyPjGEgB0BqrLaoc1jkOnDy5xRg9aI0zlt2LB9ST"
        "KQe7u9R1w6xtCSmyWvRYu5aZF7krAsfWxjA8fpnp/edJ129hTEJlzSMPP8THjt3Hj/6T/4Otv/5S"
        "fuXdv8/OaDhx47Vc9eyng1Lc8Yk7uXT5Mq02eKXIi57Ve+4mpihG7CGAAX3dMf7Hv/5pJhFe+v6v"
        "Z3XxEnqUfDNVVaANIjCU+bdV8l1QtuCdslzkAJyrSmu1pD8UDFVKGSXRnVSuAcYjpeboR6qqevLS"
        "W2T64zAwnU1lBJESQ78UAZExBSZ+ZcGVA+xoTaZTYgiSdZSzBPRFoUAPg6QvDzmjtWN7tkF/OIfo"
        "aScNSkn0ekKG1+MwYK0VEPAY0UZu4Gsnfk4BcpRbbkrEvscvOyazDcK843d+6TV84H3vY5Y1f/n5"
        "L+CbvvEfsbd3mZf/3H/iw+94J3QdaFGX2XbC6ZtuYnHpMsyXYCUAeTV0YgnIS6k+nMVNG+J2zbNf"
        "8CK+7Yu+hm+0mXte9zu40NDXFdW0ha1NEh7vPVVV43svN8byniStoKqYbk1Yzhcoo4/Sh1WpVhVg"
        "rBYjcl7L4qXdlk0SM26GiKeoO8qoq8RRuDV6R0Qw65iKI4GIkdgSszFj8aGPM3/97/Psv/ulvP83"
        "XiMtUV1RNbWwFHXAILYIjCaHgPJiIiUjTL8QRfRhZFMjZlSSyJd01BpU5KZmEeHjlw/5+O4+125s"
        "8PxTJ3ju8WNcs9FQK8MwDkQiRgl5YmNao60Sk3GUlqHVhpUPnOs7PnnhEvcfLDgMHpRDNxUmJ5JK"
        "cniBXAx0RrlycFUOVTuyNaTKQlOjKgN1JYee06RSMWhjsc5grcN3A2pnm2tufya7/+lX6D95BtoG"
        "v+gBjTEKY8DajHO6XBg0KQkdQiOp45WxNBsTKCbcrhuK1FvwZFXbkIyhGz1bkxm7e5fJKZCK9rtb"
        "STLy1rFjXH39CQ52L6OOAMBl6YxVCh8i/ScfpXrxjaQdi3eQY+YNH3knFy9d5tQN1/P0L3wpO1h2"
        "kiPvD7z34Y9y3+P344oa0CiNuf88l+59FFtVVNZx4dxZmhPbVFcd59F+n4/f82mMVrgk3RZnNTEr"
        "TFWTRnlttqoIRcgkycmZ2ojPwxhdqBmCsjJWqtjkBVatlShqQ05yIQ75iEq/Wq2wRhS70l4UAZMf"
        "RskgBMaY5GKDUDyuLFlXDrCyKufIrmLZdRCl362swjUtaRhkc06RZjohk+kXS2IK9N0AxuAqJ+ZE"
        "Y5hsbEgk+TAgPfSMTxFjDEqDjxFrNCommtqKqqsbWIRIzpG2rtg8WDHf2+PjvecdV1/Hl7zkc3nx"
        "s5/DJ+75FDd95fM4WHRcvPszjF1Pnog0Ooye1uyUHr0h5YAKiZXvidZA3ZJj5tW//mo+8NDddI3h"
        "qi/8HM69+12splPUZEq3LVUI3QjW4IdDtKuEAoG8L9aYIwq5XE/F1C2ND03OAYV8UdeU/zIAK1Dg"
        "4qfTonTLqKODLyuZ42kUpnLoyhUih4QEohXKaUhWCO/bM+59xS9xy3Uz1InjjJd3wQUa56gJDFFB"
        "EpJBClHi7pUEHWbFk4cXiDFYabTJpKBE122iIL5yBoJkv1nxVj0+jjz+8MO868xZbp9u8ILrr+Lp"
        "WxtsuZq2tkw3NumHx1Ep4bQiG83cB+472OMTly/zxDDQGwOVFatCFg9iArLRRx4iZSwYqSip5fCi"
        "dqIAdBZdVyKVr42oELVUtliDLSZcfCaEiLv+BOHdH+DgDe+CyRSdBPi7lnLHmBlHWDGITLy2WAut"
        "k0pEq4gtM7y+D2QsldM4l5nUNdpOiVmx7AdOTCb0iwP63rO9PcNaw95+h9KOTGJ/b48hBZkfFTHS"
        "UR0eZO7GpCGcWzD9zB7Di2dAotaKmAJ//JkPcPrMpzi9cYxaWfqh5+zqMouxx7kKkzJYhZ6vWN5x"
        "N2E1snFyi8PlIcooDs+dw1w95btf9dOkjz9G9fhlwqqDkFiuOrRKTJqWmCM6CpHej54UYmn/GaIf"
        "iN7jqoYQAs7K6yCMxCDfCVUuw0oBKZDQaOUEkqyNUGCSP5oN5mI5GccRV9VQzP5+7I+QXleWrCsH"
        "2HopRQhRMsBQxBhxlRO6QNVI/x+Nq2v61QJXV9SmJeZUIL6JftWRvMfWDa4W06+zlYRROiskipxw"
        "2uCslTgKoB96Kif8xTVXMHrP4vIu29vH+a+/8Au86pd/mbqu2dw5wd/+tu/kmltv48e++9s5eOBh"
        "9hd7dAcHsFig6xq7JsebGq2hmUxIrSM4Q/YD5uHz3H3+93nmX3kpr/zh/5Mf234593zk/bh2io4a"
        "Ko/qI9En4nIlqcbZoHMkjRFdNfgYyUoLbaK0S9ZBhugkrZq6FulxeurQWZSFa+Wk9PV5kuJdDpGk"
        "IKWArh1mMiV2nkxCtxYqK5VBltbfeGmPB1/xGk780D/g/DiilkuMlcyrSCZrhdEZHYAgMZRRSWSN"
        "CkmqShTaxCLuiNIaTdKywkdI6xlNljzmLMgpZR3znPjg4SEf+uQuT5vt8NzjJ/icW5+GtZbNSsDG"
        "Z/o59+yv+PTBPo8vu3IQO/EJlucPJLgxKSWdNK2FCmsMOC2tw8qSWwdtJR49rdHOyoXJAbbE9RhR"
        "OVZ1hUrQjwPxhmNsLnouvPJ3CfNOCBujlwuFtihtIYTC99SCC8sOP0ZWi4F60uCMgTjSVPKymjzS"
        "D5muy2TXs7XjQDlmdWbH9VinSaHi4v6C2UbLxuaEvYMebS2aLCQLEOpIiSOJOUGMkCLt8R3Y6+j/"
        "4ENUt57An5iIeT5n6spx2S+4eHEPnaVKrpxhUkvScdaKkCL2Y4+jzw7U28fE1B4D+eCAa17yQp7+"
        "jV/LXb/1+/hHzpL2l4T5AqsNldZY7VjuLeWz1gbIpJgw1lLXMufUGg6XC4gy55IWnyUGD0qXeag8"
        "N7lgpaytxHRfPGNKG8AewX5zjpLdliIpis/PrMN1KV2cP+/98C/IunKAlRWzolt1wvpLudhgstAt"
        "esG2TLZ3yCnihw6lBCdDkdZXTvLDorO4tsXHCEYzRI8rN6ZutWQ6mxTFYJEsZIHnZoTo7YeRrRM7"
        "9LsH6Jjplkv6c5dhc8pquIzeaviFH/sX3PxZz6JervirX/olfNu3fCvf+c9/EBcjlxa7dMPA/LEn"
        "qDupOnzwmNqht6fUGy0MHp0U9/zpO/mZ6X/iedc/nUfPPcrBtGK49mq42GGXifzEPix78rhEZ0vu"
        "BjH2tjVxjKjKknUWvEbBQ2mlQTnJDrOSJZVZq65yibNHYL+AHGhKlGe6GKSNk0MsRRJRNvMTW+QI"
        "UUcYPcwq6qtOccuLXsixU9s8cvkMX/eyv80b7n0HD9/5HqoQSM4J1zAnkqpQNpFG/+QlNkSSjpCs"
        "GFGNEjajUeSYRW4fik8tFaBtXptzM6l41lQGJhay48Gx48HHH+RPLz7BMza2ueElz+Q3Hn2Y+xYj"
        "nSqsxXoi9gNxgB21zhT8GVl81lZk/06hrFRdOINuK1LlUM6WzCohZ+RKZrNrNqIzFqMV48ozVo5j"
        "Oyfxv/wnLO85g9naIB0cQlYoXZFd+QzXmnMF2CIlMBqocdNtwjiwmi85XHm01ly37bj2lONwrPBZ"
        "5jU5B/b2OpbWcmLDcdM1M471E85fPGTWaNyW4sLhiLEVNYKAyVkSu6UazCQSTtdMp1ssBs/insfY"
        "uuM+qq98Lh5BmKnSHqzqBptTadOVMEkt3MljC7j8rnsJ/cCxq0+DSoxjz+WL53je3/9apjffwuIT"
        "99MkqaZyTgyDl0y1qqZpasbeo8vMq51OUBhCGHGVJYSRtm1JQZLcJc9PjMt1VaGNZRx78RNmUMjY"
        "YBwXWCdWCa2N0GzKpSyFWPBqmpgG6roiJBFMXWkf/tl1pRYta+P01dl3PWkchUChZePSrLN5DJsn"
        "TjIMK8I4HA1nM8JPVFp8PJONluAD2YikWhBJhjCMxBBw1hCiL/4yLXHvRks7K0vi8ambbuDgzGNs"
        "HjvOMnjCEOT2rRTGKpQ10mZzlmZni52rTqG04UUv/cs8/5nP4m9/3hfxQ//1P/Jrv/RLbF1zNdXW"
        "BpcfOoNeDSKrnlXgKqxRhCpx2+e+hJ//jh/hFU/cxfvcwHC+p73vkOFdd7M4/xnU6oDaZ4bdXfKy"
        "Z/vEFovFnNAPIi4giJIvigQ+W6mqalfjfSSnYoBWiqzSk4DeAlJURgQG0QDOkDYrMR53kVwruOka"
        "zDOfQUqGF7zwc3CHc+78jddw/XOew7d8/w/zyQfv5q2/8eu43TmnvuhFXLxxgwuf+ASbVSV+ujAS"
        "Sn5XHEbwIkYhRnlvxwCjUPrxkRwihFFYjiFDkF+rStJy0ZcIz1Fc1qxdyOIgTMS1jy0kIIB1HAVe"
        "rn+vyigtBAfWxIvSus6l8lLOSMvUVTLrshYspEZSu63WZGuk5Wgs1hoMSdShVUUOiXHlqa45zuYD"
        "l3j8P/w2wQfMbAIRYtej20kBKycYPDmL70tXIjjJRlG3La01aD+gspAoUgabA3VjifUGi5XH9wva"
        "2lIZy2pM9KserRSntmt2pg02jSinOXMYODfP5GhQCpwuAg4jIonRD2wcP47VlmG5gJzgWEv7LS9j"
        "uH6LI0GeyusPQt7DktfmUBgUszse5YHf/FPxxemK2fFNJqd2OH3LjTy2OmD/049wrC+Hx+gxMdEt"
        "O6wyjOV73jYN42ooBwwSRGkM4zAwDn3pRa/vNQlT2osoxXKxRPPUudVTfVzyMGhtitpZ+JlVJRCF"
        "lBIpBzY3d6QDFEb6fiXfnfXt6X/xdaUCK8sYRbO5gUEkwRL5HfBjRyJRty0qevyqK4IMeQC1UkVw"
        "oLDOkWKmmy9RRSm25vuprKldRYqxiBEMOhZJvQ8EEtkHNk8eh+L5sFXN6tJFKiXD42rWYozFKkdr"
        "a3KC/vw+D585j7KKh++9mw8+/3bu+sTHePCRh7DW8uwv+RL+zj/9Af749b/K217zi9z44s/m2c96"
        "EXe++084f/lxzMkdPlNFnvArfufZX81d9Lzi5ot87OQBB5d2yGaCv/wYab5LqOZAZJhNy8b95FwM"
        "lSFqdDIkm8mVgqYRWO4ykSj8Q6VFNp8Sqm7AGFIlPzA16prjPPfrvhalMx//vT9k89gWP/CT/443"
        "fPROPvL+O3jBl38Rde/54NvfxGPvvZMf+9q/Tt6/DN7B7iHzD3+K5/3KT9Lf1rH89L3MpjO0qTA5"
        "yjzCySOvkLgOk+XikZUYn9FKfFVBgw9kLQkDRCMu9ywg27X3q/T/jtSYchgZaYlqBRZUtqXWEjWl"
        "0WKteHLTfYpN1SBVqtXlGbJkZ1GVQ01qMbuaTKq0HGZKiSjAaMBIrI3SGGeJOYtydadmc8zsvvbt"
        "RyKE1PW4yYzsxGenMGUOJW2qnJL82U1LU1mcUSjfkUMkqkLCT5CpWHZysB3uH6KUYrkMbGxtsLFR"
        "c9WJlvm848Kh58Jez+bEcnzTcN0xx7ENzaXDxN7hwNBFlLKYGiKBZjalaWsOL++xXC6xzpIfPeD4"
        "/Y8Tb5gxZC1E+bKykspN54zGMKjMzSvHg+/8BFo72Nyg3ZxxoCOzZ9zAK//Df+ef/Oj3sPuOu+jt"
        "BI2icY7JZMq1V13LucfPoYOkUPfLFcF7/CDVuzbyXTdakYPYP7JWSBK3Ei/dGEjFnK3WCtos8Ukx"
        "lYgUBDMliQj6SKiUsxinY4rkJJE0VV0DWRiXWTIDr6wrB9jR6vcXdKUNgXYl1kBTb2zQq4RDkULE"
        "OSECxJCOVHEo4ao31VSSWo2R0L9i8IwpgRLWokK8YE4r8hixtiKpSIjST9/YmrHc3aOezlgtl9gY"
        "Cb5j7AdyjiwXEa0t2lpyVmztbNNONtCVQavMhY/fxxvuuhutFJvNlI+9+a089OnPYIYeZQzHrr+K"
        "l33Fl3K5O8/+PZEv/ytfzhe/+PP4zdVZrg+neZnZ5KWDY75leeBZ2+wuNjl5/W1cPPsAnIhsX31S"
        "4kzu7Umbm3DTKbh4gH78ImklIZ3cci1cs01//jL64pLqmmvJlcKfOQdh4MQtt7Kzsc1Dd99PCJ7P"
        "+fq/yZd/6Vfwite/lsMY+Zlv/DaCrvi6Rx4l3X0/lz74Ubr3fQBz10f5lfu/nVFBdbACpYgHPap3"
        "pNUItqF7fI/P/Otf4oaf/sfcfzhnuHyeSVWLDUAV0oqWzClVrAAKxOiqBASskyozJ0UeZcaUQ6nM"
        "YvEoFctAVpJWrJConZTyk2w/KNaJAhKhGGqL4bXIUkslUTbjNVWjmJKz1XLo2orcGJJTKG0lALWI"
        "NZR58rcrLWpRkxSxHwhTx85Vx1n90jtYPHRRlIxBxCLEgG4mpKFHh0wYJc5GfI0VuqkEqjwM9MGL"
        "+CBbsjEkEjF4MbanEWM07eYGKWlCmRePoeLC4R7TieP0sYqULasu8PjlkeogcnJ7yk0nJly9WXPh"
        "YODigdDpddMw2dqkmy8Yuh5rNDEHcgxc/OMPsXH7aYbTWyRji9DFSEcjS/0bU+BUvYl/9yc5OHsR"
        "t7ONchXDsYbnftnLiCe2+Kv/9p+xuONOFJrlfA5B4MHp9AnC4FnM56wO5mLvUJmUgoCNtWb0Iykn"
        "mqZhsjHjYD4/ev/lYSp0ES2z9Fyie4CnpFvLBUbiUox0qAXIxjB0YvQuyef9sKJuapTSOCfsxStL"
        "1pUDrCyjDUpZhmGA7AmjPHy2dlSbG+QsA9eNrU2gkChKsq/3HoOIAsboS8UlPXqtdUkXpmRcSRqx"
        "ShKi2cWAcQ5DpppOscYwLFdsXXWKgwuXIcJqdYg1FWn0aJ2ZbE6IWmNsw3KxZHX+IrUzmNphraFR"
        "ms53HJJBa/qHHyNFg64qPvhfX8MHf/V1qO0tzFWb3HnPXVxu4SM3Tjhz+Ek+T5/gZLZ8x+mn8fIT"
        "9/Gp6hz/4zv/Ff/hN17Jo4sTvPa7forPnHuMb/u+f8q1N9/ET/zoj/OBe+7hlT/2L/m8W5/F0174"
        "Qu6Lc/7NN3wrr3jXm/nDV7ySb/tnP8ytL3wuP/RD30t/zwN83Tf/Y774JZ/P3/9H/zth75ATJ67i"
        "2mtuQBlNfPQM3/XL/wWTM6u7PgGPP8HPffc/ldtrUzN+5jGUT4wxoFyFdS3ZGeykBh9Q9YSL7/4Y"
        "s1/6I67625/L45fOy+dorUTA64jCCvRBWxJikRB3tkj9CRmVKCKVACEVRqB+cvMX5hMqrT1Muszy"
        "eLKKgbKhGZQyMqMpz8H616CUqAbXO6CT/48xUEkVpisHlQOn0bVFK+EjKqOxSsvcqBjLhZ+bGcJI"
        "cBWbt12Pfd99XPrjj8hBqMSRpIAwBvRGjRoUse/FeN/UGOuEy5cScRiFeagEIeXDQOIpkUKsm2GW"
        "zc1tDpcr6rbGr1ZY0zDPLQe7g7S+84KtWcV2OyWQeeJg4OLeimMbFdcebzl1ouXxywsOB0jRs1gu"
        "0SqJgyplTN2yeOyA+t33U/3NFzIYqUKSAiFJyoupbM3OIws++pb3YmYtdmtK2myonnaaN3/Pv+e1"
        "93yQ73vDP2M2BIJzhFEOmM2dHVbzJfv9Lpsbm9TThuXhvJisdTlwMlZpNJpx8LTthNlsymKxlIqs"
        "EDtilj/TVY7gx6NgSrIurcby3mXBhwnNvlgRlBMBky7JDikyDD3aOEzBVaXy/P2vvq70Uctq2s0s"
        "ZuaI1lk8LinTThq0sXSLFXEcMMZI+6CyVHWDccJSU0pMvymO5KyIIRHDINH1WeGMbFIxJZqmInhP"
        "iIGQorQOUuLkdddBDgyHHZOdbfYef0IICKME62lliMnTbm3Sbm9htOXyxYvSulJi/HROALpjFNUe"
        "KqFdjdGObCr01JFUJLUV6eQmXHcSbr4a9+xbaa67irqaEQh84VW38nfqm/j5t/4WD9z3SQ7ueZBo"
        "DH/5xZ+LzpE73vdetm+4mn/8lV/Lo3sX+bX/8d95jj3OVZ/1DO7t9viOr/67/N5n7ubO33gDz77t"
        "GUxOH+fOt72dfOmAetKiYqA73EdbR6wraBqICaMy0WjwGdMtyf1AXW6sMSSij8SuQ8cIYyoVTUY5"
        "i7WOZKwIJXzgaT/x93h4O5GfmNM6RWUNOQZyFBFNiokxSPgiqYgIYha0VMgkP0IIUqmFBFF+5JTJ"
        "IUrCdUpCGMmithSYazncpLSTtuQ6E0oEjyJ+kV8l1VZ5hrBaWojGHBmRlTMkq1GVRle2HFpyYJps"
        "xMpgdOF0ygY6LgPVM65l46Bj98dfx+LRy6imwiZkpguAxmxOoPfk4Kmburw+jSITfCCOQea8VlRy"
        "wUecrUCLrFzgzhFXTzBNyxDEu6STiCg3NjcJIZCzYveJs+InBDY3aiZtjdGZ4BM5RKYzw7StyDGx"
        "DPDEwciqE++YNhZjLNW0xuw4Zn//Czi89aRUtimLfUMpVIhc1zsOX/02zt3zIPbkDv7UNrzoZm74"
        "0s/mb20+izv++E+5621vw+2uSIOn0ZZKG5Z7B6yWK1RKVK5i69QJFnsHhK6HgoMySGCthHUKoHdj"
        "Y5P5fEm3OERZkcE7tU5ZSITif5ODS/9f7D7SmrZO5qQxZPkcc8A5Sy5t7noyPap6h255Ze/mygF2"
        "tKytcwjiD1JayY3ZVWxu79AdHrJaLbDGirG1zMCUsSVDLGCsxRiNsXLTVmiiWpPMJULEey83MZ3p"
        "h15goABKY43hxI3Xc3jxApN2Rr/q6XYPCTGIfFxBXTuGscdNJkx2tqV1Uv5M2zRPstiSeH6EaJ5x"
        "kwY/DCKtbmp07ehdJm3vYK8/BVcfQ282bFx9DKqWoR/pZpZveMFfoXKOn/+1/wYff4T6Ys8wayB4"
        "6qSIjSLs7kMONK6lf/CstMBObkPdQsrYPhG6AboeOo+tnPDvuhXK1vLfX1t5rabMY7KmmUyIfoWf"
        "CxE/dCuUsqRBSCnWWvxyCTkegUBEoW8wJ7YJPnDyWdex8YNfw4OPPkqdI4011MaQghIwbxSFZvTC"
        "uos5opPMNWIIpHGUYMdC6VDl4BJGVyKXQ03lLL6lo1vxk3lmqhwIaxI/uhxiulgQRG5WFJiiyFNW"
        "y+ysAHSVNWQrsTbGiihIZwESKW1ROqNNxihL0oZhGPGzhlOnjjP85zdz4R2fRBvJazNGk8KTQGLl"
        "LIqMc1ZsA8WX50cvScTKSgVoNNZahvkKrQy2soxdL948BbZumGxuC/AW8fENY09VV8ymM1LMXD53"
        "gdAPKGdp6pYYeyyZSaOZThwqaULfUVvDxlaLrWouzz0XDxb0OWHrBpwm28zkOTdQf9MXs5sCdXaE"
        "MlfdxqH/8COcfdN7aU6dZGwVX/H138D3/ONv5bt+/xe499f+AM4taHzGGctEWfzhnL2Ll8ghSvpx"
        "iqQx0G7M2N7eYu/yroiVciaOnhRF5OXqhpwTdVVjjGW1WDKMPcoaamMZR/GBaq2PRBzrqJWj8Mvy"
        "8Coll5+qkkPMe1+UupnpdENGDK5CW01SmW730pW9mystxKOVoi8Oe3UUeeDaKRkYOpHNx5zLbVo2"
        "DescIYyk4Bn6JU3TMvYJMBhbYRr5dc6KorGpKxExkKj8lBAC47Bi7Dra7U1SkLA8Uzm68xdJKjCZ"
        "iVgjhBG0KK42NmfElGVfxLCxtYOraw72d8X1rzOVFQTSdGuTVb9kHD3tZIIKmRAGPIHsFSElTBhp"
        "tyvqbsHoDXo5MG1qfvFDH4eZ4yf/4Q/yrre9lbf8j1fBagO3CIR+EI1CP6LIGFeIFa5Gd8Do0SRy"
        "DDgv6kQ1tWjrWB72GGWJIQsBvfMlU0zef+MqwRVdPECnhM8JnSERsEoTfSD0PTrJ55TUerqYpbLa"
        "PcSe2ubiRx7EvO49bH71s1ievUhAMs+0SSS1FlUY+b0hCjVEzhBJ5M6OXKTdmCTyZlWG7zGjdJRW"
        "YjG+E3W5AOlCgICUFFnnQkgSlZzWa55hGV4pEY5QFIUYLcxIbSTQU2d05dBGHcmrTTkkMVbMxSWn"
        "bOx6UlWx8bRrSG+4k8vv/BSqnRRVpVSwxdAAiO/QNVPIAZU9wQeStaiqQXUrlLNS3cRMMmDaRmJu"
        "nKW1G1hlQWAUklUVPH700lxUEj1T1y1GwWQ64XAYxDJhwVbC95uPnsWqZzbVzKaSenzxoMOZjo3N"
        "GW66zSJkLi9WDN0Sc2KD/TMXuerhy7QvuJHhoCNlC1rhLnRc/MhncFsb9GkJGJqdGcPuIau3fgz7"
        "+IKpq6hay7hcsHvhPH61kjlmob+ssW/9csHKOTaPHeNg97L8vAGVpFWYghePo3XEONI0FSiBCmcr"
        "8v4wjmU/4WhQeXSIsa4gZHanFPhC7tF6nSmWGcceY52knNuanIb/u7bF/8evKwdYWSn/2YcJZanb"
        "lqGTIDtlRaWlChIGFNpoVAygNUZXGOvoVgvB/lhL9oFx6DHrTCBX4epGhNYxU9UNs81NVl1HNW0Z"
        "D+c0rsJ3HcF3uKphMp2xt3uZtm3o+56tk6cx1YSh79FRvDTaGC5fvoQfOzkssyijtKrpuyXzgz2s"
        "q8gJYo70w0ByGl0F1OhhsSJ2c1Tf45cB6zW5apis5qy6PV7vfpluq+Frv/u7ePiBh/nwn7wDE7xQ"
        "CwZRtZE9adUJvEI5vF8ItSNnchAVolWO3A/QB2KOUuUWc6eZTsQPlRJptSLkhBpDafnJ4NtUVvZ7"
        "pHrKOWONOdpwKGrIFAb0YoHZmnD+je/jqmtm9LefoD9YodFMa4Vxmg4IRXotSkNV5O3yeZMFTkwU"
        "/5YyGmWiVGVG5OXEXA45XVSKa6tYkUmvZx5CZQJlZM5mkANLrWdnhStpNcZaqbq0Jpu1JKA8m8X8"
        "qk0Jm9RKUGXawhBZdB1bz38GszNzzrz+DmTyksmlha2KSVtX0hK0yqJCYkyeNI5H4pRq1kKspRma"
        "BW2Us8bURuZgyYFS9F0HSoQr1aQhlVwzpeRAzSGTxoBtK2zlMM6RgRg9YycU+qqpUFTMh8D+smPW"
        "aLY2GrRRrMauMARrrj6+ydxXHEws+eqT7D58iVOf//k85p6A1ZzNesL8tz+EDxF1+jhf853fxcHZ"
        "s7zhl/4bf/CmP2A2T2xohz9YsXswJ/YLNAatS/VZWn4qS5Bs8CPLxYK6nbCxtcXe5ctYZ/BjICcZ"
        "NxhtCF7y0IIPVM6BVoyjF7oPklC9NmkfVVw8JaWZVEQ+sgPJGEOMldaWS5HK9KsFravl+3ZlAVcO"
        "sKM1m+1IBEoQeG5TV1hjWK1EvYfWqBSPHqaUcyHRa2GoWSfsQSUeEOMMYRjIMcowfEQUhePIuOqF"
        "cWYtg61wm1O0sayWHZs7Wxzs7WGNY3t7W+YyRdXYTDbIaBbzQ6qqAQ1V7Vgu9sThr5XkcZWDwNYV"
        "3aqTTVYFxijAWW0NRllMyJgxkZcjfjVHx4G88FTNJv2BEOR1F/nYm94MJzf5Gz/2cr7pa/8RX7//"
        "nRx+6GMYnYFBiOJONjRiRHVL0iBiFqkipN1FGkFpprMJXb8ix1x8M4raSRxNv1zILVhplBF5u8pZ"
        "AjSTkO8DClM3aKWkrdevpHoqrZlMJs2XUg3aioNffxfHv/evca62DMljtZMYCy2+nkSRzysJLVRr"
        "lJhWMusySkC1xZyeU1GQ+aIwy+Yo/DLHkiCtKRtUEWlooWysYSW5tKlRUmWhlRBDrEUZg7EGb+UP"
        "0lkJbFetvU8iMCFL7pSxQpc4WCzZePoz2BoMl37xzcSDEd04chhRWYkKsq6F85kzKgVS9mQdMc4R"
        "R4mwTykyLlc0kymh+CJBFI5V0zD6oSQxO7yNWCdCJdvW5OAZujkKSZnOZHqtmGzNCD4IT3AYjw42"
        "H8T8q63BVTW2mrFMifmljkkN09bS1g6VIzEs2Z5NaLam7O/MWC57Du99lM2XPIfO72Leeid7H3+Q"
        "6U1X0/uOY9dczdmHHqUZWzYe3YOoWVzaZ9g/lG4BqqQPaAHuKoW1NVpLu9RoxxAGDucHbG3vMJnO"
        "WB4c4Jwrz7b4NzOgrCEOPcYYfAGC55ypXEOfVv8f+806XqVyDq01/biS73qR26fSXciZo1ZzDCNh"
        "dYCdzf78N8S/IOvKUV5WVU2ysUZu91lTT6eklJnvXpJgP6Uxaz8HirCWyioFOdG0LT56QA4za2zx"
        "yhSEzDjg2paxk5ajboWbGEbP1tXXUDmNny8wTcXlc+dp6oZZ27Dql4AVpZfSjONI5USFFpBYCkk+"
        "1uj1LR9RZdmqYuxWKO0QzOiTrQnV1NAIELbanrKaL7j2mCH7iJkeYzhYErRjd7XAbFaEIZCu2uG6"
        "5z+Tr3nZV3GznfJ9//J7YHeOHhQzU7GaL2QeIjNpNGAypLxGI1EUd9Ku8aNnWMwxSlPPpgz9itB3"
        "T/6aELGuQluDP5gThx6UeHCwgh7KMcmQ/Sm+mJzFc5a1wZ46jr+8z7HPuZnw9z+fZbeiqgroNivC"
        "KIGjSWUMBhMhhYRP4uPJPogicX1olUOKNe4ol1t15EjkIXSLTM4BEWnYdfklr9MqUTxqU8QHEh4p"
        "ilVVyAy6VE36yYgOJbYN+SF3T1fJczk/XMDmBjc879kcvPJNnHvtn0LTFLm9FrVkgBQ8KgUqJ7T5"
        "0XtSztjZlNiP4q0yYLDyOsomrY0WMnvr8F2H70Zmx7ZJIZJGTwRRSBpYXdonjoJAKiUzp264lgz4"
        "rielRIyBsR8k9LFI+k1b4yYNWpmizvMM/YpKZTa3GtoNh2ob3HRCf/Up/Ituo7/9ZtyL/gpuopm+"
        "7S0cvuujPP0lL+Ljr/895nefwVYz9GIk7M8BxcbmBsOyoy/Pqkqgs2TqmVIFi8JYqqvRD2itaCYz"
        "Jm3LajFH5VCwc+LV1FphjWZxeEDdtvR+JCew1mG1o++WMk8sz6fWmqqqcEZ4hykljHP4cSyZX6Xi"
        "L23FdiK+y265kMPSGHKMV/ZurlRgR2scexhBKyMzARQ5jEymU1KMR5T6o6x3JBMrJ7kBQyamJNHh"
        "SuMHT4webbTkZtWFoqBGssoYZ1GAbRsmk5aDJ56QNovWzHa2ySEQUkZpy9h7ob6rKG0YYwqfUNpZ"
        "xlihh5g1Ty3hqkbI1jmjiBglqikfAsF7LGCdkQiZOZiQ6Q8GtjcrhqFH+SDsw0sHqLGlbls4c8CZ"
        "h/+EP3roMrc87Ua+5Mu/mqcdO8GrX/2LdMuArirCONKniA5iKvVBNnStwPte2qiuRilDZTR2MqXv"
        "O/zoj0zB2jhSCGSfiDmU27Au8TASCphXo7THrKGqRUiTCisuxliqUGEb2tmU/Tvu5Zrn38b43NOM"
        "yyVZKeraYq2UNRklmW1ZEW0ReZR2KIFCRojlIFHkJx8DWVFMZirlQpGXlpvKEsmSyChlj6Jm5DYk"
        "ysOsUpHTa7AJbUFrhUkyn8s6E7VsaFoL41AfVYzQdSOrDMdO7dD/0Z1c/L07yMZIjlXU5JLcbXVG"
        "GakuQwx4n45aWoSIa9ryeqX1qbUm+YDShpAzxMCw9KTBk0JgHAaGrpO5mtE4VQOJ6eYWq4OFqO+0"
        "gZhY7h+yc+okoR9YzeeFJ1gXEYkoeMV2IIIHrZWQZqpNhq7j0n5HdTiyfZVjNTOc+tLPw730s8ib"
        "G3z95jVs6Ypf+fKXsfmS29n69AXU43vow4CxK8blCmLCOUd3OGfSTqiP7zDf3YcUy/faYqwlpfL5"
        "KqHSWyPknOAHRq1xVc18f4HWhrquQRn61ZJoNJWrGPqedjqh7weUUoTkqauK0Y+yN0iBRfAjfTc8"
        "+f7HEWctzloUlhhT+S4HtDZ4Px5d0XKMXFmy/q80nf9LLmNEeKFtg21qYt+xONzF+xHrHLONDTa2"
        "N6jaSlpKOUEKkERSG2PEpIzRipQSPnjIYvbsuyV9vyKEkenGhM3jOySV8aOnqSfEsCJ6kejP9/Zx"
        "1tJuztAbEyLSO5eWhSJnyRHKWdoezlakKP9+7Q3JCYyp8F4iW4xSmByIQy/JuU5jyZhljxsDabHC"
        "+Mhqr8PlTOoGjDKocWA6mcDBCn/pgLTqmaiWhz7yMd7y2tdSj5m//oVfwYmbn4afKMYqkGqDrh2p"
        "NgSrCU4RdZYMNW2JfqRbzumWcw73dwnRY2oLSSDKVdXijMU6J3MDo/F9LzEU0ym6abBVg7VlvhBi"
        "SUD2gooqX+6cZbiujAWVcNvH2HvjB9k530FV4YfAOCayEQqLMxInou3axFzguQIWRDsJjMxGmInZ"
        "arCObF3J7nJQW3LjoFKiHqxq4UVaja6c/HNlCrOwQlUW1RhMU0v2lLNoV4OpQDtRZRoN1sp7YoSH"
        "Z420P63RBB/p+4Htm6+nvbTi/GveQho8VeNEXZ8SNYlKI0IPY+iGgB/jk94zecBIGnzfM3Q949Af"
        "8f2GYSiCo9JOLMzKGKJkx7UVppFZrHEVXdeztbNDM5WLoLKGbrGUebCTynnoexaLBfODA1arpVTA"
        "zmKcFZuFNYQUJXFZW9xsizibcuGJy6hTJ9l93vU8/sBj1IvIl9mTfJE7iX/kHB959x0MGw1Pf8bt"
        "pL1DrE+Y0tatnIOUWBxKC3G2uVF0FV4S15OkInvvi5gjkHKgqh3WShhp1/eEAOMY6LoOP/ZUzhD8"
        "UArsjO96rEZsGDGilIiqcg4MY0/fLfF+OPper+OCfIj40T+lBZkwxhFjxhhXhE5X1lPXlQqsLG0r"
        "iu8XZzTLkpHkfcCPc5TWWGeYtFMq60hJyNQxCneu7zpyytikiUluqIkiAtAW6yqGbqRfDmyd2KZx"
        "FavB004bhsMFtm1IPrDaP5BefLQo48Rka4oCMq5vx2v6g8Uahw8BZyQ80nsv1VKM6CSHXPBjmb8I"
        "BR+jMEU8YDDYBFEnxiEy7M2ZzGZ0uSGPc2bTGd5HqpRZ7c2JzjLZnsLmCf7gd17PH7zljVBXvOhb"
        "vpnT26d428/9LOHSnsjlfZBE2pClsyZZJKzTllWWNqIW7QSpDL7JSZBAlSEFgd6ZppEDOoOyluQD"
        "xjhsXTH20kI8onTnjNIGN53JBcMnogb/xGWq37mTE9/0Mi7kHt8NmLaRShBQyRJ1JiXZpDWCFdNW"
        "Bh2GTFSVtHhyFuldET2I2EH+fkEcyfxCZ6m6ovwBT8rn16GfRpf2pWSkqZIkEEs7SxfhxjqWQz53"
        "cEYRYmLsPGo2o0ka/7t30j+2S7aGsBqOMGYhRUKQmUvT1EJ/0PrPwIgyFPBxJ7MhlRnigBG8iJBM"
        "ckKIIwqFWDhs3QidRCl8irSuIbjAYb+kmbboSjyUKScO9vY5ec3V9GPA+yAzTrJ4JVUGnUhDKC14"
        "I3M5Ml5FdGVQlSY5uHjfvVztYfL0p/Po4YpXr56gMQ0P7R1wYuMa6q7m7EOfASLL+Vxu6Tmz3D2U"
        "A8vAwe5ljHFUTUt3uIebOGl/a+kA+EKNB4Hyeu8JoaepJwzFIuGDHHobsxnaGFarJVVVMfSDRNgg"
        "v0a6faKQ1cqIGIknifIKxPuHVPo5egms1ZqcJUalbhqquqHvVkcqxivrygF2tIIfIcPG1iZx7PF+"
        "QFFCFNcxD1EeyK7vJEpDaZpmgjaZpp1QdiRCvyqbXtkk1htrAmOdCED6gbqqhJqw6mm3N5lf3hWC"
        "dfSYYSRgMEmhKic8NyCoINLaGDGmXluLBJCrwGRF4xoO53PI0irSxmKrEgcBMrchITYTL0q0CK6q"
        "uHx5znWzCSMSJd/kjIqRpDRt0xK8p7u4j2lrqmlNmnvicmT3/of50u/+Wzz2yY/y8de/UQZhgKta"
        "QifvrUqx+OD00W1VaUMO6Sjccxh7jNJHybZGOVEm+gCWIz+T0jKrEkyPHHJPfrEVqm1Q05q06uXX"
        "VJZqNmXvw/dz7TU7nPirn8XeYkGvRuxmK7MeLy1AVQ4OQL4hWX4eJYKKlNYkBSM/nwtuaI2XKrML"
        "lcW4mtfyaZ3LPLXQ53Uhbainzgs5en/WacxKBh9FaKKLCi3Td55YTzhx2w2oP/ogT7zjYyKYSeqo"
        "5WmtRbCGqqgF5bCKSXh7xV0r77UxxEpwSetE7JhKK4vigVOJVEQgwUdsLLe+crAmrdC1g5Tp/UhT"
        "1ZjKE4JnWHWEIC3G5e6+zDCd/N6qnmCMCEhylvy8REbVjmZ7SlaZ5d4+x2++iZd89VfzsTffRXja"
        "1aiTp+HUSDtrOK2njE88xPt//jfZvedBTl59ghQSe7sHpCGJesZI219pSaBwdYupa4ZuicoCUW5m"
        "M8BItE5OHB7MibFcAGrxmMcxopwlpsiq79mYzTBDL1Qea/BexD/GOnRJnDZZQjBR8nmYtfkjCynT"
        "FEWtz1kuTzEQ0ojWUrHKPnRl9PXUdeUAKysnj60aTFWzOtjDWsHz5CxfzJwSrm3wcR1+CKG0r1ar"
        "FSBpzdo5qqaG5BiHUW51lSOHSMqB2lbS8gqejc1tkZVryDHgu56mmTJzGmsy+71n6DKqklBBANs6"
        "wV5ljbaOYbnEGfmXQhHXdIslKQVC8hhtsSUsUa2tAkodmaMzmugHbBRBx2rQdAdLzLTCuoq06pnW"
        "jsP5irqupV3qI36/w/qEnlZkrXjwd9/Ev33729AZtp53Kz/5HT/E777xd/iTt/wRTjWkYcBMGvIw"
        "FiOvbJxZG7QpcFyjCkYnoZXwB0Me0TmTk4chE9WaLSibrh97rHVH3qbkvVQps1qIHiGi2xpypt87"
        "QCvFuT/+MLfdchXq9uNcXK0YR49rK7LLBUhsRVihFTobUhZTqbIKFTM6iaowJ0WKEZ0hqzJvLLfz"
        "9QVZI88RZYaldDEt51QiU3SpskoVWj4jUxQG62fNaCfRMkraxKthoAuRq559O+3ZSzz2hvcLGsoY"
        "EZkojsQIrq5khpvWM68nX9+R+CXJYRbXF4v1RqkMVVth6wrXtkctr6yz0DZcxaSpjwzfUSXGmKVt"
        "60prvXKEKEberuvYOnUC29Z4InVd07YtPsprl/c7ka3QabLRLE1EXX0MvVFxywtfyJd+9dfwru//"
        "dg7f8W44fZL/cvpPMKMnfvRjcO48p6op121vM3Q9G9MNjt90A8vDBft7B/iUiDETQyariN2qGZZz"
        "aeFbg7UTwjiSUYRRiCVKKwwWKNBu4xizXMq0kVbnYrVkMp3Sdx1VVbNYLCFlJrOWvu/KiNNgK31k"
        "F9FFbZjLBcj70oGoa8a+R1tHjuORH0xUkpYYr7AQ1+vKAXa0FHUzYRx6xnE8qrAUpc2DKXSBEVWi"
        "v62ryCTxiWmRueIHVMrUkxZIxJCoKiFJV1a8Yn4YsWhcW7M8mFNPWoblQsLwKoMyEZQhRpGS15WT"
        "ikQb0uhZdocotFRzMUm6s4YYw5GD31QW68R/tm43pDW/rmzOufyznAhRKhrlmO/3HJ8GmrZlsXuZ"
        "6fYGB4dzSUVWFANnJCzlENSVkV330oqsDcOlXfSk4WVf+zd4+4fej790AENEuQrnGvwQJEoEIUFo"
        "bQjdQA4Gbaz8+TnJZpzBthW0DXmM5BDIORTfDKSYyoZT5gkZsAYzmZC6DuWkeBkvHRbFaCaOkSde"
        "926e/oNfR2haFv2KZA22kipX6QRJkVIUODaryX0AAEYlSURBVG5SqCBtPKOMEDbQRCPVh0R5ipBn"
        "fT8uf5VUnkqjtMKypu7mUuWIuk9q4yLY01LJ5Vh+PZS0A7DZYAh4P9IvRiZXX8XEe/Z+7e0sHr+E"
        "njZiATCIRN9LxSvS/vIsK5n1qrXHTRduZ12jraGeTACZlWlTPGkpMyw7cgxPvvaCLovRk1cL8TaW"
        "imW6uSmXO5WJOZfgTXn+fAhkZ5meOs7B7mVwhtFkvMpYA9qLOlPZIsOfVrjTm/zEz/xnds9f5N9/"
        "53dy5zvfBhsT9ImTMJnQNjX+/CXUMrJx8ipmw8AJpRiypuvmdPMlrqq56tRxXCVKz6HPHM57um6B"
        "zpGsjRxsyyUoU5iQqmSMST5Zil7SvCsDg16Xxihj8DkzeOl2jN5jnWMch0LjkB7zOHQi4KocMaRi"
        "bShJzcqglaLvhDzfTiaMfUdI9igNPieLc9WVA+wp68oBVpYxEj63mu8fATaVaKSJOeHq+s+of3IC"
        "Z9e4GI5aharcnJXSxNELyDcEfD9iC00hdiNVXUmbJ0Rq45ivBqy1NEZ4gD5GUgZtNUZrBj9QN1Yk"
        "3ykDkdAFUArvET1w2ZSMkdvr2uuSM6QsMRPSzUpHN/A1yy/k0lLUhtWQ2Fks5YuKotvdZ7OpWS57"
        "qtphtJgtSYm0XGFjLbDbopXvHz7Pd/zDf4A+fZIcPN/2vd/HyRMn+Dc/8P0wDKhpK0QNnUl1Tcpg"
        "2gqWFh0zjdkgDZ7+cHFU1Qbv0W2NDh6/WJDLzd5UFTFldJG8R8BctYNJSQ6wjQnj+T35LJ0lD9KS"
        "OTi3x4Xfez+f9S1fyafmT7DsOmbKYI1F63wEy0VnVJSNX0ZwSirCnI+QUPL5P9naKcpxidpBFJig"
        "5CBUhYSvcjlEZBqiy29PSgDQRilUkp8UPmESAkRMDIsBplOObW+xeMO7OX/Hx6VtZ0rL2sej1qYu"
        "8zN5BaLkrGYTYjcc8RnXRZi2Bu1FXp9GT46Zzo80k5ZhviSnIGZurUhGRC7aGWw5vI3V+CEQcyKu"
        "xQkUz5kxkCMhB/rkaba3WIaBVFu8yijT4HNGlTDI7Ec2b7ya62+/lQvjgk/eczf3vv+DorpVlugT"
        "abFC1Y7hcE7qRlLnuebkDsHA7n7PYq9n2tZsbEglPoSAj+CsxhnNqWMNKdaEsWUMUQ7YITCMnsGP"
        "jGPEr+GVxRKQlRLPm5FWa07CxtRGM3pPW9UMw0hdqijBcSnxLGqFUfJcJC10E10SotffXV2sMlor"
        "mrom2ooQRvw4oEISMZAyxaJxZV05wMqqmhbvR2IYUZSBdZQWgQYqbVj1q6N2otGmzJ4yVpsjUkLK"
        "InVPxc9hjSFmTza5tNU9YeiYbU3pF3NRkoVIVg5XOzYrYbNeGhNJgXWKYRDj6HK5LNJrUwyOTyFS"
        "l3kJ5TVlMv1qJf4W58pmlQtM1KJLe2pdJZApm2bGZ003X+BNoGo2OHf/fVxz03WMGZKPEuiHVAbW"
        "WZGeDxl0JqmECQntB9L8DKjEBz/4Pq6+9SY2n3MrX/KXPp/ff9sf4vtDaCfgKlQUsoZpa6rlyHi4"
        "oG4rNtsTLPcPiShSVkTfY43FzTYIQy/hkgmMrVE5Mowj1fFtbO0Yzl1ksrXFcn8uwZQFEySzyIQ2"
        "lkfe+XE2bjzN877287nrzAN0y57ZdCpx9zqA0sTiwcJI6zIhQY7FqCNzrvWnr4SasOb0aq1KhSNR"
        "H4Z1+1PmT8W/XHiY5WPECi6qmJ5Zz/VyIuVI33kG5dje2kbd8SnOv+EOcpTDI49BcFdJwiG1FmZn"
        "ktKLlJNYK8pBV1xpkDOpH8lbWSrhLIIDgyIPgdyCbWtCMEe/12pNKgdUOWelxkuQI+giKsoxySbu"
        "KlCeoCKYTJ62mPoU3nBUDcboyYf7EDJkw6/+zM/T7GzyVf/H/86v/NRPSMipdpIGECIqOdQwEvcO"
        "cMsRN9vk3CPnuOW6E1zMHe3GjAtzz2yyQ797Hq0jk7bC4HAxgJJLmE6RClDOMKscmIrMjOATfT8y"
        "DCNjSCRtqax8H8O4Ks+AIL+MckezzvX7V9U1PgS0tRgliLqQPJXS8j6l9Uw6H10mqsoRU8aPPYuh"
        "p3KWpp1Id6jrISPm6GHx/9N+9/8v68oBVpY1hq5biXJLQ9k9SMUoHIO0Y4yVwa1pKgY/EGMoGWKi"
        "rNNaY5uaNEQZTFuLD15aSFUtAg+jMaZitTyk3d6k76X/TlLM+4i10I3SvvCdJ6aEq2p88CXMrmye"
        "iVLxiS9JoQrWSarHBIxhBD+ijfhWJNPIlBnJGt5a2m/lrt5nw3w1sNFAr2omW1t0+wfMZptc3F2I"
        "NL8yxKKssga0ypC8GLwTBF9EJVbzoTf8PpjEVZ/9Ym64/TbsJ3d44Qu/jPt2n2C3u0w+dgyWPfmB"
        "84yffhxjFPP9AxrX0G5s0HUdOgidO6ZMqhzoRg7qGCEnxtWAObZNvbPB6vFztMc2GFc9adFjmqa0"
        "KTugHDg5oZXinte/g6tuvokvfNEz+eN7PkJnDbVpcFqRlJYUDZCNjkwsVJHMeoyXyu36SYlzGVPJ"
        "z6+l6kYO4ZwTGmkfluOUXBqQxY1W/hBQWfqQ68tCHiRkdfPqa5g+sc+5176TYdGjjRa1Z1JShVUW"
        "lYRDaLSRfDKlyEmJUjJmfN+XR7y437PCogjWCMrI2SOhSiKLjSBHMTVrLSDjEAlaZrwSWSP5ZDkn"
        "SRmIAWU12lipOFUSC4KrMCd3qKaWNK2wxjEcHHJsssE3ff4X8873vIs7330H//E1r+KR3QuMl+dU"
        "wQi+KQUISiwOMZH3FujVyHgwRyfD4Txx+YkDNqc1Y9dx3dUbXNgd2Nufg664vNthdaatKiaTimlb"
        "UxkjrbwUJakh5vJZQe00rWuxJR8uokh1xdgcY9n3DENk9BE/9uSkqa0r86yBdrpNWB0izQmhrBCQ"
        "Sxdy0xEYshi3pS1u8MPhkadx9COj91R1TVWXpObo/3w2wb+A68oBVlYKYlYERKaOKORUIT/EIPLe"
        "VDZ9raXUF+VbgqxJKWKKUiiEQN1URzMo42QY48eRqm2OsDHaWMbVIQBDTqwGaQVqaxnH/khZF1QQ"
        "lZIPR5uiVuvdVW7/awXe0Q2/RHNoIMVM3/e0kwlDv6JuGlTOUiFQ2iRyHcdqRdfDiamiG+ZsHDvB"
        "hYcf4LqtLSojIoXoA9quOYRRQgxTEBxgIT9kJVWksS3KKM599B5+9lM/jL79Br7my7+a37v4SS40"
        "iltvej53n3+YM7/9h+hLIns2xtEfzCV+Zjqhy4mULaau5KY7JDIJox1+tYCtlub0CbpzZ6mPbQCK"
        "YX+OrhuStSLCcA5ikIM7SXstdJ4P/MJv87Kdf8ALr7+FO87cx3ZtqY0j5rW0U5fDKD0lvV4RVADi"
        "kY/nqdLo8qGwjptPSuJwFKo8XyXIUgTsSHWc0EW5mpUqiMYsETPDQH/YYXY2mQ2R7g3vY372krSo"
        "YxA6Q7lEoRSpCAWIqRxG5TmPWcJa9fqrr8locpYNU1WusCfLXM7Z8nyXX10k+DhNzHJx0Wo9gxX8"
        "UTtt8VkTUigXvoByjso1hMaSm4bJ9dfg/9KNNDfdQAia/iOf4Ctufi7f/yV/nTPnz/Opj9/Nez5w"
        "J2PfoYbA2I/ynuWIqpR0NmJPjknoMV4xLJaoIfLgI5d45s2nmFmDwqO2EoeXHJgGosH7gblPLBeB"
        "y/OEUUEwlFZTV5rWaSoj352UPGNImJxpbcOwHIkB0NDUFbNGWvziISsZMhFGL8GiyQeGscOYWhwX"
        "OaFUee9jZp3SfSSsUZTwzCfRaErBOPR4H5lON+iuVF9H68oBVtYwCq9MYUpHLZHjiLUNRmm6YSiU"
        "DSXopiTtEbnhIpJoFHXdSP4RQM4MwygHmxNvSc6Kup0QfI+btGANrqlltpUTtauPcqWOHuIs4ZdG"
        "OZyt5N8fta3UkcxZ/kqpvGxd0bQ1i4XgZ3LKVHXFOAzkcrM/yqhKZePL0s5xOTOoiuWY2J44DvyA"
        "cQ3DYsmkNewvehQKoxQOJdignIq8XLFOkVm3qVIYpFrMFls3pP0FP/yKn6D9gufwtX/1b/GKzRfw"
        "M5s38lPH30PadqQ0ERq7Ar9ckRYLXNsSKiGH5JRRThiUYTWQZy3t9Sfxewe4tsI2NfNHzqPrRsQf"
        "IQrtvTKYUYP3JJVIxuBczfzCHu/79TfxJd//zbzwmtu464kH2TmxI6pDlUlaVGJFkgZaEVVGZV0G"
        "VPJayTLTyEbSuJVW8pyoJ9/fUifLkVV6vlL9Uqo8yTeLSmJiDIrkA8vlCj2pue74acY//BAXPvTp"
        "Mu8Uj6EIQspBqpS0ptb4K0obU6sSkCleQK0Ucf3aogatcdYxjgtUXVpiSVKmtTFo655SbSpUMYGn"
        "DMZWkCS7bowRtzGl61Y0lUNnywjUmxPixNJvtVz4rGt4wed9Ad939Qu4s+/59a1reeNvvpbf+e+v"
        "YnXuAlU01DFTK0fMmT5l+V6lTG0h9j0a8UeqmIr/AJTVTLZ2eOjRi9z+tGOkrmNj0nL1qU0efXxX"
        "3gMNk8mMZjKjHzxdv0KpTB8iKx/ZS3KgGa2wtnjZk8UTaaoaayCMI0PvmY9ekiGMpnUGV1Uc294k"
        "o/A5YHYmeO/xPhCCBOCOfiwdEFWq61J9qYxSZbZVbhxaC+aq73t5FpNcwK4sWVcOsLJCWHO749Gt"
        "GRSuqRl8URIpCClRaV2Sm5/006i8DpS0DKtVyQVTkKO0eBTEocNahbWGvh9oZjVxGGmmE2KGfrGk"
        "so4YPF3fF7FEOQZUPuKyKUr0g5KI8vVBsV669NtjiLRNQ7fqhOBQ1E/GuiJIkYpAZ5nrrf8chcIa"
        "y+5iyc5Gix0GlNIsVguOndhmtdSEBH4YqCu5WWpjUUeRNCIyEaUj8p6iURHCEKAPuAtLhscWLHrF"
        "pzYzj+SOEzfcwLVfNMFGw4f/4I9QIWDsDPqRseswVlM3jYg2QmJcLMkbFe21J4iHHTYl2mObHDx2"
        "ERAlYlaZnCOqzCQTQGNQVSuXDzKmtVy69zHe8xtv4ku+9e9zcX7Imf1ddna2sZWRBGKVpT1nyqwx"
        "U46hNeQxitRfJzmYTFGmm/WkSaC/oqdPaBJKZciWxJOHXM7S/FWlElY+sVysAM1tT38m3Hk/D77h"
        "3RKfBoRxQFcV0UdcZUkE0hhISh9hzHISykYmikG8ntBsb2E0RcItB7FTBq8EyWV0LfxDpTCIqATk"
        "qxG1VPxyiMtszbgKFQDtiDHhdKbZnLHqO2ztmJw4zmLD4a4/wS0veiE7n/v5HJtt81IzYd/27D98"
        "L/PHz2H25tQDpGFJ7yMpBGplmFYTaCwpe9pJy97BISn7Mu/V5BQwzrK5ucNwuE8XIo9fWnLt6Q12"
        "d5ec2N5isWzZ3V/hmgaFZRxHIGCNPPXrWWTKkItop/Piu9yup5w9exFnFdPG0laOdurY2myIKRKi"
        "Jw6JEAa6MOC0BmVIIeGsoWlE/JRRBB8Zx0jvI8FHghcumSQtZ/muaC2VujJPyRKT9r8qkOQr68oB"
        "drRc1Uq1kGTonFNCaUERjV0naqEsZsMMhBBKOyiXIMmENZVIoFMSk2MU742xQjKPfmQ6awnjWOYC"
        "itXBIcZV+JiIo2foBOGjdMJaGYRTBBjOWmHkaXHy28oRQigAUGkPGWsIQdKe+1XAOstsOsNowxCl"
        "DTN0A8kP1HVLXbfkHI98VVDO75xIueLshX2uOr3DpYsjylZEH5jVhoM+EqPcipUT+fmacl7QBwL0"
        "LWSDEOU91QHS4UCoDuCeR3j/Bz7AtzxnxZl772W4536+9av/Dl/3rJfyTUZx12teR9QZtqYwV6SD"
        "AWsss1nD/t4enNygOrEhWWcWtq85wflHz4ofylmJYkkBqyFXBl015OLTSiDy8pxRyuBcw9m338V7"
        "rzvNs77ypVz45IdZLnsmboo1Qq2PKJSWKknnTIqiwMgqH1VaQrhQpJSPmoPF8lZav+WHUmglClC5"
        "OOV1aj0aocxXWTF2K7plx6233UZ7ccGnfvWPGA5kVptL4GGOSWSxBQKbSmoCUF6HRjm5tKQYMFqz"
        "6DphRZZXRJSZXDObUm1vlNeFuHaLijUXI25G42oRusQkdoekJWoFP5IzRKNYnt4gH0a80nBqyr/4"
        "ru/jjPN8fO88xy4uuePhd/J3nr7LhYN9Dj78EepdMROTEnVC6DMoxn6kW3bUTcvW9ozQj8zqhpgL"
        "6mr0hH5k59hJVvtzll2Paadc3O/Y2phhnONg/5Cbrtkix8wyVlJFR1FMmrUYRRfySjESo4vauHBM"
        "tXb4GNlbBvYWZQRApLKKymomVlM5S2sAnYTerzOjzwy953CUwbBzFldZjk3EXhNjoh+TYKSGvnxu"
        "qfzvGsONpK0rUSrGK1UYcOUAO1rtdKMcBHIgicFwLZevJLE3Sd6PxEskSnPmSMknGBlxzGut8X6U"
        "HKxCXtco6rZltVwy2dxm7Hvx92hDv+xLHAvS4knrVgJHJsiqqnDa0DYtMSVQkcpaUjJ0QyTnSEyR"
        "qq1hzETvUWiij4x+JGbPOjRYqYwfeqwxQj3PFKPYuqKUtuhelzi2WnHq+IyDQ2mXNDXMByFoRx+x"
        "Vnr5a5LAk1EQWeDITpBPEalShzGgdpcoe5H9t76TS3d9EuZLwuXz/LsH/j2/cuNrWZ09DyryRd/+"
        "rfyVz/1i/uf/+C88+M476PYWdPuHuKtP0pzawZvEjMQkJs7f9yg+Zprjm+jKoteiiKQY/VhwRRoV"
        "IzplrFIQhBFJTKTB85nXvY3Ztad4we3P4/2f/giucTSTmlQuLnKxWRuPY2ktRlTxrWm19m6VFlGO"
        "ZT62RjeJzQFCmYkAqoQblpmZzhmHER7n/gEnt3aYGMsDr/5d5vc9ga6ctJGsBmVRVmO8zDN1qeS0"
        "s+DERK1CSRFPFghHm6M6aj1LVSl1gGKcLwGFcZZqOiGpLHNNrbFaERFzvaEROn9W6KaW+fDEEhvD"
        "aqPhxV/xJdz2vGfy23/wemad4obT1/Ded76VD7/r7dyJQp/Y5B3X30PuPfreh4i7u1SrkVwAASrn"
        "wugSvJuOI/3+nCEMxBSw2uLals22JU+n9PMVy4M9YXGmTLYVDz++y9NvPM582VMvB265bot7zxwS"
        "YhbavnrS6zUOo+DJrCuz7MRsc/NJ32dVFZGKfFUkESDhQ6TvPQcpAiNGw2wyxQ8dVWWYVIaNtmLS"
        "VPRjoh9HDvsVlAteVVfUtWHS1ohwTPxy4+gZfSCUQExjBPKb0pXqa72uHGBlhVEwMEL7dsXnASFn"
        "6qaVamsti04JW9fEIAdeTkI/j8iwVTwvkmGli/AijyPNbFr+ncFUjtV8iTaWYSUyea1LPEuR15oy"
        "bxDpe5acpiCHgzOakDPDOEgCbjYYY0VlFmQDrCYCrR3iULxEchoqzBFJf+xHqmkrgX5kaYsW7QEp"
        "Ym3Ducsrbrpui9ELmcRZaKyhi4aoAmH0VHVT3sm110naTlprxmGkaiqMKQQCH0idwE/9/Qk+8xhk"
        "jQueuOx49IOfghBAZ84+/Cjxi2tOXncdnzk+5dlf/DK2Nza468FP4K7bYee6a7AWDu78GHZ5mskp"
        "iw6BPPZ4Xw6JmFAd1EkRhkFEAd0gQ3dV4k6MGMjDuUM+9Zo38Tk/+d0847qn8+kzd1PbU7hWE5Qu"
        "9JIyW9IZchR/li7vPRwdRkoJyUPmUmVes545UcQR6271UXYYOECNnvneASdnmzzjmc/ikde+lctv"
        "v1uMxc5JK1PrcrtR5NGTIuhKDLZZaVIJ6tQqC1TWGqmKy02+mc7kM1gLctZBl0AzaYk5S6yMApU1"
        "qrIkDSjLaBJ6VqGzoMDSpMJv16g4IabM7JbreNUP/DjG1bzlT97MxQ9+hG/69n8CK8/x7SnzmIl7"
        "K9TZA2xOxMWCNHj84NFeDi4VZL7lSglrUPihFzUfYk3wy45hscLUDZOmRZ06xWJ/j+w92liyrrhw"
        "0HFiZ8alSwtumjpuv36DTzwyJ5CpssywYwpykbDl/UvxqJMw9h0hBKqqoq4l5DPGQIiBGMFVpmCw"
        "TDH7KyKOlV+w8pH9pRw4RivqymCtYbOeoJQmxMjoPYeHo6QfaEPlDM5pptOKTVPL/uQjIY7Efp2o"
        "fWXBlQPsaPXd8ki6SqmstNaiQNMWU25lCgmrtE2FUkLkjiGLqVPBhlGycSYZqscsiBgUNLMJfhyo"
        "21bMw6OnbicMoSThHnmBcrkVgnMWX6jgkKmMK4mt0JU8JaXFShqC3CDDOJJSwOmmfJnyERlCJAdP"
        "+pZCjJjRY/STfXXNergfsVrRj5pVN7C92XCwHCBbamdYjL7kGHlyWFP505PxIGu1JGJHQBki0u5U"
        "xoD3sLtCJwgxYWqHXg3QKbKM6Lj3t36bf3PHu7BpAJO5+jm38Q++6u/yxg/+PpvXXsVzr34GD5rE"
        "793yNvzvvpX04EX8MmKMIxlFmq9gOaB9YjxcEX0E56CeQKvIVlp/4gOPaK/oP32WT776N7n1n/1D"
        "NvcusTiYc7zeoa0sKxWJutgW1ofT2rgrjnEKHOrosDpSjZbUaNmANDprIJFUEu9UyrRGY0Nif/eQ"
        "PEZOP/MGlu/7NI/+2p+y/hDLRE0O0aIviT5inJZ2NEOJCEFo/KWdyXrWU1e4jSnKGTKKuhhtExlT"
        "V5i2ZohBhAZJeIS5raB1oi51BlqpvvEJAhy//Tpe83Ov5L6LZ/i+H/4+xoM53/XKl3PmsYe5+I4P"
        "YbpA42v8qiNpjR8GaBviqkPHgMtQDxGdNSkITUYIIkKrkLuVRBZREpAzInLQGfyqYz4MTGYbbJ+4"
        "igpJHw8xcnB5l4aOE1stDz5xwDOv3eDGbXh0V4ET7+Y4DljrcKXd3xebwTD0gncClquO+cEBVV3T"
        "tC1NVctnkZIokmOUytBVxChIszVOK2eIObHqA5IDLvNsYyxVZWmnQs0ZRk8/eFad7EVGU7xgDW2t"
        "mDaalA1PXFj+ueyDf9HWlQOsLMkBKjMcJcPtmAKkTFSemAN05cZudGk/iFnUVBNUTpiSw1VXQvJY"
        "K9NjimClJdPP52wc26Rfro5mRiGEo7aUtJWyhEJq8d3UtSFGuSnHlFGVY9l5ec2oI9mtdVY2NSeU"
        "gND3KGtFqJBzUb1lJI6zKMlyZux6mklD0nKrJQt5PVlIQ0aZiv19zzUnHVaBHwPOKiCCq7AKok9o"
        "U5R3Eke8DiAmmwIxTdK2MtZAZUho9JDIIaOCh5jRPhKHgM5CEqmNw14+pJrUtBstH33963nve97B"
        "yaffxNff/Fl819Yz6YF7njHnXS/ZR7cPED5zhvjAY8SDOeFgDhE0DjWpyZWkW695dCKuUOiQyZOa"
        "uL9EOcflP/oQk1uv55av/+t87P3v5HC+ZOt4UaCRZTa0hvpqaRAa4dWTSpYWSqHzEVXwyDy+rh50"
        "uU4oRNFogUYFDueHLA+WXH/rLfDwLnf//O/gV77Q2+U9pCReF5MR1azFTSeYpsVWLT6MMndUqmCf"
        "LNpZAploFWpSg7Xr4ZykXscIlcVOW4ZhEO/iRk3emJFObqGefSPp5CnUg4+R9+Z829f/I5510638"
        "2Kt/FhYjH73v07z9Pe+AM5fxwy7vuvcz4oucr8rMaYkZI7mLqEEYlyCw6OgjcfQ0pkblTOgH+X5o"
        "MdcLNCBhncX7JykUa0yaqQx+GFkd7LNz4iTLvX0GP+BDRKE4e3nJbZOKum554MwBz75hk/2uZ29I"
        "ov7Upf09jPKelTZ600hnYa32lY7CwDgI7V9XEvtjtcZp8Uc2kwndckFV1QKdzlpa9cgliZwIfiz5"
        "p54QM8Og0NpT15bZzEGui6oXQowslgJCVhqcM3+OO+FfrHXlAPt/W0fGUyV1GEg7zWpNVDL3SlkX"
        "0KwolCZaM3YjXUpobSUXyUhgpaks2jmsM6TBo61Ey/eLJaaqCeOI7OyGlFQRksQSYGiIIeGjxxpL"
        "5SqCH/F9xrmqRKEntHJFuQZKG2JKxBBQSmONQ2cjeJoi9T76gpLJWhh2wQdcZSloCaEEKKE4aCyd"
        "96SQMUTGCBPnsGUAbbRCVRRGYLkzq3w045E5oXiSlF5vRhnjLcShkL6VAH9TYtY6cshYLVlWs80N"
        "0Ip+OeAXC8xy4EI/8JbT7+K6rR0m0xNczDNm17yQL7vhc/ny62/hm7/575GUZvbMm1nsH5DmHSyX"
        "KOVQ2gj/bsxk5cQnZxOYSl6bVrAfOfeLb+b4i5/PbS98Cfe+961o49g8sQXRExTEtRIP0FneUbR4"
        "rtbtPZWRuBoDWWl0TiiSdAxzYSEmg8qJxllWyyXLS3OuuukGrtre4Z6X/3fmZy5hd7YQDpLMLE3p"
        "EGgtB3EeJEdqDGKsX/sXTeWIdSUHX+Vg1JhJTdKZocwCVU6oJJSIHWdptjfxB4eo2hE2FGxquP0G"
        "vuY7vo2/cfNf5kfe9Xs8/ppfpz22xTyMpIVn/xP38y++89thFTDayKG6jCQ/EMaRSTslp8SkaXDW"
        "sOoSsfeY0uaV2BYtIa0oydXLSarzEKitI+csh9cazXTUfoUY5MJz7Phx5ru7dCV7zBTUSapaHjl/"
        "wK03HufchZEHzi85eXzC3mOL0gasxW81euGOKgEPWCNMwxiEA0lpB6+janKIjGPAazGCJxKmMrha"
        "5ubGWYxeQ57FapJiPjp4QVIgYoQxBHxMwpxUgherKocxinZSgzaMwygXjSsLuHKA/X9fa49VyqRQ"
        "hMu5xLNrIAulIyEAVmPdkYcLshwa40BMia0TxwjjSN02DN2K4L0cYME/+S1M8gVQWhUSfmn9lLA7"
        "i8jV1/H2a2J6DFF69tZJ1ENpWVonnjGFKpQGjob28t+HVEoKQvACEmateZLQTq3EYCtZxDCpxeBr"
        "labWimWMErxYDimpupRQBox5ci5U5odJaXSUv9oTIXQYIu10Ql1VEIHksa2hrRoODhecP3Me1zS4"
        "Wc1kewPf1lR95Mw9D/NT07ex1IbFg7vEj9zNu6eb7N70NLK2PO2zX8pP/PQr+M0/+g3e+J9+mmuf"
        "cztPPH6GkCXNmlUHPpOWfUEaGlQzkzPcaPzBkgf+/au55eXfycmn3c7FR+7FTC1bW9scrrpyUMsb"
        "uVakosrs8kgWv/4MVRlXSUrzWvqnVUSrTDNxhH5g99wupp3y3C/4fO7/F6/k8J7H0c6RD1cShTIq"
        "TNsSgohDqHSxRSTSKJBklMK4Cts0Ip93jpAiqrXYYy2Tpx1jV3lQQliPe3M4GGjGSF9r3DXHUbMa"
        "PZ3y4z/yo9y/f5b/eeEejm0dZzsp4hBhyPzHf/PjsLfA6pp2OTIuBsiKOI44bQgxiELSB3BQTx3G"
        "WJb7+0zrRipAlwUJliH2AsIe+4EwrJhsbWLrmq7rcXXDwd4eKcaShCywZYpiUIHk2C2XdMsVurKl"
        "hacZ+oGNrU0OLwcuXDjg2hPHeOTcHq7VXHd6h0fPXMIoi6sd1tiS9RdxdY3349H3Q1tbFJnpKJdd"
        "ujCFQWotOXq6vmNn+xi+H5jPFxLOilyOtUZETdYcWXeUElP22sOnTC2XkpwIQdH1PdY4NrY2BQi8"
        "VmJdWVcOsPX6M+m0Za1vSQoZ2lpXlXZPKt6gMlaIIsU1IGIAJSQOXRJgjZJ2kQ+exrWs9vfkYV8/"
        "iGsMkUplTpKLrFlaBiih0qeisHDOMvqhRMsbMumInh9CRBu5nUuibC5fMoB89N8pPMUi0dUZV1n6"
        "fkWOYG0tLSctsRk5C1k8kJkqU+KqErVTzLuAsRUpib+pDCuONpWMBH8W0AOaTApiFG0rRVs7jHEo"
        "Am0E4wyoit57Vn1HO3VsmhkxKfreMxx0oC2Xzz5GdZjI5w/JOw353sfRizmP7c957G1vRVUNZ3aX"
        "/Ksf+UGGvV1ObF7L9/zIT/KvXv5DfNFf/XL+9nNfxk/92is4+5kHuerk9Zz5xMeIhx0QYRVRqiEH"
        "z/xTD/HAT7+Kre/4m7SbO+xfusykbjneTLncLwlKA4asEiZHqcTUmjUoz0+y6uiygNIiiCCLD4yA"
        "s3Kjv7x/gJ+P3PKln8f4rnt56DfeiWmcCPFcmVxqRW5NMWMZVONEIBIDOWaslQtGwhAUaKfJk4as"
        "M4nI7OZruOpvfTEbt97GE35kfvYst8wz/acf4dxdH+EHvv+f07Yz/vnP/BQkxaXDQ/bO72M+cC+/"
        "uvcqXn1iG3XvI+jHLqEuzbEeKpvwq4GJqQgxE4oGX+VEThGVI6bQ1vrlgvn+PmiDq2qqtqaqqlLR"
        "aGxlyTGSo9hXutWKdrbFdLYJSXG4d4l+tUKX1rh8bRLtZIois1p1MpsePckHtNblwJOZ74X9kaZa"
        "cur4lN2DOdvHN9g+1rK/t8CYWTlEEsYKD7WeNMznB+QSAKqUzG/XtBueAh2QkE6DMdLxmLQTrHMc"
        "Lg+pjGUc+qML5Jr2b+06V7AFpNqMIZJylM6GVqAc1rXErIlJIeaMK1UYXDnAnrLWoNuCDDr66ZKG"
        "m3ky2biEG4IqfjD5/1EZUYlpDQX2m3Kmamr82InAwieGfoVxDT6Vgyf44iUSb9JRIGL5e1FZZLvG"
        "YFzJ8jIyx0k5y5dA6+K7Eonv6D2mxGHEGFjnUaW0PsTWd8iiaVKCM4o5C6w3BUwSOK3VhpQVIXhG"
        "lYp/qGJzWnPQzfHDSNaWhBAR5GZq0EkELLEfQSe01rRtTTtrsUajY4DocbqicZKTNix6tNY0TY1B"
        "03U9u/M53VDEIVpzXNfstFvsPX4es7/PDV/wAh67fJG4u5LZnLHkfsDPFzzwm78B2qKnNT/8zf+Q"
        "cQZJGbaPncR6zTM/67n8yo++kr/18m/F3Hg9X/o5X81bfv1V3PO632LzBbfgdztWH30I9TvvQn/+"
        "M1FZc/H8BW647nq2JhNi3xP0uqYtESDoIv9WoFOxcYvBXPq4Cp0MqESdE42xnD1/meXhitntt9Dc"
        "f5n3fO8r0LMJSYu5WTvhMkp1pdEqEZ1COSNVYOMgKkIcoK7RVU3MnthaVJNor72apz37OTy8GXnh"
        "Z38hP3b95/HTLPnV8/fzL05/Fr/5xl/h8U99ird+4L1UKeMfPY8aIz/3w/8cNjeptCE9sguNRfUj"
        "aX8BPpJDYlgNjIsl1fYWxoCuimjIyiw0pYytazSK1WKFUvLdUCmQusSyWx1BbTemm9R1wzD20koP"
        "kfnlXfr9A46fOMHpa2+g6xZ03Zyh9+QguKq6qYV9GQPKGRHIlJbjZLaBrSqZ8bqKxy7MufGaTWaz"
        "hvnhgq3ZlH41sFwsmG1uop2jWy6orYWi3KQAkv9f7d1JqOXretfx79v8m9XstfeuXXVOnTrnxpje"
        "m6hEomhU0OhEA0GUCMahgqDgICQhAx1EBwFjlyAE9IImBqMggThQ1JiA14ar6cz1XKPem9tUzjlV"
        "tWs3q/13b+PgedfadePUgeLzmRxO1YbaVXut9X+b5/k92cgi7HiOcYx/Ol45hGmibmqqqmJ/v6Y5"
        "WzJPc8b9QdpTjETNxSjBytM4Ia0Vhqqq8d5SeUvO/o22FBmeOU0jJssRqlYhCn2AHeXjnoFTxdNx"
        "RL1k3OWHFyxSZ366I5PrWXJOuFP/k5HesRglCqbbM1ucMXSyQjRWqp+O03Xz6cKoxLqWsfW5fK08"
        "NNMpNNg7x1RGOeQsjc/HEny5G7Glr+j4JpMw15Qy1uY33nkS5hqCJLQT5chkVnpSKBE+JEMMieE4"
        "t2gcOQyBdy4X1E76YQ7BkmKSFBDk/mw/RZxPzOZzlsu5VDum4ZRpR5aZUt12xDhPUzfElHh9fceu"
        "H8l4spUydeMzLhpuPvsl3v76r2Jlaza//orp01/ArXvitiPWkj1ppyiTAlwr1Wu7nvHQYxYzfuZv"
        "/Cg/82P/CH79NbNHK75r/Wf44n//NGfrHenrv43L+gKIfNff/mFunn+Rf/kjP8qf/t4f5Kc++ZN0"
        "+xvG5ZznH37Ie7/pPVazGdtxlH+rsvOymFKKXYJvc354HZWfS7JQJ0trG26ub+m2O/Ced9srvvjX"
        "/wFDt4e5x9RzjPfEoYN2Bk3F2HiIUWazzTxV05CuJ9rzt/jtf+D38eLzX+KLn32f7/krf4tv+IZv"
        "4s9935/l3Y9/Ld//3d/P9//Ej/BLn/s1PvfuN3NzeMX9L/8Xvu9Tf5+793+V9n7iZ//xT7F8dEkb"
        "Ld16h7eeNlqGQ0/uBrx3uCAVk87XeCsp+e1yKU3+Y5AhnyUeSV7Sx4DsVCoKc0nFR8bXIM3/FsM0"
        "DXhf45xMq055KO+pyMsXH+F9TTurOT87x5w71usN8+WS0A8MXY+rjsNdS0Vtua+KU6Rt5wz7PeB4"
        "/tGGjz27YlYZxr7j6mrB9fWew27L7OySqpIJB/vdjtXZijCMHPpOvu+SkXos+DJIxXEOEuzsvdxl"
        "zpZLtvs989mcsRuktzObcofnviwuLqVI3x/Kh5E5na4YIxmNvq7odkOJkdKP7aP//dzs/1OG+lio"
        "K/9f7jbIx6LzfNyrlK9/8+EFmIxzFu9rsCWfbhzBWZrFjOEgZ/qb16/IqUziNXJ0OfUT0mEvlYIJ"
        "Uxphj3+ahRzlUrocUU7TRCxHkyblkn4l9zC+HE/KiAq5YzDWSsJHGflBKWfPWaoqjZFjjWkaMAbO"
        "zpZY64khMI4jcex59siTjYdkqDx84cN7jHN85Vc8IU6B7e6AO1ZSGkNTexazimGMvN4MzBeya3NW"
        "jlsOYyJjmbUzMLDd7tjtD0xYjJNii2wojbRyVyA74Ij1jvNn73D/4gVnqxUhZQ53G+y8lSrOJIHD"
        "x5xI4wzOWAIZU9vTkMiUA9kkalsxxnIf6R3WWy5+y9fhG8/9h1/iyVd+Pbvr51S/7WPcPWqJM8/8"
        "8ox33nmXYYz0KUqSA+ASZCNHdrbMAJO7RhkE6chUGc6qitvX19xd3xJ2B77ym38vj58nfv4v/VWu"
        "vvV38y3f/if4hZ/5F7z+0mf5g9/9vfzqz/0b1q+f8xf+8g/xC//zv/JzP/4Jvulrv44f/p4f4Du/"
        "84+z+ti7fOLv/SR/9x9+gn/yd/4mf+rP/0XquuUnfuwTZKC6WjEuappv/a2Y994hvLon/Mqvkd//"
        "HNx1VP1E7gdWV09w3tDdrRm7Eb+YkUrOoTWWPAVsNJJQkiJTP5DGwPmjS+pmTrff4ssJwfE1XNWe"
        "GKRAwVgpOgphIk6BFNPp3rRuW6IxUqw0SaWtNwZXqgTjJNMZTJl1N1uec3Zxxfb2JXEYGFPAGQkS"
        "iDEyX87pDh3DvmMxP2MYeuI0klNkVlvee3rGGOWG19maD1/eEUzNrJ5JRqKTQqlZ1eAqmcc39UOp"
        "Wi59jd5KpFsA3zQ0bct+s6ZZzJk1LcMgswC3t7elVadUoJ6uLbKcwJR/q+Md+vH3nPfMz6847NbS"
        "dG8qyJN+dqOP8gcmlRXRG7us42/BcY/1xu/L7xx3Z8fL2ExJp46BcTiwePJIjhXqRjLqAvjaE8tM"
        "MakWRI4Jy6bIZLlHMuXISXZ+TooyYmIcJ7x3LBczhl4mSJOlAdM6mauUUsZmi7OVNEbHY2q6fOf5"
        "WHxgpBeJcrx4tNvJiPRjjm1lkYqsKR/ThTB1SzaOzz6/xVhHXdUMuy0A81nNsnJ4EpMJXK1quVeI"
        "kSlItV7TWMYxcLfZsT+MhJywvj6FDIdYHuzOYbLkFmbKEMBpYPPiBefnF4z9gfnqgsPNFjPJ0MV8"
        "qsSUDwRpIZBKzRyS3NNkcDJ8i0jANy1MA/QTKcPtJ38eKhma+cH7Pwtj5OLVlstv/x3cpYk+r/kg"
        "JJ49fUY2hhFJl8xlUq8r94W5/DmmFOuYlFj4it1+x836ntSPLGdLqs98SK7fYvbVv5nF177D7/qO"
        "7+Azv/wp+HXLxz7+cT7/7/8jtWl4Wi0ZP/+C/PyWL7z8Bf4aP8RwmPj8f/40f+SPfhvTZovpLT/5"
        "Az8oG+zzc4x3DIcBO6+Zf/Ud/ec/Ynr/C9gxYu73sOsJ4wQhkrqOmBPDdk88DDTGkaaJeNhJf2Au"
        "x2m19EYew6UPu50MhT0cZAeFVKLGlHj85AmHYc/UDzT1XMb7VA2umfP6xTUpTBgy3rckm2TqQswl"
        "iktis3KSZBdXSUWirypmdcX9iw9LxV5LDoFpHMnk05iX4dBhjKXrOtq2ZUiZZDzd0PHR6w3P3n7M"
        "FHoykbeeXPLy1Zpuv6MqiTcWyzB22EmyCOtWpkkMQ182VHKSkctd8jjIMfjY9dgMrqoJU2S5umS7"
        "uSlzwE6Dc974vCltBQZytuW/kapqsRbmyxXMl0xToN/d/x/52Pt/nT7FT2x+8/9ORR3Znrb5uYzO"
        "OJWGl6911lE3jRQsZHDelz6RxNnjR+zXO84vLjlsdhLSW8klsHeesXsYmXJqTi0pGRJ0bvBWKs2s"
        "k3w/Se2wZOIp/sodiy4yxDfKbA329OCKoTxqjSGbeCrlzkZGP8ipZy4rQznGrKwE/rY+8NblnHGM"
        "VJWlHyMf3Oxl+F9KOCdFGYvKsprXVLUcJ05BKhBDDGQrO9QQLZtNx+7Qk6zF1pIJJ2khhhBGeYgZ"
        "Q0Z62iTd4zh+HWwMxGlidrbi7OqC7ByH1xvGMJKsDN405WgGyhTl48w2yhEulIpAqejMZHKIpYct"
        "S+yUk7De4/yrvNvx9u//RoY//HHWdiQvPavHV7z39D22U5mH9sYrKZbVdW0sLssiyVlD3+25ubkl"
        "bg/4beTJy5FX//Q/yEN8UZNXM/l+9wGfJRHGRaTtwQNjxvaR1O9g0eAX58SbjdSKWukwc8aSvSU1"
        "FVROZmiljPuqp/i6Znj+ihwTvg8wTpggFYNnyxXTNFHVFXFMbNdreVjMmnIvJX1YklrjOGx3ZfFn"
        "WV2cs16vj7M4sWUi82q14v7mhpQyTd2eKu6ss2y3W1IIeOdZPHrEMHWyeCn3tTYfi5KSVDWW1/DF"
        "4yvWt7eEbpAIL2tZrJYShpbkKHe7WcudrrXkKBWAxshQSpMDOU1crGa89eSCYexIMYGpuL3bMQSw"
        "riLGjDNJCmVKi0TlPb6qZIzKJD15bSu7/8PhgC9/vzAF6lmL9zXGOVIc6Da7MiFdLk9PR4llShyU"
        "k5HyAFusHmEMDL2kkFhrOWzv9bMb3YGdeOdOgaW/0W8cVwJffonqnMTDjNMkwyKRVedsuYQQcaXZ"
        "dOoHqSJL6WHlmh8qA3NOVJVcAOcYCVFS0J2TD4FhHDBlByKZp+YUChxDIMbj/KCHWUIxZwgTlZUh"
        "miEEuVczHkyZjWXkg0iCWaFt53TdRIoD1luGvme1aEoTZsaZEgYbE96OXKxazhcNjZWy/ikmrm87"
        "ujExbxyPL2cY33K/69ndbohJCh1M1eC8IeRyUU3GO4/3clRT/vWlbaCkJpGRu8UAWEe3uaepPPXj"
        "C/zCs3+5wTW1TCVOGVNGXdhjxWaW1X3OMnON0geXU8DkWDajckwrocpZEuangItAU/Pqk+/z1rKl"
        "+Zb36PvA5uaGzWzJo4tH7IaBqewAMQaX5OHoiTKop3Ls9x3XL15hugHbjVxcj9z8+L8jkqmXC0Ko"
        "cPeBtN2QI6TsqLwlOFmhOyuFALnsDhozw7iK3js8Xsrtk4y4IYOZgozj8V66KW732DZghtKoP04w"
        "Bfm6YWKqR6ZxYtgfWCxXtG2Lrysq53B1LT+HN3bro+2lUjfFUxbmqbgoGyrjqSvZDcUpEPtRFgZZ"
        "fr4yCsZSz2uwmRQmXPkj/LGfzppT43gMgavHj5m6njwGGi/VwTEnuu2GXHvylDHB0tYzoneEsSeU"
        "oiuQ3FKSJUyGw5B5fbPh8eWSIfVMoefJ1ZK7+z3bQ49xZaBtlkbqbBwhJkLsmc/nMunBe6ZpYr/f"
        "4Uqry/GaeTgcYAF1M4fsWJ6dsd1t5BiyjNRJ+c3dF6cKEWOkUCfsD6QwMA0H1AN9gBV1MzvtR2MI"
        "DEPHaUvPsfS8/JJ5eNAZ4wgpkvu+vB8TKTuskxVZv9tRz2dMY0fIEWskA+9YtFFVMmMpAzZIH9U4"
        "jCXF3ssbc5JEjmwMtavkTdH3EjhqZHeT8nGYJkgilnzoO2S44ZQShoD1ZfBilrLiaDJ1PSsXyQNN"
        "Gc3hHTRVIxFWaWTh54QR5rOG3Tiy3va8fTnjalVRVRUpGg5dYNMPjNlSNRWXS09lIq/vD2wPE9l4"
        "fDPHxMwwjWTiqbzeZCAbpigJ+s7IgqL8hjzEUvnCHKT3W27PWd/ccjmfUZ2d4a/XmCEQcpKS5kZ6"
        "cOIYmMJY/t1juZeSfMAUQomBMqcdKZR4KV8+RI75lMlirOP6X/0ij85mxG98QqoNH734COMsj5bn"
        "7OIkMVamVB9mi03gTOYwTdze3cDmQN4cuDzUdP/800yHAVNVTJsdrlR05iRJFICUT5vjsZwch8p9"
        "rZFjubM5flbjcpnXlYN8vXMQMt1+TwrygPa7ATMl8r6X194kDzJjPbaSe9PKVWy3e5pKClTilLi9"
        "v8cid1/Oy32sc462qktxEdR1w6OLy1I8VHa0xjClEoeWZR6Xs1YqeMvizTmP9zU2JXyUE46YpJkX"
        "Z08PHrJhvliQTWR7d09VGpwNnOaU5SlgpEGPEOSkw7cLQpDdUkyRMPY4a1iszqjqmttXH2Kt453H"
        "56x399zf7bi4XOHqnvv7HmtloSiRaHJfLJmMlNFKiX7f4cqOU0JvZEdlrWM4HLDW4H1FMrBcnbNb"
        "35Wfpfw8yzuBY+VVJlHXjcwjLMeiTdOcJlAofYCd9MNA08gHtjGOpl2U45LxlJF43JwZpNJITttK"
        "OTuc3kgpSmp9DIFpmphV52zvb0tauKwoT0d/xhDKatY6GdkScyzNjVEqD7PsqqSCvzQLlyIPOfJ4"
        "qHaT7/Mhf49S4o8pPVmp3AMdh1qRy4hyQ+VruWNwyB1HhsN+zaKt8A7Ikve4Wx94smr52GVNzobr"
        "dcfdIZAxnJ/NuZg1HPqB29sdw5gwVU1VL0kxEkKkchUmW5I5Hpfk00rUGCP3g06aqlOWuWJV1WCs"
        "ZRo6wOIqyaxLZaTI/nbN49U51XJO9+oWnDQMW+eYDoeyireSr2fk17Hya9ZJscqpxSAnwD6MOil3"
        "knA8njUQYfsvfpFHb38br70hjR0ffPAB/iscZ+2cWAaU2uP9poX9OPDq5jVxsyPfbTnbGbp/9in6"
        "57e4iyXxvkQuufQQ1Is8UGX0S3mg5Vyq0RImZlIYsFMkdz39GE/VayDDJg1SNZhLknkeZG6bLTFL"
        "pDIUMsqfE5lo53PatpWydFNCr8qE4SklhnF4eC9YOeZNZC7ahvV6DTHhqwpjjfRhxcz52UqyQ6cg"
        "D6Qsc+uMk0VV5RtiGssxoT2l5vsS2xaTLDzm8xn3tzdlJ/pwP338MR1fS9mUBul4XGxK8nsiQQiE"
        "aTwd0zezJa9vNzgDV4/P6fs1H7264cnjS2aPK17ebOSeGdlduUoakadxYrGYMwVZdJoyQy2lLNMQ"
        "jCw8nDF0+z2L5VlpbYkslit22w0PBRtvkl/zVVN+3hHjrD64fgN9gBVNI6nPMnFWdjFNsyBXCzCJ"
        "aerh+MBApttKz5Y8Tawxpzd5jJGmbem7Htc0pDAxDoMUYZwuas1DiXW5CE4JuSsy5qG8HiPvG8Dm"
        "XHrRjrvBcl91LA4wnB52vPGGxsi4DJPKEUWpFsk5l6M1GTtijSeEgYyhbRt291s8gaePVtSVFKhM"
        "YeLtR3OMN7zaRXbdBNaxWp3TNHDoBp5/dM0UMr5ucE0jdwExYlwleXHW0baO3bR940H7IJcya19V"
        "NE1L1TRYV5Vd5kNRhhlHmGQvMg0D3f2adj6jdxacwy/mshiYtfLBnzI2xDK4UBrDc8xlrIWHOskE"
        "gXLfmbMpV+1ldZwSmYDJFutqhs2B3U9/iqs/+a28cgcshg+vX/HW1SMu5kvaXGFyZsiBTb/n1fqO"
        "sNnDzY6zWJN/9n0OX3qNb+Qe0TSeNB0TMuQeLpcnkC0f1lJ0A5jSc5ZHcoyYmCSmLErRgPRgyfrH"
        "ZoiHQ1noJ1zKVBHOqxZbVZIigzzgYpDqOu/kljfliHfSSJ/L8aAprznnjqHFlrptGcMkk8VLAc0U"
        "p/KekeGNMcZy3CaZhDEEwtQzhglnkEGvh1Be9/l07zWFCefl+Ledtxx2+/L3dA8nIW+8do4t9MYe"
        "j+jt6QEXY2Q2n5Mqj/WOet4ydQOzxRLfNLy8u2OIkbevzrEObl7ecnl1xtOnS169WDMmR9vOiSkR"
        "xoFmtgAM0xhwdSXViMejvzLXTRaoSWK9ciIMA76qiMYxWyzo9ls43VWXKLZyNOFdzTROpJyonZdj"
        "4JSInT7IQB9gJ91hK/OOnJNACQxhyjjXIMn0TlIyGlf6rSKu9Hkd+ziOmX++8tSV47AfWJ09Zjx0"
        "SIZiyR/M6aGPpKz0rXVYL+nUkmU4nY7PTAl8zSafHk5COvJlsq85lhbK5OAM8sFrySSpJiw9ZiC5"
        "cTgrf6axxJQZY0/tLN5WbO7XVAS+4ukFMy/JIzgJFd4cevZDopnVXFw1GCq2657r673MWXIVrqqA"
        "ktfnDL6sqGOKhGSp2gYfPSGGEgBsHo6CgBwji/NzFqszNl3HIUwy1sN6TJQ7M5ylsjVhkgVHd7+h"
        "WS04e/Yuu+tXMlDUW2jL/KyYZScSZHSMLQuAVBYRtqpkwxsjGAnCtc6extscv7fjQqaqa/ZfvMb9"
        "9M9z9ce+hZvrLS7Dq2lkv1yyaBssjn4c2B72pK4nvrhhnjzNf/qIu8885zhY0QaHmTeYdZK7His7"
        "CGvktSfXWeX4Ex4+7GZzGYWTMpXzDMNepoQHXyYaJGKWfE2TsqTeZ8u4PbBfr+XBWBZtxshCzDnH"
        "crEkRmlmH6ZA07bUvqIbp9MO1poyQfh4X1MKE5qqIRkrrz4riezdMGFxxJAZwx5fy7Gjr2uWdYOp"
        "almMJalQPSZceFdhSMQpMqtnzOZz7l7d4JBdzHFIqCwrU1nPWTlhKHeAx/dbylBVDWTHYbeWqkZX"
        "MY090ziyODvjbHXJdrsmxcSTR0tqBy9vN8wWLe88u+TmZsthDIDDWI+rPbuDLF5sCTiIpiwGyBLi"
        "jSHGTFM1jMMosVRIuHeMlvlswaHbcwxNkJl15hRP1e87gFKJmcoCVIE+wE5sSYOfphEoHxCMGFdS"
        "p60j5zKY0nkq66m8p2kcxnk5+guBGAbqpqE/9DhfYYyjOxzwxknVEQ8hMMdqQ1mpyRtRjmQsrjbE"
        "FGRlflpBvlFkUrZlx4rINwtKcykvfKikPH74lgexr05Hc5BLFZWlqWtCiPTbNZeLircfndPaSDIV"
        "fYbN+kDfRRazlqu3DCnAOBhevn7NNCWcb2jn9SklP5cS+FTyFLGmZAVnhmGgbVv2hzIW4s3nMhnf"
        "1Ewhst1sS4yPVBFGSvxVBSZZUj+Sp7IoiBkfEiwaFqsV/WZDCkZ2I+VITTaphhxLRZuHZEzp95EP"
        "oJyiPOBP7QwOazPWlEWKlUv3mCLOOjb/4wMe/euWt/7QN/Hqi9c09zPGxz17Lw+Fi8UZ1f2e7oOX"
        "LEzN7Fc+4vaT75OdxKacJgA4j5nNmHrJWZRdiBylxknuixKQ3fE1a7EpE6aJHsPirUvOUpYBjKVp"
        "PaVIjoHkZWipmzfUdcOu62XCL0jBSUnNN+WBfjwhsCW3MYwjTd0wdB3OWLyVI3RnLCGMpTLRYFdy"
        "9D0NI1VbnypjDbLDilEmlEuxjySx24QUu1hD7SuMr6CE+MYYsMZhyDR1LY3CVc00jFBCoE+BA1/W"
        "vJ9PD31rbdlHJ6qqYhilWd86R+0rxqHDOMtus2G+WHB+ccXt7Q1hWvPuOyveeer46MWWOG25ulph"
        "1we2mw5fyxw9mYBtTyuc0qEhEwnKkX1TN+SYmIYB5+QzoZ3NcNZhvadOUWYJcjwhyVRVQzaSAHR8"
        "K8egO6836QOsSCmdyoJzTqeR8IRUPjQlmsk6Txh6qBzJOlx2ONsCBuctVbsE50gMzOxMVrFOAnen"
        "IAkFOJlua+1x4KAthR3mVF5MdmX6bShVcZCzhPamaMrXyg6uTJ88/V2MOR4RGkz50LXGlRW2NF26"
        "kjmXYqCqW4iJfneg8ZFnT2ectzMMMCXH6+3Ifhg4ayuePZmTjKGbEofdyOJsyWKxYLfrcXVNNhZX"
        "S+/ZMS7HlF62dCxlL9XCySZm8xmHw+G0s7RWkrytr8hldLqMkZDoKYs8OOTuZyL2A1gnqd9NzdiP"
        "mLShrhuqt54wlmrJmGR8fDw2NpcNqyk/c2MNcQoyTt7KLGecDDiM/SiBtAZIlkjCVJY8BLnnsobb"
        "X/ocVznz1u/5Gq5f3TPebvAlUPbOvGToOhbVjPYzL7j7t59546gIYkxUpUDALVt5fRUxBOaLJc7L"
        "QyTFdKpwzDET0iQFD1OAYWLYHahnM0nJcFambdcVdi474LptsdYQxuEUKnx8LR4XPMcHmDGyc8DI"
        "0ZtzkbZtpd/LHnsITblbk4XW8SFiyjF4zpJ96QBMJuaATeVerrRoDP2e+awmx0jXDzgrU7zruiIl"
        "RwiBEAc26zuqvmF1ccHQjxy2a1I5lgTK+8ABZTilk3tDU473fXlvj6OEN8v0arkXprS/NE3Ddr3F"
        "ZEfXJ7704T3PHp/x7OkZL17tePHynrcfLfAmsT9MhF52v9mVCITM6Wg/x/J+JTGbzehLGbw8XBPd"
        "fi/HmdZTzZaAZRwOnO6/aqkaTlF6RuWkR4N836QPsMKUogVZeVZ4fxwd/pAu75wnhEkmI8cJKOMw"
        "hh5XVfi6IRuHNwZbV5ANY9/j65q6lpVhiFLYEcIoDxTnwHFaSaYUTykd7WzOUD60xmkAk0soqiOE"
        "VL7fsvs4bRikgdnY8gmdfbmrAKxMnm2bViq7YqL2NUPfYeLI0/M5V2ezU4/Ufszc3m2oZxXPHp9R"
        "GcftesfLuz2z2Yz33lkyxYg10mRtvT8djWZbMgGzwaaExcmgTOTTKzv5XryraeuWfuglpbuusMYR"
        "k6S04xyNd4whMHQdtbFlBI2EGtcXl7hG7rhsyoS+43B7y3y+wC/KChe5A8zOkGctMWVCPzL1vRQR"
        "pHgqBJNKPGkpwBqSK1V93pd4w3isGjjthlOW5P2bX/41zq43PPmdX8Nw5hi2HTHKz+TSVNj/9pzb"
        "T3+e40GplW2DfJDGXDaJBtc2xG4s4+sTYYq4xmOC7EJiTJJkbkpjupG2DbIknIzdvfywjztaU46s"
        "Q2Tx6JLZ+YrZbMYUAzEEaayNsfTelUIVI31U4zjI8FZnmMaR5XJ5GtfjjqNcyuAq52XMS06UHD/p"
        "efPeM05BdrOZUxXdafHgLMa4U49XjAmTJ2Ic6foDVT2nrhumaSBME91uR9u0LJ+8zXa3oe8HbNn1"
        "xCxDWE+hXmUoXcyJyteMpRXFlNxSSfeQv+98PieFVI69JVt0HBIfvNhy9WTO4yfnvH694fpmz9Xj"
        "Od4l7u46wJdLaSmLN0myMHMplW1mc7kbjA9XB5JdOtH3HTMzJ3to5nMMSAV0+WyIYw9ErKtOd4Jf"
        "1miolFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUkop"
        "pZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWU"
        "UkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRSSimllFJK"
        "KaWUUkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRSSiml"
        "lFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRS"
        "SimllFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUkop"
        "pZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWU"
        "UkoppZRSSimllFJKKaWUUkoppZRSSimllFJKKaWUUv9X+V9IcWhOGtlf9QAAAABJRU5ErkJggg=="
    ),
}
for path, b64 in icons.items():
    with open(path, "wb") as f:
        f.write(base64.b64decode(b64))
    # Only the launcher PNG gets a round copy — the adaptive
    # foreground has no round twin (copying it onto itself
    # would raise SameFileError).
    if path.endswith("/ic_launcher.png"):
        shutil.copy(path, path.replace("ic_launcher.png", "ic_launcher_round.png"))
print("Successfully generated STACKR project files + launcher icons.")
