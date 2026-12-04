package app.lawnmapper.ar

import android.graphics.Bitmap
import android.util.Base64
import java.io.ByteArrayOutputStream
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt

/** Three decimals, whatever the phone's language (a comma would break the JSON). */
fun r3(x: Float): String = (Math.round(x * 1000.0) / 1000.0).toString()

/**
 * A map from the screen (VIEW_NORMALIZED: 0..1 across, 0..1 down, as the page sees it) to an image's own normalized
 * coordinates, from where ARCore puts three corners. ARCore's mapping is a rotation, a scale and a crop: affine.
 */
class Affine(val ox: Float, val oy: Float, val ux: Float, val uy: Float, val vx: Float, val vy: Float) {
    fun s(u: Float, v: Float) = ox + u * ux + v * vx
    fun t(u: Float, v: Float) = oy + u * uy + v * vy

    companion object {
        /** From the three mapped corners [x0,y0 (0,0), x1,y1 (1,0), x2,y2 (0,1)]. */
        fun of(c: FloatArray) = Affine(c[0], c[1], c[2] - c[0], c[3] - c[1], c[4] - c[0], c[5] - c[1])
    }
}

/**
 * One depth picture, copied off the frame: millimetres (0 = no depth there) and, for raw depth, ARCore's confidence
 * (0..255), with what turns a pixel into a point in the world: the camera's intrinsics in depth pixels, the camera's
 * pose then (column-major 4x4) and the screen-to-depth map.
 */
class DepthSnapshot(
    val kind: String, val w: Int, val h: Int, val mm: ShortArray, val conf: ByteArray?,
    val fx: Float, val fy: Float, val cx: Float, val cy: Float, val pose: FloatArray, val map: Affine, val t: Double,
    val sem: SemImage? = null,
) {
    /**
     * A grid over the screen, nx across and ny down, row by row: each cell's world point (or null where there is no
     * depth or the confidence is under minConf), its depth in metres as given (0 = a hole) and its confidence.
     */
    /**
     * WHAT HIDES THE DRAWING (bridge 5; the owner, 2026-11-10: real things should hide the lidar as ARCore's own
     * occlusion does): this depth picture over the screen, nx across and ny down, one byte a cell (the distance over
     * rangeM in 255 steps, at least 1; 0 = no depth there), base64. Sixty times lighter than gridJson, so the page
     * can take ARCore's whole smoothed picture every frame as a texture (scan/lib/draw.js).
     */
    fun occB64(nx: Int, ny: Int, rangeM: Float): String {
        val out = ByteArray(nx * ny)
        for (j in 0 until ny) for (i in 0 until nx) {
            val u = (i + 0.5f) / nx
            val v = (j + 0.5f) / ny
            val ix = min(w - 1, max(0, floor(map.s(u, v) * w).toInt()))
            val iy = min(h - 1, max(0, floor(map.t(u, v) * h).toInt()))
            val z = (mm[iy * w + ix].toInt() and 0xFFFF) / 1000f
            out[j * nx + i] = if (z <= 0f) 0 else min(255, max(1, (z / rangeM * 255f).roundToInt())).toByte()
        }
        return Base64.encodeToString(out, Base64.NO_WRAP)
    }

    /**
     * THE GROUND NEAR THE FEET, BY THIS DEPTH PICTURE ALONE (bridge 13, 2026-12-04; docs/SCAN-PLAN.md 172). Measured on
     * two walks: a picture's ground within 6.6 ft of the camera's foot agrees with other pictures' better than its
     * ground out to 10 ft (two halves of a walk 1.0 in apart at four looks each against 1.4), and the more pictures
     * look at a square the closer they come (2.4 in at one look, 0.9 at eight). The pictures kept with a walk come
     * every 0.7 s, so a square near the path gets about two near looks; the depth itself is new far more often. So
     * every nearEveryMs, each sure pixel of the RAW depth (every `step`th each way) that falls within `reach` of the
     * camera's foot and 0.4 to 2.6 m under the camera is put in a `cell`-metre square of the session's own frame, and
     * each square with 3 pixels or more is sent with their mean height: a few hundred numbers, no picture.
     * -> {"c":[camera x, y, z],"s":[square x, square z, height mm, pixels, ...]} or null when no square has enough.
     * Not only ground falls in that band (a shrub, a chair): what is ground is decided afterwards, from the walk's
     * labelled pictures. Nothing here reads a label.
     */
    fun nearGround(cell: Float, reach: Float, minConf: Int, step: Int): String? {
        val camX = pose[12]; val camY = pose[13]; val camZ = pose[14]
        val sumY = HashMap<Long, FloatArray>()
        val r2 = reach * reach
        var iy = 0
        while (iy < h) {
            var ix = 0
            while (ix < w) {
                val k = iy * w + ix
                val z = (mm[k].toInt() and 0xFFFF) / 1000f
                val cf = if (conf != null) (conf[k].toInt() and 0xFF) else 255
                val px = ix + 0.5f; val py = iy + 0.5f
                ix += step
                if (z < 0.4f || z > 6f || cf < minConf) continue
                val x = (px - cx) / fx * z
                val y = (py - cy) / fy * z
                val ax = x; val ay = -y; val az = -z      // the camera looks down -Z with +Y up; the picture's rows run down (as gridJson)
                val wx = pose[0] * ax + pose[4] * ay + pose[8] * az + pose[12]
                val wy = pose[1] * ax + pose[5] * ay + pose[9] * az + pose[13]
                val wz = pose[2] * ax + pose[6] * ay + pose[10] * az + pose[14]
                val dx = wx - camX; val dz = wz - camZ; val under = camY - wy
                if (dx * dx + dz * dz > r2 || under < 0.4f || under > 2.6f) continue
                val gx = floor(wx / cell).toInt(); val gz = floor(wz / cell).toInt()
                val key = ((gx + 1048576).toLong() shl 22) or (gz + 1048576).toLong()
                val a = sumY.getOrPut(key) { FloatArray(2) }
                a[0] += wy; a[1] += 1f
            }
            iy += step
        }
        val sb = StringBuilder(sumY.size * 20)
        for ((key, a) in sumY) {
            if (a[1] < 3f) continue
            val gx = (key shr 22).toInt() - 1048576; val gz = (key and 0x3FFFFF).toInt() - 1048576
            if (sb.isNotEmpty()) sb.append(',')
            sb.append(gx).append(',').append(gz).append(',').append(Math.round(a[0] / a[1] * 1000f)).append(',').append(a[1].toInt())
        }
        if (sb.isEmpty()) return null
        return "{\"c\":[${r3(camX)},${r3(camY)},${r3(camZ)}],\"s\":[$sb]}"
    }

    fun gridJson(nx: Int, ny: Int, minConf: Int): String {
        val p = StringBuilder(nx * ny * 24)
        val d = StringBuilder(nx * ny * 6)
        val c = StringBuilder(nx * ny * 4)
        var holes = 0
        // the semantic labels at the same cells (bridge 2): the label image is taken to share the depth image's frame
        // (both ARCore's GPU-aspect images in the camera's native orientation); the page checks it (sky cells with
        // near depth should be few)
        val l = if (sem != null) StringBuilder(nx * ny * 3) else null
        val lc = if (sem != null) StringBuilder(nx * ny * 4) else null
        /* (2026-11-07, app 1.7's walks: 39-47% of sky-labelled cells had near depth, so the labels did not sit on the
           depth.) Google: the label image is 256 wide and its height "will match its display aspect ratio", i.e. it
           is upright like the screen, while the depth image lies in the camera's native (landscape) orientation. A
           label image shaped unlike the depth image is read by screen position directly. */
        val semScreen = sem != null && ((sem.h > sem.w) != (h > w))
        for (j in 0 until ny) for (i in 0 until nx) {
            val u = (i + 0.5f) / nx
            val v = (j + 0.5f) / ny
            val px = map.s(u, v) * w
            val py = map.t(u, v) * h
            val ix = min(w - 1, max(0, floor(px).toInt()))
            val iy = min(h - 1, max(0, floor(py).toInt()))
            val k = iy * w + ix
            val z = (mm[k].toInt() and 0xFFFF) / 1000f
            val cf = if (conf != null) (conf[k].toInt() and 0xFF) else 255
            if (p.isNotEmpty()) { p.append(','); d.append(','); c.append(',') }
            if (sem != null && l != null && lc != null) {
                if (l.isNotEmpty()) { l.append(','); lc.append(',') }
                val su = if (semScreen) u else map.s(u, v)
                val sv = if (semScreen) v else map.t(u, v)
                val sxp = min(sem.w - 1, max(0, floor(su * sem.w).toInt()))
                val syp = min(sem.h - 1, max(0, floor(sv * sem.h).toInt()))
                val sk = syp * sem.w + sxp
                l.append(sem.labels[sk].toInt() and 0xFF); lc.append(sem.conf[sk].toInt() and 0xFF)
            }
            d.append(if (z > 0f) r3(z) else "0")
            c.append(cf)
            if (z <= 0f) holes++
            if (z <= 0f || cf < minConf) { p.append("null,null,null"); continue }
            val x = (px - cx) / fx * z
            val y = (py - cy) / fy * z
            // the camera looks down -Z with +Y up; the picture's rows run down
            val ax = x; val ay = -y; val az = -z
            val wx = pose[0] * ax + pose[4] * ay + pose[8] * az + pose[12]
            val wy = pose[1] * ax + pose[5] * ay + pose[9] * az + pose[13]
            val wz = pose[2] * ax + pose[6] * ay + pose[10] * az + pose[14]
            p.append(r3(wx)).append(',').append(r3(wy)).append(',').append(r3(wz))
        }
        val semPart = if (sem != null && l != null && lc != null) ",\"l\":[$l],\"lc\":[$lc],\"sw\":${sem.w},\"sh\":${sem.h},\"sscreen\":$semScreen" else ""
        return "{\"kind\":\"$kind\",\"nx\":$nx,\"ny\":$ny,\"w\":$w,\"h\":$h,\"t\":$t,\"holes\":$holes,\"p\":[$p],\"d\":[$d],\"c\":[$c]$semPart}"
    }
}

/** A semantic picture copied off the frame: ARCore's label (0 unlabeled, 1 sky, 2 building, 3 tree, 4 road,
 *  5 sidewalk, 6 terrain, 7 structure, 8 object, 9 vehicle, 10 person, 11 water) and its confidence, per pixel. */
class SemImage(val w: Int, val h: Int, val labels: ByteArray, val conf: ByteArray)

/** A camera picture's planes, copied off the frame, waiting to be turned into what the page wants. */
class RawPicture(
    val y: ByteArray, val u: ByteArray, val v: ByteArray, val yRow: Int, val uvRow: Int, val uvPix: Int,
    val imgW: Int, val imgH: Int, val map: Affine, val outW: Int, val outH: Int,
    val view: FloatArray, val proj: FloatArray, val t: Double,
)

/** The picture as the page wants it: the screen's view of the camera, RGBA rows from the top, and the same as a JPEG. */
/* (bridge 9, 2026-11-25) rw x rh: the size of the RGBA handed over. The page looks at about a thousand of the picture's
   pixels (the ground's colour), so with rgbaStep over 1 only every step-th pixel of every step-th row is kept: the
   string handed across the bridge about once a second falls from 1.6 MB to a few tens of KB. w x h stays the JPEG's. */
class Picture(val w: Int, val h: Int, val rgba: ByteArray, val jpeg: ByteArray, val view: FloatArray, val proj: FloatArray, val t: Double, val rw: Int = w, val rh: Int = h) {
    fun json(): String {
        val sb = StringBuilder(rgba.size * 4 / 3 + jpeg.size * 4 / 3 + 600)
        sb.append("{\"w\":").append(w).append(",\"h\":").append(h).append(",\"t\":").append(t)
        sb.append(",\"rw\":").append(rw).append(",\"rh\":").append(rh)
        sb.append(",\"view\":").append(arr(view)).append(",\"proj\":").append(arr(proj))
        sb.append(",\"rgba\":\"").append(Base64.encodeToString(rgba, Base64.NO_WRAP)).append('"')
        sb.append(",\"jpeg\":\"").append(Base64.encodeToString(jpeg, Base64.NO_WRAP)).append("\"}")
        return sb.toString()
    }

    companion object {
        fun arr(a: FloatArray) = a.joinToString(",", "[", "]") { (Math.round(it * 1e6) / 1e6).toString() }

        /** YUV (BT.601, full range) sampled through the screen-to-image map, nearest pixel. */
        fun from(r: RawPicture, quality: Int, step: Int = 1): Picture {
            val n = r.outW * r.outH
            val rgba = ByteArray(n * 4)
            val argb = IntArray(n)
            for (oy in 0 until r.outH) for (ox in 0 until r.outW) {
                val su = (ox + 0.5f) / r.outW
                val sv = (oy + 0.5f) / r.outH
                val px = min(r.imgW - 1, max(0, (r.map.s(su, sv) * r.imgW).toInt()))
                val py = min(r.imgH - 1, max(0, (r.map.t(su, sv) * r.imgH).toInt()))
                val yy = (r.y[py * r.yRow + px].toInt() and 0xFF).toFloat()
                val ci = (py / 2) * r.uvRow + (px / 2) * r.uvPix
                val uu = (r.u[min(ci, r.u.size - 1)].toInt() and 0xFF) - 128f
                val vv = (r.v[min(ci, r.v.size - 1)].toInt() and 0xFF) - 128f
                val red = clamp(yy + 1.402f * vv)
                val green = clamp(yy - 0.344136f * uu - 0.714136f * vv)
                val blue = clamp(yy + 1.772f * uu)
                val k = oy * r.outW + ox
                rgba[k * 4] = red.toByte(); rgba[k * 4 + 1] = green.toByte(); rgba[k * 4 + 2] = blue.toByte(); rgba[k * 4 + 3] = 255.toByte()
                argb[k] = (0xFF shl 24) or (red shl 16) or (green shl 8) or blue
            }
            val bmp = Bitmap.createBitmap(argb, r.outW, r.outH, Bitmap.Config.ARGB_8888)
            val out = ByteArrayOutputStream()
            bmp.compress(Bitmap.CompressFormat.JPEG, quality, out)
            bmp.recycle()
            if (step <= 1) return Picture(r.outW, r.outH, rgba, out.toByteArray(), r.view, r.proj, r.t)
            val rw = (r.outW + step - 1) / step
            val rh = (r.outH + step - 1) / step
            val small = ByteArray(rw * rh * 4)
            for (sy in 0 until rh) for (sx in 0 until rw) {
                val k = (min(r.outH - 1, sy * step + step / 2) * r.outW + min(r.outW - 1, sx * step + step / 2)) * 4
                val q = (sy * rw + sx) * 4
                small[q] = rgba[k]; small[q + 1] = rgba[k + 1]; small[q + 2] = rgba[k + 2]; small[q + 3] = rgba[k + 3]
            }
            return Picture(r.outW, r.outH, small, out.toByteArray(), r.view, r.proj, r.t, rw, rh)
        }

        private fun clamp(x: Float): Int = min(255, max(0, x.roundToInt()))
    }
}
