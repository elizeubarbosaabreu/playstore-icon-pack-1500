#!/usr/bin/env python3
"""Gera um APK instalável de icon pack (formato ADW/Nova) a partir dos 1500 PNGs.

Requer: JDK (javac/keytool), Android SDK com build-tools e platform android-34, Pillow.
Uso: python3 build_apk.py
"""
import json
import re
import shutil
import subprocess
import urllib.request
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
SDK = Path.home() / "Android" / "Sdk"
BT = SDK / "build-tools" / "34.0.0"
JAR = SDK / "platforms" / "android-34" / "android.jar"
BUILD = ROOT / "build_android"
OUT = ROOT / "GeometricIcons-1500.apk"
PKG = "com.elizeu.geometricicons"
APP_LABEL = "Geometric Icons 1500"

CACHE = Path("/tmp/opencode")
REFS = [
    (CACHE / "appfilter_ref.xml",
     "https://raw.githubusercontent.com/a-random-package/AppFilter/master/appfilter.xml"),
    (CACHE / "appfilter_candy.xml",
     "https://raw.githubusercontent.com/zixpo/candybar/0aa2f57789ef9e0af1a2edb5e646ac45ebe8ca26/app/src/main/assets/appfilter.xml"),
]


def run(cmd):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True)


def resname(stem):
    n = re.sub(r"[^a-z0-9_]", "_", stem.lower())
    if not n or not re.match(r"[a-z]", n):
        n = "ic_" + n
    return n


def make_launcher_icon(path, size):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * 0.22), fill="#0F172A")
    c = size / 2
    # anéis concêntricos
    for frac, color, width in ((0.34, "#38BDF8", 0.075), (0.24, "#F59E0B", 0.055)):
        r = size * frac
        d.ellipse([c - r, c - r, c + r, c + r], outline=color, width=max(2, int(size * width)))
    # triângulo central
    t = size * 0.15
    d.polygon([(c, c - t), (c + t * 0.9, c + t * 0.75), (c - t * 0.9, c + t * 0.75)], fill="#F8FAFC")
    img.save(path)


def main():
    apps = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    assert len(apps) == 1500, len(apps)

    # componentes reais de referência (a-random-package + candybar)
    ref = {}
    for f, url in REFS:
        if not f.exists():
            try:
                CACHE.mkdir(parents=True, exist_ok=True)
                urllib.request.urlretrieve(url, f)
            except Exception as exc:
                print(f"aviso: não foi possível baixar {url}: {exc}")
                continue
        txt = f.read_text(encoding="utf-8", errors="ignore")
        for comp in re.findall(r'ComponentInfo\{([^}]+)\}', txt):
            pkg = comp.split("/")[0]
            ref.setdefault(pkg, [])
            full = "ComponentInfo{" + comp + "}"
            if full not in ref[pkg]:
                ref[pkg].append(full)

    if BUILD.exists():
        shutil.rmtree(BUILD)
    res = BUILD / "res"
    for sub in ("drawable-nodpi", "xml", "values", "mipmap-mdpi", "mipmap-hdpi",
                "mipmap-xhdpi", "mipmap-xxhdpi", "mipmap-xxxhdpi"):
        (res / sub).mkdir(parents=True, exist_ok=True)
    src = BUILD / "src" / PKG.replace(".", "/")
    src.mkdir(parents=True, exist_ok=True)
    gen = BUILD / "gen"
    classes = BUILD / "classes"
    dex = BUILD / "dex"
    for p in (gen, classes, dex):
        p.mkdir(parents=True, exist_ok=True)

    # nomes de recurso únicos e válidos
    used, names = set(), {}
    for app in apps:
        base = resname(Path(app["png"]).stem)
        name, i = base, 2
        while name in used:
            name, i = f"{base}_{i}", i + 1
        used.add(name)
        names[app["appId"]] = name
        shutil.copy2(ROOT / app["png"], res / "drawable-nodpi" / f"{name}.png")

    # appfilter.xml: componentes reais + varredura de nomes de atividade prováveis
    lines = ['<?xml version="1.0" encoding="utf-8"?>', "<resources>"]
    for app in apps:
        pkg, name = app["appId"], names[app["appId"]]
        comps = list(ref.get(pkg, [])[:8])
        for act in (f"{pkg}.MainActivity", ".MainActivity", f"{pkg}.Main", ".Main",
                    f"{pkg}.LauncherActivity", ".LauncherActivity"):
            comps.append(f"ComponentInfo{{{pkg}/{act}}}")
        seen = set()
        for comp in comps:
            if comp in seen:
                continue
            seen.add(comp)
            lines.append(f'    <item component="{comp}" drawable="{name}" />')
    lines.append("</resources>")
    (res / "xml" / "appfilter.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # drawable.xml: necessário para o seletor manual de ícones
    dl = ['<?xml version="1.0" encoding="utf-8"?>', "<resources>"]
    dl += [f'    <item drawable="{names[a["appId"]]}" />' for a in apps]
    dl.append("</resources>")
    (res / "xml" / "drawable.xml").write_text("\n".join(dl) + "\n", encoding="utf-8")

    (res / "values" / "strings.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f'<resources><string name="app_name">{APP_LABEL}</string></resources>\n', encoding="utf-8")

    for folder, size in (("mipmap-mdpi", 48), ("mipmap-hdpi", 72), ("mipmap-xhdpi", 96),
                         ("mipmap-xxhdpi", 144), ("mipmap-xxxhdpi", 192)):
        make_launcher_icon(res / folder / "ic_launcher.png", size)

    (BUILD / "AndroidManifest.xml").write_text(f'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="{PKG}">
    <uses-sdk android:minSdkVersion="21" android:targetSdkVersion="34" />
    <application
        android:label="@string/app_name"
        android:icon="@mipmap/ic_launcher"
        android:theme="@android:style/Theme.Material.Light.NoActionBar"
        android:allowBackup="true">
        <activity android:name=".IconPackActivity" android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
            <intent-filter>
                <action android:name="org.adw.ActivityStarter.THEMES" />
            </intent-filter>
            <intent-filter>
                <action android:name="com.novalauncher.THEME" />
            </intent-filter>
        </activity>
    </application>
</manifest>
''', encoding="utf-8")

    (src / "IconPackActivity.java").write_text(f'''package {PKG};

import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.ScrollView;
import android.widget.TextView;

public class IconPackActivity extends Activity {{
    @Override
    protected void onCreate(Bundle savedInstanceState) {{
        super.onCreate(savedInstanceState);
        TextView tv = new TextView(this);
        tv.setText(
            "Geometric Icons 1500\\n\\n" +
            "1500 ícones geométricos originais.\\n\\n" +
            "Como aplicar:\\n" +
            "1. Use um launcher compatível (Nova, Lawnchair, Niagara, Action...).\\n" +
            "2. Abra Configurações do launcher > Aparência > Pacote de ícones.\\n" +
            "3. Selecione \\"Geometric Icons 1500\\".\\n\\n" +
            "Dica: no seletor de ícones do launcher você pode aplicar qualquer um dos 1500 ícones manualmente a um app específico.\\n\\n" +
            "Launchers de fábrica (Pixel, Samsung, Xiaomi) não suportam pacotes de ícones.");
        tv.setTextColor(Color.parseColor("#E2E8F0"));
        tv.setTextSize(16);
        tv.setGravity(Gravity.START);
        tv.setPadding(48, 48, 48, 48);
        ScrollView sv = new ScrollView(this);
        sv.setBackgroundColor(Color.parseColor("#0F172A"));
        sv.addView(tv);
        setContentView(sv);
    }}
}}
''', encoding="utf-8")

    compiled = BUILD / "compiled.zip"
    unsigned = BUILD / "unsigned.apk"
    aligned = BUILD / "aligned.apk"
    keystore = BUILD / "debug.jks"

    run([BT / "aapt2", "compile", "--dir", res, "-o", compiled])
    run([BT / "aapt2", "link", "-o", unsigned, "-I", JAR,
         "--manifest", BUILD / "AndroidManifest.xml", "-R", compiled,
         "--java", gen, "--min-sdk-version", "21", "--target-sdk-version", "34",
         "--version-code", "1", "--version-name", "1.0", "--auto-add-overlay"])

    rjava = gen / PKG.replace(".", "/") / "R.java"
    run(["javac", "-source", "11", "-target", "11", "-encoding", "UTF-8",
         "-cp", JAR, "-d", classes, rjava, src / "IconPackActivity.java"])

    classfiles = [str(p) for p in classes.rglob("*.class")]
    run([BT / "d8", "--lib", JAR, "--output", dex, *classfiles])

    with zipfile.ZipFile(unsigned, "a", zipfile.ZIP_DEFLATED) as z:
        z.write(dex / "classes.dex", "classes.dex")

    run([BT / "zipalign", "-f", "-p", "4", unsigned, aligned])

    if not keystore.exists():
        run(["keytool", "-genkeypair", "-keystore", keystore, "-storepass", "android",
             "-keypass", "android", "-alias", "androiddebugkey",
             "-dname", "CN=Geometric Icons, OU=Dev, O=Dev, L=SP, ST=SP, C=BR",
             "-validity", "10000", "-keyalg", "RSA", "-keysize", "2048"])

    run([BT / "apksigner", "sign", "--ks", keystore, "--ks-pass", "pass:android",
         "--key-pass", "pass:android", "--v1-signing-enabled", "true",
         "--v2-signing-enabled", "true", "--out", OUT, aligned])

    print(f"\nAPK: {OUT}  ({OUT.stat().st_size / 1024 / 1024:.1f} MB)")


if __name__ == "__main__":
    main()
