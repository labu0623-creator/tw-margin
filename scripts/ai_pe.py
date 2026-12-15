#!/usr/bin/env python3
"""AI 產業股：以 1–11 月營收與前三季獲利估算今年 EPS，配合收盤價計算本益比。

輸出 data/ai_pe.json。只用標準函式庫，沿用 update.py 的 http_get。
"""
import datetime as dt
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import update as u  # noqa: E402

OUT = os.path.join(u.DATA, "ai_pe.json")

# 代號: (領域, 題材)
AI = {
    # AI 伺服器／系統組裝
    "2317": ("AI 伺服器組裝", "GB 系列機櫃、全球最大 ODM"),
    "2382": ("AI 伺服器組裝", "雲端伺服器 ODM、GB200/GB300 機櫃"),
    "3231": ("AI 伺服器組裝", "AI 伺服器主板與 GPU 模組"),
    "6669": ("AI 伺服器組裝", "雲端資料中心伺服器、ASIC 伺服器"),
    "2356": ("AI 伺服器組裝", "伺服器 ODM、L10/L11 機櫃"),
    "2376": ("AI 伺服器／板卡", "AI 伺服器、顯示卡"),
    "2377": ("AI 伺服器／板卡", "AI PC、伺服器、顯示卡"),
    "3706": ("AI 伺服器組裝", "伺服器 ODM"),
    "2324": ("AI 伺服器組裝", "AI 伺服器、筆電 ODM"),
    "4938": ("AI 伺服器組裝", "AI 伺服器、電子代工"),
    "2357": ("AI 伺服器／板卡", "AI 伺服器、AI PC"),
    "2353": ("AI PC", "AI PC 品牌"),
    "2395": ("邊緣 AI", "工業電腦、邊緣 AI 平台"),
    "6414": ("邊緣 AI", "工業電腦、資料中心"),
    # 機殼、滑軌
    "8210": ("伺服器機殼", "伺服器機殼、機櫃"),
    "2059": ("伺服器滑軌", "伺服器滑軌、AI 機櫃"),
    "3013": ("伺服器機殼", "伺服器機殼、機櫃"),
    "3693": ("伺服器機殼", "伺服器機殼、儲存伺服器"),
    "6117": ("伺服器機殼", "伺服器機殼"),
    # 散熱
    "3017": ("散熱", "水冷板、3D VC、液冷"),
    "3324": ("散熱", "水冷板、液冷模組"),
    "3653": ("散熱", "均熱片、液冷"),
    "2421": ("散熱", "伺服器風扇、液冷"),
    "6230": ("散熱", "散熱模組、液冷"),
    "3338": ("散熱", "散熱模組"),
    "8996": ("散熱", "液冷 CDU、熱交換器"),
    # 電源與電力
    "2308": ("電源", "AI 伺服器電源、HVDC、液冷"),
    "2301": ("電源", "伺服器電源、BBU"),
    "6412": ("電源", "伺服器電源"),
    "3015": ("電源", "伺服器電源"),
    "6282": ("電源", "伺服器電源"),
    "1503": ("重電／電力", "電力設備、資料中心用電"),
    "1519": ("重電／電力", "變壓器、資料中心用電"),
    "1513": ("重電／電力", "電力設備、GIS"),
    "1514": ("重電／電力", "電力設備"),
    "1504": ("重電／電力", "馬達、電力設備"),
    "1609": ("重電／電力", "電線電纜"),
    # PCB、CCL、材料
    "2383": ("PCB 材料", "高階 CCL（銅箔基板）"),
    "6274": ("PCB 材料", "高速 CCL"),
    "6213": ("PCB 材料", "CCL"),
    "8358": ("PCB 材料", "高階銅箔"),
    "1815": ("PCB 材料", "玻纖布"),
    "2368": ("PCB", "伺服器、交換器高層板"),
    "3037": ("PCB／載板", "ABF 載板"),
    "8046": ("PCB／載板", "ABF 載板"),
    "3189": ("PCB／載板", "ABF／BT 載板"),
    "4958": ("PCB", "PCB、載板"),
    "2313": ("PCB", "HDI、伺服器板"),
    "3044": ("PCB", "伺服器板"),
    "5469": ("PCB", "PCB"),
    "6191": ("PCB", "伺服器板"),
    "2367": ("PCB", "PCB"),
    "5439": ("PCB", "伺服器板"),
    # 連接器、線材
    "3533": ("連接器", "CPU／GPU Socket、高速連接器"),
    "6197": ("連接器", "伺服器線材、連接器"),
    "3665": ("連接器", "高速線束、AI 機櫃線材"),
    "2392": ("連接器", "連接器、線材"),
    "3605": ("連接器", "連接器"),
    "6205": ("連接器", "高速傳輸線"),
    "3023": ("連接器", "線束、連接器"),
    "8103": ("連接器", "連接器"),
    # 晶圓代工、記憶體
    "2330": ("晶圓代工", "先進製程、CoWoS 先進封裝"),
    "2303": ("晶圓代工", "成熟製程、先進封裝中介層"),
    "5347": ("晶圓代工", "成熟製程"),
    "6770": ("晶圓代工", "記憶體代工、中介層"),
    "2344": ("記憶體", "DRAM、NOR Flash"),
    "2408": ("記憶體", "DRAM"),
    "2337": ("記憶體", "NOR Flash"),
    "8299": ("記憶體", "NAND 控制 IC、企業級 SSD"),
    "3260": ("記憶體", "記憶體模組"),
    "4967": ("記憶體", "記憶體模組"),
    "3006": ("記憶體", "利基型 DRAM"),
    "6531": ("記憶體", "客製化記憶體（VHM）"),
    # IC 設計
    "2454": ("IC 設計", "ASIC、AI 手機晶片"),
    "3661": ("IC 設計", "AI ASIC 設計服務"),
    "3443": ("IC 設計", "AI ASIC 設計服務"),
    "3035": ("IC 設計", "ASIC 設計服務"),
    "6643": ("IC 設計", "矽智財（IP）"),
    "3529": ("IC 設計", "矽智財（IP）"),
    "6533": ("IC 設計", "RISC-V 處理器 IP"),
    "5274": ("IC 設計", "伺服器 BMC 晶片"),
    "2379": ("IC 設計", "網通晶片、AI PC"),
    "5269": ("IC 設計", "高速傳輸 IC"),
    "4966": ("IC 設計", "高速傳輸 IC"),
    "6415": ("IC 設計", "電源管理 IC"),
    "3034": ("IC 設計", "驅動 IC、AI 應用"),
    "4919": ("IC 設計", "微控制器"),
    "6526": ("IC 設計", "網通晶片"),
    "3014": ("IC 設計", "嵌入式控制器"),
    # 矽晶圓
    "6488": ("矽晶圓", "矽晶圓"),
    "5483": ("矽晶圓", "矽晶圓、功率元件"),
    "6182": ("矽晶圓", "矽晶圓"),
    "3532": ("矽晶圓", "矽晶圓"),
    # 封測、測試介面
    "3711": ("封裝測試", "先進封裝、AI 晶片封測"),
    "2449": ("封裝測試", "AI 晶片測試"),
    "6239": ("封裝測試", "記憶體封測、面板級封裝"),
    "6147": ("封裝測試", "凸塊、覆晶封裝"),
    "3264": ("封裝測試", "晶圓測試"),
    "6257": ("封裝測試", "晶片測試"),
    "8150": ("封裝測試", "記憶體、驅動 IC 封測"),
    "3374": ("封裝測試", "晶圓級封裝"),
    "6510": ("測試介面", "探針卡、測試板"),
    "6223": ("測試介面", "探針卡、AI 晶片測試"),
    "6515": ("測試介面", "測試座、AI 晶片測試"),
    "7769": ("測試介面", "測試分類機"),
    "3680": ("半導體材料", "光罩盒、晶圓載具"),
    # 設備與廠務
    "3131": ("半導體設備", "CoWoS 濕製程設備"),
    "3583": ("半導體設備", "CoWoS 濕製程、再生晶圓"),
    "6187": ("半導體設備", "CoWoS 點膠、AOI"),
    "2467": ("半導體設備", "先進封裝烘烤設備"),
    "6640": ("半導體設備", "先進封裝挑揀設備"),
    "3413": ("半導體設備", "半導體設備零組件"),
    "5536": ("廠務工程", "無塵室、機電工程"),
    "6196": ("廠務工程", "廠務工程、設備"),
    "2404": ("廠務工程", "無塵室"),
    "6139": ("廠務工程", "無塵室"),
    "3402": ("廠務工程", "特殊氣體供應系統"),
    "8027": ("半導體設備", "雷射設備"),
    "6664": ("半導體設備", "載板設備"),
    "1560": ("半導體材料", "鑽石碟"),
    "3010": ("半導體材料", "材料通路"),
    "6830": ("材料分析", "材料分析、失效分析"),
    "3587": ("材料分析", "材料分析、失效分析"),
    "2360": ("測試設備", "電源與半導體測試設備"),
    "3030": ("測試設備", "AOI 檢測、伺服器測試"),
    # 光通訊、網通
    "3363": ("光通訊", "CPO、光纖連接"),
    "4979": ("光通訊", "光收發模組"),
    "3081": ("光通訊", "雷射磊晶"),
    "4977": ("光通訊", "光收發元件"),
    "3450": ("光通訊", "光收發元件"),
    "6442": ("光通訊", "光纖跳線、光通訊元件"),
    "4908": ("光通訊", "光收發模組"),
    "3163": ("光通訊", "光通訊元件"),
    "2455": ("光通訊", "化合物半導體磊晶"),
    "8086": ("光通訊", "化合物半導體代工"),
    "3105": ("光通訊", "化合物半導體代工、光電"),
    "6451": ("光通訊", "SiP 模組、CPO"),
    "2345": ("網通", "AI 資料中心交換器"),
    "6285": ("網通", "網通設備"),
    "3596": ("網通", "網通設備"),
    "5388": ("網通", "網通設備"),
    # 被動元件、通路
    "2327": ("被動元件", "MLCC、AI 伺服器用元件"),
    "2492": ("被動元件", "MLCC"),
    "3026": ("被動元件", "MLCC"),
    "2472": ("被動元件", "鋁質電容"),
    "6173": ("被動元件", "MLCC"),
    "6284": ("被動元件", "保護元件"),
    "3036": ("電子通路", "半導體通路"),
    "2347": ("電子通路", "電子通路"),
    "3702": ("電子通路", "半導體通路"),
    # AI 機器人
    "2049": ("AI 機器人", "線性滑軌、機器人"),
    "4576": ("AI 機器人", "精密運動控制"),
    "6215": ("AI 機器人", "機器人自動化"),
}


def k(row, *subs):
    for key in row:
        if all(s in key for s in subs):
            return row[key]
    return None


def main():
    today = dt.datetime.now(u.TZ).date()
    tw_rev = u.http_get("https://openapi.twse.com.tw/v1/opendata/t187ap05_L") or []
    tw_is = u.http_get("https://openapi.twse.com.tw/v1/opendata/t187ap06_L_ci") or []
    otc_rev = u.http_get("https://www.tpex.org.tw/openapi/v1/mopsfin_t187ap05_O") or []
    otc_is = u.http_get("https://www.tpex.org.tw/openapi/v1/mopsfin_t187ap06_O_ci") or []
    print("筆數", len(tw_rev), len(tw_is), len(otc_rev), len(otc_is))
    if tw_rev:
        print("上市營收欄位", list(tw_rev[0].keys()))
    if tw_is:
        print("上市損益欄位", list(tw_is[0].keys())[:8])

    rev = {}
    for r in tw_rev + otc_rev:
        code = str(k(r, "公司代號") or "").strip()
        rev[code] = {"name": str(k(r, "公司名稱") or "").strip(), "ym": str(k(r, "資料年月") or ""),
                     "cum": u.num(k(r, "累計", "當月累計")), "yoy": u.num(k(r, "累計", "前期比較")),
                     "ind": str(k(r, "產業別") or "")}
    inc = {}
    for r in tw_is + otc_is:
        code = str(k(r, "公司代號") or k(r, "SecuritiesCompanyCode") or "").strip()
        inc[code] = {"year": str(k(r, "年度") or k(r, "Year") or ""), "season": str(k(r, "季別") or k(r, "Season") or ""),
                     "rev": u.num(k(r, "營業收入")), "eps": u.num(k(r, "基本每股盈餘")),
                     "op": u.num(k(r, "營業利益")), "pretax": u.num(k(r, "稅前淨利")),
                     "ni": u.num(k(r, "歸屬於母公司業主")) if k(r, "淨利", "歸屬於母公司業主") is None else u.num(k(r, "淨利", "歸屬於母公司業主"))}

    # 前一個交易日收盤
    d = today - dt.timedelta(days=1)
    px, pdate = {}, None
    for _ in range(7):
        if d.weekday() < 5:
            tq = u.twse_quotes(d)
            oq = u.tpex_quotes(d)
            if tq and oq:
                px = {c: v[0] for c, v in tq["px"].items()}
                px.update({c: v[0] for c, v in oq["px"].items() if c not in px or not px[c]})
                pdate = u.ymd(d)
                break
        d -= dt.timedelta(days=1)
    print("收盤日", pdate)

    rows, skipped = [], []
    for code, (field, theme) in AI.items():
        rv, ic, p = rev.get(code), inc.get(code), px.get(code)
        why = None
        if not rv or not rv["cum"]:
            why = "無月營收"
        elif not ic or not ic["rev"] or ic["eps"] is None:
            why = "無財報"
        elif ic["season"] != "3":
            why = f"財報為第 {ic['season']} 季"
        elif not p:
            why = "無收盤價"
        if why:
            skipped.append([code, rv["name"] if rv else "", why])
            continue
        months = int(rv["ym"][-2:]) if rv["ym"] else 11
        rev_fy = rv["cum"] * 12 / months
        eps_fy = ic["eps"] * rev_fy / ic["rev"]
        row = {"code": code, "name": rv["name"], "mkt": "上市" if code in {str(k(r, "公司代號")).strip() for r in tw_rev[:0]} else None,
               "field": field, "theme": theme, "close": p, "cumRev": rv["cum"], "months": months, "revYoY": rv["yoy"],
               "q3Rev": ic["rev"], "q3Eps": ic["eps"], "epsEst": round(eps_fy, 2),
               "pe": round(p / eps_fy, 1) if eps_fy > 0 else None,
               "nonOpShare": round((ic["pretax"] - ic["op"]) / ic["pretax"] * 100, 1)
               if ic.get("pretax") and ic.get("op") is not None and ic["pretax"] > 0 else None}
        rows.append(row)
    tw_codes = {str(k(r, "公司代號") or "").strip() for r in tw_rev}
    for r in rows:
        r["mkt"] = "上市" if r["code"] in tw_codes else "上櫃"
    pos = sorted([r for r in rows if r["pe"]], key=lambda r: r["pe"])
    neg = [r for r in rows if not r["pe"]]
    out = {"updated": dt.datetime.now(u.TZ).isoformat(timespec="minutes"), "priceDate": pdate,
           "revMonth": max((v["ym"] for v in rev.values() if v["ym"]), default=None),
           "ranked": pos, "lossOrZero": neg, "skipped": skipped}
    u.save(OUT, out)
    print(f"完成：{len(pos)} 檔有本益比、{len(neg)} 檔虧損、{len(skipped)} 檔略過")
    for s in skipped:
        print("  略過", s)


if __name__ == "__main__":
    main()
