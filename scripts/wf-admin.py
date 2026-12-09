"""Row 5 of the wireframe: the back office (admin panel), drawn as lo-fi desktop wireframes.

The admin is already built (../website/src/app/admin), so every screen here is a redrawing of the real one, with numbered notes.
This script writes the HTML between <!-- admin-wf:start --> and <!-- admin-wf:end --> in src/wireframe.html (it is safe to re-run)
and adds the translations to i18n/th.json and i18n/zh-Hant.json (existing translations are never overwritten).
Every visible string is written as T("English", "ไทย", "繁中"); keep the English text in its own element so build.py can translate it.

usage (from prototype/):   python3 scripts/wf-admin.py && npm run build:html
add a screen: write a function that calls screen(...), append it to SCREENS.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TR = {}


def T(en, th, zh):
    TR[en] = (th, zh)
    return en


# ---------- small drawing helpers (inline styles, same look as rows 1-4) ----------
MONO = "font:500 10px/1.5 'IBM Plex Mono',monospace;color:#777;letter-spacing:.06em;text-transform:uppercase"
BLUE = "background:#2F5BEA;color:#fff"
PLUS = '<span style="margin-right:4px">+</span> '  # own element, so the word after it matches its translation


def mark(n, html, pos="top:-8px;right:-8px"):
    """wrap an element and pin a blue number badge to its corner"""
    return f'<div style="position:relative">{html}<b style="position:absolute;{pos};z-index:4;width:18px;height:18px;border-radius:9px;{BLUE};font:600 10px/18px \'IBM Plex Sans\',sans-serif;text-align:center;letter-spacing:0">{n}</b></div>'


def bar(w=80, h=9):
    return f'<i style="display:block;width:{w}px;max-width:100%;height:{h}px;border-radius:3px;background:#dcdcdc"></i>'


def txt(s, size=12, color="#333", bold=False, extra=""):
    return f'<span style="font-size:{size}px;color:{color};{"font-weight:600;" if bold else ""}{extra}">{s}</span>'


def btn(s, dark=False, danger=False, small=False):
    if dark:
        st = "background:#111;color:#fff;border:1px solid #111"
    elif danger:
        st = "background:#fde7e5;color:#b42318;border:1px solid #fde7e5"
    else:
        st = "background:#fff;color:#111;border:1px solid #bbb"
    return f'<span style="display:inline-flex;align-items:center;justify-content:center;height:{26 if small else 30}px;padding:0 12px;border-radius:7px;font-size:12px;font-weight:500;white-space:nowrap;{st}">{s}</span>'


def chip(s, dark=False):
    st = "background:#111;color:#fff;border:1px solid #111" if dark else "background:#fff;color:#444;border:1px solid #ccc"
    return f'<span style="display:inline-block;padding:1px 8px;border-radius:9px;font-size:10px;font-weight:600;white-space:nowrap;{st}">{s}</span>'


def toggle(on=True):
    knob = "right:2px;background:#fff" if on else "left:2px;background:#fff"
    return f'<i style="position:relative;display:inline-block;flex:none;width:30px;height:17px;border-radius:9px;background:{"#111" if on else "#bbb"}"><i style="position:absolute;top:2px;{knob};width:13px;height:13px;border-radius:7px"></i></i>'


def field(label, value=None, w="100%", h=30, hint=None, area=False):
    lab = f'<div style="font-size:11px;font-weight:600;color:#222;margin-bottom:4px">{label}</div>' if label else ""
    inner = f'<span style="font-size:12px;color:#555">{value}</span>' if value else ""
    box = f'<div style="width:{w};height:{h}px;border:1px solid #c4c4c4;border-radius:6px;background:#fff;display:flex;align-items:{"flex-start" if area else "center"};padding:{"8px" if area else "0"} 10px;box-sizing:border-box">{inner}</div>'
    hn = f'<div style="font-size:10px;color:#888;margin-top:3px">{hint}</div>' if hint else ""
    return f'<div style="margin-bottom:10px">{lab}{box}{hn}</div>'


def select(label, value, w="100%"):
    lab = f'<div style="font-size:11px;font-weight:600;color:#222;margin-bottom:4px">{label}</div>' if label else ""
    return f'<div style="margin-bottom:10px">{lab}<div style="width:{w};height:30px;border:1px solid #c4c4c4;border-radius:6px;background:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 10px;box-sizing:border-box;font-size:12px;color:#555"><span>{value}</span><span style="font-size:9px;color:#777">▼</span></div></div>'


def card(title, sub=None, body="", w=None, extra=""):
    st = f"width:{w};" if w else ""
    sb = f'<div style="font-size:11px;color:#777;margin:2px 0 10px;line-height:1.5">{sub}</div>' if sub else '<div style="height:8px"></div>'
    return f'<div style="{st}border:1px solid #d4d4d4;border-radius:10px;padding:14px 16px;background:#fff;box-sizing:border-box;{extra}"><div style="font-size:14px;font-weight:600">{title}</div>{sb}{body}</div>'


def kv(label, value):
    return f'<div style="display:flex;gap:12px;font-size:12px;padding:3px 0"><span style="flex:none;width:96px;color:#777">{label}</span><span style="color:#222">{value}</span></div>'


def tabs(items, active=0, counts=True):
    out = []
    for k, it in enumerate(items):
        on = k == active
        out.append(f'<span style="padding:6px 2px;font-size:12px;{"font-weight:600;border-bottom:2px solid #111;color:#111" if on else "color:#777"}">{it}</span>')
    return f'<div style="display:flex;gap:18px;margin:12px 0 12px">{"".join(out)}</div>'


def table(cols, rows, widths=None, aligns=None, first_bold=False):
    """cols: header strings. rows: list of rows; a cell is html or an int (grey bar of that width)"""
    n = len(cols)
    widths = widths or [1] * n
    tpl = " ".join(f"{w}fr" for w in widths)
    al = aligns or ["left"] * n

    def cell(c, k):
        v = bar(c) if isinstance(c, int) else c
        return f'<div style="display:flex;align-items:center;justify-content:{"flex-end" if al[k] == "right" else "flex-start"};font-size:12px;min-height:34px">{v}</div>'

    head = f'<div style="display:grid;grid-template-columns:{tpl};gap:12px;padding:8px 12px;border-bottom:1px solid #ddd;font-size:11px;font-weight:600;color:#222">' + "".join(f'<div style="text-align:{al[k]}">{c}</div>' for k, c in enumerate(cols)) + "</div>"
    body = "".join(f'<div style="display:grid;grid-template-columns:{tpl};gap:12px;padding:0 12px;border-bottom:1px solid #eee">' + "".join(cell(c, k) for k, c in enumerate(r)) + "</div>" for r in rows)
    return f'<div style="border:1px solid #d4d4d4;border-radius:10px;overflow:hidden;background:#fff">{head}{body}</div>'


def head(title, sub=None, right=""):
    sb = f'<div style="font-size:12px;color:#777;margin-top:3px">{sub}</div>' if sub else ""
    return f'<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:20px;margin-bottom:6px"><div><div style="font-size:20px;font-weight:700">{title}</div>{sb}</div><div style="display:flex;gap:8px;align-items:center">{right}</div></div>'


def thumb(s=34):
    return f'<i style="display:block;flex:none;width:{s}px;height:{s}px;border-radius:5px;background:#e8e8e8"></i>'


def grip():
    return '<span style="color:#999;font-size:12px;letter-spacing:-2px;margin-right:6px">⠿</span>'


# ---------- the admin shell ----------
NAV = [
    (T("Overview", "ภาพรวม", "總覽"), [("dashboard", T("Dashboard", "แดชบอร์ด", "儀表板"))]),
    (T("Sales", "การขาย", "銷售"), [("orders", T("Orders", "ออเดอร์", "訂單")), ("members", T("Members", "สมาชิก", "會員")), ("coupons", T("Coupons", "คูปอง", "優惠券")), ("addons", T("Add-on deals", "ดีลซื้อเพิ่ม", "加價購"))]),
    (T("Catalog", "แคตตาล็อก", "商品目錄"), [("products", T("Products", "สินค้า", "商品")), ("categories", T("Categories", "หมวดหมู่", "分類")), ("reviews", T("Reviews", "รีวิว", "評價")), ("notify", T("Notify me", "แจ้งเตือนเมื่อมีของ", "到貨通知"))]),
    (T("Content", "เนื้อหา", "內容"), [("home", T("Home page", "หน้าแรก", "首頁")), ("content", T("Announcement & menus", "ประกาศและเมนู", "公告與選單")), ("pages", T("Pages", "หน้าเนื้อหา", "頁面"))]),
    (T("Store", "ร้านค้า", "商店"), [("settings", T("Settings", "ตั้งค่า", "設定"))]),
]
NAME = {k: v for _, items in NAV for k, v in items}


def shell(active, crumb, body, min_h=640):
    side = ['<div style="display:flex;align-items:center;gap:8px;margin-bottom:18px"><i style="display:block;width:26px;height:26px;border-radius:7px;background:#111"></i><div><div style="font-size:12px;font-weight:700">9Lab</div><div style="font-size:10px;color:#777">' + T("Admin", "ผู้ดูแล", "管理") + "</div></div></div>"]
    for g, items in NAV:
        side.append(f'<div style="{MONO};margin:12px 0 4px">{g}</div>')
        for k, name in items:
            on = k == active
            side.append(f'<div style="padding:6px 8px;border-radius:6px;font-size:12px;{"background:#dedede;font-weight:600" if on else "color:#444"}">{name}</div>')
    side.append('<div style="flex:1"></div><div style="display:flex;align-items:center;gap:8px;font-size:11px;color:#666;padding-top:14px"><i style="display:block;width:22px;height:22px;border-radius:11px;background:#ddd"></i>admin@9lab.test</div>')
    parts = crumb if isinstance(crumb, list) else [crumb]
    trail = "".join(f'<span>›</span><span style="color:#222">{c}</span>' for c in parts)
    bc = f'<div style="height:38px;border-bottom:1px solid #e3e3e3;display:flex;align-items:center;gap:8px;padding:0 20px;font-size:11px;color:#888"><span>{T("Admin", "ผู้ดูแล", "管理")}</span>{trail}</div>'
    return (f'<div style="display:flex;width:1200px;min-height:{min_h}px;border:1px solid #c4c4c4;background:#fff;overflow:hidden">'
            f'<div style="flex:none;width:190px;background:#f3f3f3;border-right:1px solid #ddd;padding:16px 12px;display:flex;flex-direction:column;box-sizing:border-box">{"".join(side)}</div>'
            f'<div style="flex:1;min-width:0">{bc}<div style="padding:18px 22px 26px">{body}</div></div></div>')


def notes(intro, items):
    rows = "".join(
        f'<div style="display:flex;gap:8px;break-inside:avoid;margin-bottom:8px"><b style="flex:none;width:18px;height:18px;border-radius:9px;{BLUE};font-size:10px;font-weight:600;line-height:18px;text-align:center;margin-top:2px">{n}</b><span>{s}</span></div>'
        for n, s in enumerate(items, 1))
    return (f'<div style="width:1200px;box-sizing:border-box;background:#fff;border:1px solid #d4d4d4;padding:14px 16px;font-size:13px;line-height:1.55;color:#333">'
            f'<div style="margin-bottom:10px">{intro}</div><div style="column-count:2;column-gap:32px">{rows}</div></div>')


SCREENS = []


def screen(num, title, active, crumb, body, intro, items, min_h=640):
    sid = f"s5-{num.split('.')[1]}"
    SCREENS.append(
        f'<div id="{sid}" style="width:1200px;flex:none;display:flex;flex-direction:column;gap:14px">'
        f'<div style="display:flex;gap:10px;align-items:baseline"><b style="font-size:26px">{num}</b><span style="font-size:15px;color:#444">{title}</span></div>'
        f'{shell(active, crumb, body, min_h)}{notes(intro, items)}</div>')


def two(left, right, cols="1fr 340px"):
    return f'<div style="display:grid;grid-template-columns:{cols};gap:16px;align-items:start"><div>{left}</div><div>{right}</div></div>'


def stack(*parts, gap=14):
    return f'<div style="display:flex;flex-direction:column;gap:{gap}px">{"".join(parts)}</div>'


def search(ph):
    return f'<div style="width:240px;height:30px;border:1px solid #c4c4c4;border-radius:6px;display:flex;align-items:center;padding:0 10px;box-sizing:border-box;font-size:12px;color:#999">{ph}</div>'


def pager(n=None):
    n = n or T("Page 1 of 8", "หน้า 1 จาก 8", "第 1 頁，共 8 頁")
    return f'<div style="display:flex;justify-content:center;gap:14px;margin-top:14px;font-size:12px;color:#777"><span>{n}</span><b style="color:#111"><span>{T("Next", "ถัดไป", "下一頁")}</span> ›</b></div>'


# ===================== screens =====================
LAST30 = T("Last 30 days, compared with the 30 days before. Days follow Taipei time.", "30 วันล่าสุด เทียบกับ 30 วันก่อนหน้า วันนับตามเวลาไทเป", "最近 30 天，與前 30 天比較。日期以台北時間計算。")


def kpi(name, delta, sub=None):
    return card(f'<span style="font-size:12px;font-weight:400;color:#666">{name}</span>', None,
                f'<div style="display:flex;justify-content:space-between;align-items:center"><i style="display:block;width:70px;height:20px;border-radius:4px;background:#cfcfcf"></i>{delta}</div>' + (f'<div style="font-size:11px;color:#777;margin-top:10px">{sub}</div>' if sub else '<div style="height:30px;margin-top:8px;border-bottom:2px solid #e07a3a;opacity:.6"></div>'))


def s_dashboard():
    kp = ('<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:14px">'
          + kpi(T("Revenue", "รายได้", "營收"), chip("+0.0%")) + kpi(T("Orders", "ออเดอร์", "訂單"), chip("+0.0%"))
          + kpi(T("Average order value", "ยอดเฉลี่ยต่อออเดอร์", "平均訂單金額"), chip("+0.0%"), T("Previous period", "ช่วงก่อนหน้า", "前一期間"))
          + kpi(T("To ship now", "ต้องส่งตอนนี้", "待出貨"), chip(T("Overdue", "เกินกำหนด", "逾期")), T("Paid orders not shipped yet. The oldest has waited the longest.", "ออเดอร์ที่จ่ายแล้วแต่ยังไม่ส่ง อันที่รอนานที่สุดแสดงไว้", "已付款但尚未出貨的訂單，並標示等最久的一筆。")) + "</div>")
    ch = lambda t_, s_, h=130: card(t_, s_, f'<div style="height:{h}px;background:#f1f1f1;border-radius:6px;display:flex;align-items:center;justify-content:center;{MONO}">{T("CHART", "กราฟ", "圖表")}</div>')
    charts = (f'<div style="display:grid;grid-template-columns:2fr 1fr;gap:14px">{ch(T("Revenue over time", "รายได้ตามเวลา", "營收趨勢"), T("Daily sales; dashed line is the previous period", "ยอดขายรายวัน เส้นประคือช่วงก่อนหน้า", "每日銷售；虛線為前一期間"))}{ch(T("Order pipeline", "สถานะออเดอร์", "訂單流程"), T("Orders created in this period, by status", "ออเดอร์ที่สร้างในช่วงนี้ แยกตามสถานะ", "本期間建立的訂單，依狀態分類"))}</div>'
              f'<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px">{ch(T("Top products", "สินค้าขายดี", "熱銷商品"), T("Units sold, top 5", "จำนวนที่ขายได้ 5 อันดับแรก", "銷售數量前 5 名"), 90)}{ch(T("Payment & shipping", "การชำระเงินและการจัดส่ง", "付款與配送"), T("How paid orders were paid and sent", "ออเดอร์ที่จ่ายแล้วจ่ายและส่งอย่างไร", "已付款訂單的付款與配送方式"), 90)}{ch(T("New members", "สมาชิกใหม่", "新會員"), T("New in this period · total", "ใหม่ในช่วงนี้ · ทั้งหมด", "本期新增 · 總數"), 90)}</div>')
    recent = card(T("Recent orders", "ออเดอร์ล่าสุด", "最近訂單"), T("Latest 8, any status", "8 รายการล่าสุด ทุกสถานะ", "最新 8 筆，不限狀態"),
                  table([T("Order", "ออเดอร์", "訂單"), T("Recipient", "ผู้รับ", "收件人"), T("Status", "สถานะ", "狀態"), T("Total", "รวม", "合計")], [[60, 70, chip(T("Paid", "จ่ายแล้ว", "已付款"), True), 50]] * 3, [1, 1.2, 1, .8], ["left", "left", "left", "right"]))
    low = card(T("Low stock", "สต็อกต่ำ", "低庫存"), T("5 or fewer left", "เหลือ 5 ชิ้นหรือน้อยกว่า", "剩 5 件或更少"),
               "".join(f'<div style="display:flex;justify-content:space-between;align-items:center;padding:5px 0">{bar(110)}{chip(T("Sold out", "หมด", "售完"))}</div>' for _ in range(3)))
    bottom = f'<div style="display:grid;grid-template-columns:2fr 1fr;gap:14px">{mark(5, recent)}{mark(6, low)}</div>'
    rng = '<span style="display:flex;gap:6px">' + btn(T("7 days", "7 วัน", "7 天"), small=True) + btn(T("30 days", "30 วัน", "30 天"), dark=True, small=True) + btn(T("90 days", "90 วัน", "90 天"), small=True) + "</span>"
    alert = f'<div style="border:1px solid #e9b4ae;background:#fff5f4;color:#b42318;border-radius:8px;padding:10px 14px;font-size:12px"><b>{T("1 refund is waiting", "มีการคืนเงินรออยู่ 1 รายการ", "有 1 筆退款待處理")}</b><span> · </span><span>{T("Cancelled orders that were already paid. Send the money back, then mark each one done.", "ออเดอร์ที่ยกเลิกแต่จ่ายเงินแล้ว ให้โอนเงินคืน แล้วกดทำเครื่องหมายว่าเสร็จ", "已取消但已付款的訂單。請將款項退回，再逐筆標記完成。")}</span></div>'
    body = stack(head(T("Dashboard", "แดชบอร์ด", "儀表板"), LAST30, mark(1, rng)), mark(2, alert), mark(3, kp), mark(4, charts), bottom)
    screen("5.1", T("Dashboard", "แดชบอร์ด", "儀表板"), "dashboard", T("Dashboard", "แดชบอร์ด", "儀表板"), body,
           T("The first screen after sign-in: sales at a glance and what needs action today.", "หน้าแรกหลังเข้าสู่ระบบ: ภาพรวมยอดขายและสิ่งที่ต้องทำวันนี้", "登入後的第一個畫面：銷售概況與今天需要處理的事項。"),
           [T("Switch the period: 7, 30 or 90 days. Every figure is compared with the period of the same length before it.", "สลับช่วงเวลา 7, 30 หรือ 90 วัน ทุกตัวเลขเทียบกับช่วงก่อนหน้าที่ยาวเท่ากัน", "切換期間：7、30 或 90 天。所有數字都與前一段相同長度的期間比較。"),
            T("Red strip: a paid order was cancelled and the money still has to go back. It opens the refunds list.", "แถบสีแดง: มีออเดอร์ที่จ่ายแล้วถูกยกเลิก และต้องคืนเงิน กดเพื่อเปิดรายการคืนเงิน", "紅色提示：有已付款的訂單被取消，款項仍需退回。點擊可開啟退款清單。"),
            T("Four numbers: revenue, orders, average order value, and paid orders not shipped yet (marked Overdue when one waits too long).", "ตัวเลข 4 ตัว: รายได้ จำนวนออเดอร์ ยอดเฉลี่ยต่อออเดอร์ และออเดอร์ที่จ่ายแล้วแต่ยังไม่ส่ง (ขึ้น Overdue เมื่อรอนานเกินไป)", "四個數字：營收、訂單數、平均訂單金額，以及已付款未出貨的訂單（等待過久會標示逾期）。"),
            T("Charts: revenue over time, order pipeline by status, top 5 products, payment and shipping mix, new members, coupons claimed vs used.", "กราฟ: รายได้ตามเวลา สถานะออเดอร์ สินค้าขายดี 5 อันดับ สัดส่วนการชำระเงินและจัดส่ง สมาชิกใหม่ และคูปองที่รับเทียบกับที่ใช้", "圖表：營收趨勢、訂單流程、熱銷前 5 名、付款與配送比例、新會員、優惠券領取與使用。"),
            T("The latest 8 orders; click one to open it.", "ออเดอร์ล่าสุด 8 รายการ กดเพื่อเปิดดู", "最新 8 筆訂單，點擊即可開啟。"),
            T("Options with 5 or fewer left (Sold out at 0).", "ตัวเลือกที่เหลือ 5 ชิ้นหรือน้อยกว่า (หมดเมื่อเป็น 0)", "庫存 5 件或更少的選項（為 0 時顯示售完）。")],
           min_h=960)


def s_orders():
    st = [T("All", "ทั้งหมด", "全部"), T("To ship", "ต้องส่ง", "待出貨"), T("In transit", "กำลังจัดส่ง", "配送中"), T("Arrived", "ถึงร้านแล้ว", "已到店"), T("Picked up", "รับแล้ว", "已取貨"), T("Awaiting payment", "รอชำระเงิน", "待付款"), T("Cancelled", "ยกเลิก", "已取消"), T("Refunds needed", "ต้องคืนเงิน", "待退款"), T("Returns", "คืนสินค้า", "退貨")]
    rows = [[f'<span style="width:13px;height:13px;border:1px solid #888;border-radius:3px;display:block"></span>', 70, 70, 80, 60, 70, chip(T("Paid", "จ่ายแล้ว", "已付款"), True), 50] for _ in range(8)]
    tb = table(["", T("Order", "ออเดอร์", "訂單"), T("Date", "วันที่", "日期"), T("Recipient", "ผู้รับ", "收件人"), T("Shipping", "การจัดส่ง", "配送"), T("Payment", "การชำระเงิน", "付款"), T("Status", "สถานะ", "狀態"), T("Total", "รวม", "合計")], rows, [.3, 1.1, 1.2, 1.4, 1, 1, 1, .8], ["left"] * 7 + ["right"])
    bulk = f'<div style="display:flex;gap:10px;align-items:center;margin-bottom:10px">{btn(T("Print labels", "พิมพ์ป้ายจัดส่ง", "列印標籤"), dark=True, small=True)}{btn(T("Print slips", "พิมพ์ใบแพ็ค", "列印出貨單"), small=True)}<span style="font-size:11px;color:#777">{T("Tick paid orders to print their labels and packing slips together", "ติ๊กออเดอร์ที่จ่ายแล้วเพื่อพิมพ์ป้ายและใบแพ็คพร้อมกัน", "勾選已付款訂單，一次列印標籤與出貨單")}</span></div>'
    body = stack(head(T("Orders", "ออเดอร์", "訂單"), T("154 orders", "154 ออเดอร์", "154 筆訂單"), mark(1, search(T("Order no., phone, email or name", "เลขออเดอร์ เบอร์โทร อีเมล หรือชื่อ", "訂單編號、電話、Email 或姓名")))), mark(2, tabs(st, 0), "top:-4px;right:-8px"), mark(3, bulk, "top:-8px;right:auto;left:-8px"), mark(4, tb), pager(), gap=6)
    screen("5.2", T("Orders · list", "ออเดอร์ · รายการ", "訂單 · 列表"), "orders", T("Orders", "ออเดอร์", "訂單"), body,
           T("Every order from payment to pickup, newest first.", "ทุกออเดอร์ตั้งแต่ชำระเงินจนถึงรับของ เรียงจากใหม่ไปเก่า", "從付款到取貨的每筆訂單，由新到舊。"),
           [T("Search by order number, phone, email or name.", "ค้นหาด้วยเลขออเดอร์ เบอร์โทร อีเมล หรือชื่อ", "以訂單編號、電話、Email 或姓名搜尋。"),
            T("Status tabs with counts: To ship = paid and not yet sent; Refunds needed = cancelled after paying; Returns = customer asked to send back.", "แท็บสถานะพร้อมจำนวน: ต้องส่ง = จ่ายแล้วยังไม่ส่ง ต้องคืนเงิน = ยกเลิกหลังจ่าย คืนสินค้า = ลูกค้าขอส่งคืน", "狀態分頁附數量：待出貨＝已付款尚未寄出；待退款＝付款後取消；退貨＝顧客申請退回。"),
            T("Tick paid orders, then print the 7-ELEVEN labels or the packing slips for all of them at once.", "ติ๊กออเดอร์ที่จ่ายแล้ว แล้วพิมพ์ป้าย 7-ELEVEN หรือใบแพ็คของทุกรายการพร้อมกัน", "勾選已付款訂單，一次列印 7-ELEVEN 標籤或出貨單。"),
            T("Click a row to open the order (screen 5.3).", "กดแถวเพื่อเปิดออเดอร์ (หน้าจอ 5.3)", "點擊列即可開啟訂單（畫面 5.3）。")], min_h=700)


def s_order_detail():
    items = card(T("Items", "สินค้า", "商品"), None, table([T("Item", "สินค้า", "商品"), T("Price", "ราคา", "價格"), T("Qty", "จำนวน", "數量"), T("Subtotal", "ยอดรวมย่อย", "小計")], [[110, 40, 20, 40]] * 2, [3, 1, .6, 1], ["left", "right", "right", "right"]) + f'<div style="text-align:right;font-size:12px;margin-top:8px;color:#555"><span>{T("Shipping", "ค่าส่ง", "運費")}</span><span> · </span><b>{T("Total", "รวม", "合計")}</b></div>')
    ship = card(T("Shipping", "การจัดส่ง", "配送"), T("7-ELEVEN store pickup", "รับที่ 7-ELEVEN", "7-ELEVEN 超商取貨"), kv(T("Recipient", "ผู้รับ", "收件人"), bar(80)) + kv(T("Mobile", "มือถือ", "手機"), bar(70)) + kv(T("Store", "ร้านค้า", "門市"), bar(90)) + kv(T("Tracking no.", "เลขพัสดุ", "物流單號"), bar(70)))
    cust = card(T("Customer", "ลูกค้า", "顧客"), T("Account phone", "เบอร์ที่ใช้สมัคร", "帳號電話"), kv("Email", bar(90)) + kv(T("Points earned", "แต้มที่ได้", "獲得點數"), bar(20)))
    pay = card(T("Payment", "การชำระเงิน", "付款"), None, kv(T("Method", "วิธีชำระ", "方式"), bar(70)) + kv(T("Paid at", "ชำระเมื่อ", "付款時間"), bar(80)) + kv(T("NewebPay no.", "เลขอ้างอิง NewebPay", "藍新單號"), bar(80)))
    inv = card(T("E-invoice", "ใบกำกับภาษีอิเล็กทรอนิกส์", "電子發票"), None, kv(T("Type", "ประเภท", "類型"), bar(70)) + f'<div style="margin-top:6px">{btn(T("Issue invoice", "ออกใบกำกับภาษี", "開立發票"), small=True)}</div>')
    manage = card(T("Manage", "จัดการ", "管理"), T("Current status: Preparing", "สถานะปัจจุบัน: กำลังเตรียมของ", "目前狀態：備貨中"),
                  f'<div style="font-size:11px;font-weight:600;margin-bottom:6px">{T("Move to", "เปลี่ยนเป็น", "改為")}</div>' + mark(1, f'<div style="display:flex;gap:6px;margin-bottom:12px">{btn(T("In transit", "กำลังจัดส่ง", "配送中"), dark=True, small=True)}{btn(T("Arrived", "ถึงร้านแล้ว", "已到店"), small=True)}{btn(T("Picked up", "รับแล้ว", "已取貨"), small=True)}</div>', "top:-10px;right:-6px")
                  + mark(2, field(T("Tracking number", "เลขพัสดุ", "物流單號"), None), "top:-6px;right:-6px") + mark(3, field(T("Internal note", "บันทึกภายใน", "內部備註"), T("Only the team sees this", "เห็นเฉพาะทีมงาน", "僅團隊可見"), h=56, area=True), "top:-6px;right:-6px")
                  + mark(4, btn(T("Cancel order", "ยกเลิกออเดอร์", "取消訂單"), danger=True), "top:-8px;right:auto;left:100px"))
    parcel = card(T("Parcel (NewebPay logistics)", "พัสดุ (โลจิสติกส์ NewebPay)", "包裹（藍新物流）"), None, kv(T("Status", "สถานะ", "狀態"), bar(70)) + f'<div style="margin-top:6px">{btn(T("Create shipment", "สร้างพัสดุ", "建立託運單"), small=True)}</div>')
    slip = card(T("Packing slip", "ใบแพ็คสินค้า", "出貨單"), T("A printable summary to put in the parcel.", "สรุปที่พิมพ์ใส่ในพัสดุได้", "可列印放入包裹的明細。"),
                f'<div style="width:420px;margin:0 auto;border:1px solid #d4d4d4;padding:16px"><div style="font-size:18px;font-weight:800">9LAB</div><div style="height:8px"></div>{bar(260)}<div style="height:8px"></div>{bar(200)}<div style="height:8px"></div>{bar(300)}</div>')
    left = stack(items, f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">{ship}{cust}</div>', f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">{pay}{mark(5, inv)}</div>')
    right = stack(manage, mark(6, parcel))
    body = stack(head(T("Order", "ออเดอร์", "訂單") + "<span> #9L2612…</span>", None, chip(T("Preparing", "กำลังเตรียมของ", "備貨中"), True)), two(left, right), mark(7, slip, "top:-8px;right:20px"))
    screen("5.3", T("Orders · one order", "ออเดอร์ · รายละเอียด", "訂單 · 單筆"), "orders", [T("Orders", "ออเดอร์", "訂單"), "#9L2612…"], body,
           T("Everything about one order, and the buttons to move it forward.", "ทุกอย่างเกี่ยวกับออเดอร์เดียว และปุ่มสำหรับเลื่อนสถานะ", "單筆訂單的所有資訊，以及推進狀態的按鈕。"),
           [T("Move the order forward: In transit → Arrived → Picked up. The customer sees the status in Track my order.", "เลื่อนสถานะ: กำลังจัดส่ง → ถึงร้านแล้ว → รับแล้ว ลูกค้าเห็นสถานะใน Track my order", "推進狀態：配送中 → 已到店 → 已取貨。顧客可在「訂單查詢」看到。"),
            T("Tracking number: type the shipping code and save.", "เลขพัสดุ: กรอกรหัสการจัดส่งแล้วบันทึก", "物流單號：輸入託運代碼並儲存。"),
            T("Internal note: only the team sees it.", "บันทึกภายใน: เห็นเฉพาะทีมงาน", "內部備註：只有團隊看得到。"),
            T("Cancel order: for unpaid orders, or paid ones (then it appears under Refunds needed).", "ยกเลิกออเดอร์: ใช้กับออเดอร์ที่ยังไม่จ่าย หรือจ่ายแล้ว (จะไปอยู่ใน ต้องคืนเงิน)", "取消訂單：適用未付款或已付款訂單（已付款者會列入待退款）。"),
            T("E-invoice: issue the invoice through NewebPay's e-invoice service; shows the invoice number and any error.", "ใบกำกับภาษีอิเล็กทรอนิกส์: ออกผ่านบริการของ NewebPay แสดงเลขที่ใบกำกับและข้อผิดพลาด (ถ้ามี)", "電子發票：透過藍新電子發票服務開立；顯示發票號碼與錯誤訊息。"),
            T("Parcel: create the 7-ELEVEN shipment (needs the logistics account).", "พัสดุ: สร้างพัสดุ 7-ELEVEN (ต้องมีบัญชีโลจิสติกส์)", "包裹：建立 7-ELEVEN 託運單（需要物流帳號）。"),
            T("Packing slip: a printable page to put in the parcel.", "ใบแพ็ค: หน้าที่พิมพ์ใส่ในพัสดุได้", "出貨單：可列印並放入包裹的頁面。")], min_h=880)


def s_members():
    tb = table([T("Member", "สมาชิก", "會員"), T("Mobile", "มือถือ", "手機"), T("Joined", "สมัครเมื่อ", "加入日期"), T("Orders", "ออเดอร์", "訂單"), T("Spent", "ใช้จ่าย", "消費"), T("Points", "แต้ม", "點數"), T("Tier", "ระดับ", "等級")],
               [[80, 90, 70, 20, 50, 20, chip(T("Member", "สมาชิก", "會員"))]] * 9, [1.4, 1.2, 1.1, .6, .8, .6, .8], ["left", "left", "left", "right", "right", "right", "left"])
    body = stack(head(T("Members", "สมาชิก", "會員"), T("58 members", "สมาชิก 58 คน", "58 位會員"), mark(1, search(T("Mobile, name or email", "มือถือ ชื่อ หรืออีเมล", "手機、姓名或 Email")))), mark(2, tb), pager(T("Page 1 of 3", "หน้า 1 จาก 3", "第 1 頁，共 3 頁")))
    screen("5.4", T("Members · list", "สมาชิก · รายการ", "會員 · 列表"), "members", T("Members", "สมาชิก", "會員"), body,
           T("The people who signed up (by SMS code).", "คนที่สมัครสมาชิก (ด้วยรหัส SMS)", "已註冊的會員（以簡訊驗證碼）。"),
           [T("Search by mobile, name or email.", "ค้นหาด้วยมือถือ ชื่อ หรืออีเมล", "以手機、姓名或 Email 搜尋。"),
            T("One row per member with orders, total spent and points; click a row to open the member (screen 5.5).", "หนึ่งแถวต่อสมาชิก แสดงจำนวนออเดอร์ ยอดใช้จ่าย และแต้ม กดแถวเพื่อเปิดสมาชิก (หน้าจอ 5.5)", "每位會員一列，顯示訂單數、消費金額與點數；點擊可開啟會員（畫面 5.5）。")], min_h=640)


def s_member_detail():
    prof = card(T("Profile", "โปรไฟล์", "資料"), T("As the member entered it. Read-only: they edit it themselves.", "ตามที่สมาชิกกรอก อ่านอย่างเดียว สมาชิกแก้เอง", "會員自行填寫的資料。唯讀：由會員自己修改。"),
                "".join(kv(k, bar(w)) for k, w in [(T("Mobile", "มือถือ", "手機"), 80), ("Email", 90), (T("Birthday", "วันเกิด", "生日"), 60), (T("Gender", "เพศ", "性別"), 40), (T("Address", "ที่อยู่", "地址"), 120), (T("Pickup store", "ร้านรับของ", "取貨門市"), 100), (T("Terms accepted", "ยอมรับเงื่อนไข", "同意條款"), 70)]))
    orders = card(T("Orders", "ออเดอร์", "訂單"), T("Latest 20.", "ล่าสุด 20 รายการ", "最近 20 筆。"), table([T("Order", "ออเดอร์", "訂單"), T("Status", "สถานะ", "狀態"), T("Total", "รวม", "合計")], [[70, chip(T("Paid", "จ่ายแล้ว", "已付款"), True), 40]] * 2, [1, 1, 1], ["left", "left", "right"]))
    pts = f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">{mark(4, card(T("Points", "แต้ม", "點數"), T("Balance · newest first, latest 100", "ยอดคงเหลือ · ใหม่สุดก่อน 100 รายการล่าสุด", "餘額 · 由新到舊，最近 100 筆"), bar(120) + "<div style='height:8px'></div>" + bar(90)))}{card(T("Coupons", "คูปอง", "優惠券"), T("Their wallet.", "กระเป๋าคูปองของสมาชิก", "會員的優惠券夾。"), bar(110))}</div>'
    adj = card(T("Adjust points", "ปรับแต้ม", "調整點數"), T("Use + to give, − to take.", "ใช้ + เพื่อเพิ่ม − เพื่อหัก", "用 + 加點，用 − 扣點。"), field(T("Points", "แต้ม", "點數"), "50 / -20", hint=T("Whole numbers, up to 10,000 at a time. The balance can't go below 0.", "จำนวนเต็ม ครั้งละไม่เกิน 10,000 ยอดคงเหลือต่ำกว่า 0 ไม่ได้", "整數，每次最多 10,000。餘額不可低於 0。")) + field(T("Reason", "เหตุผล", "原因"), T("Shown in the member's points history", "แสดงในประวัติแต้มของสมาชิก", "會顯示在會員的點數紀錄")) + btn(T("Apply", "ยืนยัน", "套用"), dark=True, small=True))
    give = card(T("Give a coupon", "มอบคูปอง", "發送優惠券"), T("It appears in their My coupon, ready to use.", "จะแสดงใน My coupon ของสมาชิก พร้อมใช้งาน", "會出現在會員的「我的優惠券」，可直接使用。"), select(T("Coupon", "คูปอง", "優惠券"), T("Choose…", "เลือก…", "請選擇…")) + btn(T("Give coupon", "มอบคูปอง", "發送優惠券"), dark=True, small=True))
    body = stack(head(T("Member", "สมาชิก", "會員") + "<span> · </span><span>Demo 24</span>", None, f'<span style="font-size:12px;text-decoration:underline">{T("All members", "สมาชิกทั้งหมด", "全部會員")}</span>'), two(stack(mark(1, prof), orders, pts), stack(mark(2, adj), mark(3, give))))
    screen("5.5", T("Members · one member", "สมาชิก · รายละเอียด", "會員 · 單一會員"), "members", [T("Members", "สมาชิก", "會員"), "Demo 24"], body,
           T("A member's profile, history, and two actions for the team.", "โปรไฟล์ ประวัติของสมาชิก และ 2 การกระทำสำหรับทีมงาน", "會員資料、紀錄，以及團隊可用的兩個操作。"),
           [T("Profile as the member entered it (mobile, email, birthday, address, pickup store, marketing opt-in). Read-only.", "โปรไฟล์ตามที่สมาชิกกรอก (มือถือ อีเมล วันเกิด ที่อยู่ ร้านรับของ การรับข่าวสาร) อ่านอย่างเดียว", "會員自行填寫的資料（手機、Email、生日、地址、取貨門市、是否接收優惠訊息）。唯讀。"),
            T("Adjust points: + to give, − to take, with a reason the member can see in their history.", "ปรับแต้ม: + เพื่อเพิ่ม − เพื่อหัก พร้อมเหตุผลที่สมาชิกเห็นในประวัติ", "調整點數：+ 加點、− 扣點，並附上會員在紀錄中看得到的原因。"),
            T("Give a coupon: pick any active coupon the member doesn't have yet.", "มอบคูปอง: เลือกคูปองที่เปิดอยู่ซึ่งสมาชิกยังไม่มี", "發送優惠券：選擇會員尚未擁有且啟用中的優惠券。"),
            T("Points history and coupon wallet, newest first.", "ประวัติแต้มและกระเป๋าคูปอง ใหม่สุดก่อน", "點數紀錄與優惠券夾，由新到舊。")], min_h=800)


def s_coupons():
    st = [T("All", "ทั้งหมด", "全部"), T("Active", "ใช้งานอยู่", "啟用中"), T("Scheduled", "ตั้งเวลาไว้", "已排程"), T("Expired", "หมดอายุ", "已過期"), T("Inactive", "ปิดอยู่", "已停用")]
    tb = table([T("Coupon", "คูปอง", "優惠券"), T("Offer", "ข้อเสนอ", "優惠內容"), T("Min. spend", "ยอดขั้นต่ำ", "最低消費"), T("Valid", "ใช้ได้", "有效期間"), T("Status", "สถานะ", "狀態"), T("Claimed / used", "รับ / ใช้", "領取 / 使用")],
               [[f'<div>{bar(70)}<div style="height:4px"></div>{bar(50, 7)}</div>', 90, 40, 110, f'{chip(T("Active", "ใช้งานอยู่", "啟用中"), True)} {chip(T("Listed", "แสดงในรายการ", "已列出"))}', 40]] * 4, [1.2, 1.4, .8, 1.4, 1.6, .9], ["left", "left", "right", "left", "left", "right"])
    right = f'<div style="display:flex;gap:8px">{search(T("Search code or title", "ค้นหาโค้ดหรือชื่อ", "搜尋代碼或標題"))}{mark(1, btn(PLUS + T("New coupon", "คูปองใหม่", "新增優惠券"), dark=True))}</div>'
    body = stack(head(T("Coupons", "คูปอง", "優惠券"), T("4 coupons. Times are Taipei time.", "4 คูปอง เวลาเป็นเวลาไทเป", "4 張優惠券。時間為台北時間。"), right), mark(2, tabs(st, 0), "top:-4px;right:-8px"), mark(3, tb))
    screen("5.6", T("Coupons · list", "คูปอง · รายการ", "優惠券 · 列表"), "coupons", T("Coupons", "คูปอง", "優惠券"), body,
           T("Discount codes and free gifts.", "โค้ดส่วนลดและของแถม", "折扣碼與贈品。"),
           [T("New coupon opens the form (screen 5.7).", "คูปองใหม่ จะเปิดฟอร์ม (หน้าจอ 5.7)", "新增優惠券會開啟表單（畫面 5.7）。"),
            T("Filter by state: Active, Scheduled (starts later), Expired, Inactive (switched off).", "กรองตามสถานะ: ใช้งานอยู่ ตั้งเวลาไว้ (เริ่มภายหลัง) หมดอายุ ปิดอยู่", "依狀態篩選：啟用中、已排程（稍後開始）、已過期、已停用。"),
            T("Listed = shoppers can claim it in My coupon; Code only = only people who know the code can use it.", "แสดงในรายการ = ลูกค้ากดรับใน My coupon ได้ / ใช้โค้ดเท่านั้น = ต้องรู้โค้ดจึงใช้ได้", "已列出＝顧客可在「我的優惠券」領取；僅限代碼＝只有知道代碼的人可使用。")], min_h=560)


def s_coupon_edit():
    form = card(T("Edit coupon", "แก้ไขคูปอง", "編輯優惠券"), T("Customers type the code at checkout, or claim it from My coupon when it is listed. One coupon per order.", "ลูกค้ากรอกโค้ดตอนชำระเงิน หรือกดรับจาก My coupon เมื่อแสดงในรายการ ใช้ได้ 1 คูปองต่อออเดอร์", "顧客於結帳時輸入代碼，或在列出時從「我的優惠券」領取。每筆訂單限用一張。"),
                mark(1, field(T("Code", "โค้ด", "代碼"), "GIFTMASK", hint=T("Capital letters, numbers, dashes. Shoppers can type it in any case.", "ตัวพิมพ์ใหญ่ ตัวเลข ขีด ลูกค้าพิมพ์ตัวพิมพ์เล็กได้", "大寫字母、數字、連字號。顧客輸入大小寫皆可。")), "top:-6px;right:-6px") + field(T("Title shown to shoppers", "ชื่อที่ลูกค้าเห็น", "顯示給顧客的標題"), T("Free sheet mask", "มาส์กชีทฟรี", "免費面膜"))
                + mark(2, select(T("Type", "ประเภท", "類型"), T("Free gift", "ของแถม", "贈品")) + select(T("Gift", "ของแถม", "贈品內容"), "Centella Sheet Mask · 1 pc"), "top:-6px;right:-6px")
                + mark(3, field(T("Minimum spend (NT$)", "ยอดขั้นต่ำ (NT$)", "最低消費 (NT$)"), "500", hint=T("Counted on the products, before the discount. 0 = any order.", "นับจากสินค้าก่อนหักส่วนลด 0 = ทุกออเดอร์", "以商品金額計算，折扣前。0＝不限金額。")) + select(T("Valid with", "ใช้ได้กับ", "適用配送"), T("Any shipping method", "ทุกวิธีจัดส่ง", "任何配送方式")), "top:-6px;right:-6px")
                + mark(4, f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">{field(T("Starts (Taipei time)", "เริ่ม (เวลาไทเป)", "開始（台北時間）"), None, hint=T("Empty = already started.", "ว่าง = เริ่มแล้ว", "留空＝已開始。"))}{field(T("Ends (Taipei time)", "สิ้นสุด (เวลาไทเป)", "結束（台北時間）"), "2027-12-09", hint=T("Empty = no end date.", "ว่าง = ไม่มีวันสิ้นสุด", "留空＝無結束日。"))}</div>', "top:-6px;right:-6px")
                + mark(5, f'<div style="display:flex;gap:10px;align-items:center;margin:4px 0 8px">{toggle()}<span style="font-size:12px">{T("List it under “Unclaimed” in My coupon", "แสดงใต้ “ยังไม่ได้รับ” ใน My coupon", "列在「我的優惠券」的「未領取」中")}</span></div>', "top:-8px;right:-6px")
                + mark(6, f'<div style="display:flex;gap:10px;align-items:center;margin-bottom:12px">{toggle()}<span style="font-size:12px">{T("Active", "ใช้งานอยู่", "啟用")}</span><span style="font-size:10px;color:#888">{T("Off stops it working everywhere without deleting it.", "ปิดเพื่อหยุดใช้ทุกที่โดยไม่ต้องลบ", "關閉即可在所有地方停用，不需刪除。")}</span></div>', "top:-8px;right:-6px")
                + f'<div style="display:flex;justify-content:space-between">{btn(T("Save", "บันทึก", "儲存"), dark=True, small=True)}{btn(T("Delete coupon", "ลบคูปอง", "刪除優惠券"), danger=True, small=True)}</div>')
    stats = card("GIFTMASK", T("How this coupon is doing", "คูปองนี้ใช้ได้ผลแค่ไหน", "這張優惠券的成效"), kv(T("Claimed", "รับแล้ว", "已領取"), bar(20)) + kv(T("Used", "ใช้แล้ว", "已使用"), bar(20)) + kv(T("Discount given", "ส่วนลดที่ให้ไป", "已折抵金額"), bar(40)))
    body = two(form, stats, "1fr 300px")
    screen("5.7", T("Coupons · edit", "คูปอง · แก้ไข", "優惠券 · 編輯"), "coupons", [T("Coupons", "คูปอง", "優惠券"), "GIFTMASK"], body,
           T("One form for every kind of coupon.", "ฟอร์มเดียวสำหรับคูปองทุกประเภท", "一個表單涵蓋所有類型的優惠券。"),
           [T("Code shoppers type; the title is what they see in My coupon.", "โค้ดที่ลูกค้าพิมพ์ ส่วนชื่อคือสิ่งที่เห็นใน My coupon", "顧客輸入的代碼；標題則是「我的優惠券」中顯示的名稱。"),
            T("Type: percent off, amount off, free shipping or a free gift (then pick the gift; it comes out of that option's stock).", "ประเภท: ลดเปอร์เซ็นต์ ลดเป็นเงิน ส่งฟรี หรือของแถม (เลือกของแถมได้ หักจากสต็อกของตัวเลือกนั้น)", "類型：折扣百分比、折抵金額、免運或贈品（贈品需選擇，並從該選項的庫存扣除）。"),
            T("Minimum spend and which shipping method it works with.", "ยอดขั้นต่ำ และวิธีจัดส่งที่ใช้ได้", "最低消費與適用的配送方式。"),
            T("Start and end time in Taipei time; leave a field empty for no limit.", "เวลาเริ่มและสิ้นสุดตามเวลาไทเป เว้นว่างไว้ = ไม่จำกัด", "開始與結束時間（台北時間）；留空表示不限制。"),
            T("Listed = shoppers can claim it; off = code only.", "แสดงในรายการ = ลูกค้ากดรับได้ ปิด = ใช้โค้ดเท่านั้น", "列出＝顧客可領取；關閉＝僅限輸入代碼。"),
            T("Active switch: stop it everywhere without deleting. The side card shows claimed, used and discount given.", "สวิตช์ใช้งาน: หยุดทุกที่โดยไม่ต้องลบ การ์ดด้านข้างแสดงจำนวนที่รับ ใช้ และส่วนลดที่ให้", "啟用開關：不需刪除即可全面停用。側邊卡片顯示已領取、已使用與已折抵金額。")], min_h=740)


def s_addons():
    empty = f'<div style="text-align:center;padding:40px 0"><div style="font-size:13px;font-weight:600">{T("No deals yet", "ยังไม่มีดีล", "尚無特價")}</div><div style="font-size:12px;color:#777;margin-top:6px;line-height:1.6">{T("Add one on the right. It shows in the cart of anyone who has something else in it.", "เพิ่มทางขวา จะแสดงในตะกร้าของคนที่มีสินค้าอื่นอยู่แล้ว", "請在右側新增。購物車內已有其他商品的人會看到。")}</div></div>'
    add = card(T("Add a deal", "เพิ่มดีล", "新增特價"), T("The deal price must be below the normal price.", "ราคาดีลต้องต่ำกว่าราคาปกติ", "特價必須低於原價。"), select(T("Product option", "ตัวเลือกสินค้า", "商品選項"), T("Choose an option", "เลือกตัวเลือก", "請選擇選項")) + field(T("Deal price (NT$)", "ราคาดีล (NT$)", "特價 (NT$)"), None) + btn(T("Add deal", "เพิ่มดีล", "新增特價"), dark=True, small=True))
    body = stack(head(T("Add-on deals", "ดีลซื้อเพิ่ม", "加價購"), T("Special prices shown in the cart. A deal gives its price to one unit, and only while the cart also holds something that isn't a deal.", "ราคาพิเศษที่แสดงในตะกร้า ดีลให้ราคานี้กับ 1 ชิ้น และใช้ได้เมื่อในตะกร้ามีสินค้าที่ไม่ใช่ดีลด้วย", "顯示在購物車的特價。一項特價只適用 1 件，且購物車內需同時有非特價商品。")), two(mark(1, empty), mark(2, add), "1fr 340px"))
    screen("5.8", T("Add-on deals", "ดีลซื้อเพิ่ม", "加價購"), "addons", T("Add-on deals", "ดีลซื้อเพิ่ม", "加價購"), body,
           T("Special prices that appear in the cart to lift the order value.", "ราคาพิเศษที่แสดงในตะกร้าเพื่อเพิ่มยอดสั่งซื้อ", "顯示在購物車、用來提高客單價的特價。"),
           [T("Deals already set up are listed here, each with its price and a switch.", "ดีลที่ตั้งไว้แล้วจะแสดงที่นี่ พร้อมราคาและสวิตช์", "已設定的特價會列在這裡，附價格與開關。"),
            T("Pick a product option and a deal price below its normal price; the deal then shows in the cart.", "เลือกตัวเลือกสินค้าและราคาดีลที่ต่ำกว่าราคาปกติ ดีลจะแสดงในตะกร้า", "選擇商品選項並設定低於原價的特價，特價就會顯示在購物車。")], min_h=420)


def s_products():
    st = [T("All", "ทั้งหมด", "全部"), T("Active", "ใช้งานอยู่", "啟用中"), T("Hidden", "ซ่อนอยู่", "已隱藏"), T("Low stock", "สต็อกต่ำ", "低庫存")]
    prod = lambda c: f'<div style="display:flex;gap:10px;align-items:center;padding:8px 0">{thumb()}<div>{bar(110)}<div style="height:4px"></div>{bar(80, 7)}</div></div>'
    tb = table([T("Product", "สินค้า", "商品"), T("Category", "หมวดหมู่", "分類"), T("Price", "ราคา", "價格"), T("Stock", "สต็อก", "庫存"), T("Status", "สถานะ", "狀態")],
               [[prod(0), 60, 70, 20, f'{chip(T("Active", "ใช้งานอยู่", "啟用中"), True)} {chip(T("Low stock", "สต็อกต่ำ", "低庫存"))}']] * 5, [3, 1.2, 1.2, .6, 1.6], ["left", "left", "right", "right", "left"])
    right = f'<div style="display:flex;gap:8px">{search(T("Search name or slug", "ค้นหาชื่อหรือ slug", "搜尋名稱或網址代稱"))}{mark(1, btn(PLUS + T("New product", "สินค้าใหม่", "新增商品"), dark=True))}</div>'
    body = stack(head(T("Products", "สินค้า", "商品"), T("6 products", "6 สินค้า", "6 件商品"), right), mark(2, tabs(st, 0), "top:-4px;right:-8px"), mark(3, tb))
    screen("5.9", T("Products · list", "สินค้า · รายการ", "商品 · 列表"), "products", T("Products", "สินค้า", "商品"), body,
           T("What the shop sells.", "สิ่งที่ร้านขาย", "商店販售的商品。"),
           [T("New product opens an empty product form.", "สินค้าใหม่ จะเปิดฟอร์มสินค้าเปล่า", "新增商品會開啟空白的商品表單。"),
            T("Tabs: All, Active, Hidden, Low stock (an option has 5 or fewer left).", "แท็บ: ทั้งหมด ใช้งานอยู่ ซ่อนอยู่ สต็อกต่ำ (มีตัวเลือกเหลือ 5 ชิ้นหรือน้อยกว่า)", "分頁：全部、啟用中、已隱藏、低庫存（有選項剩 5 件或更少）。"),
            T("Price shows a range when there are several options; click a row to edit (screen 5.10).", "ราคาแสดงเป็นช่วงเมื่อมีหลายตัวเลือก กดแถวเพื่อแก้ไข (หน้าจอ 5.10)", "有多個選項時價格顯示為區間；點擊列即可編輯（畫面 5.10）。")], min_h=600)


def s_product_edit():
    skin = "".join(f'<span style="display:inline-flex;align-items:center;gap:5px;margin-right:12px;font-size:12px"><i style="display:block;width:13px;height:13px;border:1px solid #888;border-radius:3px"></i>{s}</span>' for s in [T("Dry", "แห้ง", "乾性"), T("Oily", "มัน", "油性"), T("Combination", "ผสม", "混合性"), T("Sensitive", "แพ้ง่าย", "敏感性"), T("Acne-prone", "เป็นสิว", "易長痘")])
    basics = card(T("Basics", "ข้อมูลพื้นฐาน", "基本資料"), T("Visible in the shop.", "แสดงในร้าน", "顯示於商店。"),
                  field(T("Name", "ชื่อ", "名稱"), "Niacinamide 10% Clarifying Serum") + mark(1, field(T("Slug", "slug", "網址代稱"), "niacinamide-10-clarifying-serum", hint=T("The web address. Changing it breaks links people already have.", "ที่อยู่เว็บ การเปลี่ยนจะทำให้ลิงก์เดิมของลูกค้าใช้ไม่ได้", "網址。更改會讓顧客已有的連結失效。")), "top:-6px;right:-6px")
                  + field(T("Short description", "คำอธิบายสั้น", "簡短說明"), None, h=48, area=True) + select(T("Category", "หมวดหมู่", "分類"), T("Serum", "เซรั่ม", "精華液"))
                  + mark(2, f'<div style="font-size:11px;font-weight:600;margin-bottom:6px">{T("Skin types", "ประเภทผิว", "膚質")}</div><div style="margin-bottom:10px">{skin}</div>', "top:-8px;right:-6px")
                  + f'<div style="display:flex;gap:10px;align-items:center;margin-bottom:12px">{toggle()}<span style="font-size:12px">{T("Visible in the shop", "แสดงในร้าน", "顯示於商店")}</span></div>'
                  + f'<div style="display:flex;justify-content:space-between">{btn(T("Save", "บันทึก", "儲存"), dark=True, small=True)}{btn(T("Delete product", "ลบสินค้า", "刪除商品"), danger=True, small=True)}</div>')
    photos = card(T("Photos", "รูปภาพ", "照片"), T("Drag to reorder. The first photo is the cover. JPEG, PNG or WebP up to 8 MB; they are resized automatically.", "ลากเพื่อจัดลำดับ รูปแรกคือภาพปก JPEG, PNG หรือ WebP ไม่เกิน 8 MB ระบบย่อขนาดให้อัตโนมัติ", "拖曳排序，第一張為封面。支援 JPEG、PNG 或 WebP，最大 8 MB，會自動縮圖。"),
                  f'<div style="display:flex;gap:10px">' + "".join(f'<div style="width:100px;height:100px;border-radius:8px;background:#e8e8e8;position:relative">{"<span style=\"position:absolute;top:6px;left:6px;font-size:9px;background:#111;color:#fff;border-radius:8px;padding:1px 7px\">" + T("Cover", "ปก", "封面") + "</span>" if i == 0 else ""}</div>' for i in range(3)) + f'</div><div style="margin-top:10px">{btn(T("Upload photos", "อัปโหลดรูป", "上傳照片"), small=True)}</div>')
    opts = card(T("Options", "ตัวเลือก", "選項"), T("Sizes or sets, each with its own price and stock. The compare-at price shows struck through with a SALE tag.", "ขนาดหรือเซ็ต แต่ละอันมีราคาและสต็อกของตัวเอง ราคาก่อนลดแสดงขีดฆ่าพร้อมป้าย SALE", "容量或組合，各有獨立價格與庫存。原價會以刪除線與 SALE 標籤顯示。"),
                table([T("Name", "ชื่อ", "名稱"), T("Price (NT$)", "ราคา (NT$)", "價格 (NT$)"), T("Compare at", "ราคาก่อนลด", "原價"), T("Stock", "สต็อก", "庫存"), ""], [[60, 40, 40, 20, f'{btn(T("Save", "บันทึก", "儲存"), small=True)}'], [f'<span style="color:#999;font-size:12px"><span>+</span> {T("New option", "ตัวเลือกใหม่", "新增選項")}</span>', 30, 30, 20, btn(T("Add", "เพิ่ม", "新增"), small=True)]], [2, 1, 1, .8, 1], ["left", "right", "right", "right", "right"]))
    det = card(T("Details", "รายละเอียด", "詳情"), T("The expandable rows on the product page (highlights, how to use, ingredients…). Drag to reorder.", "แถวที่กางออกได้บนหน้าสินค้า (จุดเด่น วิธีใช้ ส่วนผสม…) ลากเพื่อจัดลำดับ", "商品頁上可展開的列（重點、使用方式、成分…）。可拖曳排序。"),
               field(T("Title", "หัวข้อ", "標題"), "Highlights") + field(T("Content (one bullet per line)", "เนื้อหา (หนึ่งบรรทัดต่อหนึ่งข้อ)", "內容（每行一點）"), None, h=56, area=True) + mark(5, select(T("Shown on desktop as", "แสดงบนเดสก์ท็อปเป็น", "桌機顯示方式"), T("Key benefits (ticks)", "จุดเด่น (เครื่องหมายถูก)", "重點（打勾）")), "top:-6px;right:-6px")
               + f'<div style="font-size:10px;color:#888">{T("Choices: Text, Key benefits, Steps, Tags. On mobile it is always an expandable row.", "ตัวเลือก: ข้อความ จุดเด่น ขั้นตอน แท็ก บนมือถือเป็นแถวที่กางออกเสมอ", "選項：文字、重點、步驟、標籤。手機上一律為可展開的列。")}</div>')
    body = stack(head("Niacinamide 10% Clarifying Serum", T("Each card below saves on its own.", "แต่ละการ์ดด้านล่างบันทึกแยกกัน", "下方每張卡片各自儲存。")), two(basics, stack(mark(3, photos))), mark(4, opts), det)
    screen("5.10", T("Products · edit", "สินค้า · แก้ไข", "商品 · 編輯"), "products", [T("Products", "สินค้า", "商品"), "Niacinamide…"], body,
           T("Everything about one product on one page; every card saves by itself.", "ทุกอย่างของสินค้าหนึ่งชิ้นในหน้าเดียว แต่ละการ์ดบันทึกเอง", "單一商品的所有資料在同一頁；每張卡片各自儲存。"),
           [T("Slug is the web address of the product page.", "slug คือที่อยู่เว็บของหน้าสินค้า", "網址代稱就是商品頁的網址。"),
            T("Skin types: the shop's skin-type filter uses these.", "ประเภทผิว: ตัวกรองประเภทผิวในร้านใช้ค่าเหล่านี้", "膚質：商店的膚質篩選會使用這些設定。"),
            T("Photos: upload, drag to reorder, first one is the cover.", "รูปภาพ: อัปโหลด ลากจัดลำดับ รูปแรกคือภาพปก", "照片：上傳、拖曳排序，第一張為封面。"),
            T("Options: sizes or sets, each with price, compare-at price and stock. Stock can't be sold below 0.", "ตัวเลือก: ขนาดหรือเซ็ต แต่ละอันมีราคา ราคาก่อนลด และสต็อก ขายต่ำกว่า 0 ไม่ได้", "選項：容量或組合，各有價格、原價與庫存。庫存不會賣到低於 0。"),
            T("Details: write the expandable rows, and choose how each one looks on desktop: text, key benefits (ticks), steps (numbered) or tags (pills).", "รายละเอียด: เขียนแถวที่กางออกได้ และเลือกรูปแบบบนเดสก์ท็อป: ข้อความ จุดเด่น (เครื่องหมายถูก) ขั้นตอน (มีเลข) หรือแท็ก", "詳情：撰寫可展開的列，並選擇桌機的顯示方式：文字、重點（打勾）、步驟（編號）或標籤。")], min_h=1180)


def s_categories():
    rows = [[f'{grip()}{bar(70)}', 70, 20, toggle(), f'<span style="font-size:11px;color:#777"><span>✎</span><span style="margin-left:10px">🗑</span></span>'] for _ in range(6)]
    tb = table([T("Category", "หมวดหมู่", "分類"), T("Slug", "slug", "網址代稱"), T("Products", "สินค้า", "商品數"), T("Visible", "แสดง", "顯示"), ""], rows, [2, 1.5, .8, .8, .8], ["left", "left", "right", "left", "right"])
    body = stack(head(T("Categories", "หมวดหมู่", "分類"), T("Shoppers browse by these. A category also shows the products of its sub-categories.", "ลูกค้าใช้เลือกดู หมวดหมู่หนึ่งจะแสดงสินค้าของหมวดย่อยด้วย", "顧客依此瀏覽。一個分類也會顯示其子分類的商品。"), mark(1, btn(PLUS + T("New category", "หมวดหมู่ใหม่", "新增分類"), dark=True))), mark(2, tb))
    screen("5.11", T("Categories", "หมวดหมู่", "分類"), "categories", T("Categories", "หมวดหมู่", "分類"), body,
           T("The menu and filters shoppers browse by.", "เมนูและตัวกรองที่ลูกค้าใช้เลือกดู", "顧客瀏覽時使用的選單與篩選。"),
           [T("New category: name, slug and optional parent (to make a sub-category).", "หมวดหมู่ใหม่: ชื่อ slug และหมวดแม่ (ถ้าต้องการให้เป็นหมวดย่อย)", "新增分類：名稱、網址代稱，以及可選的上層分類（做成子分類）。"),
            T("Drag a row to reorder; the shop menu follows this order. The switch hides a category without deleting it; ✎ edits, 🗑 deletes (only when empty).", "ลากแถวเพื่อจัดลำดับ เมนูร้านเรียงตามนี้ สวิตช์ซ่อนหมวดหมู่โดยไม่ลบ ✎ แก้ไข 🗑 ลบ (เมื่อไม่มีสินค้า)", "拖曳列即可排序，商店選單依此順序顯示。開關可隱藏分類而不刪除；✎ 編輯，🗑 刪除（僅限無商品時）。")], min_h=520)


def s_reviews():
    one = f'<div style="display:flex;justify-content:space-between;gap:16px;padding:12px 0;border-bottom:1px solid #eee"><div><div style="font-size:12px;letter-spacing:2px">★★★★★</div><div style="height:6px"></div>{bar(300)}<div style="height:5px"></div>{bar(200, 7)}</div><div style="display:flex;gap:10px;align-items:center">{bar(80)}{btn(T("Hide", "ซ่อน", "隱藏"), small=True)}</div></div>'
    body = stack(head(T("Reviews", "รีวิว", "評價"), T("New reviews go live straight away. Hide one to take it off the shop (and out of the average) without losing it.", "รีวิวใหม่แสดงทันที ซ่อนรีวิวเพื่อเอาออกจากร้าน (และออกจากคะแนนเฉลี่ย) โดยไม่ลบทิ้ง", "新評價會立即上線。隱藏評價即可從商店（與平均星等）移除而不遺失。")), mark(1, tabs([T("All", "ทั้งหมด", "全部"), T("Visible", "แสดงอยู่", "顯示中"), T("Hidden", "ซ่อนอยู่", "已隱藏")], 0), "top:-4px;right:-8px"), mark(2, card(T("Reviews", "รีวิว", "評價"), None, one * 3)))
    screen("5.12", T("Reviews", "รีวิว", "評價"), "reviews", T("Reviews", "รีวิว", "評價"), body,
           T("What shoppers wrote about products.", "สิ่งที่ลูกค้าเขียนถึงสินค้า", "顧客對商品的評價。"),
           [T("Filter: All, Visible, Hidden.", "กรอง: ทั้งหมด แสดงอยู่ ซ่อนอยู่", "篩選：全部、顯示中、已隱藏。"),
            T("Each review shows stars, text, the product and the author. Hide / Show switches it on the shop; nothing is deleted.", "แต่ละรีวิวแสดงดาว ข้อความ สินค้า และผู้เขียน ซ่อน/แสดง สลับการแสดงบนร้าน ไม่มีการลบ", "每則評價顯示星等、內容、商品與作者。隱藏／顯示可切換是否出現在商店；不會刪除。")], min_h=520)


def s_notify():
    st = lambda a: card(f'<span style="font-size:12px;font-weight:400;color:#666">{a}</span>', None, '<i style="display:block;width:40px;height:20px;border-radius:4px;background:#cfcfcf"></i>')
    stats = f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px">{st(T("People waiting", "คนที่รออยู่", "等待人數"))}{st(T("Products with requests", "สินค้าที่มีคำขอ", "有人詢問的商品"))}{st(T("Back in stock, still listed", "กลับมามีของแล้วแต่ยังอยู่ในรายการ", "已補貨但仍列出"))}</div>'
    tb = table([T("Product option", "ตัวเลือกสินค้า", "商品選項"), T("People waiting", "คนที่รออยู่", "等待人數"), T("Stock", "สต็อก", "庫存")], [[110, 20, 20]] * 3, [3, 1, 1], ["left", "right", "right"])
    body = stack(head(T("Notify me", "แจ้งเตือนเมื่อมีของ", "到貨通知"), T("Members who pressed “Notify me” on a sold-out product. They see it marked “Back!” in their Back in stock tab once it has stock again.", "สมาชิกที่กด “Notify me” ที่สินค้าหมด จะเห็นป้าย “Back!” ในแท็บ Back in stock เมื่อสินค้ากลับมามีของ", "在缺貨商品按下「到貨通知」的會員。商品補貨後，會在「Back in stock」分頁看到標示「Back!」。")), mark(1, stats), mark(2, tb))
    screen("5.13", T("Notify me", "แจ้งเตือนเมื่อมีของ", "到貨通知"), "notify", T("Notify me", "แจ้งเตือนเมื่อมีของ", "到貨通知"), body,
           T("Demand for sold-out products, so 9Lab knows what to restock.", "ความต้องการสินค้าที่หมด เพื่อให้ 9Lab รู้ว่าควรเติมของอะไร", "缺貨商品的需求，讓 9Lab 知道該補什麼貨。"),
           [T("Three numbers: people waiting, products with requests, products back in stock but still listed.", "ตัวเลข 3 ตัว: คนที่รออยู่ สินค้าที่มีคำขอ สินค้าที่กลับมามีของแต่ยังอยู่ในรายการ", "三個數字：等待人數、有人詢問的商品、已補貨但仍列出的商品。"),
            T("The list shows how many people wait for each product option; members are told through their Back in stock tab.", "รายการแสดงจำนวนคนที่รอสินค้าแต่ละตัวเลือก สมาชิกจะทราบผ่านแท็บ Back in stock", "清單顯示每個商品選項有多少人等待；會員透過「Back in stock」分頁得知。")], min_h=520)


def s_home():
    rows = [(T("Hero banner (auto-slide)", "แบนเนอร์ hero (สไลด์อัตโนมัติ)", "主視覺輪播（自動切換）"), "4 slides"), (T("Trust strip (4 selling points, desktop)", "แถบจุดขาย (4 ข้อ เดสก์ท็อป)", "信任列（4 個賣點，桌機）"), "4 points"), (T("Image tiles (small banners / More info)", "ภาพกระเบื้อง (แบนเนอร์เล็ก / More info)", "圖片磚（小橫幅／More info）"), ""), (T("Products", "สินค้า", "商品"), ""), (T("Feature (promotion / our story)", "ฟีเจอร์ (โปรโมชัน / เรื่องราวของเรา)", "特色區（促銷／品牌故事）"), ""), (T("Shop by category", "เลือกซื้อตามหมวดหมู่", "依分類選購"), "")]
    lst = "".join(f'<div style="display:flex;justify-content:space-between;align-items:center;padding:10px 12px;border:1px solid #e3e3e3;border-radius:8px;margin-bottom:8px"><div style="display:flex;align-items:center">{grip()}<div><div style="font-size:12px;font-weight:600">{n}</div><div style="margin-top:3px">{bar(100, 7)}</div></div></div><div style="display:flex;gap:10px;align-items:center">{toggle()}<span style="font-size:11px;color:#777"><span>✎</span><span style="margin-left:10px">🗑</span></span></div></div>' for n, _ in rows)
    sections = card(T("Sections", "ส่วนต่างๆ", "區塊"), T("8 on the home page, top to bottom.", "8 ส่วนบนหน้าแรก เรียงจากบนลงล่าง", "首頁共 8 個區塊，由上而下。"), lst)
    add = card(T("Add a section", "เพิ่มส่วน", "新增區塊"), T("New sections start hidden. Fill them in, then switch them on.", "ส่วนใหม่เริ่มต้นเป็นซ่อน กรอกข้อมูลแล้วเปิดใช้", "新區塊預設隱藏。填寫完成後再開啟。"), select("", T("Hero banner (auto-slide)", "แบนเนอร์ hero (สไลด์อัตโนมัติ)", "主視覺輪播（自動切換）")) + btn(PLUS + T("Add section", "เพิ่มส่วน", "新增區塊"), dark=True))
    body = stack(head(T("Home page", "หน้าแรก", "首頁"), T("The sections shoppers see, top to bottom. Drag the grip to reorder; hidden sections stay saved.", "ส่วนที่ลูกค้าเห็น เรียงจากบนลงล่าง ลากเพื่อจัดลำดับ ส่วนที่ซ่อนยังคงบันทึกไว้", "顧客看到的區塊，由上而下。拖曳可排序；隱藏的區塊仍會保留。"), mark(1, btn(T("Preview", "ดูตัวอย่าง", "預覽")))), two(mark(2, sections, "top:-8px;right:16px"), mark(4, add), "1fr 330px"))
    screen("5.14", T("Home page · sections", "หน้าแรก · ส่วนต่างๆ", "首頁 · 區塊"), "home", T("Home page", "หน้าแรก", "首頁"), body,
           T("The home page is a stack of sections 9Lab can reorder, hide and edit.", "หน้าแรกคือส่วนต่างๆ ที่ 9Lab จัดลำดับ ซ่อน และแก้ไขได้", "首頁由多個區塊堆疊而成，9Lab 可自行排序、隱藏與編輯。"),
           [T("Preview opens the shop's home page in a new tab.", "ดูตัวอย่าง เปิดหน้าแรกของร้านในแท็บใหม่", "預覽會在新分頁開啟商店首頁。"),
            T("Drag the grip to reorder. The switch shows or hides a section; ✎ edits it (screen 5.15); 🗑 deletes it.", "ลากเพื่อจัดลำดับ สวิตช์แสดง/ซ่อนส่วน ✎ แก้ไข (หน้าจอ 5.15) 🗑 ลบ", "拖曳排序。開關可顯示或隱藏區塊；✎ 編輯（畫面 5.15）；🗑 刪除。"),
            T("Section types: hero slides, trust strip, image tiles, products, feature, shop by category.", "ชนิดของส่วน: สไลด์ hero แถบจุดขาย ภาพกระเบื้อง สินค้า ฟีเจอร์ เลือกซื้อตามหมวดหมู่", "區塊類型：主視覺輪播、信任列、圖片磚、商品、特色區、依分類選購。"),
            T("Add a section: pick a type; it starts hidden until filled in and switched on.", "เพิ่มส่วน: เลือกชนิด จะเริ่มเป็นซ่อนจนกว่าจะกรอกและเปิดใช้", "新增區塊：選擇類型；填寫完成並開啟前預設隱藏。")], min_h=760)


def s_home_edit():
    slide = lambda: (f'<div style="display:flex;gap:12px;padding:10px;border:1px solid #e3e3e3;border-radius:8px;margin-bottom:8px">{grip()}{thumb(56)}<div style="flex:1">{field("", T("Autumn barrier care", "ดูแลเกราะผิวรับฤดูใบไม้ร่วง", "秋季屏障修護"), h=26)}{field("", "/products", h=26)}<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">{field("", T("FOR DRY & SENSITIVE SKIN", "สำหรับผิวแห้งและแพ้ง่าย", "適合乾性與敏感肌"), h=26)}{field("", T("Shop Now", "ช้อปเลย", "立即選購"), h=26)}</div></div></div>')
    hero = card(T("Hero banner (auto-slide)", "แบนเนอร์ hero (สไลด์อัตโนมัติ)", "主視覺輪播（自動切換）"), T("Images are resized when uploaded. Links are a path like /products or an https:// address.", "รูปจะถูกย่อเมื่ออัปโหลด ลิงก์คือพาธ เช่น /products หรือที่อยู่ https://", "圖片上傳時會自動縮圖。連結可填路徑（如 /products）或 https:// 網址。"),
                mark(1, f'<div style="border:1px solid #c4c4c4;border-radius:6px;height:30px;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:600;margin-bottom:10px">{T("Upload slide images", "อัปโหลดรูปสไลด์", "上傳輪播圖片")}</div>', "top:-8px;right:-6px") + mark(2, slide() + slide(), "top:-8px;right:-6px") + btn(T("Save section", "บันทึกส่วนนี้", "儲存區塊"), dark=True, small=True))
    pt = lambda ic, a, b: f'<div style="display:flex;gap:10px;padding:10px;border:1px solid #e3e3e3;border-radius:8px;margin-bottom:8px">{grip()}<div style="flex:1">{select("", ic, "130px")}{field("", a, h=26)}{field("", b, h=26)}</div></div>'
    trust = card(T("Trust strip (4 selling points, desktop)", "แถบจุดขาย (4 ข้อ เดสก์ท็อป)", "信任列（4 個賣點，桌機）"), T("Shown as a row of up to 4 selling points under the hero, on desktop only.", "แสดงเป็นแถวจุดขายสูงสุด 4 ข้อใต้ hero เฉพาะบนเดสก์ท็อป", "最多 4 個賣點，顯示在主視覺下方，僅限桌機。"),
                 mark(3, pt(T("Flask", "ขวดทดลอง", "燒瓶"), T("Evidence-based Formula", "สูตรที่มีหลักฐานรองรับ", "有實證依據的配方"), T("Science-backed, visible results", "ได้รับการพิสูจน์ทางวิทยาศาสตร์ เห็นผลชัด", "科學驗證，效果看得見")) + pt(T("Leaf", "ใบไม้", "葉子"), T("Gentle & Skin-friendly", "อ่อนโยนและเป็นมิตรกับผิว", "溫和親膚"), T("For sensitive skin", "สำหรับผิวแพ้ง่าย", "適合敏感肌")), "top:-8px;right:-6px") + btn(PLUS + T("Add point", "เพิ่มข้อ", "新增重點"), small=True))
    body = stack(head(T("Home page", "หน้าแรก", "首頁") + "<span> · </span>" + T("edit a section", "แก้ไขส่วน", "編輯區塊"), T("Two examples of the section editors: hero slides (left) and the trust strip (right).", "ตัวอย่างหน้าแก้ไขส่วน 2 แบบ: สไลด์ hero (ซ้าย) และแถบจุดขาย (ขวา)", "兩種區塊編輯器範例：主視覺輪播（左）與信任列（右）。"), btn(T("Preview", "ดูตัวอย่าง", "預覽"))), f'<div style="display:grid;grid-template-columns:1.4fr 1fr;gap:16px;align-items:start">{hero}{trust}</div>')
    screen("5.15", T("Home page · edit a section", "หน้าแรก · แก้ไขส่วน", "首頁 · 編輯區塊"), "home", [T("Home page", "หน้าแรก", "首頁"), T("Hero banner (auto-slide)", "แบนเนอร์ hero (สไลด์อัตโนมัติ)", "主視覺輪播（自動切換）")], body,
           T("Each section type has its own editor; every text on the banner is editable.", "แต่ละชนิดของส่วนมีหน้าแก้ไขของตัวเอง ข้อความบนแบนเนอร์แก้ได้ทั้งหมด", "每種區塊都有專屬編輯器；橫幅上的所有文字皆可編輯。"),
           [T("Upload several slide images at once; they are resized automatically.", "อัปโหลดรูปสไลด์ได้หลายรูปพร้อมกัน ระบบย่อขนาดให้อัตโนมัติ", "可一次上傳多張輪播圖片，會自動縮圖。"),
            T("Per slide: picture, link, small heading, title, text and button label. Drag the grip to reorder slides; 🗑 removes one.", "ต่อสไลด์: รูป ลิงก์ หัวข้อเล็ก ชื่อ ข้อความ และปุ่ม ลากเพื่อจัดลำดับ 🗑 ลบสไลด์", "每張輪播：圖片、連結、小標、標題、文字與按鈕文字。拖曳可排序；🗑 可移除。"),
            T("Trust strip: up to 4 short points, each with an icon (flask, leaf, shield, recycle), a title and a line of text.", "แถบจุดขาย: สูงสุด 4 ข้อสั้น ๆ แต่ละข้อมีไอคอน (ขวดทดลอง ใบไม้ โล่ รีไซเคิล) หัวข้อ และข้อความ 1 บรรทัด", "信任列：最多 4 個簡短重點，各有圖示（燒瓶、葉子、盾牌、回收）、標題與一行文字。")], min_h=760)


def s_content():
    ann = card(T("Announcement bar", "แถบประกาศ", "公告列"), T("The thin bar above the header. With several lines it moves every 4 seconds. Drag the grip to reorder. Up to 10.", "แถบบางเหนือส่วนหัว มีหลายบรรทัดจะเลื่อนทุก 4 วินาที ลากเพื่อจัดลำดับ สูงสุด 10 บรรทัด", "頁首上方的細條。多行時每 4 秒切換。可拖曳排序，最多 10 行。"),
               "".join(f'<div style="display:flex;gap:8px;align-items:center;margin-bottom:6px">{grip()}<div style="flex:1;height:28px;border:1px solid #c4c4c4;border-radius:6px;display:flex;align-items:center;padding:0 10px;font-size:12px">{t_}</div><div style="width:130px;height:28px;border:1px solid #c4c4c4;border-radius:6px;display:flex;align-items:center;padding:0 10px;font-size:11px;color:#999">/products</div></div>' for t_ in [T("Free shipping on orders over NT$1,500", "ส่งฟรีเมื่อสั่งครบ NT$1,500", "訂單滿 NT$1,500 免運"), T("Add us on LINE for a NT$100 coupon", "เพิ่มเพื่อน LINE รับคูปอง NT$100", "加入 LINE 好友領 NT$100 優惠券")])
               + f'<div style="display:flex;gap:8px;margin-top:8px">{btn(PLUS + T("Add line", "เพิ่มบรรทัด", "新增一行"), small=True)}{btn(T("Save announcement", "บันทึกประกาศ", "儲存公告"), dark=True, small=True)}</div>')
    social = card(T("Social links", "ลิงก์โซเชียล", "社群連結"), T("Shown in the footer. Leave one empty to hide it.", "แสดงที่ท้ายเว็บ เว้นว่างเพื่อซ่อน", "顯示於頁尾。留空即隱藏。"), field("Instagram", "https://www.instagram.com/") + field("LINE", "https://line.me/") + btn(T("Save social links", "บันทึกลิงก์โซเชียล", "儲存社群連結"), dark=True, small=True))
    popup = card(T("Welcome popup", "ป๊อปอัปต้อนรับ", "歡迎彈窗"), T("Shown on the home page to visitors who aren't signed in. Closing it hides it for 7 days; rewriting it shows it again.", "แสดงบนหน้าแรกกับผู้เยี่ยมชมที่ยังไม่ได้เข้าสู่ระบบ ปิดแล้วซ่อน 7 วัน แก้ข้อความจะแสดงใหม่", "向未登入的訪客顯示於首頁。關閉後隱藏 7 天；改寫內容後會再次顯示。"),
                 f'<div style="display:flex;gap:10px;align-items:center;margin-bottom:10px">{toggle()}<span style="font-size:12px">{T("Show the popup", "แสดงป๊อปอัป", "顯示彈窗")}</span></div>' + field(T("Title", "หัวข้อ", "標題"), "Join 9Lab Rewards") + field(T("Text", "ข้อความ", "文字"), None, h=44, area=True) + f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">{field(T("Button label", "ข้อความปุ่ม", "按鈕文字"), T("Join now", "สมัครเลย", "立即加入"))}{field(T("Button link", "ลิงก์ปุ่ม", "按鈕連結"), "/login")}</div>')
    pop = card(T("Popular searches", "คำค้นยอดนิยม", "熱門搜尋"), T("Shown when a shopper opens search and on the no-results page. One per line, up to 8.", "แสดงเมื่อเปิดค้นหาและในหน้าไม่พบผลลัพธ์ หนึ่งบรรทัดต่อหนึ่งคำ สูงสุด 8", "顧客開啟搜尋與無結果頁時顯示。每行一個，最多 8 個。"), field("", "toner / vitamin c / sunscreen", h=70, area=True))
    menu = card(T("Member menu & footer links", "เมนูสมาชิกและลิงก์ท้ายเว็บ", "會員選單與頁尾連結"), T("The dropdown under Account, and the links at the bottom of every page. Drag to reorder.", "เมนูที่เปิดจาก Account และลิงก์ท้ายทุกหน้า ลากเพื่อจัดลำดับ", "「帳號」下的選單，以及每頁底部的連結。可拖曳排序。"),
                "".join(f'<div style="display:flex;gap:8px;align-items:center;margin-bottom:6px">{grip()}<div style="flex:1;height:28px;border:1px solid #c4c4c4;border-radius:6px;display:flex;align-items:center;padding:0 10px;font-size:12px">{a}</div><div style="width:160px;height:28px;border:1px solid #c4c4c4;border-radius:6px;display:flex;align-items:center;padding:0 10px;font-size:11px;color:#888">{b}</div>{toggle()}</div>' for a, b in [(T("About us", "เกี่ยวกับเรา", "關於我們"), "/pages/about"), (T("FAQ", "คำถามที่พบบ่อย", "常見問題"), "/pages/faq"), (T("Shipping & returns", "การจัดส่งและคืนสินค้า", "運送與退貨"), "/pages/shipping-returns")]))
    body = stack(head(T("Announcement & menus", "ประกาศและเมนู", "公告與選單"), T("What shoppers see around every page. Each card saves on its own and goes live straight away.", "สิ่งที่ลูกค้าเห็นรอบทุกหน้า แต่ละการ์ดบันทึกเอง และมีผลทันที", "顧客在每個頁面周圍看到的內容。每張卡片各自儲存並立即上線。")), f'<div style="display:grid;grid-template-columns:2fr 1fr;gap:14px;align-items:start">{mark(1, ann)}{social}</div>', f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;align-items:start">{mark(2, popup)}{stack(pop, mark(3, menu))}</div>')
    screen("5.16", T("Announcement & menus", "ประกาศและเมนู", "公告與選單"), "content", T("Announcement & menus", "ประกาศและเมนู", "公告與選單"), body,
           T("The small texts and links around the shop, all editable.", "ข้อความและลิงก์เล็ก ๆ รอบร้านที่แก้ไขได้ทั้งหมด", "商店周圍的小段文字與連結，皆可編輯。"),
           [T("Announcement bar: up to 10 lines above the header, each with an optional link; several lines rotate.", "แถบประกาศ: สูงสุด 10 บรรทัดเหนือส่วนหัว แต่ละบรรทัดใส่ลิงก์ได้ หลายบรรทัดจะหมุนเวียน", "公告列：頁首上方最多 10 行，每行可附連結；多行會輪播。"),
            T("Welcome popup: title, text, button and link; switch it off any time.", "ป๊อปอัปต้อนรับ: หัวข้อ ข้อความ ปุ่ม และลิงก์ ปิดได้ทุกเมื่อ", "歡迎彈窗：標題、文字、按鈕與連結；可隨時關閉。"),
            T("Member menu and footer links: label, address and a switch for each; a link to a page that is still a draft stays hidden. Also on this screen: popular searches and social links.", "เมนูสมาชิกและลิงก์ท้ายเว็บ: แต่ละรายการมีชื่อ ที่อยู่ และสวิตช์ ลิงก์ไปหน้าที่ยังเป็นฉบับร่างจะถูกซ่อน และในหน้านี้ยังมีคำค้นยอดนิยมและลิงก์โซเชียล", "會員選單與頁尾連結：每項有名稱、位址與開關；連到草稿頁面的連結會保持隱藏。此畫面也可編輯熱門搜尋與社群連結。")], min_h=820)


def s_pages():
    lst = table([T("Page", "หน้า", "頁面"), T("Address", "ที่อยู่", "位址"), T("Status", "สถานะ", "狀態"), T("Last edited", "แก้ไขล่าสุด", "最後編輯")], [[80, 100, chip(T("Live", "เผยแพร่แล้ว", "已上線"), True), 80]] * 2 + [[80, 100, chip(T("Draft", "ฉบับร่าง", "草稿")), 80]], [1.5, 2, 1, 1.5])
    edit = card(T("Edit page", "แก้ไขหน้า", "編輯頁面"), T("Plain text only. A blank line starts a new paragraph, ## makes a heading, - makes a bullet.", "ข้อความล้วนเท่านั้น บรรทัดว่างเริ่มย่อหน้าใหม่ ## ทำเป็นหัวข้อ - ทำเป็นหัวข้อย่อย", "僅限純文字。空白行開始新段落，## 為標題，- 為項目符號。"),
                field(T("Title", "หัวข้อ", "標題"), "About us") + field(T("Address", "ที่อยู่", "位址"), "about", hint="<span>/pages/about</span><span> · </span><span>" + T("changing it breaks links people already have", "การเปลี่ยนจะทำให้ลิงก์เดิมใช้ไม่ได้", "更改會讓已有的連結失效") + "</span>") + mark(2, field(T("Text", "ข้อความ", "內容"), None, h=70, area=True), "top:-6px;right:-6px")
                + mark(3, f'<div style="display:flex;gap:10px;align-items:center;margin:4px 0 12px">{toggle()}<span style="font-size:12px">{T("Live (visible on the site)", "เผยแพร่ (ผู้เยี่ยมชมเห็น)", "上線（網站上可見）")}</span><span style="font-size:10px;color:#888">{T("Drafts show “not found” to visitors, and footer links to them stay hidden.", "ฉบับร่างจะแสดง “ไม่พบหน้า” กับผู้เยี่ยมชม และลิงก์ท้ายเว็บจะถูกซ่อน", "草稿對訪客顯示「找不到頁面」，頁尾連結也會隱藏。")}</span></div>', "top:-8px;right:-6px")
                + f'<div style="display:flex;justify-content:space-between">{btn(T("Save", "บันทึก", "儲存"), dark=True, small=True)}{btn(T("Delete page", "ลบหน้า", "刪除頁面"), danger=True, small=True)}</div>', w="640px")
    body = stack(head(T("Pages", "หน้าเนื้อหา", "頁面"), T("About us, FAQ, shipping & returns, privacy… A page is only visible once you switch it on.", "เกี่ยวกับเรา คำถามที่พบบ่อย การจัดส่งและคืนสินค้า ความเป็นส่วนตัว… หน้าจะแสดงเมื่อเปิดใช้เท่านั้น", "關於我們、常見問題、運送與退貨、隱私權… 頁面開啟後才會顯示。"), mark(1, btn(PLUS + T("New page", "หน้าใหม่", "新增頁面"), dark=True))), lst, f'<div style="font-size:11px;color:#777">{T("Clicking a row opens the editor below.", "กดแถวเพื่อเปิดหน้าแก้ไขด้านล่าง", "點擊列即可開啟下方的編輯器。")}</div>', edit)
    screen("5.17", T("Pages · list and editor", "หน้าเนื้อหา · รายการและตัวแก้ไข", "頁面 · 列表與編輯"), "pages", T("Pages", "หน้าเนื้อหา", "頁面"), body,
           T("Text pages such as About, Customer info, Shipping & returns, FAQ and Privacy.", "หน้าข้อความ เช่น เกี่ยวกับเรา ข้อมูลลูกค้า การจัดส่งและคืนสินค้า คำถามที่พบบ่อย และความเป็นส่วนตัว", "文字頁面，例如關於我們、顧客資訊、運送與退貨、常見問題與隱私權政策。"),
           [T("New page: title and address, then the text.", "หน้าใหม่: ใส่หัวข้อและที่อยู่ แล้วเขียนข้อความ", "新增頁面：填寫標題與位址，再撰寫內容。"),
            T("Text is plain: blank line = new paragraph, ## = heading, - = bullet. No HTML is accepted.", "ข้อความล้วน: บรรทัดว่าง = ย่อหน้าใหม่ ## = หัวข้อ - = หัวข้อย่อย ไม่รับ HTML", "純文字：空白行＝新段落，## ＝標題，- ＝項目符號。不接受 HTML。"),
            T("Live switch: a page is invisible to shoppers until it is switched on; footer links to drafts stay hidden.", "สวิตช์เผยแพร่: หน้าจะไม่แสดงกับลูกค้าจนกว่าจะเปิดใช้ ลิงก์ท้ายเว็บไปยังฉบับร่างจะถูกซ่อน", "上線開關：開啟前顧客看不到該頁面；連到草稿的頁尾連結會隱藏。")], min_h=860)


def s_settings():
    ship = card(T("Shipping", "การจัดส่ง", "運費"), T("Prices in whole NT$. They apply to every new order; orders already placed keep the price they were charged.", "ราคาเป็น NT$ เต็มจำนวน ใช้กับทุกออเดอร์ใหม่ ออเดอร์ที่สั่งแล้วคงราคาเดิม", "價格為整數 NT$，適用於所有新訂單；已成立的訂單維持原收費。"),
                field(T("7-ELEVEN store pickup fee (NT$)", "ค่ารับที่ 7-ELEVEN (NT$)", "7-ELEVEN 取貨運費 (NT$)"), "60") + field(T("Home delivery fee (NT$)", "ค่าส่งถึงบ้าน (NT$)", "宅配運費 (NT$)"), "100")
                + field(T("Free shipping from (NT$)", "ส่งฟรีเมื่อสั่งครบ (NT$)", "免運門檻 (NT$)"), "1500", hint=T("Orders at or above this product subtotal ship free (before any coupon).", "ออเดอร์ที่ยอดสินค้าถึงจำนวนนี้ส่งฟรี (ก่อนหักคูปอง)", "商品小計達此金額即免運（折扣前）。")) + btn(T("Save shipping", "บันทึกค่าส่ง", "儲存運費"), dark=True, small=True))
    note = card(T("Purchase notice", "ประกาศก่อนสั่งซื้อ", "購買須知"), T("Shown to shoppers above the Place order button. Plain text; line breaks are kept.", "แสดงเหนือปุ่ม Place order ข้อความล้วน เก็บการขึ้นบรรทัดไว้", "顯示在「送出訂單」按鈕上方。純文字，保留換行。"),
                field(T("Notice", "ประกาศ", "須知"), None, h=70, area=True) + f'<div style="display:flex;gap:8px">{btn(T("Save notice", "บันทึกประกาศ", "儲存須知"), dark=True, small=True)}{btn(T("Use the original wording", "ใช้ข้อความเดิม", "還原預設文字"), small=True)}</div>')
    body = stack(head(T("Settings", "ตั้งค่า", "設定"), T("Each card saves on its own and applies to new checkouts straight away.", "แต่ละการ์ดบันทึกเอง และใช้กับการชำระเงินใหม่ทันที", "每張卡片各自儲存，並立即套用到新的結帳。")), f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start">{mark(1, ship)}{mark(2, note)}</div>')
    screen("5.18", T("Settings", "ตั้งค่า", "設定"), "settings", T("Settings", "ตั้งค่า", "設定"), body,
           T("The few numbers and sentences that shoppers meet at checkout.", "ตัวเลขและข้อความไม่กี่อย่างที่ลูกค้าพบตอนชำระเงิน", "顧客在結帳時會看到的少數數字與文字。"),
           [T("Shipping fees and the free-shipping amount. New prices apply to new orders only.", "ค่าส่งและยอดที่ส่งฟรี ราคาใหม่ใช้กับออเดอร์ใหม่เท่านั้น", "運費與免運門檻。新價格只適用於新訂單。"),
            T("The notice above the Place order button (for example the real-name rule for pickup); one click restores the original wording.", "ประกาศเหนือปุ่ม Place order (เช่น กฎต้องใช้ชื่อจริงตอนรับของ) กดครั้งเดียวคืนข้อความเดิมได้", "「送出訂單」按鈕上方的須知（例如取貨需用真實姓名）；一鍵即可還原預設文字。")], min_h=460)


for fn in (s_dashboard, s_orders, s_order_detail, s_members, s_member_detail, s_coupons, s_coupon_edit, s_addons, s_products, s_product_edit, s_categories, s_reviews, s_notify, s_home, s_home_edit, s_content, s_pages, s_settings):
    fn()

# ---------- write the fragment into src/wireframe.html ----------
title = T("Back office (admin)", "หลังบ้าน (ผู้ดูแล)", "後台（管理）")
sub = T("Desktop wireframes of the admin panel that is already built", "Wireframe เดสก์ท็อปของระบบหลังบ้านที่สร้างเสร็จแล้ว", "已完成後台的桌機 Wireframe")
frag = ('<!-- admin-wf:start -->\n<section id="row5" style="padding:56px 80px 120px;width:max-content">\n'
        f'<div style="display:flex;align-items:baseline;gap:20px;margin-bottom:36px;border-bottom:2px solid #111;padding-bottom:14px"><b style="font-size:44px">{T("Row 5", "แถว 5", "第 5 列")}</b><span style="font-size:24px;color:#333">{title}</span><span style="font-size:15px;color:#666">{sub}</span></div>\n'
        '<div style="display:grid;grid-template-columns:repeat(3,1200px);gap:72px 64px;align-items:start">\n' + "\n".join(SCREENS) + "\n</div>\n</section>\n<!-- admin-wf:end -->")

wf = ROOT / "src" / "wireframe.html"
s = wf.read_text(encoding="utf-8")
if "<!-- admin-wf:start -->" in s:
    s = re.sub(r"<!-- admin-wf:start -->.*?<!-- admin-wf:end -->", lambda m: frag, s, flags=re.S)
else:
    i = s.index('<section id="row4"')
    j = s.index("</section>", i) + len("</section>")
    s = s[:j] + "\n" + frag + s[j:]
wf.write_text(s, encoding="utf-8")

for k, f in ((0, "th"), (1, "zh-Hant")):
    p = ROOT / "i18n" / f"{f}.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    added = 0
    for en, tr in TR.items():
        if en not in d:
            d[en] = tr[k]
            added += 1
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f, "translations added:", added)
print("screens:", len(SCREENS), "strings:", len(TR))
