# QuizAway als Android-App bauen (Implementierungsplan Phase 1a v0.2, Abschnitt 3).
# Kopiert die Seite aus apps/quizaway-reise nach apps/quizaway-app/www, prüft die Vollständigkeit, gleicht das
# Android-Projekt ab und baut die Debug-Fassung. Mit -Aufspielen wird sie per USB auf das angeschlossene Gerät gespielt
# (am Samsung muss dafür die „Automatische Sperre“ aus sein; sie schaltet sich nach 30 Minuten wieder ein).
# Aufruf:  .\scripts\sync\quizaway_app_bauen.ps1 [-Aufspielen]
param([switch]$Aufspielen)
$ErrorActionPreference = "Stop"

$quelle = (Resolve-Path (Join-Path $PSScriptRoot "..\..\apps\quizaway-reise")).Path
$app = (Resolve-Path (Join-Path $PSScriptRoot "..\..\apps\quizaway-app")).Path
$www = Join-Path $app "www"
$env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
$env:ANDROID_HOME = Join-Path $env:LOCALAPPDATA "Android\Sdk"
$adb = Join-Path $env:ANDROID_HOME "platform-tools\adb.exe"
# Java legt für Selector/Pipe eine Unix-Socket-Datei im Temp-Ordner an. Im Benutzer-Temp auf C: scheitert das an diesem PC
# („Unable to establish loopback connection“ / „Invalid argument: connect“, gemessen 3.12.2026 mit Selector.open());
# in einem Ordner auf D: geht es. Gilt über JAVA_TOOL_OPTIONS für Gradle samt Hintergrund- und Arbeitsprozessen.
$sockel = Join-Path $app ".tmp"
New-Item -ItemType Directory -Force $sockel | Out-Null
$env:JAVA_TOOL_OPTIONS = "-Djdk.net.unixdomain.tmpdir=$sockel"
foreach ($p in $env:JAVA_HOME, $env:ANDROID_HOME) { if (-not (Test-Path $p)) { throw "fehlt: $p" } }

# 1. Seite kopieren – nur die Dateien der Webseite, ohne das artifact/-Duplikat
if (Test-Path $www) { Remove-Item -Recurse -Force $www }
New-Item -ItemType Directory -Force $www | Out-Null
$dateien = "index.html", "daten.js", "grund-de.js"
foreach ($f in $dateien) { Copy-Item (Join-Path $quelle $f) $www }
Copy-Item (Join-Path $quelle "schrift") $www -Recurse

# 2. Vollständigkeit: jede Datei da und so groß wie die Quelle
$soll = @($dateien) + (Get-ChildItem (Join-Path $quelle "schrift") -File | ForEach-Object { "schrift\" + $_.Name })
foreach ($f in $soll) {
    $a = Join-Path $quelle $f; $b = Join-Path $www $f
    if (-not (Test-Path $b)) { throw "www unvollständig: $f fehlt" }
    if ((Get-Item $a).Length -ne (Get-Item $b).Length) { throw "www unvollständig: $f hat eine andere Größe" }
}
$treffer = Select-String -Path (Join-Path $www "index.html") -Pattern "Testfassung . Build (\d+)" -Encoding UTF8 | Select-Object -First 1
$build = if ($treffer) { $treffer.Matches[0].Groups[1].Value } else { "" }
if (-not $build) { throw 'Build-Nummer in index.html nicht gefunden (Muster: Testfassung, Build N)' }   # keine typografischen Anführungszeichen in "…": PowerShell liest sie als Zeichenketten-Ende
"Seite kopiert: $($soll.Count) Dateien, Build $build"

# 3. Android-Projekt abgleichen und bauen
# Ab hier zählt die Rückgabe der Programme: Gradle schreibt Fortschritt auf die Fehlerausgabe, was Windows PowerShell 5.1
# mit „Stop“ als Abbruch werten würde (erster Lauf 3.12.2026).
$ErrorActionPreference = "Continue"
Push-Location $app
try {
    npx cap sync android
    if ($LASTEXITCODE -ne 0) { throw "cap sync: Rückgabe $LASTEXITCODE" }
    Push-Location (Join-Path $app "android")
    try {
        .\gradlew.bat assembleDebug --console=plain
        if ($LASTEXITCODE -ne 0) { throw "gradle: Rückgabe $LASTEXITCODE" }
    } finally { Pop-Location }
} finally { Pop-Location }

$apk = Join-Path $app "android\app\build\outputs\apk\debug\app-debug.apk"
if (-not (Test-Path $apk)) { throw "keine App-Datei: $apk" }
"App-Datei: $apk ($([math]::Round((Get-Item $apk).Length / 1MB, 1)) MB), Build $build"

# 4. Aufspielen
if ($Aufspielen) {
    & $adb install -r $apk
    if ($LASTEXITCODE -ne 0) { throw "adb install: Rückgabe $LASTEXITCODE (Automatische Sperre am Handy aus?)" }
    "aufgespielt"
}
