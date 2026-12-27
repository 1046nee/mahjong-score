# -*- coding: utf-8 -*-
"""**端が切れても、人と字が途中で切れない画角**を、場面ごとに計算で決める（2026-12-23 ユーザーの指定。すべての3D動画に共通）。
  SNSでは、縦長のスマホで左右が、Instagram の一覧とフィードで上下が切れる（残る所＝safe.CROP）。
  ・主役（その場面でいちばん大きい頭の6割以上の人）は、頭・手・肩を CROP の中に全部入れる。読ませる字・表も同じ
  ・うしろの小さい人で、CROP の線に頭がかかる人は、**その場面だけ出さない**（席だけが残る。主役を小さくしてまで入れない）
  カメラの場所・向き・動きは変えず、レンズ（引く）と画面のずらし（shift）だけで直す。ふちに別の絵を足す直し方はしない。
使い方（場面のファイル）:
  FIT = Fit(sc, cam, PEOPLE, W, H)                       # 人を置いたあとに1回
  FIT.plan([(キー, 始め, 終わり)…], pose, 書き出し先)      # カメラが切り替わるごとの、画角を決める（結果は fit.json に残して使い回す）
  nm = pose(t); FIT.apply(t)                             # 毎コマ。FIT.cut() が、途中で切れている人の名前を返す（コマの .json の _cut に残す）
"""
import glob, json, math, os
import numpy as np
import bpy
from mathutils import Vector
from safe import CROP
X0, Y0, X1, Y1 = CROP[0] / 1080, CROP[1] / 1920, CROP[2] / 1080, CROP[3] / 1920; ASP = 1920 / 1080      # 縦の1は、横の1の 1.78倍


class Fit:
    def __init__(s, sc, cam, people, step=9, texts=None):
        s.sc, s.cam, s.P = sc, cam, people; s.seg = []; s.res = {}; s.now = None; s.texts = texts or {}; bpy.context.view_layer.update(); s.head = {}
        for nm, p in people.items():      # 頭（髪・帽子・ハチマキをふくむ）の点を、頭の座標で持っておく
            h = p["body"]["head"]; inv = h.matrix_world.inverted(); pts = []
            for o in [h] + list(h.children_recursive):
                if o.type != "MESH" or not len(o.data.vertices): continue
                n = len(o.data.vertices); co = np.empty(n * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[::max(1, n // 60)]; M = np.array(inv @ o.matrix_world); pts.append(co @ M[:3, :3].T + M[:3, 3])
            pts = np.concatenate(pts); c = np.median(pts, 0); r = np.linalg.norm(pts - c, axis=1); s.head[nm] = pts[r < np.percentile(r, 99) * 1.05]

    def _f(s):
        """(横の1がレンズの何倍か, 縦, shift_x→横, shift_y→縦)。sensor_fit が横なら画面の幅、自動（縦長）なら画面の高さが、センサーの幅に当たる"""
        d = s.cam.data; r = s.sc.render; a = r.resolution_y / r.resolution_x; u = d.lens / d.sensor_width
        return (u, u / a, 1.0, 1 / a) if d.sensor_fit == "HORIZONTAL" or d.sensor_fit == "AUTO" and a <= 1 else (u * a, u, a, 1.0)

    def _proj(s, W):
        """世界の点 (N,3) → 画面（0〜1。上が0）と奥行き"""
        d = s.cam.data; fx, fy, sx, sy = s._f(); M = np.array(s.cam.matrix_world.inverted()); q = W @ M[:3, :3].T + M[:3, 3]; z = -q[:, 2]
        with np.errstate(divide="ignore", invalid="ignore"): x, y = q[:, 0] / z * fx, q[:, 1] / z * fy
        return .5 + x - d.shift_x * sx, .5 - y + d.shift_y * sy, z

    def boxes(s):
        """現在の絵の {名前: (頭の左, 上, 右, 下, 体の左, 右, 根元の場所)}。映らない人は入れない"""
        out = {}
        for nm, p in s.P.items():
            r = p["root"]; h = p["body"]["head"]
            if r.matrix_world.translation.z < -20 or h.hide_render: continue
            M = np.array(h.matrix_world); x, y, z = s._proj(s.head[nm] @ M[:3, :3].T + M[:3, 3])
            if z.min() < .12: continue
            bx = (x.min(), y.min(), x.max(), y.max())
            if bx[2] < -.35 or bx[0] > 1.35 or bx[3] < -.3 or bx[1] > 1.3: continue
            R = r.matrix_world; k = R.to_scale()[0]; b = p["body"]; q = []
            for S_ in "RL":
                A = b[S_]
                for v, w in ((A["hand"].location, .055), (A["shd"].location, .075)): c = R @ Vector(v); q += [(c.x, c.y, c.z, w * k)]
            q = np.array(q); u, _, z = s._proj(q[:, :3]); rr = q[:, 3] / np.maximum(z, .1) * s._f()[0]
            out[nm] = (*bx, min(u - rr), max(u + rr), tuple(r.matrix_world.translation))
        for nm, f in s.texts.items():      # 読ませる字・表（4すみの世界の場所を返す関数。出ていない時は None）
            c = f()
            if c is None: continue
            x, y, z = s._proj(np.array([tuple(v) for v in c]))
            if z.min() > .1 and x.max() > 0 and x.min() < 1 and y.max() > 0 and y.min() < 1: out["字:" + nm] = (x.min(), y.min(), x.max(), y.max(), x.min(), x.max(), (0, 0, 0))
        return out

    @staticmethod
    def _t(b, k, dx, dy): return [.5 + (b[0] - .5) * k + dx, .5 + (b[1] - .5) * k + dy, .5 + (b[2] - .5) * k + dx, .5 + (b[3] - .5) * k + dy, .5 + (b[4] - .5) * k + dx, .5 + (b[5] - .5) * k + dx]

    def solve(s, samples, must=None, kmin=.58, free=(), top=None, hide=()):
        """samples＝[{名前: 箱}…]（ずらす前）。must＝必ず入れる人（None なら自動）。free＝切れてよい人。hide＝切れる位置に来る、うしろの人（その場面だけ出さない）。top＝頭の上の限り（0〜1。締めの字の下に顔を置く時）。返すのは (引く倍率, 横, 縦)"""
        big = max([b[2] - b[0] for S_ in samples for n, b in S_.items() if n[:2] != "字:" and n not in hide and -.1 < (b[0] + b[2]) / 2 < 1.1] or [0]); M, G = [], []; s.main = set()
        for S_ in samples:
            for n, b in S_.items():
                if n in free or n in hide: continue
                last = samples[-1].get(n); moved = last is not None and math.dist(b[6], last[6]) > .15 and n[:2] != "字:"      # 歩いて入ってくる途中の人は、着いてから数える
                main = n in must or n[:2] == "字:" if must is not None else n[:2] == "字:" or (b[2] - b[0] > .60 * big and 0 < (b[0] + b[2]) / 2 < 1 and 0 < (b[1] + b[3]) / 2 < 1)
                if main or moved: s.main.add(n)
                if moved: continue
                (M if main else G).append(b[:6])
        M, G = np.array(M).reshape(-1, 6), np.array(G).reshape(-1, 6); best = (1e9, 1, 0, 0); Yt = top or Y0
        for k in np.arange(1.0, kmin - .001, -.02):
            for dy in np.arange(-.05, .24 if top else .051, .01):
                dxs = np.arange(-.16, .161, .01)[:, None]; t = lambda A, i: .5 + (A[None, :, i] - .5) * k
                c = 2.6 * (1 - k) + 1.0 * np.abs(dxs[:, 0]) + (.4 if top else 1.6) * abs(dy)
                if len(M):
                    ox = np.maximum(0, X0 - t(M, 0) - dxs) + np.maximum(0, t(M, 2) + dxs - X1); oy = (np.maximum(0, Yt - t(M, 1) - dy) + np.maximum(0, t(M, 3) + dy - Y1)) * ASP; o = ox + oy
                    ob = np.maximum(0, X0 - t(M, 4) - dxs) + np.maximum(0, t(M, 5) + dxs - X1); c = c + (45 * o + 1.5 * (o > .003) + 14 * ob).sum(1) / max(1, len(samples)) * 1.6
                if len(G):
                    sz = np.clip((t(G, 2) - t(G, 0)) / .10, .25, 1.4)
                    for (a0, b0, a1, b1), w in (((X0, Y0, X1, Y1), .30), ((0, 0, 1, 1), .12)):
                        fx = np.clip((np.minimum(t(G, 2) + dxs, a1) - np.maximum(t(G, 0) + dxs, a0)) / (t(G, 2) - t(G, 0)), 0, 1); fy = np.clip((np.minimum(t(G, 3) + dy, b1) - np.maximum(t(G, 1) + dy, b0)) / (t(G, 3) - t(G, 1)), 0, 1); f = fx * fy; c = c + (w * 4 * f * (1 - f) * sz).sum(1) / max(1, len(samples))
                i = int(np.argmin(c))
                if c[i] < best[0]: best = (float(c[i]), float(k), float(dxs[i, 0]), float(dy))
        return best[1:]

    def cutlist(s, bx, k=1.0, dx=0.0, dy=0.0, least=.07, tiny=.035):
        """頭が CROP の線で途中で切れる人 {名前: 切れる割合}（ほとんど外・ほとんど中は数えない）。画面にまったく映らない人は入れない"""
        o = {}
        for n, b in bx.items():
            a = s._t(b, k, dx, dy); w, h = a[2] - a[0], a[3] - a[1]; f = max(0, min(a[2], X1) - max(a[0], X0)) / w * max(0, min(a[3], Y1) - max(a[1], Y0)) / h; v = max(0, min(a[2], 1) - max(a[0], 0)) / w * max(0, min(a[3], 1) - max(a[1], 0)) / h
            if v > .02 and w > tiny and least < f < 1 - least or n[:2] == "字:" and .01 < f < .985: o[n] = round(1 - f, 2)
        return o

    def plan(s, segs, pose, out, opts=None, at=(.10, .34, .58, .80, .97), part=""):
        """segs＝[(キー, 始め, 終わり)]。opts＝{キー: dict(must=…, free=…, kmin=…, top=…)}。part＝"0/4"（4つに分けて並列に計算。直した場面は、fit*.json を消してから）"""
        s.seg = segs; opts = opts or {}; s.hide = {k: v.get("hide", ()) for k, v in opts.items()}; os.makedirs(out, exist_ok=True); i_, n_ = (int(v) for v in part.split("/")) if part else (0, 1); fp = os.path.join(out, f"fit.{i_}.json"); old = {}
        for f in sorted(glob.glob(os.path.join(out, "fit*.json"))): old.update(json.load(open(f)))
        for key, a, b in segs[i_::n_] if part else segs:
            if key in old: s.res[key] = old[key]; continue
            S_ = []
            for u in at: s.cam.data.shift_x = s.cam.data.shift_y = 0; pose(a + (b - a) * u); bpy.context.view_layer.update(); S_.append(s.boxes())
            os.makedirs(os.path.join(out, "fitbox"), exist_ok=True); json.dump(S_, open(os.path.join(out, "fitbox", key + ".json"), "w"))      # 測った箱（Blender なしで解き直せる）
            s.settle(key, S_, opts.get(key, {}))
            new = json.load(open(fp)) if os.path.exists(fp) else {}; json.dump({**new, key: s.res[key]}, open(fp, "w"), ensure_ascii=False, indent=1)
        s.cam.data.shift_x = s.cam.data.shift_y = 0
        return s.res

    def settle(s, key, S_, o):
        """測った箱 S_ から、画角と「その場面だけ出さない人」を決めて、res に入れる"""
        if o.get("nashi"): s.res[key] = (1.0, 0.0, 0.0, [], dict(free=sorted(n for x in S_ for n in x), go={})); print(f"画角 {key:10s} そのまま（引かない・人を消さない）", flush=True); return      # nashi＝上から見た引きの絵・画面への寄りで、うしろの小さい人が端で切れてもよい場面
        k, dx, dy = s.solve(S_, **o); H = set(o.get("hide", ())); keep = s.main | set(o.get("free", ())) | set(o.get("must") or ())
        for x in S_: H |= {n for n in s.cutlist({m: b for m, b in x.items() if m not in keep and m[:2] != "字:"}, k, dx, dy, .05, .015)}
        go = {n: [round(v, 3) for v in b[6]] for n, b in S_[-1].items() if n[:2] != "字:" and any(n in x and math.dist(b[6], x[n][6]) > .15 for x in S_)}      # 場面の中で歩く人の、着く場所
        s.res[key] = (round(k, 3), round(dx, 3), round(dy, 3), sorted(H), dict(free=sorted(o.get("free", ())), go=go)); L_ = S_[-1]; c0, c1 = s.cutlist(L_), s.cutlist({n: b for n, b in L_.items() if n not in H}, k, dx, dy)
        print(f"画角 {key:10s} 引く {k:.2f} 横 {dx:+.2f} 縦 {dy:+.2f} ｜切れる人 前: {c0 or 'なし'} → 後: {c1 or 'なし'}" + (f" ｜出さない人 {'・'.join(sorted(H))}" if H else ""), flush=True)

    def apply(s, t):
        """pose() のあとに呼ぶ。その場面の画角に直す"""
        key = next((k for k, a, b in s.seg if a <= t < b), s.seg[-1][0]); k, dx, dy, *H = s.res[key]; d = s.cam.data; d.lens *= k; _, _, sx, sy = s._f(); d.shift_x = -dx / sx; d.shift_y = dy / sy
        for n in (H[0] if H else s.hide.get(key, ())): s.P[n]["root"].location = (0, 0, -60)
        s.now = key; bpy.context.view_layer.update(); return key

    def cut(s):
        """端で途中で切れている人と字。**切れてよい人は数えない**（場面の opts の free に書いた人・歩いて着く前の人）"""
        b = s.boxes(); H = s.res.get(s.now, ())[4:]; x = H[0] if H else {}; go = x.get("go", {})
        return {n: v for n, v in s.cutlist(b).items() if n not in x.get("free", ()) and not (n in go and math.dist(b[n][6], go[n]) > .15)}

    # ---- 1本撮り: 時刻ごとに解いて、なめらかにつなぐ ----
    def track(s, spans, pose, out, step=.2, part="", **opt):
        """spans＝[(始め, 終わり)…]（人が映っている間）。その外は、もとの画角のまま。part＝"0/4" なら、箱を測って残すだけ（並列に）。apply_track(t) を毎コマ呼ぶ"""
        D = os.path.join(out, "fitbox"); os.makedirs(D, exist_ok=True); i_, n_ = (int(v) for v in part.split("/")) if part else (0, 1)
        T = [round(a + step * i, 3) for a, b in spans for i in range(int(round((b - a) / step)) + 1)]; F = {t: os.path.join(D, f"t{t:07.3f}.json") for t in T}
        for t in T[i_::n_]:
            if os.path.exists(F[t]): continue
            s.cam.data.shift_x = s.cam.data.shift_y = 0; pose(t); bpy.context.view_layer.update(); json.dump(s.boxes(), open(F[t], "w"))
        s.cam.data.shift_x = s.cam.data.shift_y = 0
        if part: return
        s.curve = []      # [(時刻の列, [引く, 横, 縦] の列)]
        for a, b in spans:
            ts = [t for t in T if a - 1e-6 <= t <= b + 1e-6]; B = [json.load(open(F[t])) for t in ts]; R = np.array([s.solve([x], **{**opt, "must": opt["must"](t) if callable(opt.get("must")) else opt.get("must")}) for t, x in zip(ts, B)]); n = len(ts); kk = R[:, 0].copy(); w = max(1, int(round(.4 / step)))
            kk = np.array([kk[max(0, i - w):i + w + 1].min() for i in range(n)]); R = np.column_stack([kk, R[:, 1:]]); g = np.exp(-.5 * (np.arange(-3 * w, 3 * w + 1) / w) ** 2); g /= g.sum(); P = np.pad(R, ((3 * w, 3 * w), (0, 0)), mode="edge"); R = np.column_stack([np.convolve(P[:, j], g, "valid") for j in range(3)]); s.curve.append((np.array(ts), R))
            for t, x, r in zip(ts, B, R):
                c0, c1 = s.cutlist(x), s.cutlist(x, *r)
                if c0 or c1: print(f"画角 {t:6.2f}秒 引く {r[0]:.2f} 横 {r[1]:+.2f} 縦 {r[2]:+.2f} ｜切れる人 前: {c0 or 'なし'} → 後: {c1 or 'なし'}", flush=True)

    def apply_track(s, t, fade=.5):
        k, dx, dy = 1.0, 0.0, 0.0
        for ts, R in s.curve:      # 区間の外へは、fade 秒でなめらかに元へ戻す
            if ts[0] - fade < t < ts[-1] + fade: q = max(0, min(1, 1 - max(ts[0] - t if ts[0] > .01 else 0, t - ts[-1]) / fade)); q = q * q * (3 - 2 * q); r = [np.interp(t, ts, R[:, j]) for j in range(3)]; k, dx, dy = 1 + (r[0] - 1) * q, r[1] * q, r[2] * q
        d = s.cam.data; d.lens *= k; _, _, sx, sy = s._f(); d.shift_x = -dx / sx; d.shift_y = dy / sy; bpy.context.view_layer.update()


def rect_of(*objs, on=lambda: True):
    """読ませる字・表の、4すみの場所を返す関数（texts に渡す）。隠れている時は数えない"""
    def f():
        o = [q for a in objs for q in [a] + list(a.children_recursive) if q.type in ("MESH", "FONT") and not q.hide_render]
        return [q.matrix_world @ Vector(c) for q in o for c in q.bound_box] if o and on() else None
    return f
