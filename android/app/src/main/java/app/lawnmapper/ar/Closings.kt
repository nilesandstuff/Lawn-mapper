package app.lawnmapper.ar

import android.app.ActivityManager
import android.app.Application
import android.app.ApplicationExitInfo
import android.content.Context
import android.os.Build
import android.os.Debug
import android.os.Process
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.util.concurrent.ConcurrentHashMap

/** The process, before anything else of the app: what there is of the last one's end is read, and this one's is watched for. */
class App : Application() {
    override fun onCreate() {
        super.onCreate()
        try { Closings.install(this) } catch (e: Throwable) { android.util.Log.w("LawnAR", "closings: ${e.message}") }
    }
}

/**
 * WHY THE APP CLOSED BY ITSELF (bridge 17, 2026-12-31; docs/SCAN-PLAN.md 218). The owner, 2026-12-30: "the replay of the
 * 12-18 walk keeps crashing the app when I attempt to play it", and there was nothing to read: the app kept no word of
 * any end of its own. Three things are put together here at the next start:
 *   - ANDROID'S OWN RECORD (ApplicationExitInfo, Android 11 on): each time one of the app's processes ended, why, how much
 *     memory it held, and for a native crash or a freeze the head of its trace (Traces.kt). Android keeps the last 16,
 *     through an update of the app too, so the first start of this version can tell of closings before it;
 *   - WHAT THE APP WAS DOING (Run): a small file rewritten at every step of a walk or a replay and every 5 s of it, and
 *     taken away when it ends as it should. One left behind names the step that never came back;
 *   - A FAULT OF THE APP'S OWN (Java or Kotlin): its stack, written as it happens; Android keeps none of it.
 * The page asks for what has not been told yet (Bridge.closings), says it, sends it to the site and answers that it has
 * (closingsTold). Nothing here holds a place, a picture or a log. It must never be the thing that closes the app: every
 * way in is caught.
 */
object Closings {
    private lateinit var app: Application
    private val started = System.currentTimeMillis()
    private val pid = Process.myPid()
    private val dir: File get() = File(app.filesDir, "closings").apply { mkdirs() }
    @Volatile private var ready = false
    /** What the last process left, put together once at the start; and the files each was made from. */
    private var past: List<JSONObject> = emptyList()
    private val files = ConcurrentHashMap<String, List<File>>()
    private val prefs get() = app.getSharedPreferences("closings", Context.MODE_PRIVATE)
    @Volatile private var run: Run? = null

    fun install(a: Application) {
        app = a
        val before = Thread.getDefaultUncaughtExceptionHandler()
        Thread.setDefaultUncaughtExceptionHandler { t, e ->
            try {
                write(File(dir, "java-$pid-$started.json"), JSONObject().put("pid", pid).put("at", System.currentTimeMillis())
                    .put("thread", Traces.clean(t.name, 40)).put("stack", JSONArray(Traces.stackOf(e))))
            } catch (_: Throwable) { }
            before?.uncaughtException(t, e)   // and it closes as it would have
        }
        Thread { try { past = look() } catch (e: Throwable) { android.util.Log.w("LawnAR", "closings: ${e.message}") } finally { ready = true } }.start()
    }

    private fun write(f: File, j: JSONObject) {
        // a file of its own and then its name: one cut short by the very crash it is there for would say nothing
        val t = File(f.path + ".tmp"); t.writeText(j.toString()); t.renameTo(f)
    }
    private fun read(f: File) = try { JSONObject(f.readText()) } catch (_: Exception) { null }
    private fun left(kind: String) = dir.listFiles { f -> f.name.startsWith("$kind-") && f.name.endsWith(".json") }?.toList() ?: emptyList()

    /* ---- what the last one left ---- */

    /** Android's reasons, by its own numbers. The first group is the app closing by itself. */
    private val REASONS = mapOf(2 to "signal", 3 to "low memory", 4 to "java crash", 5 to "native crash", 6 to "freeze", 7 to "did not start", 9 to "used too much", 12 to "something it needed closed")
    /** These say little by themselves, and are told only when a walk or a replay was cut short by one. */
    private val CUT = mapOf(0 to "not said by Android", 1 to "ended itself", 13 to "the system")

    private fun look(): List<JSONObject> {
        val told = prefs.getStringSet("told", emptySet()) ?: emptySet()
        // files of processes before this one: this one's own are begun later, and named by its own start
        dir.listFiles { f -> f.name.endsWith(".tmp") && !f.name.contains("-$started") }?.forEach { it.delete() }
        fun before(kind: String) = left(kind).filter { !it.name.contains("-$started") }.mapNotNull { f -> read(f)?.let { it to f }.also { if (it == null) f.delete() } }.sortedByDescending { it.first.optLong("from") }.toMutableList()
        val runs = before("run"); val javas = before("java")
        val pages = left("page").mapNotNull { read(it)?.optLong("at") }
        val out = ArrayList<JSONObject>()
        if (Build.VERSION.SDK_INT >= 30) {
            val all = app.getSystemService(ActivityManager::class.java).getHistoricalProcessExitReasons(app.packageName, 0, 32)
            val own = all.filter { it.processName == app.packageName }
            val bad = own.filter { REASONS.containsKey(it.reason) && it.importance < 300 }.map { it.timestamp }
            for (e in all) {
                val id = "x${e.timestamp}-${e.pid}"
                val mine = e.processName == app.packageName
                val r = if (mine) runs.firstOrNull { it.first.optInt("pid") == e.pid && e.timestamp >= it.first.optLong("from") - 2000 } else null
                val v = if (mine) javas.firstOrNull { it.first.optInt("pid") == e.pid && kotlin.math.abs(e.timestamp - it.first.optLong("at")) < 60000 } else null
                val had = listOfNotNull(r?.second, v?.second) + (if (r != null) runs.filter { it !== r && it.first.optInt("pid") == e.pid }.map { it.second } else emptyList())
                if (r != null) runs.removeAll { it.first.optInt("pid") == e.pid }
                if (v != null) javas.remove(v)
                /* An end asked for (swiped away, updated, stopped in the settings) is no closing by itself, a walk under way or
                   not. The page's own process is told of when it crashed, or went within 20 s of the app or of a page lost:
                   Android taking either back while the app rests, with nothing under way, is ordinary. */
                val resting = e.reason in listOf(2, 3, 9, 12) && e.importance >= 300 && r == null
                val cut = r != null && CUT.containsKey(e.reason) && e.description?.contains("remove task") != true
                val tell = cut || REASONS.containsKey(e.reason) && ((mine && !resting) || e.reason == 4 || e.reason == 5 || (bad + pages).any { kotlin.math.abs(it - e.timestamp) < 20000 })
                if (!tell || id in told) { had.forEach { it.delete() }; continue }
                files[id] = had
                val j = JSONObject().put("id", id).put("at", e.timestamp).put("whose", if (mine) "app" else "page").put("reason", REASONS[e.reason] ?: CUT[e.reason]).put("status", e.status)
                    .put("said", Traces.clean(e.description, 160)).put("importance", e.importance).put("pssMb", e.pss / 1024).put("rssMb", e.rss / 1024)
                try { trace(e, j) } catch (x: Throwable) { j.put("noTrace", x.javaClass.simpleName) }
                if (r != null) j.put("run", r.first)
                if (v != null) j.put("java", v.first)
                out.add(j)
            }
        }
        // a walk that never ended, or a fault written down, with no record of Android's own (before Android 11, or not kept)
        for ((k, list) in listOf("run" to runs, "java" to javas)) for ((j, f) in list) {
            val id = "f${j.optLong(if (k == "run") "from" else "at")}-${j.optInt("pid")}"
            if (id in told) { f.delete(); continue }
            val o = JSONObject().put("id", id).put("at", j.optLong("at")).put("whose", "app").put("reason", if (k == "java") "java crash" else "not said by Android").also { out.add(it) }
            o.put(k, j); files[id] = listOf(f)
        }
        return out.sortedByDescending { it.optLong("at") }.take(20)
    }

    private fun trace(e: ApplicationExitInfo, j: JSONObject) {
        if (Build.VERSION.SDK_INT < 30 || (e.reason != 5 && e.reason != 6)) return
        val b = e.traceInputStream?.use { Traces.readSome(it) } ?: run { j.put("noTrace", "Android kept none"); return }
        if (e.reason == 6) { j.put("main", JSONArray(Traces.freeze(String(b)))); return }
        val n = Traces.tombstone(b) ?: run { j.put("noTrace", "not one that can be read (${b.size} bytes)"); return }
        j.put("native", JSONObject().put("signal", n.signal).put("abort", n.abort).put("cause", n.cause).put("thread", n.thread).put("upS", n.upS).put("frames", JSONArray(n.frames)))
    }

    /** For the page: what has not been told yet; "" while it is still being read. */
    fun json(): String {
        if (!ready) return ""
        val told = prefs.getStringSet("told", emptySet()) ?: emptySet()
        val pages = left("page").mapNotNull { f -> read(f)?.also { files[it.optString("id")] = listOf(f) } }
        val list = (pages + past).filter { it.optString("id") !in told }
        return JSONObject().put("v", 1).put("app", BuildConfig.VERSION_NAME).put("code", BuildConfig.VERSION_CODE).put("android", Build.VERSION.SDK_INT)
            .put("device", Traces.clean("${Build.MANUFACTURER} ${Build.MODEL}", 60)).put("arcore", arcore).put("list", JSONArray(list)).toString()
    }

    /** The page has said these and the site has them: never told again. */
    fun told(ids: List<String>) {
        val now = (prefs.getStringSet("told", emptySet()) ?: emptySet()) + ids
        // Android keeps 16 a package: the newest 64 ids are plenty (each begins with a letter and its time)
        prefs.edit().putStringSet("told", now.sortedByDescending { it.drop(1).substringBefore('-').toLongOrNull() ?: 0L }.take(64).toSet()).apply()
        for (id in ids) files.remove(id)?.forEach { it.delete() }
    }

    /** The version of Google Play Services for AR on this phone, which updates by itself. */
    val arcore: String by lazy { try { app.packageManager.getPackageInfo("com.google.ar.core", 0).versionName ?: "?" } catch (_: Exception) { "?" } }

    /** The page's own process ended while the app went on (MainActivity.pageGone). */
    fun page(crashed: Boolean, priority: Int?, which: String) {
        try {
            val at = System.currentTimeMillis()
            write(File(dir, "page-$at.json"), JSONObject().put("id", "p$at-$pid").put("at", at).put("whose", "page").put("reason", if (crashed) "page crash" else "page taken back")
                .put("said", which).put("importance", priority ?: -1).apply { run?.let { put("run", it.json()) } })
        } catch (_: Throwable) { }
    }

    /* ---- what this one is doing ---- */

    fun begin(what: JSONObject): Run { val r = Run(what); run = r; return r }

    /** A walk or a replay under way, in a file that is gone again when it ends as it should. */
    class Run(private val what: JSONObject) {
        private val from = System.currentTimeMillis()
        private val file = File(dir, "run-$pid-$from-$started.json")
        private val steps = JSONArray()
        private val once: MutableSet<String> = ConcurrentHashMap.newKeySet()
        private val caught = HashMap<String, Int>()
        private var over = false
        // counted by the drawing thread, written down by the clock below
        @Volatile var frames = 0
        @Volatile var tracked = 0
        @Volatile var status = ""

        init {
            save()
            Thread({
                try { while (true) { Thread.sleep(5000); if (!save()) break } } catch (_: Throwable) { }
            }, "doing").apply { isDaemon = true; priority = Thread.MIN_PRIORITY }.start()
        }

        /** Said BEFORE what may not come back, so that the last one written is where it stopped. */
        fun step(name: String) { synchronized(this) { if (steps.length() < 60) steps.put(JSONArray().put(name).put(System.currentTimeMillis() - from)) }; save() }
        /** The same, the first time only: cheap enough to be asked at every frame. */
        fun first(name: String) { if (once.add(name)) step(name) }
        fun note(key: String, v: Any?) { synchronized(this) { what.put(key, v ?: JSONObject.NULL) }; save() }
        /** A fault caught, and gone on after. -> true the first time it is met. */
        fun caught(where: String, e: Throwable): Boolean {
            val k = "$where: ${e.javaClass.simpleName}"
            val n = synchronized(this) { ((caught[k] ?: 0) + 1).also { if (caught.size < 12 || it > 1) caught[k] = it } }
            if (n == 1) { android.util.Log.w("LawnAR", k, e); note("fault", Traces.stackOf(e).take(8).joinToString(" | ").take(900)) }
            return n == 1
        }
        fun json(): JSONObject = synchronized(this) {
            val rt = Runtime.getRuntime()
            val m = ActivityManager.MemoryInfo().also { try { app.getSystemService(ActivityManager::class.java).getMemoryInfo(it) } catch (_: Throwable) { } }
            JSONObject(what.toString()).put("pid", pid).put("from", from).put("at", System.currentTimeMillis()).put("arcore", arcore).put("steps", JSONArray(steps.toString()))
                .put("frames", frames).put("tracked", tracked).put("status", status).put("caught", JSONObject(caught as Map<*, *>))
                .put("javaMb", (rt.totalMemory() - rt.freeMemory()) shr 20).put("javaMostMb", rt.maxMemory() shr 20).put("nativeMb", Debug.getNativeHeapAllocatedSize() shr 20)
                .put("heldMb", held()).put("freeMb", m.availMem shr 20).put("low", m.lowMemory)
        }
        /** What the process holds in memory, by the kernel's own count (a read of a line, not Android's slow sum). */
        private fun held(): Long = try { File("/proc/self/statm").readText().split(' ')[1].toLong() * android.system.Os.sysconf(android.system.OsConstants._SC_PAGESIZE) shr 20 } catch (_: Throwable) { -1 }
        private fun save(): Boolean = synchronized(file) {
            if (over) return false
            try { write(file, json()) } catch (_: Throwable) { }
            true
        }
        /** It ended as it should: there is nothing to tell. */
        fun end() { synchronized(file) { over = true; file.delete(); File(file.path + ".tmp").delete() }; if (run === this) run = null }
    }
}
