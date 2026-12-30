plugins { id("com.android.application"); id("org.jetbrains.kotlin.android") }
android {
    namespace = "cloud.railshield.demo"
    compileSdk = 35
    defaultConfig { applicationId = "cloud.railshield.demo"; minSdk = 26; targetSdk = 35; versionCode = 2; versionName = "0.2.0" }
    sourceSets["main"].assets.srcDir("../../docs/assets")
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = "17" }
}
dependencies {
    implementation("com.journeyapps:zxing-android-embedded:4.3.0")
    implementation("org.bouncycastle:bcprov-jdk18on:1.80")
}
