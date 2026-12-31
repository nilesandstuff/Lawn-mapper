package app.lawnmapper.ar

import android.opengl.GLES20
import android.opengl.GLSurfaceView
import android.view.Surface
import com.google.ar.core.Anchor
import com.google.ar.core.Config
import com.google.ar.core.Coordinates2d
import com.google.ar.core.DepthPoint
import com.google.ar.core.Frame
import com.google.ar.core.Plane
import com.google.ar.core.Point
import com.google.ar.core.Pose
import com.google.ar.core.SemanticLabel
import com.google.ar.core.Session
import com.google.ar.core.TrackingState
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.UUID
import com.google.ar.core.PlaybackStatus
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.ConcurrentLinkedQueue
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicInteger
import javax.microedition.khronos.egl.EGLConfig
import javax.microedition.khronos.opengles.GL10
import kotlin.math.roundToInt

/**
 * The GL thread: ARCore's frame, the camera drawn behind the page, and what the page asks for, kept ready (the page's
 * calls arrive on another thread, so they read copies made here). What the page can tune comes in Options, from the
 * page itself, so a tweak is a site deploy.
 */
class ArEngine(private val send: (String) -> Unit) : GLSurfaceView.Renderer {

    class Options(
        var grabW: Int = 480, var jpegQ: Int = 80, var rgbaStep: Int = 1, var near: Float = 0.05f, var far: Float = 300f,
        var depthEveryMs: Long = 200, var pictureEveryMs: Long = 700, var geoEveryMs: Long = 1000,
        var semEveryMs: Long = 500, var anchorsEveryMs: Long = 1000, var planesEveryMs: Long = 0, var feetEveryMs: Long = 0, var pointsEveryMs: Long = 0, var nearEveryMs: Long = 0, var loopEveryMs: Long = 0,
    )

    @Volatile var session: Session? = null
    @Volatile var options = Options()
    @Volatile var crossX = 0.5f
    @Volatile var crossY = 0.5f
    @Volatile var depthRaw: DepthSnapshot? = null
    @Volatile var depthSmooth: DepthSnapshot? = null
    // the raw depth image's own time: ARCore does not make new raw depth every frame, and a repeat is the last depth
    // reprojected (developers.google.com/ar/develop/java/depth/raw-depth), so a repeat is not kept as a new picture
    private var lastRawImageTs = 0L
    @Volatile var picture: Picture? = null
    @Volatile var geoOn = false
    // ARCore's Scene Semantics (bridge 2): a label for each pixel of an outdoor picture, read with the depth
    @Volatile var semOn = false
    @Volatile private var inFlight = false

    /* RECORDING AND REPLAY (bridge 3): while ARCore records, what the page does (a check mark, a pin) goes into the
       recording as a data track beside the camera, with the frame it happened on; on a replay those come back with
       the same frames ("events" in the frame), so the page can do them again. */
    @Volatile var recording = false
    @Volatile var bothDepths = false
    @Volatile var playback = false
    @Volatile var onPlaybackEnd: ((String) -> Unit)? = null
    private val toRecord = ConcurrentLinkedQueue<String>()
    private val replayed = StringBuilder()
    private var playbackEnded = false
    fun record(json: String) { if (recording) toRecord.add(json) }

    /* WHAT IT IS AT (bridge 17, Closings.kt): each thing asked of ARCore for the first time is written down before it is
       asked, so that a crash inside ARCore, which nothing here can catch, leaves the name of the step it was in. And a
       fault of our own on this thread, which used to close the app, is caught, counted and gone on after: said once. */
    @Volatile var run: Closings.Run? = null
    @Volatile var onTrouble: ((String) -> Unit)? = null
    /** The size of the camera picture a replay really hands over, and how wide its pictures are kept: said once. */
    @Volatile var onPicture: ((String, Int) -> Unit)? = null
    private fun trouble(where: String, e: Throwable) { if (run?.caught(where, e) == true) onTrouble?.invoke("$where: ${e.javaClass.simpleName}") }

    /* ANCHORS (bridge 2): the page asks for one at a session point and gets its id at once; it is made on this thread
       with the next frame, and every anchorsEveryMs the frame carries where ARCore now puts each one. ARCore moves an
       anchor when it corrects its own map, so the moves are its drift, admitted. */
    private val anchors = ConcurrentHashMap<Int, Anchor>()
    private val anchorAsks = ConcurrentLinkedQueue<Pair<Int, FloatArray>>()
    private val anchorDrops = ConcurrentLinkedQueue<Int>()
    private val nextAnchor = AtomicInteger(1)
    private var lastAnchors = 0L
    private var lastSem = 0L
    private var semJson: String? = null
    private var anchorsJson: String? = null

    /** An anchor asked for at a session point; its id, or -1 when too many are held (the page drops old ones). */
    fun askAnchor(x: Float, y: Float, z: Float): Int {
        if (anchors.size + anchorAsks.size >= MAX_ANCHORS) return -1
        val id = nextAnchor.getAndIncrement()
        anchorAsks.add(id to floatArrayOf(x, y, z))
        return id
    }
    fun dropAnchor(id: Int) { anchorDrops.add(id) }

    /* THE DEPTH STARTED AGAIN (bridge 14, 2026-12-05; docs/SCAN-PLAN.md 179). A walk at dusk had ARCore's depth for its
       first six seconds and none after: the raw depth all holes, the smoothed depth one picture held for 24 minutes,
       while the tracking and the planes went on. Nothing in the app could bring it back short of starting the walk
       again. The page (lib/health.js) asks this when a walk has had no depth for 15 s: the session's depth is switched
       off here, on the drawing thread, and on again half a second later. Whether that brings a stopped depth back is
       NOT known: it is tried because it costs a walk nothing that has no depth anyway. Never during a replay.
       -> how many restarts have been asked for, or -1 when one is under way or this is a replay. */
    @Volatile private var depthRestart = 0
    private var depthRestartAt = 0L
    @Volatile var depthRestarts = 0
    fun askDepthRestart(): Int {
        if (playback || depthRestart != 0) return -1
        depthRestart = 1
        return ++depthRestarts
    }
    private fun depthRestartStep(s: Session) {
        val st = depthRestart
        if (st == 0) return
        val now = System.currentTimeMillis()
        try {
            if (st == 1) {
                val c = s.config; c.depthMode = Config.DepthMode.DISABLED; s.configure(c)
                depthRestartAt = now; depthRestart = 2
            } else if (now - depthRestartAt >= 500) {
                val c = s.config
                if (s.isDepthModeSupported(Config.DepthMode.AUTOMATIC)) c.depthMode = Config.DepthMode.AUTOMATIC
                s.configure(c)
                depthRestart = 0
            }
        } catch (_: Exception) {
            // left as it is: the next ask tries again; a session that would not take the change keeps what it had
            if (st == 2) { try { val c = s.config; c.depthMode = Config.DepthMode.AUTOMATIC; s.configure(c) } catch (_: Exception) { } }
            depthRestart = 0
        }
    }
    /** A new session: the old one's anchors died with it. */
    fun reset() { inFlight = false; loop.reset(); loopJson = null; planeIds.clear(); anchors.clear(); anchorAsks.clear(); anchorDrops.clear(); lastRawImageTs = 0L; depthRaw = null; depthSmooth = null; toRecord.clear(); replayed.setLength(0); playbackEnded = false; pictureSaid = false }

    private val bg = BackgroundRenderer()
    private val worker = Executors.newSingleThreadExecutor()
    @Volatile private var pictureBusy = false
    private var pictureSaid = false
    private var textureFor: Session? = null
    private var geometryFor: Session? = null
    private var viewW = 1
    private var viewH = 1
    private var lastTs = 0L
    private var lastDepth = 0L
    private var lastPicture = 0L
    private var lastGeo = 0L
    private var geoJson: String? = null
    private val view = FloatArray(16)
    private val proj = FloatArray(16)

    fun delivered() { inFlight = false }

    // the drawing loop's own stopwatch (bridge 15); its counts ride to the page every loopEveryMs
    private val loop = LoopWatch()
    private var loopJson: String? = null
    /** How hot the phone says it is, said with those counts (Heat.kt). */
    var heat: Heat? = null

    override fun onSurfaceCreated(gl: GL10?, config: EGLConfig?) {
        GLES20.glClearColor(0f, 0f, 0f, 1f)
        bg.create()
        textureFor = null
    }

    override fun onSurfaceChanged(gl: GL10?, width: Int, height: Int) {
        GLES20.glViewport(0, 0, width, height)
        viewW = width; viewH = height
        geometryFor = null
    }

    override fun onDrawFrame(gl: GL10?) {
        try { turn() } catch (e: Throwable) {
            trouble("the drawing", e)
            if (handing) { handing = false; inFlight = false }   // the frame begun was never handed over: the next one is
        }
    }
    private var handing = false

    private fun turn() {
        GLES20.glClear(GLES20.GL_COLOR_BUFFER_BIT or GLES20.GL_DEPTH_BUFFER_BIT)
        val s = session ?: return
        val r = run
        r?.first("the first camera frame asked for")
        if (textureFor !== s) { s.setCameraTextureName(bg.textureId); textureFor = s }
        if (geometryFor !== s) { s.setDisplayGeometry(Surface.ROTATION_0, viewW, viewH); geometryFor = s }
        // the loop's own stopwatch (bridge 15, LoopWatch.kt): a turn begins; each thing below is a lap under its name
        val lw = loop
        lw.turn(System.nanoTime())
        val frame = try { s.update() } catch (e: Exception) { r?.caught("update", e); return }
        r?.first("the first camera frame came")
        lw.lap(LoopWatch.UPDATE, System.nanoTime())
        depthRestartStep(s)
        bg.draw(frame)
        lw.lap(LoopWatch.DRAW, System.nanoTime())
        if (recording) while (true) { val j = toRecord.poll() ?: break; try { frame.recordTrackData(TRACK, ByteBuffer.wrap(j.toByteArray())) } catch (_: Exception) { } }
        if (playback) {
            try {
                for (d in frame.getUpdatedTrackData(TRACK)) {
                    val b = d.data; val bytes = ByteArray(b.remaining()); b.get(bytes)
                    d.close()   // let go here, not by a finalizer after the session is gone (SCAN-PLAN 218)
                    if (replayed.isNotEmpty()) replayed.append(',')
                    replayed.append(String(bytes))
                }
            } catch (_: Exception) { }
            val ps = try { s.playbackStatus } catch (_: Exception) { PlaybackStatus.OK }
            r?.status = ps.name
            if (!playbackEnded && ps != PlaybackStatus.OK && ps != PlaybackStatus.NONE) { playbackEnded = true; onPlaybackEnd?.invoke(ps.name) }
        }
        val ts = frame.timestamp
        if (ts == 0L || ts == lastTs) { lw.camera(ts, false); return }
        lastTs = ts
        lw.camera(ts, true)
        val cam = frame.camera
        val tracking = cam.trackingState == TrackingState.TRACKING
        if (r != null) { r.frames++; if (tracking) { r.tracked++; r.first("the phone's place found") } }
        run { val p = cam.pose; lw.pose(ts, p.tx(), p.ty(), p.tz(), tracking, System.nanoTime()) }
        Extras.arFrame(ts, cam.pose, tracking)   // the dev build's thermal camera keeps ARCore's raw pose and clock (nothing in the store build)
        val now = System.currentTimeMillis()
        lw.skip(System.nanoTime())
        if (tracking && now - lastDepth >= options.depthEveryMs) { lastDepth = now; r?.first("the first depth asked for"); snapDepth(frame); r?.first("and answered"); lw.lap(LoopWatch.DEPTH, System.nanoTime()) }
        if (tracking && !pictureBusy && now - lastPicture >= options.pictureEveryMs) { lastPicture = now; r?.first("the first picture asked for"); snapPicture(frame); r?.first("and copied"); lw.lap(LoopWatch.PICTURE, System.nanoTime()) }
        if (geoOn && now - lastGeo >= options.geoEveryMs) { lastGeo = now; r?.first("the first Street View place asked for"); geoJson = geo(s); lw.lap(LoopWatch.GEO, System.nanoTime()) }
        if (semOn && now - lastSem >= options.semEveryMs) { lastSem = now; r?.first("the first labels asked for"); semJson = semShares(frame); lw.lap(LoopWatch.LABELS, System.nanoTime()) }
        if (tracking) anchorWork(s)
        if ((anchors.isNotEmpty()) && now - lastAnchors >= options.anchorsEveryMs) { lastAnchors = now; anchorsJson = anchorPoses() }
        lw.lap(LoopWatch.ANCHORS, System.nanoTime())
        if (tracking && options.planesEveryMs > 0 && now - lastPlanes >= options.planesEveryMs) { lastPlanes = now; planesJson = try { planes(s) } catch (_: Exception) { null }; lw.lap(LoopWatch.PLANES, System.nanoTime()) }
        if (tracking && options.feetEveryMs > 0 && now - lastFeet >= options.feetEveryMs) { lastFeet = now; feetJson = try { feet(frame) } catch (_: Exception) { null }; lw.lap(LoopWatch.FEET, System.nanoTime()) }
        if (tracking && options.pointsEveryMs > 0 && now - lastPoints >= options.pointsEveryMs) { lastPoints = now; pointsJson = try { mapPoints(frame) } catch (_: Exception) { null }; lw.lap(LoopWatch.POINTS, System.nanoTime()) }
        if (inFlight) { lw.sent(false); return }
        inFlight = true; handing = true
        lw.sent(true)
        if (options.loopEveryMs > 0) lw.report(System.nanoTime(), options.loopEveryMs * 1_000_000L)?.let { loopJson = it.dropLast(1) + (heat?.said() ?: "") + "}" }
        lw.skip(System.nanoTime())
        val json = frameJson(frame, tracking)
        lw.lap(LoopWatch.FRAME, System.nanoTime())
        send(json); handing = false
        lw.lap(LoopWatch.SEND, System.nanoTime())
    }

    /** One frame for the page: the display's camera pose, view and projection, the crosshair's hit, ARCore's state. */
    private fun frameJson(frame: Frame, tracking: Boolean): String {
        val cam = frame.camera
        val sb = StringBuilder(900)
        sb.append("{\"t\":").append(frame.timestamp / 1e6)
        sb.append(",\"w\":").append(viewW).append(",\"h\":").append(viewH)
        sb.append(",\"tracking\":\"").append(if (tracking) "normal" else "lost").append('"')
        if (!tracking) sb.append(",\"reason\":\"").append(cam.trackingFailureReason.name).append('"')
        if (tracking) {
            val p = cam.displayOrientedPose
            sb.append(",\"pose\":{\"p\":[").append(r3(p.tx())).append(',').append(r3(p.ty())).append(',').append(r3(p.tz()))
            sb.append("],\"q\":[").append(p.qx()).append(',').append(p.qy()).append(',').append(p.qz()).append(',').append(p.qw()).append("]}")
            cam.getViewMatrix(view, 0)
            cam.getProjectionMatrix(proj, 0, options.near, options.far)
            sb.append(",\"view\":").append(Picture.arr(view)).append(",\"proj\":").append(Picture.arr(proj))
            hit(frame)?.let { sb.append(",\"hit\":").append(it) }
        }
        sb.append(",\"depth\":").append(depthRaw != null || depthSmooth != null)
        geoJson?.let { sb.append(",\"geo\":").append(it); geoJson = null }
        semJson?.let { sb.append(",\"sem\":").append(it); semJson = null }
        anchorsJson?.let { sb.append(",\"anchors\":").append(it); anchorsJson = null }
        planesJson?.let { sb.append(",\"planes\":").append(it); planesJson = null }
        feetJson?.let { sb.append(",\"feet\":").append(it); feetJson = null }
        pointsJson?.let { sb.append(",\"pts\":").append(it); pointsJson = null }
        nearJson?.let { sb.append(",\"near\":").append(it); nearJson = null }
        loopJson?.let { sb.append(",\"loop\":").append(it); loopJson = null }
        if (replayed.isNotEmpty()) { sb.append(",\"events\":[").append(replayed).append(']'); replayed.setLength(0) }
        sb.append('}')
        return sb.toString()
    }

    /** What is under the crosshair: ARCore's depth first, then a found surface, then a tracked feature point. */
    private fun hit(frame: Frame): String? {
        val cam = frame.camera.pose
        for (h in frame.hitTest(crossX * viewW, crossY * viewH)) {
            val tr = h.trackable
            val type = when {
                tr is DepthPoint -> "DEPTH"
                tr is Plane && tr.isPoseInPolygon(h.hitPose) -> "SURFACE"
                tr is Point -> "FEATURE_POINT"
                else -> null
            } ?: continue
            val p = h.hitPose
            val d = Math.hypot(Math.hypot((p.tx() - cam.tx()).toDouble(), (p.ty() - cam.ty()).toDouble()), (p.tz() - cam.tz()).toDouble())
            return "{\"p\":[${r3(p.tx())},${r3(p.ty())},${r3(p.tz())}],\"type\":\"$type\",\"d\":${r3(d.toFloat())}}"
        }
        return null
    }

    private fun screenTo(frame: Frame, to: Coordinates2d): Affine {
        val out = FloatArray(6)
        frame.transformCoordinates2d(Coordinates2d.VIEW_NORMALIZED, floatArrayOf(0f, 0f, 1f, 0f, 0f, 1f), to, out)
        return Affine.of(out)
    }

    private fun snapDepth(frame: Frame) {
        val cam = frame.camera
        val pose = FloatArray(16).also { cam.pose.toMatrix(it, 0) }
        val k = cam.textureIntrinsics
        val dims = k.imageDimensions
        val f = k.focalLength
        val c = k.principalPoint
        val map = screenTo(frame, Coordinates2d.TEXTURE_NORMALIZED)
        val t = frame.timestamp / 1e6
        fun make(kind: String, img: android.media.Image, confImg: android.media.Image?): DepthSnapshot {
            val w = img.width; val h = img.height
            val plane = img.planes[0]
            val sb = plane.buffer.order(ByteOrder.LITTLE_ENDIAN).asShortBuffer()
            val rowShorts = plane.rowStride / 2
            val mm = ShortArray(w * h)
            for (y in 0 until h) { sb.position(y * rowShorts); sb.get(mm, y * w, w) }
            var conf: ByteArray? = null
            if (confImg != null) {
                val cp = confImg.planes[0]
                val cb = cp.buffer
                conf = ByteArray(w * h)
                for (y in 0 until h) { cb.position(y * cp.rowStride); cb.get(conf, y * w, w) }
            }
            val sx = w.toFloat() / dims[0]; val sy = h.toFloat() / dims[1]
            return DepthSnapshot(kind, w, h, mm, conf, f[0] * sx, f[1] * sy, c[0] * sx, c[1] * sy, pose, map, t, if (semOn) semantics(frame) else null)
        }
        var raw = false
        try {
            frame.acquireRawDepthImage16Bits().use { img ->
                raw = true
                if (img.timestamp != lastRawImageTs) {
                    lastRawImageTs = img.timestamp
                    frame.acquireRawDepthConfidenceImage().use { ci -> depthRaw = make("raw", img, ci) }
                    // bridge 13: the ground near the feet by this new raw depth picture (Snapshots.kt nearGround)
                    val nowNear = System.currentTimeMillis()
                    if (options.nearEveryMs > 0 && nowNear - lastNear >= options.nearEveryMs) {
                        lastNear = nowNear
                        nearJson = try { depthRaw?.nearGround(0.25f, 2.5f, 128, 2) } catch (_: Exception) { null }
                    }
                }
            }
        } catch (_: Exception) { } catch (e: OutOfMemoryError) { trouble("a depth picture", e) }
        // the smoothed depth every frame (bridge 5): the page's points still come from raw when there is raw, and the
        // smoothed picture is what hides the drawing behind real things (Bridge.occGrid). Before bridge 5 it was taken
        // only where there was no raw, or when Geospatial Depth was on (bridge 3).
        try {
            frame.acquireDepthImage16Bits().use { img -> depthSmooth = make("smooth", img, null) }
        } catch (_: Exception) { } catch (e: OutOfMemoryError) { trouble("a depth picture", e) }
    }

    /** The frame's semantic labels and their confidence, copied off (256 wide; ARCore's own label numbers 0..11). */
    private fun semantics(frame: Frame): SemImage? = try {
        frame.acquireSemanticImage().use { img ->
            frame.acquireSemanticConfidenceImage().use { ci ->
                val w = img.width; val h = img.height
                fun copy(im: android.media.Image): ByteArray {
                    val pl = im.planes[0]; val b = pl.buffer; val out = ByteArray(w * h)
                    for (y in 0 until h) { b.position(y * pl.rowStride); b.get(out, y * w, w) }
                    return out
                }
                SemImage(w, h, copy(img), copy(ci))
            }
        }
    } catch (_: Exception) { null }

    /** The share of the latest semantic picture under each label that matters here. */
    private fun semShares(frame: Frame): String? = try {
        val sb = StringBuilder("{")
        for ((k, l) in SEM_LABELS) {
            if (sb.length > 1) sb.append(',')
            sb.append('"').append(k).append("\":").append(r3(frame.getSemanticLabelFraction(l)))
        }
        sb.append('}').toString()
    } catch (_: Exception) { null }

    /** The anchors asked for and dropped since the last frame (here, on the GL thread, where ARCore wants them). */
    private fun anchorWork(s: Session) {
        while (true) {
            val (id, p) = anchorAsks.poll() ?: break
            try { anchors[id] = s.createAnchor(Pose.makeTranslation(p[0], p[1], p[2])) } catch (_: Exception) { }
        }
        while (true) {
            val id = anchorDrops.poll() ?: break
            anchors.remove(id)?.let { try { it.detach() } catch (_: Exception) { } }
        }
    }

    /* THE SURFACES ARCORE FOUND (bridge 10, 2026-11-27; the owner: "Perhaps the native ARcore plane surfaces might help
       a lot with that, atleast for walls"). Every planesEveryMs, each plane ARCore holds and has not merged into
       another: [id, kind (0 floor-like, facing up; 1 ceiling-like, facing down; 2 a wall), tracking (0 now, 1 paused),
       [its outline in session metres, x, y, z, ...]]. The id is this session's own count; a plane's outline grows and
       moves as ARCore sees more of it, so the latest outline of an id is the one to keep. */
    private val planeIds = HashMap<Plane, Int>()
    private var lastPlanes = 0L
    @Volatile private var planesJson: String? = null
    private fun planes(s: Session): String {
        val sb = StringBuilder("[")
        val pt = FloatArray(3)
        for (pl in s.getAllTrackables(Plane::class.java)) {
            if (pl.subsumedBy != null || pl.trackingState == TrackingState.STOPPED) continue
            val id = planeIds.getOrPut(pl) { planeIds.size + 1 }
            val kind = when (pl.type) { Plane.Type.HORIZONTAL_UPWARD_FACING -> 0; Plane.Type.HORIZONTAL_DOWNWARD_FACING -> 1; else -> 2 }
            val poly = pl.polygon; poly.rewind()
            val n = poly.remaining() / 2
            if (n < 3) continue
            val c = pl.centerPose
            if (sb.length > 1) sb.append(',')
            sb.append('[').append(id).append(',').append(kind).append(',').append(if (pl.trackingState == TrackingState.TRACKING) 0 else 1).append(",[")
            val step = maxOf(1, n / 32)   // at most 32 corners an outline
            var first = true
            var i = 0
            while (i < n) {
                c.transformPoint(floatArrayOf(poly.get(2 * i), 0f, poly.get(2 * i + 1)), 0, pt, 0)
                if (!first) sb.append(',')
                sb.append(r2(pt[0])).append(',').append(r2(pt[1])).append(',').append(r2(pt[2]))
                first = false; i += step
            }
            sb.append("]]")
        }
        return sb.append(']').toString()
    }
    private fun r2(v: Float) = Math.round(v * 100) / 100.0

    /* THE POINTS ARCORE ITSELF TRACKS (bridge 12, 2026-12-03; docs/SCAN-PLAN.md 167). ARCore knows where the phone is by
       following points of the scene from picture to picture; each is placed by many pictures together, so they are not
       bent the way one picture's depth is (every picture's ground came out tilted about 10% either way, a smooth warp
       of that picture's depth; SCAN-PLAN 167). They are few, and they are there on a slope or a stair where ARCore
       finds no plane. Every pointsEveryMs, those in this picture within 8 m of the camera and not unsure:
       [id (the session's own, the same point keeps it), x, y, z (session metres), confidence 0-1], at most 300 a send.
       The page keeps each id's latest place (lib/mappoints.js). The owner, 2026-12-03: "Make 1.3 if you need to". */
    private var lastPoints = 0L
    @Volatile private var pointsJson: String? = null
    @Volatile private var nearJson: String? = null
    private var lastNear = 0L
    private fun mapPoints(frame: Frame): String? {
        val cam = frame.camera.pose
        val pc = frame.acquirePointCloud()
        try {
            val pts = pc.points; val ids = pc.ids
            val p0 = pts.position(); val i0 = ids.position()
            val n = minOf(ids.remaining(), pts.remaining() / 4)
            if (n <= 0) return null
            val sb = StringBuilder("[")
            var kept = 0; var i = 0
            while (i < n && kept < 300) {
                val x = pts.get(p0 + 4 * i); val y = pts.get(p0 + 4 * i + 1); val z = pts.get(p0 + 4 * i + 2); val c = pts.get(p0 + 4 * i + 3)
                val id = ids.get(i0 + i); i++
                if (c < 0.2f) continue
                val dx = x - cam.tx(); val dz = z - cam.tz()
                if (dx * dx + dz * dz > 64f) continue
                if (kept > 0) sb.append(',')
                sb.append('[').append(id).append(',').append(r3(x)).append(',').append(r3(y)).append(',').append(r3(z)).append(',').append(r2(c)).append(']')
                kept++
            }
            return if (kept == 0) null else sb.append(']').toString()
        } finally { pc.release() }
    }

    /* THE GROUND UNDER AND AHEAD OF THE FEET, AS ARCORE HOLDS IT AT THIS MOMENT (bridge 11, 2026-12-03; the owner's
       reading: "arcore's camera position vs ground plane is reliable in small areas, but not area to area... So that
       could be a periodic check on the ground points to be sure the depth points hit the real ground", and "Direct
       point/ray method"). Every feetEveryMs, a line of sight through each of a few points in the lower half of the
       view is met with what ARCore holds there (its hit test): the first plane FACING UP that the line lands inside,
       under the camera and within 6 m, and beside it the depth's own answer on the same line when there is one. Each:
       [u, v (where in the view, 0-1), x, y, z (where the line met the plane, session metres), the plane's id (the same
       ids as planes()), how far, the depth's y on the same line or null, how far that was or null].
       The planes kept after a walk are each plane's LAST GROWN OUTLINE and say nothing of where it was really seen
       (docs/SCAN-PLAN.md 162: outlines of 6,000-12,000 sq ft, level, on lots that rise 6-25 ft); this is the plane
       where and when ARCore is measuring it. No carrying height is assumed (the owner: the phone goes lower down a
       slope, higher up one, much higher looking at a roof). */
    private val feetAt = floatArrayOf(0.5f, 0.62f, 0.25f, 0.74f, 0.75f, 0.74f, 0.5f, 0.84f, 0.25f, 0.94f, 0.75f, 0.94f)
    private var lastFeet = 0L
    @Volatile private var feetJson: String? = null
    private fun feet(frame: Frame): String? {
        val cam = frame.camera.pose
        val sb = StringBuilder("[")
        var i = 0
        while (i < feetAt.size) {
            val u = feetAt[i]; val v = feetAt[i + 1]; i += 2
            var depthY: Float? = null; var depthD = 0f
            for (h in frame.hitTest(u * viewW, v * viewH)) {
                val tr = h.trackable
                if (tr is DepthPoint) { if (depthY == null) { depthY = h.hitPose.ty(); depthD = h.distance }; continue }
                if (tr !is Plane) continue
                if (tr.type != Plane.Type.HORIZONTAL_UPWARD_FACING || !tr.isPoseInPolygon(h.hitPose)) continue
                val p = h.hitPose
                if (p.ty() > cam.ty() - 0.3f || h.distance > 6f) break      // not under the camera, or too far to say
                val id = planeIds.getOrPut(tr) { planeIds.size + 1 }
                if (sb.length > 1) sb.append(',')
                sb.append('[').append(r2(u)).append(',').append(r2(v)).append(',').append(r3(p.tx())).append(',').append(r3(p.ty())).append(',').append(r3(p.tz()))
                    .append(',').append(id).append(',').append(r2(h.distance)).append(',')
                if (depthY != null) sb.append(r3(depthY)).append(',').append(r2(depthD)) else sb.append("null,null")
                sb.append(']')
                break
            }
        }
        return if (sb.length == 1) null else sb.append(']').toString()
    }

    /** [[id, x, y, z, state], ...]: state 0 tracking, 1 paused, 2 stopped for good. */
    private fun anchorPoses(): String {
        val sb = StringBuilder("[")
        for ((id, a) in anchors) {
            val p = a.pose
            val st = when (a.trackingState) { TrackingState.TRACKING -> 0; TrackingState.PAUSED -> 1; else -> 2 }
            if (sb.length > 1) sb.append(',')
            sb.append('[').append(id).append(',').append(r3(p.tx())).append(',').append(r3(p.ty())).append(',').append(r3(p.tz())).append(',').append(st).append(']')
        }
        return sb.append(']').toString()
    }

    private fun snapPicture(frame: Frame) {
        val o = options
        val raw = try {
            frame.acquireCameraImage().use { img ->
                val yp = img.planes[0]; val up = img.planes[1]; val vp = img.planes[2]
                fun bytes(b: java.nio.ByteBuffer) = ByteArray(b.remaining()).also { b.get(it) }
                val cam = frame.camera
                val v = FloatArray(16).also { cam.getViewMatrix(it, 0) }
                val p = FloatArray(16).also { cam.getProjectionMatrix(it, 0, o.near, o.far) }
                /* NO WIDER THAN THERE IS (2026-12-31): a replay of a 1920x1080 recording handed over 640x480 all the same
                   (the one there has been: SCAN-PLAN 218), and a picture 1080 wide made of that is the same
                   pixels repeated, at five times the memory. By the picture's own size, so one that does come whole is kept whole. */
                val outW = if (playback && minOf(img.width, img.height) <= 480) minOf(o.grabW, 480) else o.grabW
                if (playback && !pictureSaid) { pictureSaid = true; run?.note("picture", "${img.width}x${img.height}, kept $outW wide"); onPicture?.invoke("${img.width}x${img.height}", outW) }
                val outH = (outW.toFloat() * viewH / viewW).roundToInt()
                RawPicture(bytes(yp.buffer), bytes(up.buffer), bytes(vp.buffer), yp.rowStride, up.rowStride, up.pixelStride,
                    img.width, img.height, screenTo(frame, Coordinates2d.IMAGE_NORMALIZED), outW, outH, v, p, frame.timestamp / 1e6)
            }
        } catch (_: Exception) { return } catch (e: OutOfMemoryError) { trouble("a camera picture", e); return }
        pictureBusy = true
        worker.execute {
            try { picture = Picture.from(raw, o.jpegQ, o.rgbaStep) } catch (_: Exception) { } catch (e: OutOfMemoryError) { trouble("a camera picture", e) } finally { pictureBusy = false }
        }
    }

    /** ARCore's Geospatial pose (Street View's localisation), when the build has a key and Earth is tracking. */
    private fun geo(s: Session): String? {
        val earth = s.earth ?: return null
        if (earth.trackingState != TrackingState.TRACKING) return "{\"state\":\"${earth.earthState.name}\"}"
        val g = earth.cameraGeospatialPose
        val q = g.eastUpSouthQuaternion
        return "{\"state\":\"ENABLED\",\"lat\":${g.latitude},\"lng\":${g.longitude},\"alt\":${r3(g.altitude.toFloat())}," +
            "\"hacc\":${r3(g.horizontalAccuracy.toFloat())},\"vacc\":${r3(g.verticalAccuracy.toFloat())}," +
            "\"yawAcc\":${r3(g.orientationYawAccuracy.toFloat())},\"eus\":[${q[0]},${q[1]},${q[2]},${q[3]}]}"
    }

    companion object {
        const val MAX_ANCHORS = 64
        /** The page's own track in a recording (its actions, as JSON, with their frames). */
        val TRACK: UUID = UUID.fromString("5b0f3a1e-6c2d-4c4e-9a57-1a2b3c4d5e6f")
        val SEM_LABELS = listOf(
            "sky" to SemanticLabel.SKY, "building" to SemanticLabel.BUILDING, "tree" to SemanticLabel.TREE,
            "road" to SemanticLabel.ROAD, "sidewalk" to SemanticLabel.SIDEWALK, "terrain" to SemanticLabel.TERRAIN,
            "structure" to SemanticLabel.STRUCTURE, "object" to SemanticLabel.OBJECT, "vehicle" to SemanticLabel.VEHICLE,
            "person" to SemanticLabel.PERSON,
        )
    }
}
