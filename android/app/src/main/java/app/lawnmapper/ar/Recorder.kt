package app.lawnmapper.ar

import android.content.Context
import android.content.Intent
import android.os.Handler
import android.os.Looper
import android.webkit.CookieManager
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.RandomAccessFile
import java.net.HttpURLConnection
import java.net.URL

/**
 * A WALK'S ARCORE RECORDING, SENT AND FETCHED (bridge 3; the owner, 2026-11-08: "let's do it so I don't have to keep
 * doing the same walks over and over"). ARCore writes the walk's camera, motion and Geospatial input to an MP4 in
 * recordings/<walk>.mp4; once the walk ends it goes to the scan site in 8 MB pieces (scan/src/recording.js) with the
 * page's own sign-in cookie, and is deleted from the phone once the site has it whole. A recording not yet sent is
 * sent again when the app next opens. For a replay the MP4 is fetched back, in pieces that a break does not lose
 * (Fetch.kt, DownloadService.kt; bridge 16). How each goes is told to the page as events: { type: "upload" |
 * "download", walk, sent | got, total, done, error, paused }.
 */
class Recorder private constructor(ctx: Context, val base: String) {
    /* IN THE BACKGROUND (1.12; the owner, 2026-11-08: "Is there any way to upload in the background?"): the sending is
       done by UploadService, a foreground service with a notification, so it carries on with the screen off or the app
       in the background. One Recorder per process, shared by the activity and the service. */
    companion object {
        @Volatile private var one: Recorder? = null
        fun of(ctx: Context, base: String): Recorder = one ?: synchronized(this) { one ?: Recorder(ctx, base).also { one = it } }
    }
    private val app: Context = ctx.applicationContext
    private val main = Handler(Looper.getMainLooper())
    /** Where the events go: the page, while the activity is alive. */
    @Volatile var sink: ((String) -> Unit)? = null
    /** The app is on the screen (MainActivity): ARCore may start, and the page itself says what has landed. */
    @Volatile var front = false
    private fun event(json: String) { sink?.invoke(json) }
    val dir: File get() = File(app.filesDir, "recordings").apply { mkdirs() }
    fun fileFor(walk: String) = File(dir, "${safe(walk)}.mp4")
    @Volatile private var sending = false

    /* KEEPING RECORDINGS ON THE PHONE (bridge 4; the owner, 2026-11-08: "I don't want to have to download every time
       to replay it"): with keep on (the default), a recording stays in recordings/ once the site has it, marked sent
       (<walk>.sent), and a recording fetched for a replay is kept there too; a replay uses the phone's copy when there
       is one. Each can be removed from the phone by hand; the site's copy stays. */
    private val prefs get() = app.getSharedPreferences("recordings", Context.MODE_PRIVATE)
    var keep: Boolean
        get() = prefs.getBoolean("keep", true)
        set(v) { prefs.edit().putBoolean("keep", v).apply() }
    private fun sentMark(f: File) = File(f.parentFile, f.nameWithoutExtension + ".sent")
    /** The phone's copy of a walk's recording, sent or not, or the file a replay fetches into. */
    fun replayFile(walk: String) = fileFor(walk)

    /** Every recording on the phone: [{ walk, bytes, sent }]. */
    fun local(): String = JSONArray(dir.listFiles { f -> f.name.endsWith(".mp4") }?.sortedByDescending { it.lastModified() }?.map { f ->
        JSONObject().put("walk", f.nameWithoutExtension).put("bytes", f.length()).put("sent", sentMark(f).exists())
    } ?: emptyList<JSONObject>()).toString()

    fun isSent(walk: String) = sentMark(fileFor(walk)).exists()

    /** Off the phone (the site keeps its copy); a recording not yet sent is lost with it. */
    fun remove(walk: String): Boolean {
        val f = fileFor(walk)
        // one on its way is stopped first; the thread fetching it takes away what has come (fetchOne)
        synchronized(lock) {
            val w = safe(walk)
            queue.remove(w); troubles.remove(w)
            if (active == w) { halt = true; drop = true } else Pieces.drop(partOf(f))
        }
        val ok = !f.exists() || f.delete()
        sentMark(f).delete(); sideOf(f).delete()
        return ok
    }

    private fun safe(w: String) = w.replace(Regex("[^0-9a-zA-Z_-]"), "").take(40)
    private fun cookie(): String? = try { CookieManager.getInstance().getCookie(base) } catch (_: Exception) { null }

    private fun open(path: String, method: String): HttpURLConnection {
        val c = URL(base + path).openConnection() as HttpURLConnection
        c.requestMethod = method
        c.connectTimeout = 20000; c.readTimeout = 120000
        cookie()?.let { c.setRequestProperty("Cookie", it) }
        return c
    }
    private fun readJson(c: HttpURLConnection): JSONObject {
        val code = c.responseCode
        val body = (if (code in 200..299) c.inputStream else c.errorStream)?.bufferedReader()?.readText() ?: ""
        if (code !in 200..299) throw RuntimeException("the site answered $code ${body.take(120)}")
        return JSONObject(body)
    }

    /** Recordings on the phone not yet sent: [{ walk, bytes }]. */
    fun pending(): String = JSONArray(dir.listFiles { f -> f.name.endsWith(".mp4") && !sentMark(f).exists() }?.map { f ->
        val k = try { JSONObject(sideOf(f).readText()) } catch (_: Exception) { null }
        JSONObject().put("walk", f.nameWithoutExtension).put("bytes", f.length()).put("sent", if (k != null) minOf(f.length(), k.getJSONArray("parts").length() * k.getLong("piece")) else 0L)
    } ?: emptyList<JSONObject>()).toString()

    private fun waiting() = dir.listFiles { x -> x.name.endsWith(".mp4") && x.length() > 0 && !sentMark(x).exists() }?.sortedBy { it.lastModified() } ?: emptyList()

    /** Send every recording waiting on the phone: UploadService does it, in the background, with a notification. */
    fun sendAll() {
        if (sending || waiting().isEmpty()) return
        val i = Intent(app, UploadService::class.java).putExtra("base", base)
        try { app.startForegroundService(i) } catch (e: Exception) {
            // not allowed to start one now (the app in the background on Android 12+): sent on this thread instead
            Thread { sendPending { _, _, _ -> } }.start()
        }
    }

    /** The sending itself, one recording after another, on the caller's thread; progress(walk, sent, total). True when
     *  every one went. */
    fun sendPending(progress: (String, Long, Long) -> Unit): Boolean {
        synchronized(this) { if (sending) return true; sending = true }
        try {
            var ok = true
            for (f in waiting()) if (!send(f, progress)) ok = false
            return ok
        } finally { sending = false }
    }

    /* RESUMABLE (1.10): the upload's id and the pieces the site has are kept beside the file (<walk>.json), so a send
       cut off -- no signal, the app closed -- carries on where it stopped instead of starting again (the owner's first
       recording was 2.2 GB). R2 keeps an unfinished upload for days; one it no longer knows is started afresh. */
    private fun sideOf(f: File) = File(f.parentFile, f.nameWithoutExtension + ".json")

    private fun send(f: File, progress: (String, Long, Long) -> Unit): Boolean {
        val walk = f.nameWithoutExtension
        val total = f.length()
        val side = sideOf(f)
        try {
            var kept = try { JSONObject(side.readText()) } catch (_: Exception) { null }
            if (kept != null && kept.optLong("bytes") != total) kept = null
            val upload: String
            val piece: Long
            val parts: JSONArray
            if (kept != null) {
                upload = kept.getString("upload"); piece = kept.getLong("piece"); parts = kept.getJSONArray("parts")
            } else {
                val start = readJson(open("/api/scan/recording/start?walk=$walk", "POST").apply { doOutput = true; outputStream.close() })
                upload = start.getString("upload"); piece = start.optLong("piece", 8L * 1024 * 1024); parts = JSONArray()
                side.writeText(JSONObject().put("upload", upload).put("piece", piece).put("bytes", total).put("parts", parts).toString())
            }
            var n = parts.length() + 1
            var sent = minOf(total, parts.length() * piece)
            RandomAccessFile(f, "r").use { raf ->
                val buf = ByteArray(piece.toInt())
                while (sent < total) {
                    val len = minOf(piece, total - sent).toInt()
                    raf.seek(sent); raf.readFully(buf, 0, len)
                    var tries = 0
                    while (true) {
                        try {
                            val c = open("/api/scan/recording/part?walk=$walk&upload=${java.net.URLEncoder.encode(upload, "UTF-8")}&n=$n", "PUT")
                            c.doOutput = true; c.setFixedLengthStreamingMode(len)
                            c.setRequestProperty("Content-Type", "application/octet-stream")
                            c.outputStream.use { it.write(buf, 0, len) }
                            val j = readJson(c)
                            parts.put(JSONObject().put("n", n).put("etag", j.getString("etag")))
                            side.writeText(JSONObject().put("upload", upload).put("piece", piece).put("bytes", total).put("parts", parts).toString())
                            break
                        } catch (e: Exception) {
                            // the site no longer knows this upload (expired): start afresh next time
                            if (e.message?.contains(" 404") == true || e.message?.contains("NoSuchUpload") == true) { side.delete(); throw e }
                            if (++tries >= 4) throw e
                            Thread.sleep(2000L * tries)
                        }
                    }
                    sent += len; n++
                    progress(walk, sent, total)
                    event(JSONObject().put("type", "upload").put("walk", walk).put("sent", sent).put("total", total).toString())
                }
            }
            val done = open("/api/scan/recording/done?walk=$walk&upload=${java.net.URLEncoder.encode(upload, "UTF-8")}", "POST")
            done.doOutput = true; done.setRequestProperty("Content-Type", "application/json")
            done.outputStream.use { it.write(JSONObject().put("parts", parts).toString().toByteArray()) }
            readJson(done)
            side.delete()
            // the site has it whole: kept and marked sent, or off the phone, as the owner chose
            if (keep) sentMark(f).writeText("sent") else f.delete()
            event(JSONObject().put("type", "upload").put("walk", walk).put("sent", total).put("total", total).put("done", true).toString())
            return true
        } catch (e: Exception) {
            event(JSONObject().put("type", "upload").put("walk", walk).put("total", total).put("error", e.message ?: e.javaClass.simpleName).toString())
            return false
        }
    }

    /* A RECORDING BROUGHT BACK TO THE PHONE (bridge 16; the owner, 2026-12-30: "yes I do need to do that. I don't have
       any of the long video walks saved on my phone"). Asked for by the page's download button or by a replay of one
       that is not here; one at a time, in the order asked, by one thread of DownloadService, so two never write one
       file. What has come of each is on the phone as <walk>.mp4.part (Fetch.kt) and is carried on from when it is
       asked for again. Everything below is changed under `lock`, and never while waiting on the network. */
    private val lock = Any()
    private val queue = LinkedHashSet<String>()                       // asked for, not begun
    private var active: String? = null                                // the one coming now
    private var fetching = false                                      // a thread is on the queue
    @Volatile private var halt = false                                // the one coming is to stop...
    private var drop = false                                          // ...and what has come of it to go
    @Volatile private var hereNow = 0L
    @Volatile private var allNow = 0L
    private val troubles = HashMap<String, String>()                  // why each last stopped by itself
    private val waiters = HashMap<String, (File?, String?) -> Unit>()  // a replay waiting for its recording
    private fun partOf(f: File) = File(f.path + ".part")

    /** Bring a recording to the phone and nothing more, or carry on one that stopped. Tapped twice does nothing twice. */
    fun download(walk: String) {
        val w = safe(walk)
        if (w.isEmpty() || fileFor(w).length() > 0) return
        synchronized(lock) { troubles.remove(w); if (active != w || halt) queue.add(w); if (fetching) return }
        try { app.startForegroundService(Intent(app, DownloadService::class.java).putExtra("base", base)) }
        catch (e: Exception) { Thread { fetchQueued { _, _ -> } }.start() }   // not allowed one now: on a plain thread, while the app is open
    }

    /** Stop it where it is; what has come is kept. */
    fun pause(walk: String) = synchronized(lock) { val w = safe(walk); queue.remove(w); if (active == w) halt = true }

    /** Stop whatever is coming, and say why (Android's own limit: DownloadService.onTimeout). */
    fun pauseAll(why: String) = synchronized(lock) {
        for (w in queue) troubles[w] = why
        queue.clear()
        active?.let { troubles[it] = why; halt = true }
        Unit
    }

    /** Something asked for that no thread is on. */
    fun fetchWaiting() = synchronized(lock) { queue.isNotEmpty() && !fetching }

    /** What is on its way, or stopped part way: [{ walk, got, total, state: "going" | "waiting" | "stopped", error }]. */
    fun downloads(): String {
        val out = JSONArray()
        synchronized(lock) {
            val parts = dir.listFiles { f -> f.name.endsWith(".mp4.part") }?.map { it.name.removeSuffix(".mp4.part") } ?: emptyList()
            for (w in LinkedHashSet<String>().apply { active?.let { add(it) }; addAll(queue); addAll(parts); addAll(troubles.keys) }) {
                val going = active == w && !halt
                val note = if (active == w) null else Pieces.read(partOf(fileFor(w)))
                out.put(JSONObject().put("walk", w).put("got", if (active == w) hereNow else note?.got ?: 0L).put("total", if (active == w) allNow else note?.total ?: 0L)
                    .put("state", if (going) "going" else if (w in queue) "waiting" else "stopped").put("error", troubles[w] ?: JSONObject.NULL))
            }
        }
        return out.toString()
    }

    /** Everything asked for, one after another, on the caller's thread; progress(here, in all). -> how the last one
     *  ended: null when it is on the phone, else why not ("" when it was stopped by hand). */
    fun fetchQueued(progress: (Long, Long) -> Unit): String? {
        synchronized(lock) { if (fetching) return ""; fetching = true }
        var last: String? = null
        while (true) {
            val w = synchronized(lock) {
                val n = queue.firstOrNull()
                if (n == null) fetching = false
                else { queue.remove(n); halt = false; drop = false; hereNow = 0; allNow = 0; active = n }
                n
            } ?: return last
            last = fetchOne(w, progress)
        }
    }

    private fun fetchOne(w: String, progress: (Long, Long) -> Unit): String? {
        val f = fileFor(w)
        val part = partOf(f)
        fun tell() = JSONObject().put("type", "download").put("walk", w).put("got", hereNow).put("total", allNow)
        var why: String? = null
        try {
            if (f.length() == 0L) {
                Pieces.read(part)?.let { hereNow = it.got; allNow = it.total }
                var told = 0L
                PieceFetch(part, { open("/api/scan/recording?walk=$w", "GET").apply { readTimeout = Pieces.QUIET_MS } }, { dir.usableSpace }, { halt }, { got, total ->
                    hereNow = got; allNow = total
                    val now = System.currentTimeMillis()
                    if (now - told >= 1000) { told = now; progress(got, total); event(tell().toString()) }
                }).run()
                synchronized(lock) {
                    if (halt) throw FetchPaused()
                    sentMark(f).writeText("sent")   // the site's copy, never sent back: said before it has its name, or a send starting now would take it for a new one
                    if (!part.renameTo(f)) { sentMark(f).delete(); throw FetchFailed("this phone could not put it in its place") }
                    Pieces.drop(part)
                }
            }
        } catch (e: FetchPaused) { why = "" } catch (e: Exception) { why = e.message ?: e.javaClass.simpleName }
        val then = synchronized(lock) {
            active = null
            val e = why
            if (drop) { Pieces.drop(part); hereNow = 0; why = "" }        // removed by hand while it came (remove)
            else if (e == null) troubles.remove(w)
            else if (e.isEmpty()) why = troubles[w] ?: ""                 // stopped by hand, or by pauseAll, which has said why
            else troubles[w] = e
            if (w in queue) null else waiters.remove(w)   // asked for again meanwhile: it is still waited for
        }
        event(tell().apply { if (why == null) put("done", true) else if (why == "") put("paused", true) else put("error", why) }.toString())
        if (then != null) main.post { then(if (why == null) f else null, why) }
        return why
    }

    /** A recording for a replay: then(file, null) on the UI thread once it is on the phone, or then(null, why). */
    fun fetch(walk: String, then: (File?, String?) -> Unit) {
        val f = replayFile(walk)
        val here = synchronized(lock) { (f.length() > 0).also { if (!it) waiters[safe(walk)] = then } }   // one landing just now either has its name or will find this waiter
        if (here) main.post { then(f, null) } else download(walk)
    }
}
