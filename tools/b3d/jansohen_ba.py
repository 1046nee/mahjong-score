# -*- coding: utf-8 -*-
"""「雀荘の、変遷100年」を描く入口。時代ごとに、人の顔ぶれ（髪・服）を替えて、shinkah3d.py の部屋・卓・体の動きを使う。共通のファイルは書き替えずに、読む時だけ直す
  JC=1924|1978|ima|kodomo <bpyの入ったpython> jansohen_ba.py --frames 場面@.5 …（ほかの引数は shinkah3d.py と同じ）
場面: jansohen_mise.py（店）・jansohen_fuku.py（時代の服）・jansohen_ma.py（地図と町）・jansohen_hito.py（場面）"""
import os, sys
JC = os.environ.get("JC", "ima")
if "_SHINKAH" not in globals():
    _d = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _d); _src = open(os.path.join(_d, "scene.py"), encoding="utf-8").read(); _a = 'SCENE + "3d.py"'; assert _a in _src
    sys.argv += ["--scene", "hitob", "--video", "jansohen"]; _g = {"__name__": "__main__", "__file__": os.path.join(_d, "scene.py"), "_SHINKAH": 1}
    exec(compile(_src.replace(_a, '"jansohen_ba.py"'), "scene.py", "exec"), _g); sys.exit(0)
_D = os.path.dirname(os.path.abspath(__file__)); yomu_ = lambda f: open(os.path.join(_D, f), encoding="utf-8").read()
exec(compile(yomu_("jansohen_kao.py"), "jansohen_kao.py", "exec"))      # KAO＝時代ごとの8人
_s0 = yomu_("shinkah3d.py")
def kae(s, a, b, n=1): assert s.count(a) == n, (a[:60], s.count(a)); return s.replace(a, b)
_s0 = kae(_s0, 'exec(compile(_h[:_i], "hitob3d.py", "exec"))', 'exec(compile(kae(_h[:_i].replace("FOLK[:4] = eval(YONIN)", "FOLK[:8] = eval(YONIN)"), "YONIN = \'\'\'", "YONIN = KAO[JC]; _Y = \'\'\'"), "hitob3d.py", "exec"))')
_s0 = kae(_s0, 'tateru("ie", heya_ie, "#5A4632", .16); tateru("70", lambda: heya_mise("70"), "#5A4430", .14); tateru("94", lambda: heya_mise("94"), "#8A8F92", .20); tateru("00", lambda: heya_mise("00"), "#8A857C", .18)', 'exec(compile(yomu_("jansohen_mise.py"), "jansohen_mise.py", "exec")); exec(compile(yomu_("jansohen_fuku.py"), "jansohen_fuku.py", "exec")); exec(compile(yomu_("jansohen_soto.py"), "jansohen_soto.py", "exec"))')
exec(compile(_s0, "shinkah3d.py", "exec"))
