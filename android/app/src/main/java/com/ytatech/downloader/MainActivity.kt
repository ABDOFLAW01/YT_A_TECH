package com.ytatech.downloader

import android.content.ContentValues
import android.graphics.Typeface
import android.net.Uri
import android.os.Bundle
import android.os.Environment
import android.provider.MediaStore
import android.text.Editable
import android.text.TextWatcher
import android.util.TypedValue
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.AdapterView
import android.widget.ArrayAdapter
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ProgressBar
import android.widget.ScrollView
import android.widget.Spinner
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.appcompat.app.AppCompatDelegate
import androidx.core.view.setPadding
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.lifecycle.lifecycleScope
import coil.load
import com.google.android.material.button.MaterialButton
import com.google.android.material.card.MaterialCardView
import com.google.android.material.materialswitch.MaterialSwitch
import com.google.android.material.textfield.TextInputEditText
import com.google.android.material.textfield.TextInputLayout
import com.yausername.youtubedl_android.FFmpeg
import com.yausername.youtubedl_android.YoutubeDL
import com.yausername.youtubedl_android.YoutubeDLRequest
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.File
import java.io.FileInputStream
import java.io.IOException
import java.util.Locale

private data class MediaMetadata(
    val title: String,
    val platform: String,
    val thumbnail: String?,
    val isPlaylist: Boolean,
)

class MainActivity : AppCompatActivity() {
    private val preferences by lazy { getSharedPreferences("settings", MODE_PRIVATE) }
    private var language = "ar"
    private var themeMode = "system"
    private var quality = "best"
    private var metadata: MediaMetadata? = null
    private var libraryReady = false
    private var inspecting = false
    private var downloading = false
    private var inspectionGeneration = 0
    private var linkWatcher: TextWatcher? = null

    private lateinit var linkInput: TextInputEditText
    private lateinit var startInput: TextInputEditText
    private lateinit var endInput: TextInputEditText
    private lateinit var playlistSwitch: MaterialSwitch
    private lateinit var checkButton: MaterialButton
    private lateinit var downloadButton: MaterialButton
    private lateinit var thumbnail: ImageView
    private lateinit var mediaDetails: TextView
    private lateinit var status: TextView
    private lateinit var progress: ProgressBar

    override fun onCreate(savedInstanceState: Bundle?) {
        language = preferences.getString("language", "ar") ?: "ar"
        themeMode = preferences.getString("theme", "system") ?: "system"
        quality = preferences.getString("quality", "best") ?: "best"
        applyTheme(themeMode)
        super.onCreate(savedInstanceState)
        buildScreen()
        initializeDownloader()
    }

    override fun onDestroy() {
        linkWatcher?.let { linkInput.removeTextChangedListener(it) }
        super.onDestroy()
    }

    private fun text(key: String): String {
        val arabic = language == "ar"
        return when (key) {
            "subtitle" -> if (arabic) "تنزيل الفيديوهات ببساطة" else "Download videos with ease"
            "link" -> if (arabic) "رابط الفيديو أو قائمة التشغيل" else "Video or playlist URL"
            "check" -> if (arabic) "فحص الرابط" else "Check link"
            "save" -> if (arabic) "مكان الحفظ: التنزيلات/YT_A_TECH" else "Save location: Downloads/YT_A_TECH"
            "quality" -> if (arabic) "جودة الفيديو" else "Video quality"
            "playlist" -> if (arabic) "تنزيل قائمة التشغيل" else "Download playlist"
            "range" -> if (arabic) "نطاق أرقام الفيديوهات (اختياري)" else "Video number range (optional)"
            "from" -> if (arabic) "من رقم" else "From number"
            "to" -> if (arabic) "إلى رقم" else "To number"
            "download" -> if (arabic) "تنزيل" else "Download"
            "theme" -> if (arabic) "المظهر" else "Theme"
            "language" -> if (arabic) "اللغة" else "Language"
            "best" -> if (arabic) "أفضل جودة" else "Best quality"
            "1080" -> if (arabic) "حتى 1080p" else "Up to 1080p"
            "720" -> if (arabic) "حتى 720p" else "Up to 720p"
            "480" -> if (arabic) "حتى 480p" else "Up to 480p"
            "system" -> if (arabic) "إعدادات النظام" else "System"
            "light" -> if (arabic) "فاتح" else "Light"
            "dark" -> if (arabic) "داكن" else "Dark"
            "arabic" -> "العربية"
            "english" -> "English"
            "checking" -> if (arabic) "جاري فحص الرابط..." else "Checking link..."
            "init" -> if (arabic) "جاري تجهيز أداة التنزيل..." else "Preparing downloader..."
            "initial" -> if (arabic) "أدخل رابط فيديو أو قائمة تشغيل مدعومة." else "Enter a supported video or playlist link."
            "invalid" -> if (arabic) "أدخل رابطًا صحيحًا يبدأ بـ http أو https." else "Enter a valid http or https URL."
            "unsupported" -> if (arabic) "لم يتمكن yt-dlp من التعرف على هذا الرابط أو المنصة." else "yt-dlp could not recognize this URL or site."
            "thumbnail" -> if (arabic) "ستظهر صورة الغلاف هنا" else "Video thumbnail will appear here"
            "video" -> if (arabic) "فيديو" else "Video"
            "playlist_type" -> if (arabic) "قائمة تشغيل" else "Playlist"
            "download_started" -> if (arabic) "جاري بدء التنزيل..." else "Starting download..."
            "download_complete" -> if (arabic) "تم حفظ الفيديو في التنزيلات/YT_A_TECH." else "Saved to Downloads/YT_A_TECH."
            "download_failed" -> if (arabic) "فشل التنزيل: " else "Download failed: "
            "range_integer" -> if (arabic) "أدخل أرقامًا صحيحة لنطاق القائمة." else "Enter whole numbers for the playlist range."
            "range_min" -> if (arabic) "أرقام النطاق يجب أن تكون 1 أو أكبر." else "Range numbers must be 1 or greater."
            "range_order" -> if (arabic) "رقم البداية يجب ألا يكون أكبر من النهاية." else "The start number must not be greater than the end number."
            "inspect_first" -> if (arabic) "افحص الرابط وانتظر حتى تظهر بياناته أولًا." else "Check the link and wait for its details first."
            "detected" -> if (arabic) "المنصة: %1\$s  •  النوع: %2\$s\n%3\$s" else "Platform: %1\$s  •  Type: %2\$s\n%3\$s"
            "progress" -> if (arabic) "التنزيل: %1\$d%%" else "Downloading: %1\$d%%"
            else -> key
        }
    }

    private fun applyTheme(mode: String) {
        AppCompatDelegate.setDefaultNightMode(
            when (mode) {
                "dark" -> AppCompatDelegate.MODE_NIGHT_YES
                "light" -> AppCompatDelegate.MODE_NIGHT_NO
                else -> AppCompatDelegate.MODE_NIGHT_FOLLOW_SYSTEM
            },
        )
    }

    private fun buildScreen() {
        val scroll = ScrollView(this).apply {
            isFillViewport = true
            setBackgroundColor(resolveColor(com.google.android.material.R.attr.colorSurface))
        }
        ViewCompat.setOnApplyWindowInsetsListener(scroll) { view, windowInsets ->
            val systemBars = windowInsets.getInsets(WindowInsetsCompat.Type.systemBars())
            view.setPadding(dp(20), systemBars.top + dp(20), dp(20), systemBars.bottom + dp(20))
            windowInsets
        }
        val content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            layoutDirection = if (language == "ar") View.LAYOUT_DIRECTION_RTL else View.LAYOUT_DIRECTION_LTR
        }
        scroll.addView(content)

        val brandHeader = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        brandHeader.addView(ImageView(this).apply {
            setImageResource(R.drawable.brand_logo)
            contentDescription = "YT_A_TECH"
            scaleType = ImageView.ScaleType.FIT_CENTER
        }, LinearLayout.LayoutParams(dp(82), dp(82)))
        val brandText = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            addView(label("YT_A_TECH", 27f, bold = true))
            addView(label(text("subtitle"), 14f, muted = true))
        }
        brandHeader.addView(brandText, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        content.addView(brandHeader)
        content.addView(settingsRow())

        val card = MaterialCardView(this).apply {
            radius = dp(18).toFloat()
            cardElevation = dp(2).toFloat()
            setCardBackgroundColor(resolveColor(com.google.android.material.R.attr.colorSurfaceContainerLow))
        }
        val fields = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(18))
        }
        card.addView(fields)
        content.addView(card, margin(top = 18))

        fields.addView(label(text("link"), 14f, bold = true))
        val linkField = inputField("https://...", singleLine = true)
        linkInput = linkField.editText as TextInputEditText
        fields.addView(linkField, margin(top = 6))
        checkButton = button(text("check"), outlined = true)
        fields.addView(checkButton, margin(top = 8))

        thumbnail = ImageView(this).apply {
            scaleType = ImageView.ScaleType.CENTER_CROP
            setBackgroundColor(resolveColor(com.google.android.material.R.attr.colorSurfaceVariant))
            contentDescription = if (language == "ar") "صورة الغلاف" else "Video thumbnail"
        }
        fields.addView(thumbnail, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT,
            dp(190),
        ).apply { topMargin = dp(14) })
        mediaDetails = label(text("thumbnail"), 13f, muted = true).apply {
            gravity = if (language == "ar") Gravity.RIGHT else Gravity.LEFT
        }
        fields.addView(mediaDetails, margin(top = 8))

        fields.addView(label(text("save"), 13f, muted = true), margin(top = 12))
        fields.addView(label(text("quality"), 14f, bold = true), margin(top = 14))
        fields.addView(selectionSpinner(
            listOf(text("best"), text("1080"), text("720"), text("480")),
            listOf("best", "1080", "720", "480").indexOf(quality).coerceAtLeast(0),
        ) { position ->
            quality = listOf("best", "1080", "720", "480")[position]
            preferences.edit().putString("quality", quality).apply()
        }, margin(top = 4))

        playlistSwitch = MaterialSwitch(this).apply {
            text = text("playlist")
            textSize = 14f
            setOnCheckedChangeListener { _, checked -> updateRangeVisibility(checked) }
        }
        fields.addView(playlistSwitch, margin(top = 6))
        rangeLabel = label(text("range"), 13f, muted = true)
        fields.addView(rangeLabel, margin(top = 4))
        rangeContainer = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val startField = inputField(text("from"), singleLine = true, numeric = true)
        val endField = inputField(text("to"), singleLine = true, numeric = true)
        startInput = startField.editText as TextInputEditText
        endInput = endField.editText as TextInputEditText
        rangeContainer.addView(startField, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f).apply {
            marginEnd = dp(6)
        })
        rangeContainer.addView(endField, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f).apply {
            marginStart = dp(6)
        })
        fields.addView(rangeContainer)

        downloadButton = button(text("download"))
        fields.addView(downloadButton, margin(top = 14))
        progress = ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal).apply {
            max = 100
            visibility = View.GONE
        }
        fields.addView(progress, margin(top = 12))
        status = label(text("init"), 13f, muted = true)
        fields.addView(status, margin(top = 8))
        downloadButton.isEnabled = false

        setContentView(scroll)
        checkButton.setOnClickListener { inspectLink() }
        downloadButton.setOnClickListener { downloadMedia() }
        playlistSwitch.isChecked = false
        updateRangeVisibility(false)
        installLinkWatcher()
        status.text = if (libraryReady) text("initial") else text("init")
    }

    private fun settingsRow(): View {
        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val languageSpinner = selectionSpinner(
            listOf(text("arabic"), text("english")),
            if (language == "ar") 0 else 1,
        ) { position ->
            val newLanguage = if (position == 0) "ar" else "en"
            if (newLanguage != language) {
                language = newLanguage
                preferences.edit().putString("language", language).apply()
                recreate()
            }
        }
        val themeKeys = listOf("system", "light", "dark")
        val themeSpinner = selectionSpinner(
            themeKeys.map(::text),
            themeKeys.indexOf(themeMode).coerceAtLeast(0),
        ) { position ->
            val newTheme = themeKeys[position]
            if (newTheme != themeMode) {
                themeMode = newTheme
                preferences.edit().putString("theme", themeMode).apply()
                applyTheme(themeMode)
            }
        }
        row.addView(languageSpinner, LinearLayout.LayoutParams(0, dp(52), 1f).apply {
            marginEnd = dp(6)
        })
        row.addView(themeSpinner, LinearLayout.LayoutParams(0, dp(52), 1f).apply {
            marginStart = dp(6)
        })
        return row.apply { setPadding(0, dp(12), 0, 0) }
    }

    private fun selectionSpinner(
        values: List<String>,
        selected: Int,
        onSelected: (Int) -> Unit,
    ): Spinner {
        val spinner = Spinner(this).apply {
            adapter = ArrayAdapter(
                this@MainActivity,
                android.R.layout.simple_spinner_item,
                values,
            ).also { it.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item) }
            setSelection(selected, false)
        }
        spinner.onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
            override fun onItemSelected(parent: AdapterView<*>?, view: View?, position: Int, id: Long) {
                onSelected(position)
            }

            override fun onNothingSelected(parent: AdapterView<*>?) = Unit
        }
        return spinner
    }

    private fun label(value: String, size: Float, bold: Boolean = false, muted: Boolean = false) =
        TextView(this).apply {
            text = value
            textSize = size
            setTextColor(resolveColor(
                if (muted) com.google.android.material.R.attr.colorOnSurfaceVariant
                else com.google.android.material.R.attr.colorOnSurface,
            ))
            if (bold) setTypeface(typeface, Typeface.BOLD)
            gravity = if (language == "ar") Gravity.RIGHT else Gravity.LEFT
        }

    private lateinit var rangeLabel: TextView
    private lateinit var rangeContainer: LinearLayout

    private fun inputField(
        hintText: String,
        singleLine: Boolean,
        numeric: Boolean = false,
    ): TextInputLayout {
        val layout = TextInputLayout(this).apply {
            hint = hintText
            boxBackgroundMode = TextInputLayout.BOX_BACKGROUND_OUTLINE
            layoutDirection = if (language == "ar") View.LAYOUT_DIRECTION_RTL else View.LAYOUT_DIRECTION_LTR
        }
        val edit = TextInputEditText(layout.context).apply {
            hint = hintText
            textSize = 15f
            isSingleLine = singleLine
            if (numeric) inputType = android.text.InputType.TYPE_CLASS_NUMBER
            setTextColor(resolveColor(com.google.android.material.R.attr.colorOnSurface))
            setPadding(dp(12))
        }
        layout.addView(edit)
        return layout
    }

    private fun button(value: String, outlined: Boolean = false) =
        MaterialButton(this, null, if (outlined) com.google.android.material.R.attr.materialButtonOutlinedStyle else com.google.android.material.R.attr.materialButtonStyle).apply {
            text = value
            isAllCaps = false
            textSize = 15f
        }

    private fun margin(top: Int = 0): LinearLayout.LayoutParams =
        LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            .apply { topMargin = dp(top) }

    private fun dp(value: Int): Int = (value * resources.displayMetrics.density).toInt()

    private fun resolveColor(attribute: Int): Int {
        val value = TypedValue()
        theme.resolveAttribute(attribute, value, true)
        return if (value.resourceId != 0) getColor(value.resourceId) else value.data
    }

    private fun initializeDownloader() {
        status.text = text("init")
        lifecycleScope.launch {
            val result = withContext(Dispatchers.IO) {
                try {
                    YoutubeDL.getInstance().init(applicationContext)
                    FFmpeg.getInstance().init(applicationContext)
                    null
                } catch (error: Exception) {
                    error.message ?: error.toString()
                }
            }
            if (result == null) {
                libraryReady = true
                status.text = text("initial")
                if (linkInput.text?.isNotBlank() == true) inspectLink()
            } else {
                status.text = text("download_failed") + result
            }
        }
    }

    private fun installLinkWatcher() {
        linkWatcher = object : TextWatcher {
            private var pending: Runnable? = null
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) = Unit

            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {
                inspectionGeneration++
                pending?.let { linkInput.removeCallbacks(it) }
                metadata = null
                downloadButton.isEnabled = false
                mediaDetails.text = text("thumbnail")
                thumbnail.setImageDrawable(null)
                val value = s?.toString()?.trim().orEmpty()
                if (value.startsWith("http://") || value.startsWith("https://")) {
                    val generation = inspectionGeneration
                    pending = Runnable {
                        if (generation == inspectionGeneration && libraryReady) inspectLink()
                    }.also { linkInput.postDelayed(it, 700) }
                } else if (value.isNotEmpty()) {
                    status.text = text("invalid")
                }
            }

            override fun afterTextChanged(s: Editable?) = Unit
        }.also(linkInput::addTextChangedListener)
    }

    private fun inspectLink() {
        val url = linkInput.text?.toString()?.trim().orEmpty()
        if (!url.startsWith("https://") && !url.startsWith("http://")) {
            status.text = text("invalid")
            return
        }
        if (!libraryReady) return
        val generation = ++inspectionGeneration
        checkButton.isEnabled = false
        downloadButton.isEnabled = false
        status.text = text("checking")
        lifecycleScope.launch {
            val result = withContext(Dispatchers.IO) {
                try {
                    val request = YoutubeDLRequest(url)
                        .addOption("--dump-single-json")
                        .addOption("--skip-download")
                        .addOption("--flat-playlist")
                    val json = JSONObject(YoutubeDL.getInstance().execute(request).out)
                    val entries = json.optJSONArray("entries")
                    val playlist = json.optString("_type") == "playlist" ||
                        (entries != null && entries.length() > 0)
                    val firstEntry = entries?.optJSONObject(0)
                    val platform = json.optString("extractor_key")
                        .takeIf { it.isNotBlank() && it != "null" }
                        ?: json.optString("extractor", "Unknown")
                    val title = json.optString("title").takeIf { it != "null" }.orEmpty()
                    val thumb = json.optString("thumbnail")
                        .takeIf { it.startsWith("https://") || it.startsWith("http://") }
                        ?: firstEntry?.optString("thumbnail")
                            ?.takeIf { it.startsWith("https://") || it.startsWith("http://") }
                    MediaMetadata(title, if (platform.startsWith("Youtube", true)) "YouTube" else platform, thumb, playlist)
                } catch (error: Exception) {
                    error.message ?: error.toString()
                }
            }
            checkButton.isEnabled = true
            if (generation != inspectionGeneration || url != linkInput.text?.toString()?.trim()) return@launch
            if (result is MediaMetadata) {
                metadata = result
                playlistSwitch.setOnCheckedChangeListener(null)
                playlistSwitch.isChecked = result.isPlaylist
                playlistSwitch.setOnCheckedChangeListener { _, checked -> updateRangeVisibility(checked) }
                updateRangeVisibility(result.isPlaylist)
                mediaDetails.text = String.format(
                    Locale.ROOT,
                    text("detected"),
                    result.platform,
                    text(if (result.isPlaylist) "playlist_type" else "video"),
                    result.title,
                )
                result.thumbnail?.let { thumbnail.load(it) }
                downloadButton.isEnabled = true
                status.text = text("initial")
            } else {
                metadata = null
                status.text = text("download_failed") + result
            }
        }
    }

    private fun updateRangeVisibility(enabled: Boolean) {
        val visibility = if (enabled) View.VISIBLE else View.GONE
        rangeLabel.visibility = visibility
        rangeContainer.visibility = visibility
    }

    private fun downloadMedia() {
        val item = metadata
        if (item == null) {
            status.text = text("inspect_first")
            inspectLink()
            return
        }
        val startText = startInput.text?.toString()?.trim().orEmpty()
        val endText = endInput.text?.toString()?.trim().orEmpty()
        val start = startText.toIntOrNull()
        val end = endText.toIntOrNull()
        if (playlistSwitch.isChecked && (
                (startText.isNotEmpty() && start == null) ||
                    (endText.isNotEmpty() && end == null)
                )
        ) {
            status.text = text("range_integer")
            return
        }
        if (playlistSwitch.isChecked && ((start != null && start < 1) || (end != null && end < 1))) {
            status.text = text("range_min")
            return
        }
        if (playlistSwitch.isChecked && start != null && end != null && start > end) {
            status.text = text("range_order")
            return
        }
        if (downloading) return
        downloading = true
        downloadButton.isEnabled = false
        checkButton.isEnabled = false
        progress.progress = 0
        progress.visibility = View.VISIBLE
        status.text = text("download_started")
        val url = linkInput.text?.toString()?.trim().orEmpty()
        val playlist = playlistSwitch.isChecked
        lifecycleScope.launch {
            val result = withContext(Dispatchers.IO) {
                try {
                    val outputDirectory = File(cacheDir, "yt-a-tech-${System.currentTimeMillis()}")
                    if (!outputDirectory.mkdirs()) throw IOException("Could not create download directory.")
                    try {
                        val formats = mapOf(
                            "best" to "bv*+ba/b",
                            "1080" to "bv*[height<=1080]+ba/b[height<=1080]",
                            "720" to "bv*[height<=720]+ba/b[height<=720]",
                            "480" to "bv*[height<=480]+ba/b[height<=480]",
                        )
                        val request = YoutubeDLRequest(url)
                            .addOption("--format", formats[quality] ?: formats.getValue("best"))
                            .addOption("--output", File(outputDirectory, "%(title)s [%(id)s].%(ext)s").absolutePath)
                        if (playlist) {
                            request.addOption("--yes-playlist")
                            start?.let { request.addOption("--playlist-start", it) }
                            end?.let { request.addOption("--playlist-end", it) }
                        } else {
                            request.addOption("--no-playlist")
                        }
                        YoutubeDL.getInstance().execute(
                            request,
                            "download-${System.currentTimeMillis()}",
                            false,
                        ) { percentage, _, _ ->
                            runOnUiThread {
                                progress.progress = percentage.toInt().coerceIn(0, 100)
                                status.text = String.format(
                                    Locale.ROOT,
                                    text("progress"),
                                    percentage.toInt().coerceIn(0, 100),
                                )
                            }
                        }
                        val files = outputDirectory.listFiles()
                            ?.filter { it.isFile && !it.name.endsWith(".part") && !it.name.endsWith(".ytdl") }
                            .orEmpty()
                        if (files.isEmpty()) throw IOException("yt-dlp did not produce any video files.")
                        files.forEach(::saveToDownloads)
                    } finally {
                        outputDirectory.deleteRecursively()
                    }
                    null
                } catch (error: Exception) {
                    error.message ?: error.toString()
                }
            }
            downloading = false
            checkButton.isEnabled = true
            downloadButton.isEnabled = metadata != null
            progress.visibility = View.GONE
            status.text = if (result == null) text("download_complete") else text("download_failed") + result
        }
    }

    private fun saveToDownloads(file: File) {
        val values = ContentValues().apply {
            put(MediaStore.MediaColumns.DISPLAY_NAME, file.name)
            put(MediaStore.MediaColumns.MIME_TYPE, when (file.extension.lowercase(Locale.ROOT)) {
                "mkv" -> "video/x-matroska"
                "webm" -> "video/webm"
                else -> "video/mp4"
            })
            put(
                MediaStore.MediaColumns.RELATIVE_PATH,
                "${Environment.DIRECTORY_DOWNLOADS}/YT_A_TECH",
            )
            put(MediaStore.MediaColumns.IS_PENDING, 1)
        }
        val destination: Uri = contentResolver.insert(
            MediaStore.Downloads.EXTERNAL_CONTENT_URI,
            values,
        ) ?: throw IOException("Could not add video to Downloads.")
        try {
            contentResolver.openOutputStream(destination)?.use { output ->
                FileInputStream(file).use { input -> input.copyTo(output) }
            } ?: throw IOException("Could not write video to Downloads.")
            contentResolver.update(
                destination,
                ContentValues().apply { put(MediaStore.MediaColumns.IS_PENDING, 0) },
                null,
                null,
            )
        } catch (error: Exception) {
            contentResolver.delete(destination, null, null)
            throw error
        }
    }
}
