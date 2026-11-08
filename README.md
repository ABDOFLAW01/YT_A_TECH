# YT_A_TECH

برنامج لتنزيل الفيديوهات وقوائم التشغيل من المواقع التي يدعمها `yt-dlp`، بواجهة عربية أو إنجليزية ومظهر فاتح أو داكن أو مطابق للنظام.

الصق الرابط ليكتشف التطبيق المنصة ونوع المحتوى ويعرض صورة الغلاف إن كانت متاحة. يمكن تحديد نطاق أرقام الفيديوهات في قائمة التشغيل واختيار الجودة ومجلد الحفظ.

## Windows

نزّل `YT_A_TECH-Setup.exe` من صفحة [Releases](https://github.com/ABDOFLAW01/YT_A_TECH/releases). يتيح المثبّت اختيار مجلد التثبيت، إنشاء اختصار اختياري على سطح المكتب، ويضيف اختصارًا إلى قائمة ابدأ وأداة إزالة التثبيت.

لتشغيل المصدر مباشرة:

```powershell
python -m pip install -r requirements.txt
python ytdisk.py
```

لإنشاء EXE ومثبّت Windows من المصدر، ثبّت Inno Setup ثم شغّل:

```powershell
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed --name YT_A_TECH --distpath .\dist_final --icon assets\branding\yt-a-tech.ico --add-data "assets\branding\yt-a-tech-logo.png;assets\branding" --collect-all yt_dlp --collect-all customtkinter --collect-all imageio_ffmpeg downloader_gui.py
iscc packaging\windows\YT_A_TECH.iss
```

## macOS وLinux وAndroid

عند دفع tag بصيغة `v*` إلى GitHub، يبني سير العمل حزمًا لأنظمة Windows وmacOS (Apple Silicon وIntel) وLinux (DEB وRPM) وAndroid، ثم يرفقها تلقائيًا بإصدار GitHub. يمكن تشغيل بناء الحزم يدويًا من تبويب Actions، لكن إنشاء Release يتم عند دفع tag فقط.

حزم macOS غير موقّعة بشهادة Apple Developer، وقد يعرض Gatekeeper تحذيرًا. APK Android المبني في CI نسخة debug موقّعة تلقائيًا ومناسبة للتثبيت اليدوي والاختبار، وليست إصدارًا موقّعًا للنشر على Google Play.

## سطر الأوامر

وظائف تخزين الملفات داخل الفيديو متاحة أيضًا من سطر الأوامر:

```bash
python ytdisk.py encode file.zip -o upload.mp4
python ytdisk.py decode downloaded.mp4 -o restored
```

يعتمد دعم المواقع على `yt-dlp`، وقد تتطلب بعض المواقع تسجيل الدخول أو لا تكون مدعومة. استخدم الأداة لتنزيل المحتوى الذي تملك حق تنزيله، واحترم حقوق النشر وشروط المنصة.
