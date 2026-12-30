package app.lawnmapper.ar

import java.io.File
import java.io.IOException
import java.io.RandomAccessFile
import java.net.HttpURLConnection
import java.util.Locale

/**
 * A RECORDING FETCHED IN PIECES (bridge 16; the owner, 2026-12-30, of the long captures to be replayed: "I don't have
 * any of the long video walks saved on my phone"). One is 5.4 GB. Until now it came as one plain stream, and any break
 * of the wifi lost all that had come. Now it is asked for 16 MB at a time (scan/src/recording.js, a Range), each piece
 * put at the end of <walk>.mp4.part; a piece that fails is asked for again from the last byte that came, several times
 * with growing waits, and a connection that has gone quiet is cut by its read time-out. What has come stays on the
 * phone when it fails, is stopped or the app is killed, and the next try carries on from there.
 *
 * Beside the part, <walk>.mp4.part.txt says which recording it is of (its size and the site's ETag) and how many of
 * its bytes are safely down: a next try cuts the part back to that many. It is written after every piece and at every
 * stop, so only a phone switched off in the middle loses anything, a piece at most. A recording that has changed on
 * the site is begun afresh. A site that does not know Range answers with the whole (200): taken as it was before, in
 * one go, with nothing to carry on from.
 *
 * Nothing of Android in this file on purpose: it runs, and was tried, on an ordinary Java machine against a site that
 * breaks (docs/SCAN-PLAN.md 216).
 */
object Pieces {
    const val PIECE = 16L * 1024 * 1024
    const val TRIES = 9        // in a row with nothing coming: about four minutes, a router starting again
    const val REFUSED = 3      // the site says no such recording: also what it says when it could not check the sign-in
    const val QUIET_MS = 30_000

    /** What one Content-Range header says: the bytes from..to of total. */
    data class Told(val from: Long, val to: Long, val total: Long)
    fun told(header: String?): Told? {
        val m = Regex("""^\s*bytes\s+(\d{1,15})-(\d{1,15})/(\d{1,15})\s*$""").find(header ?: "") ?: return null
        val (a, b, t) = m.destructured.toList().map { it.toLong() }
        return if (b >= a && t > b) Told(a, b, t) else null
    }
    /** The next piece to ask for, with `got` bytes here of `total` (0: not known yet). */
    fun ask(got: Long, total: Long): String {
        val end = got + PIECE - 1
        return "bytes=$got-${if (total > 0) minOf(end, total - 1) else end}"
    }
    /** An ETag without the "weak" mark a relay may put on it. */
    fun tagOf(header: String?): String = (header ?: "").trim().removePrefix("W/")
    /** The wait before try n (1, 2, ...) after a failure: 2, 4, 8, 16, 32, then 60 s. */
    fun waitMs(n: Int): Long = minOf(60_000L, 1000L shl n.coerceIn(1, 6))
    /** The room a replay itself needs beside the recording (its pictures and points, until they are sent): 1.5 GB for
     *  a long capture, a small walk's in proportion. */
    fun margin(total: Long): Long = minOf(1_500_000_000L, total * 3 / 10)
    fun gb(bytes: Long): String = if (bytes >= 100_000_000L) String.format(Locale.US, "%.1f GB", bytes / 1e9) else "${maxOf(1L, bytes / 1_000_000L)} MB"
    /** Why there is not room enough, in words, or null when there is. */
    fun short(free: Long, got: Long, total: Long): String? {
        val need = total - got + margin(total)
        return if (free >= need) null else "there is not enough room on this phone. ${gb(total - got)} are still to come and a replay writes about ${gb(margin(total))} more, and ${gb(free)} are free: free up ${gb(need - free)} and tap it again"
    }

    /** What the note beside a part says: the recording's size and ETag, and how many bytes are safely down. */
    data class Note(val total: Long, val got: Long, val tag: String)
    fun noteOf(part: File) = File(part.path + ".txt")
    fun read(part: File): Note? = try {
        val (total, got, tag) = noteOf(part).readText().split("\n", limit = 3)
        Note(total.toLong(), got.toLong(), tag).takeIf { it.total > 0 && it.got in 0..it.total && part.length() >= it.got }
    } catch (_: Exception) { null }
    fun write(part: File, n: Note) {
        val tmp = File(part.path + ".tmp")
        tmp.outputStream().use { it.write("${n.total}\n${n.got}\n${n.tag}".toByteArray()); it.fd.sync() }
        if (!tmp.renameTo(noteOf(part))) throw IOException("the phone would not keep the note of the download")
    }
    fun drop(part: File) { part.delete(); noteOf(part).delete(); File(part.path + ".tmp").delete() }
}

/** It was asked to stop; what has come is kept. */
class FetchPaused : IOException("stopped")
/** It is no use trying again by itself; message: why, in words for the screen. */
class FetchFailed(message: String) : IOException(message)

/**
 * One recording into `part`, on the caller's thread. open: a new GET of it, not yet sent; room: the phone's free bytes;
 * stopped: asked often, true ends it; progress: bytes here and in all; nap: waits so many ms. Returns when the part is whole.
 */
class PieceFetch(
    private val part: File, private val open: () -> HttpURLConnection, private val room: () -> Long,
    private val stopped: () -> Boolean, private val progress: (Long, Long) -> Unit, private val nap: (Long) -> Unit = { Thread.sleep(it) },
) {
    private class Changed : IOException("the recording on the site has changed")
    private class Refused : IOException("the site says it has no such recording (or the app is signed out: open it from Chrome with \"Open in the app\")")
    private var got = 0L
    private var total = 0L
    private var tag = ""
    private var whole = false      // the site does not know Range: all of it in one answer
    private var roomSeen = false
    private val buf = ByteArray(1 shl 16)

    fun run(): Long {
        val note = Pieces.read(part)
        try { return all(note) } catch (e: Exception) { if (whole) Pieces.drop(part); throw e }   // nothing to carry on from: not left filling the phone
    }

    private fun all(note: Pieces.Note?): Long {
        if (note == null) Pieces.drop(part) else { got = note.got; total = note.total; tag = note.tag }   // a part nobody can vouch for (an older app's) is worth nothing
        RandomAccessFile(part, "rw").use { out ->
            out.setLength(got)
            if (got > 0) progress(got, total)
            var tries = 0; var refused = 0; var afresh = 0
            try {
                while (total == 0L || got < total) {
                    if (stopped()) throw FetchPaused()
                    val before = got
                    try {
                        if (one(out)) break
                        tries = 0; refused = 0
                        keep(out)
                    } catch (e: Exception) {
                        if (e is FetchPaused || e is FetchFailed) throw e
                        if (e is Changed) {
                            if (++afresh > 2) throw FetchFailed("the site's answers did not agree with each other")
                            got = 0; total = 0; tag = ""; roomSeen = false; out.setLength(0); Pieces.noteOf(part).delete()
                            continue
                        }
                        if (whole) throw FetchFailed("${why(e)} before all of it had come, and this site cannot carry on from there")
                        if (got > before) { tries = 0; refused = 0 }
                        keep(out)
                        if (e is Refused) refused++ else refused = 0   // counted by themselves: one refusal after a long loss of signal is not the third
                        if (++tries >= Pieces.TRIES || refused >= Pieces.REFUSED) throw FetchFailed(why(e))
                        var left = Pieces.waitMs(tries)
                        while (left > 0) { if (stopped()) throw FetchPaused(); nap(minOf(500L, left)); left -= 500 }
                    }
                }
            } finally { try { keep(out) } catch (_: Exception) { } }
            if (total > 0 && got != total) throw FetchFailed("${Pieces.gb(got)} came of ${Pieces.gb(total)}")
        }
        if (part.length() != got || got == 0L) { Pieces.drop(part); throw FetchFailed("what came was not whole") }
        return got
    }

    /** What is here is put safely down, and the note says so. */
    private fun keep(out: RandomAccessFile) {
        if (whole || total == 0L) return
        try { out.setLength(got); out.fd.sync(); Pieces.write(part, Pieces.Note(total, got, tag)) } catch (e: IOException) { throw full() }
    }

    private fun full() = FetchFailed("this phone could not write it (is it full? ${Pieces.gb(room())} are free)")

    private fun why(e: Exception): String = when {
        e is Refused || e.message?.startsWith("the site ") == true -> e.message!!
        e is java.net.SocketTimeoutException -> "the site stopped answering"
        else -> "the connection was lost"
    }

    /** One request and what it brings; true when it brought the whole recording. */
    private fun one(out: RandomAccessFile): Boolean {
        val c = open()
        var clean = false
        try {
            c.setRequestProperty("Range", Pieces.ask(got, total))
            c.setRequestProperty("Accept-Encoding", "identity")   // the bytes as they are, with their length
            when (val code = c.responseCode) {
                206 -> {
                    val r = Pieces.told(c.getHeaderField("Content-Range")) ?: throw IOException("the site did not say which piece it sent")
                    val t = Pieces.tagOf(c.getHeaderField("ETag"))
                    // an answer without its ETag (a relay may drop it) is no word of a change: gigabytes are not thrown away for it
                    if (total > 0 && (r.total != total || (t.isNotEmpty() && tag.isNotEmpty() && t != tag))) throw Changed()
                    if (r.from != got) throw IOException("the site sent another piece than the one asked for")
                    total = r.total; if (t.isNotEmpty()) tag = t
                    roomFor()
                    copy(c, out, minOf(r.to, got + Pieces.PIECE - 1) + 1 - got)
                }
                200 -> {
                    // a page is not a recording (a wifi's own sign-in page answers 200 to anything): what is here is not given up for it
                    if ((c.contentType ?: "").startsWith("text/")) throw IOException("the site answered with a page instead of the recording")
                    whole = true; got = 0; tag = ""; total = maxOf(0L, c.contentLengthLong)
                    Pieces.noteOf(part).delete(); out.setLength(0); roomSeen = false
                    if (total > 0) roomFor()
                    copy(c, out, if (total > 0) total else null)
                }
                416 -> if (got > 0) throw Changed() else throw FetchFailed("the site's recording is empty")
                401, 403, 404 -> throw Refused()
                else -> throw IOException("the site answered $code")
            }
            clean = true
            return whole
        } finally { if (!clean) try { c.disconnect() } catch (_: Exception) { } }   // else the connection is kept for the next piece
    }

    private fun roomFor() {
        if (roomSeen) return
        Pieces.short(room(), got, total)?.let { throw FetchFailed(it) }
        roomSeen = true
    }

    /** `want` bytes from the answer onto the end of the part (null: until it ends). */
    private fun copy(c: HttpURLConnection, out: RandomAccessFile, want: Long?) {
        out.seek(got)
        var left = want ?: Long.MAX_VALUE
        c.inputStream.use { ins ->
            while (left > 0) {
                if (stopped()) throw FetchPaused()
                val k = ins.read(buf, 0, minOf(buf.size.toLong(), left).toInt())
                if (k < 0) { if (want == null) return; throw IOException("cut off") }
                try { out.write(buf, 0, k) } catch (e: IOException) { throw full() }
                got += k; left -= k
                progress(got, total)
            }
        }
    }
}
