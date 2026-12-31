package app.lawnmapper.ar

import android.content.Context
import android.os.Build
import android.os.PowerManager

/**
 * HOW HOT THE PHONE SAYS IT IS (2026-12-31; docs/SCAN-PLAN.md 214), said with each report of the loop's stopwatch
 * (LoopWatch.kt, every 5 s): Android's own word for it, 0 none, 1 light, 2 moderate, 3 severe, 4 critical, 5 emergency,
 * 6 shut down (Android 10 on), and how near the phone is to slowing itself, 1 = there (Android 11 on). The second is asked
 * for ten seconds ahead and at most once in ten seconds: asked too often, Android answers nothing. A page that does not
 * know of them passes over them.
 */
class Heat(context: Context) {
    private val power = context.getSystemService(PowerManager::class.java)
    private var askedAt = 0L

    /** The end of the loop's report: `,"heat":1,"warm":0.82`, or as much of it as this phone can say. */
    fun said(now: Long = System.currentTimeMillis()): String = try {
        val sb = StringBuilder()
        if (Build.VERSION.SDK_INT >= 29) sb.append(",\"heat\":").append(power.currentThermalStatus)
        if (Build.VERSION.SDK_INT >= 30 && now - askedAt >= 10_000) {
            askedAt = now
            val warm = power.getThermalHeadroom(10)
            if (warm.isFinite()) sb.append(",\"warm\":").append(Math.round(warm * 100) / 100.0)
        }
        sb.toString()
    } catch (_: Exception) { "" }
}
