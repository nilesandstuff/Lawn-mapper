package app.lawnmapper.ar

import java.io.File
import java.io.InputStream
import java.io.RandomAccessFile

/**
 * WHAT A CLOSING LEFT BEHIND, READ SMALL (bridge 17, 2026-12-31; docs/SCAN-PLAN.md 218). Android keeps a trace of a
 * native crash (from Android 12: a protobuf, system/core/debuggerd/proto/tombstone.proto) and of a freeze (a text of every
 * thread). They are megabytes, and hold memory, files' paths and this phone's build. Taken from them here, and nothing
 * else: the signal, the abort's own words, the thread, and the libraries and functions on top of it. No Android in this
 * file, so that it can be tried on a desktop Java with made-up traces before it is ever on a phone.
 */
object Traces {
    /** The most of a trace that is read into memory. */
    const val MOST = 12 * 1024 * 1024

    /** Words from a crash, fit to be sent: no links, sign-ins, mail addresses, phone paths, places or long codes. */
    fun clean(s: String?, max: Int = 300): String {
        if (s.isNullOrBlank()) return ""
        return s.take(max * 4)
            .replace(Regex("[\\p{Cntrl}]+"), " ")
            .replace(Regex("[a-z]{2,10}://\\S+", RegexOption.IGNORE_CASE), "<link>")
            .replace(Regex("[\\w.+-]+@[\\w-]+\\.[\\w.]+"), "<mail>")
            .replace(Regex("(?:/[\\w.~=@+-]+){2,}/"), "")
            .replace(Regex("(?<![\\w.])-?\\d{1,3}\\.\\d{4,}"), "#")
            .replace(Regex("(?=[A-Za-z_+=-]*\\d)[A-Za-z0-9_+=-]{36,}"), "<code>")
            .trim().take(max)
    }

    fun readSome(s: InputStream, most: Int = MOST): ByteArray {
        val out = java.io.ByteArrayOutputStream()
        val b = ByteArray(65536)
        while (out.size() < most) { val n = s.read(b, 0, minOf(b.size, most - out.size())); if (n < 0) break; out.write(b, 0, n) }
        return out.toByteArray()
    }

    /* ---- a native crash ---- */

    class Native(var signal: String = "", var abort: String = "", var cause: String = "", var thread: String = "", var upS: Long = -1, val frames: MutableList<String> = mutableListOf())

    /** One protobuf message's fields, one after another; anything out of its bounds ends it. */
    private class Pb(val b: ByteArray, var p: Int, val end: Int) {
        var field = 0; var v = 0L; var from = 0; var to = 0
        private fun varint(): Long {
            var r = 0L; var s = 0
            while (p < end && s < 64) { val x = b[p++].toInt(); r = r or ((x and 0x7F).toLong() shl s); if (x and 0x80 == 0) return r; s += 7 }
            throw IllegalStateException("cut short")
        }
        fun next(): Boolean {
            if (p >= end) return false
            val tag = varint(); field = (tag ushr 3).toInt(); v = 0; from = 0; to = 0
            when ((tag and 7).toInt()) {
                0 -> v = varint()
                1 -> p += 8
                5 -> p += 4
                2 -> { val n = varint(); if (n < 0 || n > end - p) throw IllegalStateException("cut short"); from = p; to = p + n.toInt(); p = to }
                else -> throw IllegalStateException("not a message")
            }
            return field > 0 && p <= end
        }
        fun text() = String(b, from, to - from)
        fun sub() = Pb(b, from, to)
    }

    /** The head of a tombstone; whatever could be read before anything in it was out of shape. Null when it is none. */
    fun tombstone(b: ByteArray): Native? {
        val o = Native()
        var tid = -1L
        val threads = HashMap<Long, IntArray>()
        try {
            val m = Pb(b, 0, b.size)
            while (m.next()) when (m.field) {
                6 -> tid = m.v
                10 -> o.signal = signalOf(m.sub())
                14 -> o.abort = clean(m.text(), 400)
                15 -> if (o.cause.isEmpty()) { val c = m.sub(); while (c.next()) if (c.field == 1) o.cause = clean(c.text(), 200) }
                20 -> o.upS = m.v
                16 -> { val e = m.sub(); var id = 0L; while (e.next()) if (e.field == 1) id = e.v else if (e.field == 2) threads[id] = intArrayOf(e.from, e.to) }
            }
        } catch (_: IllegalStateException) { }
        threads[tid]?.let { r ->
            try {
                val t = Pb(b, r[0], r[1])
                while (t.next()) if (t.field == 2) o.thread = clean(t.text(), 40) else if (t.field == 4 && o.frames.size < 16) o.frames.add(frameOf(t.sub()))
            } catch (_: IllegalStateException) { }
        }
        return if (o.signal.isEmpty() && o.abort.isEmpty() && o.frames.isEmpty()) null else o
    }

    private fun signalOf(s: Pb): String {
        var name = ""; var code = ""; var has = false; var at = 0L
        while (s.next()) when (s.field) { 2 -> name = clean(s.text(), 20); 4 -> code = clean(s.text(), 24); 8 -> has = s.v != 0L; 9 -> at = s.v }
        // only whether it reached for nothing at all: the address itself says nothing to anybody
        return listOf(name, code, if (has && at in 0..65535) "near nothing (0x${at.toString(16)})" else "").filter { it.isNotEmpty() }.joinToString(" ")
    }

    private fun frameOf(f: Pb): String {
        var pc = 0L; var fn = ""; var off = 0L; var file = ""; var build = ""
        while (f.next()) when (f.field) { 1 -> pc = f.v; 4 -> fn = f.text(); 5 -> off = f.v; 6 -> file = f.text(); 8 -> build = f.text() }
        return "${libOf(file)} ${if (fn.isNotEmpty()) "${fn.filter { it > ' ' }.take(110)}+$off" else "0x${pc.toString(16)}"}${if (build.length >= 8) " (build ${build.filter { it.isLetterOrDigit() }.take(12)})" else ""}"
    }

    /** A library by its own name, with the app it belongs to when the path says so: "com.google.ar.core libarcore_c.so". */
    fun libOf(path: String): String {
        val app = Regex("/([a-z][\\w]*(?:\\.[\\w]+)+)-[^/]*/").find(path)?.groupValues?.get(1)
        return listOfNotNull(app, path.substringAfterLast('/').filter { it > ' ' }.take(60).ifEmpty { "?" }).joinToString(" ")
    }

    /* ---- a freeze ("isn't responding") ---- */

    /** The main thread's own lines of a freeze's text, and those of the thread it waited for. */
    fun freeze(text: String): List<String> {
        val lines = text.lineSequence().iterator()
        val blocks = ArrayList<List<String>>()
        var now: ArrayList<String>? = null
        while (lines.hasNext() && blocks.size < 400) {
            val l = lines.next()
            if (l.startsWith("\"")) { now?.let { blocks.add(it) }; now = arrayListOf(l) } else if (l.isBlank()) { now?.let { blocks.add(it) }; now = null } else if ((now?.size ?: 99) < 60) now?.add(l)
        }
        now?.let { blocks.add(it) }
        val main = blocks.firstOrNull { it[0].startsWith("\"main\"") } ?: return emptyList()
        val holder = main.firstNotNullOfOrNull { Regex("held by thread (\\d+)").find(it)?.groupValues?.get(1) }
        val other = holder?.let { h -> blocks.firstOrNull { Regex("\\btid=$h\\b").containsMatchIn(it[0]) } }
        return said(main, 22) + (other?.let { said(it, 10) } ?: emptyList())
    }

    private fun said(block: List<String>, most: Int): List<String> = (listOf(clean(block[0], 80)) + block.drop(1).map { it.trim() }.filter { !it.startsWith("|") }.map { l ->
        // "native: #03 pc 0012ab /data/app/.../libarcore_c.so (fn+12)"
        val n = Regex("^native: #\\d+ pc \\w+\\s+(\\S+)(?: \\((.*?)\\+(\\d+)\\))?").find(l)
        if (n != null) "${libOf(n.groupValues[1])} ${n.groupValues[2].filter { it > ' ' }.take(110)}".trim() else if (l.startsWith("at ")) l.filter { it >= ' ' }.take(160) else clean(l, 160)
    }).take(most)

    /** A Java crash: each error in turn and where it was thrown. */
    fun stackOf(e: Throwable): List<String> {
        val out = ArrayList<String>()
        var x: Throwable? = e; var n = 0
        while (x != null && n++ < 3) {
            out.add("${if (n > 1) "because of " else ""}${x.javaClass.name}: ${clean(x.message, 200)}")
            for (f in x.stackTrace.take(if (n == 1) 16 else 8)) out.add("at ${f.className}.${f.methodName}(${f.fileName ?: "?"}:${f.lineNumber})".take(160))
            x = x.cause?.takeIf { it !== x }
        }
        return out
    }

    /* ---- the recording itself ---- */

    /** A recording's own outermost parts, in their order, and whether they fill it to its last byte: "ftyp mdat moov(12.3 MB)".
     *  A few reads of 16 bytes, whatever its size. Said, never used to refuse one. */
    fun parts(f: File): Pair<String, Boolean> = try {
        RandomAccessFile(f, "r").use { r ->
            val end = r.length(); var at = 0L
            val out = ArrayList<String>()
            while (at + 8 <= end && out.size < 24) {
                r.seek(at)
                val small = r.readInt().toLong() and 0xFFFFFFFFL
                val name = ByteArray(4).also { r.readFully(it) }.map { val c = it.toInt().toChar(); if (c.isLetterOrDigit() && c.code < 128) c else '?' }.joinToString("")
                val size = when (small) { 0L -> end - at; 1L -> if (at + 16 <= end) r.readLong() else -1L; else -> small }
                if (size < 8) { out.add("$name(?)"); break }
                out.add(if (size >= 100_000 || name == "moov") "$name(${size / 100_000 / 10.0} MB)" else name)
                at += size
            }
            Pair(out.joinToString(" "), at == end && listOf("ftyp", "mdat", "moov").all { k -> out.any { it.startsWith(k) } })
        }
    } catch (e: Exception) { Pair("could not be read: ${clean(e.message, 80)}", false) }
}
