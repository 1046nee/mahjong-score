# -*- coding: utf-8 -*-
"""**震え・刻みが無いか**を、絵を描く前に、全部のコマ・全部の物の動きで調べる（2026-12-24。雀荘の本番の事故から）。
  1. 書き出しの命令に  --times times.json --yure 0/4 （1/4・2/4・3/4 も。同時に動かしてよい）を付ける → 絵は描かずに、毎コマの全部の物の画面の場所を yure_0.npz に残す
  2. python3.13 tools/b3d/yure.py <出力の場所> [コマ数/秒]      → 震え・刻みがあれば、場面・物・秒・ずれ（画面の幅1080として何px）を出す。1つも無ければ「なし ○」
見つけ方: 1コマごとの速さの変わり方（加速）が、続く2回で、ほぼ反対の向きに、どちらも大きい所＝1コマだけ飛んで戻る動き。
  1コマおきのずれ（震え）は毎コマ・コマの取りこぼし（刻み）は何コマかに1回、必ずこの形になる。手をふる・歩く・ぶつかって止まるなどの本当の動きは、30コマ/秒では、この形にならない
物の**真ん中**で見る（円柱の手足は、自分の軸で回っても見た目が変わらないので、角では見ない。手の向きは指、顔の向きは目鼻の真ん中に出る）。×にするのは「8コマの中で3回以上」か「1回で15pxより大きい」物
絵が無くても調べられるので、本番を描く前に必ず通す（docs/video-rules.md「確認」）"""
import glob, json, os, sys
import numpy as np
W, H = 1080, 1920
PX = 1.6                         # これより小さいゆれは、見えない
JUMP = 15.0                      # 1回だけでも、これより大きい飛びは「飛び」として出す（手がくるっと裏返る・物が瞬間移動する）。小さい1回だけの急な動き（足が床に着く・たたく）は、本当の動き。速い動きの山（前後のコマも大きく動いている）も数えない
BUTSURI = ("set", "rib", "yk", "cf", "meguru", "ochiru")      # 物理計算でぶつかり合う牌・ローラーの上を回るベルトのすじ・雪・紙吹雪・meguru_…＝滝・花びら・光の粒（下まで落ちたら、大きさ0で上へもどって、降り直す）・ochiru_…＝物理計算でなだれ落ちて、ぶつかり合う物は数えない。床の下（z -30 より下）は、出番のない物の置き場＝隠れている物と同じ
def kiroku(pose, T, out, part="0/1", cam=None, name=""):
    """3Dの側（Blender）: 秒の一覧 T の、part（続いたかたまり）の分を記録する。pose(t)＝形を作って、場面の名前を返す"""
    import bpy, time
    i, m = (int(v) for v in part.split("/")); n = len(T); a, b = n * i // m, min(n, n * (i + 1) // m + 4); T = T[a:b]; sc = bpy.context.scene; cam = cam or sc.camera; ob = [o for o in bpy.data.objects if o.type in ("MESH", "FONT", "CURVE", "SURFACE", "META")]; t0 = time.time()
    P = np.full((len(T), len(ob), 1, 2), np.nan, np.float32); C = np.zeros((len(T), 8), np.float32); NM = []
    def root(o):
        while o.parent: o = o.parent
        return o.name
    for f, t in enumerate(T):
        NM.append(str(pose(t))); bpy.context.view_layer.update(); V = np.array(cam.matrix_world.normalized().inverted()); fr = [-(v / v.z) for v in cam.data.view_frame(scene=sc)[:3]]; x0, x1, y0, y1 = fr[2].x, fr[1].x, fr[1].y, fr[0].y; C[f] = (*cam.matrix_world.translation, *(cam.matrix_world.to_3x3() @ __import__("mathutils").Vector((0, 0, -1))), cam.data.lens, 0)
        ix = [k for k, o in enumerate(ob) if not o.hide_render and o.visible_camera]
        if not ix: continue
        M = np.array([ob[k].matrix_world for k in ix]); BB = np.array([[c[:] for c in ob[k].bound_box] for k in ix]); L = BB.mean(1)[:, None]; w = np.einsum("nij,nkj->nki", M[:, :3, :3], L) + M[:, None, :3, 3]; c0 = w; c = w @ V[:3, :3].T + V[:3, 3]; z = -c[..., 2]; ok = z > .03
        with np.errstate(all="ignore"): x = (c[..., 0] / z - x0) / (x1 - x0); y = (c[..., 1] / z - y0) / (y1 - y0)
        q = np.stack([x * W, (1 - y) * H], -1); q[~ok] = np.nan; q[c0[..., 2] < -30] = np.nan; P[f, ix] = q
        if f % 100 == 0: print("記録", f, "/", len(T), round(time.time() - t0), "秒", flush=True)
    np.savez_compressed(os.path.join(out, f"yure_{i}.npz"), P=P, C=C, T=np.array(T), N=np.array([o.name for o in ob]), R=np.array([root(o) for o in ob]), S=np.array(NM), G=np.array(__import__("koma").SIG)); print(f"記録 {len(T)}コマ・{len(ob)}物・{time.time() - t0:.0f}秒", flush=True)
def cuts(C, S):
    """場面の切れ目（次のコマとつながらない所）: 場面の名前が変わる・カメラが飛ぶ"""
    d = np.linalg.norm(np.diff(C[:, :3], axis=0), axis=1); a = np.degrees(np.arccos(np.clip((C[1:, 3:6] * C[:-1, 3:6]).sum(1), -1, 1))); return (S[1:] != S[:-1]) | (d > .25) | (a > 7) | (np.abs(np.diff(C[:, 6])) > 3)
def kick(P, cut, px=PX):
    """[(コマ, 物, ずれpx), …]　P[コマ,物,点,2]"""
    d = np.diff(P, axis=0); d[cut] = np.nan; a = np.diff(d, axis=0); a0, a1 = a[:-1], a[1:]; n0, n1 = np.linalg.norm(a0, axis=-1), np.linalg.norm(a1, axis=-1)
    with np.errstate(all="ignore"): cs = (a0 * a1).sum(-1) / (n0 * n1); m = np.minimum(n0, n1)
    p = P[1:-2]; on = (p[..., 0] > -40) & (p[..., 0] < W + 40) & (p[..., 1] > -40) & (p[..., 1] < H + 40); m = np.where((cs < -.75) & on, m, 0); m = np.nan_to_num(m).max(2); return m      # m[f] は、コマ f+1 と f+2 のあいだの飛び
def shiraberu(out, fps=30, px=PX, show=40):
    import koma; bad = {}; tot = 0; L = sorted(glob.glob(os.path.join(out, "yure_[0-9]*.npz"))); assert L, "記録が無い（--yure 0/4 など を先に）"
    for fp in L:
        z = np.load(fp, allow_pickle=False); P, C, T, N, R, S = (z[k] for k in "PCTNRS"); assert str(z["G"]) == koma.SIG, "記録したあとで、プログラムが変わった（--yure をやり直す）"; m = kick(P[:, :, :1], cuts(C, S), px); tot += len(T); st = np.nan_to_num(np.linalg.norm(np.diff(P[:, :, 0], axis=0), axis=-1)); n_ = len(m); side = np.maximum(st[:n_], st[2:2 + n_]); on = (m > px) & (m > .5 * side); w = np.lib.stride_tricks.sliding_window_view(np.pad(on, ((0, 7), (0, 0))), 8, 0).sum(-1); near = np.zeros_like(on); [near.__setitem__(slice(q, None), near[q:] | (w >= 3)[:len(w) - q]) for q in range(8)]; m = np.where(on & near | ((m > JUMP) & (st[1:1 + n_] > 2.5 * side + 6)), m, 0); m[:, [str(n).startswith(BUTSURI) for n in N]] = 0
        for f, o in zip(*np.nonzero(m > px)): b = bad.setdefault((str(S[f + 2]), str(R[o])), {}); t = round(float(T[f + 2]), 3); b[t] = max(b.get(t, (0, ""))[0], float(m[f, o])), str(N[o])
    print(f"震え・刻み: {tot}コマを調べた", "→ なし ○" if not bad else f"→ {len(bad)}か所 ×")
    for (s, r), b in sorted(bad.items(), key=lambda x: -len(x[1]) * max(v[0] for v in x[1].values()))[:show]:
        w = max(b.values()); print(f"  × 場面 {s}・{r}（{w[1]} など）{len(b)}コマ・最大 {w[0]:.1f}px  秒 {sorted(b)[:6]}")
    koma.mark(out, "yure", not bad, n=len(bad), frames=tot); return bad
if __name__ == "__main__": sys.exit(1 if shiraberu(sys.argv[1]) else 0)
