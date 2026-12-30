package app.lawnmapper.ar

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Intent
import android.content.pm.ServiceInfo
import android.net.wifi.WifiManager
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.PowerManager

/**
 * A RECORDING BROUGHT BACK IN THE BACKGROUND (bridge 16, 2026-12-30; Recorder.download, Fetch.kt). A long capture is
 * 5.4 GB, many minutes of home wifi: nobody holds a phone open for that. A foreground service of the data-sync kind,
 * as UploadService is for the way there: it goes on with the screen off or the app left, its notice says how far, and
 * the processor is kept awake. It only fetches: a recording that lands is said to be here, and ARCore is
 * never started from here (it needs the app in front). Android 15 allows such services 6 hours a day in all; what is
 * left then waits on the phone and is carried on when it is tapped again.
 */
class DownloadService : Service() {
    // both on the main thread only: whether the thread is at work, and the last start Android handed over
    private var busy = false
    private var lastStart = 0
    private var base: String? = null
    private val main = Handler(Looper.getMainLooper())
    private val nm get() = getSystemService(NotificationManager::class.java)

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        lastStart = startId
        nm.createNotificationChannel(NotificationChannel(CHANNEL, "Fetching recordings", NotificationManager.IMPORTANCE_LOW))
        val first = note("Fetching a walk's recording", "Starting…", -1, true)
        // refused when Android 15's hours are used up, or with the app no longer in front: it is begun all the same, without
        // the notice, for as long as Android leaves the app running. Not caught, the refusal would close the app
        try { if (Build.VERSION.SDK_INT >= 29) startForeground(ID, first, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC) else startForeground(ID, first) }
        catch (e: IllegalStateException) { android.util.Log.w("LawnAR", "download notice: ${e.message}") }
        base = intent?.getStringExtra("base") ?: base
        if (!busy) work()   // else the thread at work finds the new one in the queue, or finish() does
        return START_NOT_STICKY
    }

    private fun work() {
        val rec = base?.let { Recorder.of(this, it) } ?: run { finish(""); return }
        busy = true
        nm.cancel(DONE)
        Thread {
            // the processor kept awake while it comes, the screen off or not; and the wifi at full speed, which from Android
            // 14 on holds only with the app in front and the screen on (behind, the wifi stays up and may be slower)
            val wake = (getSystemService(POWER_SERVICE) as PowerManager).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "lawnar:download")
            wake.acquire(6L * 3600 * 1000)
            @Suppress("DEPRECATION")
            val wifi = try { (applicationContext.getSystemService(WIFI_SERVICE) as WifiManager).createWifiLock(WifiManager.WIFI_MODE_FULL_HIGH_PERF, "lawnar:download").apply { acquire() } } catch (_: Exception) { null }
            var why: String? = ""
            var said = 0L
            try {
                why = rec.fetchQueued { got, total ->
                    val now = System.currentTimeMillis()
                    if (total > 0 && now - said > 1500) {   // Android drops notices that change faster than that
                        said = now
                        val pct = (got * 100 / total).toInt()
                        nm.notify(ID, note("Fetching a walk's recording", "$pct%, ${Pieces.gb(got)} of ${Pieces.gb(total)}. The phone can be left.", pct, true))
                    }
                }
            } finally {
                if (wake.isHeld) wake.release()
                try { if (wifi?.isHeld == true) wifi.release() } catch (_: Exception) { }
                main.post { busy = false; if (rec.fetchWaiting()) work() else finish(why) }
            }
        }.start()
    }

    /** Android 15's limit for a data-sync service: stop at once; what has come is kept, and tapped again it carries on. */
    override fun onTimeout(startId: Int, fgsType: Int) {
        base?.let { Recorder.of(this, it).pauseAll("Android lets the app fetch for six hours a day, and they are used up") }
        stopForeground(STOP_FOREGROUND_REMOVE)
        stopSelf()
    }

    /** why: null when the last one is on the phone, "" when it was stopped by hand, else what went wrong. */
    private fun finish(why: String?) {
        stopForeground(STOP_FOREGROUND_REMOVE)
        // what happened, left in the notification shade (dismissable); with the app in front its page says so itself
        val rec = base?.let { Recorder.of(this, it) }
        if (rec?.front == true || why == "") { stopSelf(lastStart); return }
        if (why == null) nm.notify(DONE, note("The recording is on this phone", "Open the app and tap it in the list to replay it.", -2, false))
        else nm.notify(DONE, note("The recording stopped part way", "What has come is kept: open the app and tap it to carry on. (${why.replaceFirstChar { it.uppercase() }}.)", -2, false))
        stopSelf(lastStart)   // not if another was asked for since: that start brings its own work
    }

    /** pct: 0-100 a bar, -1 a bar with no end yet, -2 none. */
    private fun note(title: String, text: String, pct: Int, ongoing: Boolean): Notification {
        val open = PendingIntent.getActivity(this, 0, Intent(this, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP), PendingIntent.FLAG_IMMUTABLE)
        return Notification.Builder(this, CHANNEL)
            .setSmallIcon(if (ongoing) android.R.drawable.stat_sys_download else android.R.drawable.stat_sys_download_done)
            .setContentTitle(title).setContentText(text).setStyle(Notification.BigTextStyle().bigText(text))
            .setContentIntent(open)
            .setOngoing(ongoing).setOnlyAlertOnce(true).setAutoCancel(!ongoing)
            .apply { if (pct >= -1) setProgress(100, maxOf(pct, 0), pct == -1) }
            .build()
    }

    companion object {
        const val CHANNEL = "downloads"
        const val ID = 44
        const val DONE = 45
    }
}
