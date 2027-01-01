# -*- coding: utf-8 -*-
"""時代ごとの8人（髪・顔・体の色）。0〜3＝主役の卓の4人・4と5＝お店の人・6と7＝ほかのお客さん。服の形（着物・前かけ・ぼうしなど）は jansohen_fuku.py"""
KAO = {
    # 1920〜30年代: スーツの会社員・モガ・学生・着物の作家・女給さん・店主・モボ・モガ
    "1924": '''[P_(["#3B4658"] * 2, ("slick", "#1E1814"), "pachi", collar="#F4F0E4", glasses="#3A2A1C"), P_(["#B8433F"] * 2, ("short_bob", "#17120F"), "matsuge", True, collar="#F6E6C8"), P_(["#23262E"] * 2, ("short", "#15110E"), "pachi", collar="#23262E"), P_(["#5A6A4A"] * 2, ("center", "#2A211B"), "hoso", collar="#EFE7D4"),
                P_(["#7A4E8C"] * 2, ("bun_pony", "#1A1411"), "nikkori", True, collar="#F4EEDC"), P_(["#6B4A32"] * 2, ("side_part", "#6A625A"), "nikkori", collar="#F4F0E4"), P_(["#C9A35A"] * 2, ("slick", "#33251B"), "tare", collar="#FFFFFF"), P_(["#2F7F86"] * 2, ("bob", "#2A1B14"), "matsuge", True, collar="#F4EEDC")]''',
    # 1950〜70年代: ワイシャツの会社員・パーマ・長い髪・はではでなえり・おかみさん・ちょうネクタイ・作業服の人・学生
    "1978": '''[P_(["#F1EEE6"] * 2, ("side_part", "#1E1814"), "pachi", collar="#F1EEE6", glasses="#1E1A18"), P_(["#E07A2A"] * 2, ("perm", "#3A2418"), "nikkori", collar="#F6D77A"), P_(["#3F7DB8"] * 2, ("medium", "#2A1D15"), "tare", collar="#F4F0E4"), P_(["#C4383A"] * 2, ("long_wavy", "#5A3420"), "matsuge", True, collar="#F4E2C0"),
                P_(["#4E8C6A"] * 2, ("perm", "#2A211D"), "nikkori", True, collar="#F4F0E4"), P_(["#F4F2EC"] * 2, ("slick", "#17120F"), "pachi", collar="#F4F2EC"), P_(["#5E7C9C"] * 2, ("kakugari2", "#1E1814"), "pachi", collar="#5E7C9C"), P_(["#7C8C3E"] * 2, ("center", "#2F2018"), "hoso", collar="#F0E8D0")]''',
    # 今: いつもの4人・店の人2人・ほかのお客さん
    "ima": '''[P_(["#177083"] * 2, ("short_messy", "#3A2A20"), "pachi"), P_(["#D9A72E"] * 2, ("bob", "#5A3A26"), "matsuge", True), P_(["#8A5AA8"] * 2, ("mush", "#1E1A18"), "tare", glasses="#2A2A2A"), P_(["#4E9A5A"] * 2, ("wavy", "#6B4226"), "pachi"),
                P_(["#F2F0EA"] * 2, ("ponytail", "#3A261B"), "matsuge", True, collar="#F2F0EA"), P_(["#F2F0EA"] * 2, ("two_block", "#1E1814"), "nikkori", collar="#F2F0EA"), P_(["#5F86B8"] * 2, ("short", "#2A1F18"), "pachi"), P_(["#D98A98"] * 2, ("long_side", "#4A2E20"), "matsuge", True)]''',
    # 麻雀教室: 女の子・男の子・おじいちゃん・女の子・先生・店の人・男の子・お母さん
    "kodomo": '''[P_(["#F6C63C"] * 2, ("twintail", "#3A2419"), "pachi", True, collar="#F6C63C"), P_(["#3E8FD0"] * 2, ("short_messy", "#1E1612"), "pachi", collar="#FFFFFF"), P_(["#8A7A5E"] * 2, ("side_part", "#D9D6CE"), "nikkori", collar="#EFE8D8", glasses="#7A5A34"), P_(["#F08FA8"] * 2, ("donut", "#4A2C1C"), "matsuge", True, collar="#FFFFFF"),
                P_(["#F2F0EA"] * 2, ("ponytail", "#3A261B"), "matsuge", True, collar="#F2F0EA", glasses="#C0392B"), P_(["#F2F0EA"] * 2, ("two_block", "#1E1814"), "nikkori", collar="#F2F0EA"), P_(["#5CB85C"] * 2, ("mush", "#2A1B14"), "pachi", collar="#FFFFFF"), P_(["#C98AA0"] * 2, ("long_side", "#4A2E20"), "nikkori", True)]''',
}
KAO["ie"] = KAO["ima"]      # 5つの店の通り（人は、写した形だけを使う）
