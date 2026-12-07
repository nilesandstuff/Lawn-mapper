package app.lawnmapper.ar

/**
 * THE DRAWING LOOP'S OWN STOPWATCH (bridge 15, 2026-12-07; docs/SCAN-PLAN.md 184).
 *
 * The owner: "Don't forget the stutters and performance stuff, i think a decent amount of the jumps and drift are due
 * to stutters." The page has timed its own work since 2026-11-12, and on the walks of December its work no longer
 * explains its stalls (38 stalls over 250 ms on a walk whose frame work was under 38 ms 19 times in 20). What it cannot
 * see is THIS loop: ARCore's update runs here, on the drawing thread, and so does everything the app makes for the
 * page (the depth pictures, the near-ground looks, the planes, the labels' shares). A slow turn of this loop is a late
 * camera frame for ARCore, whatever the page is doing.
 *
 * So each turn is timed here: the gap since the last turn, how long ARCore's update took, how long each thing made
 * for the page took, how far apart the camera's own frames were (ARCore's clock), and every step of the phone's place
 * too fast to be walking (a JUMP), with the longest gap of this loop in the two seconds before it. Every few seconds
 * the counts go to the page with a frame; the page keeps them by the minute with the walk's other speed numbers.
 * Times and counts only.
 *
 * Plain arithmetic, no ARCore in it, called from the drawing thread alone.
 */
class LoopWatch {
    companion object {
        val NAMES = arrayOf("update", "camera drawn", "depth", "picture", "geo", "labels", "anchors", "planes", "feet", "points", "frame made", "handed over")
        const val UPDATE = 0; const val DRAW = 1; const val DEPTH = 2; const val PICTURE = 3; const val GEO = 4; const val LABELS = 5
        const val ANCHORS = 6; const val PLANES = 7; const val FEET = 8; const val POINTS = 9; const val FRAME = 10; const val SEND = 11
        const val JUMP_M = 0.15          // further than this between two camera frames
        const val JUMP_MPS = 3.0         // and faster than this: not walking (a brisk walk is 1.5 m/s)
        const val JUMP_DT_S = 0.5        // across a longer hole than this nothing is said: the phone may have moved
        const val BEFORE_NS = 2_000_000_000L
        const val MAX_JUMPS = 12
    }

    private var winAt = 0L
    private var lastTurn = 0L
    private var n = 0
    private var gapSum = 0L; private var gapMax = 0L
    private var over50 = 0; private var over100 = 0; private var over250 = 0
    private val sum = LongArray(NAMES.size); private val max = LongArray(NAMES.size); private val cnt = IntArray(NAMES.size)
    private var lapAt = 0L
    private var camLast = 0L; private var camN = 0; private var camGapMax = 0L; private var camOver50 = 0; private var camSame = 0
    private var sent = 0; private var busy = 0
    private val px = FloatArray(3); private var poseTs = 0L; private var poseOk = false
    // the loop's long gaps lately, for "what came before a jump": (when, how long), a short ring
    private val bigAt = LongArray(16); private val bigNs = LongArray(16); private var bigI = 0
    private val jumps = StringBuilder(); private var nJumps = 0; private var jumpsAll = 0

    /** A turn begins. */
    fun turn(now: Long) {
        if (winAt == 0L) winAt = now
        if (lastTurn != 0L) {
            val g = now - lastTurn
            n++; gapSum += g; if (g > gapMax) gapMax = g
            if (g > 50_000_000L) over50++
            if (g > 100_000_000L) { over100++; bigAt[bigI] = now; bigNs[bigI] = g; bigI = (bigI + 1) % bigAt.size }
            if (g > 250_000_000L) over250++
        }
        lastTurn = now; lapAt = now
    }

    /** The time since the last lap (or the turn's start) goes under `what`. */
    fun lap(what: Int, now: Long) {
        val d = now - lapAt; lapAt = now
        sum[what] += d; cnt[what]++; if (d > max[what]) max[what] = d
    }
    /** Skip the clock on without counting it (work that is not one of the named things). */
    fun skip(now: Long) { lapAt = now }

    /** The camera's own frame time (ARCore's clock, ns): a new one, or the same one again. */
    fun camera(ts: Long, fresh: Boolean) {
        if (!fresh) { camSame++; return }
        if (camLast != 0L) { val g = ts - camLast; if (g > camGapMax) camGapMax = g; if (g > 50_000_000L) camOver50++ }
        camLast = ts; camN++
    }

    /** The phone's place on a new camera frame (session metres), or tracking lost. */
    fun pose(ts: Long, x: Float, y: Float, z: Float, tracking: Boolean, now: Long) {
        if (tracking && poseOk && ts > poseTs) {
            val dt = (ts - poseTs) / 1e9
            val dx = x - px[0]; val dy = y - px[1]; val dz = z - px[2]
            val d = Math.sqrt((dx * dx + dy * dy + dz * dz).toDouble())
            if (dt < JUMP_DT_S && d > JUMP_M && d / dt > JUMP_MPS) {
                jumpsAll++
                if (nJumps < MAX_JUMPS) {
                    var before = 0L
                    for (i in bigAt.indices) if (bigAt[i] != 0L && now - bigAt[i] <= BEFORE_NS && bigNs[i] > before) before = bigNs[i]
                    if (nJumps > 0) jumps.append(',')
                    jumps.append('[').append(ts / 1_000_000L).append(',').append(Math.round(d * 100)).append(',').append(Math.round(dt * 1000)).append(',').append(before / 1_000_000L).append(']')
                    nJumps++
                }
            }
        }
        if (tracking) { px[0] = x; px[1] = y; px[2] = z; poseTs = ts }
        poseOk = tracking
    }

    fun sent(went: Boolean) { if (went) sent++ else busy++ }

    /** The counts since the last report as JSON, when `everyNs` has passed; null until then. */
    fun report(now: Long, everyNs: Long): String? {
        if (winAt == 0L || now - winAt < everyNs || n == 0) return null
        val sb = StringBuilder(400)
        sb.append("{\"s\":").append(Math.round((now - winAt) / 1e8) / 10.0)
        sb.append(",\"n\":").append(n)
        sb.append(",\"gap\":[").append(gapSum / n / 1_000_000L).append(',').append(gapMax / 1_000_000L).append(']')
        sb.append(",\"over\":[").append(over50).append(',').append(over100).append(',').append(over250).append(']')
        sb.append(",\"cam\":[").append(camN).append(',').append(camGapMax / 1_000_000L).append(',').append(camOver50).append(',').append(camSame).append(']')
        sb.append(",\"sent\":").append(sent).append(",\"busy\":").append(busy)
        sb.append(",\"ms\":{")
        var first = true
        for (i in NAMES.indices) {
            if (cnt[i] == 0) continue
            if (!first) sb.append(','); first = false
            // [times, the sum in tenths of a millisecond, the longest in ms]
            sb.append('"').append(NAMES[i]).append("\":[").append(cnt[i]).append(',').append(sum[i] / 100_000L).append(',').append(max[i] / 1_000_000L).append(']')
        }
        sb.append('}')
        if (jumpsAll > 0) sb.append(",\"jumps\":[").append(jumps).append("],\"jumpsAll\":").append(jumpsAll)
        sb.append('}')
        clear(now)
        return sb.toString()
    }

    private fun clear(now: Long) {
        winAt = now; n = 0; gapSum = 0; gapMax = 0; over50 = 0; over100 = 0; over250 = 0
        java.util.Arrays.fill(sum, 0); java.util.Arrays.fill(max, 0); java.util.Arrays.fill(cnt, 0)
        camN = 0; camGapMax = 0; camOver50 = 0; camSame = 0; sent = 0; busy = 0
        jumps.setLength(0); nJumps = 0; jumpsAll = 0
    }

    /** A new session: nothing carried over. */
    fun reset() { clear(0); lastTurn = 0; camLast = 0; poseOk = false; java.util.Arrays.fill(bigAt, 0) }
}
