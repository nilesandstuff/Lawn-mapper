package app.lawnmapper.ar

import android.os.Build
import android.util.Log
import android.webkit.JavascriptInterface
import com.google.ar.core.ArCoreApk

/**
 * What the page can call, as window.LawnARNative (scan/lib/track.js, engine "native"). Every answer is a string (JSON
 * where it has parts). BRIDGE in build.gradle.kts counts its versions: a page that needs a newer one says so and offers
 * the update (scan/public/app.js). Keep each call general -- what to do with the camera belongs in the page.
 *
 * The other way, the app calls window.LawnARNative_onFrame(frame) about 30 times a second and
 * window.LawnARNative_onEvent(event) for started / installing / error / end.
 */
class Bridge(private val a: MainActivity) {

    /** The app and the phone: { app, code, bridge, geoKey, arcore, device, android }. */
    @JavascriptInterface
    fun info(): String {
        val avail = try { ArCoreApk.getInstance().checkAvailability(a).name } catch (e: Exception) { "UNKNOWN" }
        val dev = "${Build.MANUFACTURER} ${Build.MODEL}".replace("\"", "")
        return "{\"app\":\"${BuildConfig.VERSION_NAME}\",\"code\":${BuildConfig.VERSION_CODE},\"bridge\":${BuildConfig.BRIDGE}," +
            "\"geoKey\":${BuildConfig.GEO_KEY},\"arcore\":\"$avail\",\"device\":\"$dev\"," +
            "\"android\":${Build.VERSION.SDK_INT},\"arcoreV\":\"${Closings.arcore.filter { it.isLetterOrDigit() || it == '.' }}\"}"
    }

    /**
     * Start ARCore with the page's options (JSON, all optional): { grabW, jpegQ, near, far, depthEveryMs,
     * pictureEveryMs, geoEveryMs, semEveryMs, anchorsEveryMs, depth: true, geospatial: true, semantics: true,
     * planes: true, streetscape: true, record: <walk id> (bridge 3: an ARCore recording of the walk),
     * playback: <walk id> (bridge 3: run ARCore on that walk's recording instead of the camera), light: true (bridge 17:
     * the page says this replay is run lighter, kept with what the app was doing) }. Answers at once;
     * how it went comes
     * as an event.
     */
    @JavascriptInterface
    fun start(json: String): String { a.runOnUiThread { a.startAr(json) }; return "ok" }

    @JavascriptInterface
    fun stop(): String { a.runOnUiThread { a.stopAr() }; return "ok" }

    /** Bridge 7: the water site's readings page, over the AR view (MainActivity.showReadings); Back returns. */
    @JavascriptInterface
    fun readings(): String { a.runOnUiThread { a.showReadings(true) }; return "ok" }

    /** Where on the screen (0..1, 0..1) the crosshair is, for the hit test sent with each frame. */
    @JavascriptInterface
    fun setCross(x: Float, y: Float) { a.engine.crossX = x; a.engine.crossY = y }

    /** Bridge 14: ARCore's depth switched off and on again (ArEngine.askDepthRestart), asked by the page when a walk has
     *  had no depth for a while. -> how many times it has been asked, or -1 (one under way, or a replay). */
    @JavascriptInterface
    fun restartDepth(): Int = a.engine.askDepthRestart()

    /** The latest depth as a grid over the screen (DepthSnapshot.gridJson); kind "raw" or "smooth"; null when none. */
    @JavascriptInterface
    fun depthGrid(nx: Int, ny: Int, kind: String, minConf: Int): String {
        val d = if (kind == "smooth") a.engine.depthSmooth else a.engine.depthRaw ?: a.engine.depthSmooth
        return d?.gridJson(nx.coerceIn(1, 200), ny.coerceIn(1, 400), minConf) ?: "null"
    }

    /**
     * Bridge 5: what hides the drawing (DepthSnapshot.occB64): ARCore's SMOOTHED depth picture (no holes; the raw one
     * only if there is no smoothed yet) as "w,h,t,<base64 bytes>", rangeM metres over 255; "" when there is none.
     * nx or ny 0 asks for the picture's own size as it lies on the screen.
     */
    @JavascriptInterface
    fun occGrid(nx: Int, ny: Int, rangeM: Float): String {
        val d = a.engine.depthSmooth ?: a.engine.depthRaw ?: return ""
        // the depth picture lies in the camera's own (landscape) frame; upright on the screen its sides swap
        val wide = d.w >= d.h
        val w = (if (nx > 0) nx else if (wide) d.h else d.w).coerceIn(1, 400)
        val h = (if (ny > 0) ny else if (wide) d.w else d.h).coerceIn(1, 400)
        return "$w,$h,${d.t},${d.occB64(w, h, rangeM.coerceIn(1f, 200f))}"
    }

    /**
     * Bridge 2: an ARCore anchor at a session point; answers its id at once (made with the next frame), or -1 when too
     * many are held. Where ARCore puts each anchor comes with the frames: "anchors": [[id, x, y, z, state], ...].
     */
    @JavascriptInterface
    fun anchor(x: Float, y: Float, z: Float): Int = a.engine.askAnchor(x, y, z)

    /** Bridge 2: let an anchor go (ARCore stops spending on it). */
    @JavascriptInterface
    fun dropAnchor(id: Int) { a.engine.dropAnchor(id) }

    /** The latest camera picture as the screen shows it (Picture.json): RGBA and JPEG, base64; null when none yet. */
    @JavascriptInterface
    fun grab(): String = a.engine.picture?.json() ?: "null"

    /** Open a link outside the app (Chrome): the update's download, a page off the scan site. */
    @JavascriptInterface
    fun openExternal(url: String) { a.runOnUiThread { a.openExternal(url) } }

    /** Bridge 3: something the page did (a check mark, a pin), as JSON, kept in the walk's recording with this frame;
     *  a replay hands it back in the frame's "events". */
    @JavascriptInterface
    fun record(json: String) { a.engine.record(json.take(4000)) }

    /**
     * Bridge 6: how many of a walk's parts the page still has to send, and their size. Above zero the app keeps the
     * page running with the screen off or the app in the background (PartsService, a notification); zero lets it rest.
     */
    @JavascriptInterface
    fun partsPending(n: Int, bytes: Double) {
        a.partsLeft = maxOf(0, n)   // the page is left unpaused while it holds parts of its own (bridge 8 sends for it)
    }

    /**
     * Bridge 8: one of a walk's parts handed to the app to keep and send (Parts.kt): the scan site's own route for it
     * (path with its query), its content type, and its bytes as base64. True once it is kept on the phone; from then
     * the app sends it, in the background too.
     */
    @JavascriptInterface
    fun keepPart(path: String, type: String, b64: String): Boolean = a.parts.keep(path, type, b64)

    /** Bridge 8: { pending, bytes, sent, sentBytes, dropped, sending, lastError, off } of the parts the app holds. */
    @JavascriptInterface
    fun partsStatus(): String = a.parts.status()

    /** Bridge 3: recordings on the phone not yet sent to the site: [{ walk, bytes }]. */
    @JavascriptInterface
    fun pendingRecordings(): String = a.recorder.pending()

    /** Bridge 3: send the waiting recordings now (they are also sent when a walk ends and when the app opens). */
    @JavascriptInterface
    fun sendRecordings() { a.recorder.sendAll() }

    /** Bridge 4: every recording on the phone, [{ walk, bytes, sent }]; replays use these without fetching. */
    @JavascriptInterface
    fun localRecordings(): String = a.recorder.local()

    /** Bridge 4: take a recording off the phone (the site keeps its copy). */
    @JavascriptInterface
    fun removeRecording(walk: String): Boolean = a.recorder.remove(walk)

    /** Bridge 16: bring a walk's recording to the phone and nothing more (no replay is begun), or carry on one that
     *  stopped part way (Recorder.download). It goes on with the screen off or the app left. How it goes: downloads(). */
    @JavascriptInterface
    fun downloadRecording(walk: String) { a.recorder.download(walk) }

    /** Bridge 16: stop one on its way; what has come is kept (removeRecording takes that away too). */
    @JavascriptInterface
    fun pauseDownload(walk: String) { a.recorder.pause(walk) }

    /** Bridge 16: what is on its way or stopped part way, [{ walk, got, total, state: "going" | "waiting" | "stopped",
     *  error }]; one that is whole is in localRecordings() instead. */
    @JavascriptInterface
    fun downloads(): String = a.recorder.downloads()

    /** Bridge 4: keep recordings on the phone once sent (and those fetched for replays), or not. */
    @JavascriptInterface
    fun keepRecordings(): Boolean = a.recorder.keep

    @JavascriptInterface
    fun setKeepRecordings(on: Boolean) { a.recorder.keep = on }

    /** Bridge 17: why the app, or its page, closed by itself, what has not been told yet (Closings.json: { app, android,
     *  arcore, list: [{ id, at, whose, reason, run, native, java, main }] }); "" while Android's record is still being read. */
    @JavascriptInterface
    fun closings(): String = try { Closings.json() } catch (e: Throwable) { "{\"list\":[]}" }

    /** Bridge 17: these (a JSON list of their ids) are on the site and are not to be told again. */
    @JavascriptInterface
    fun closingsTold(ids: String) { try { val a = org.json.JSONArray(ids); Closings.told((0 until a.length()).map { a.getString(it) }) } catch (_: Throwable) { } }

    @JavascriptInterface
    fun log(msg: String) { Log.i("LawnAR", msg.take(500)) }
}
