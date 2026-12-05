import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime, timedelta
import gspread
from google.oauth2.service_account import Credentials

st.set_page_config(page_title="ফ্রেশ সেলস ও টার্গেট ট্র্যাকার", page_icon="📊", layout="wide")

# --- ছোট, চ্যাপ্টা ও আকর্ষণীয় বক্স এবং রেসপন্সিভ CSS ---
st.markdown(
    """
<style>
    .stNumberInput input, .stTextInput input, .stSelectbox div[data-baseweb="select"] {
        padding-top: 2px !important;
        padding-bottom: 2px !important;
        font-size: 13px !important;
        min-height: 32px !important;
    }
    /* ৪টি ছোট ও কম উচ্চতার KPI বক্স গ্রিড */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 8px;
        margin-top: 6px;
        margin-bottom: 10px;
    }
    .kpi-box {
        background: linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%);
        border: 1px solid #cbd5e1;
        border-top: 3px solid #1e3a8a;
        border-radius: 8px;
        padding: 7px 9px;
        box-shadow: 0 2px 5px rgba(0, 0, 0, 0.05);
        min-width: 0;
    }
    .kpi-box.sales-box {
        border-top-color: #15803d;
        background: linear-gradient(135deg, #ffffff 0%, #f0fdf4 100%);
    }
    .kpi-box.short-box {
        border-top-color: #dc2626;
        background: linear-gradient(135deg, #ffffff 0%, #fef2f2 100%);
    }
    .kpi-box.today-box {
        border-top-color: #0369a1;
        background: linear-gradient(135deg, #ffffff 0%, #f0f9ff 100%);
    }
    .kpi-title {
        font-size: 11px;
        font-weight: 600;
        color: #475569;
        margin-bottom: 2px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .kpi-val {
        font-size: 14.5px;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.2;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .kpi-sub {
        font-size: 10.5px;
        font-weight: 600;
        color: #334155;
        margin-top: 2px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .kpi-sub.good { color: #15803d; }
    .kpi-sub.bad { color: #dc2626; }
    .kpi-sub.info { color: #0369a1; }

    /* রেসপন্সিভ টেবিল র‍্যাপার */
    .table-wrapper {
        width: 100%;
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
        border-radius: 10px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        border: 1px solid #cbd5e1;
        margin-top: 6px;
        margin-bottom: 14px;
    }
    .fresh-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 13px;
        text-align: right;
        background-color: #ffffff;
        white-space: nowrap;
    }
    .fresh-table thead tr {
        background: linear-gradient(90deg, #0f172a 0%, #1e3a8a 100%);
        color: #ffffff;
        font-weight: 600;
    }
    .fresh-table th {
        padding: 8px 9px;
        border-right: 1px solid rgba(255,255,255,0.15);
        text-align: center;
        font-size: 12px;
    }
    .fresh-table td {
        padding: 6px 9px;
        border-bottom: 1px solid #e2e8f0;
        border-right: 1px solid #f1f5f9;
        color: #1e293b;
    }
    .fresh-table tbody tr:nth-child(even) {
        background-color: #f8fafc;
    }
    .fresh-table tbody tr:hover {
        background-color: #eff6ff;
        transition: 0.15s ease-in-out;
    }
    .fresh-table td.sr-col, .fresh-table th.sr-col-head {
        text-align: left;
        font-weight: 700;
        position: sticky;
        left: 0;
        z-index: 2;
    }
    .fresh-table td.sr-col {
        color: #0f172a;
        background-color: #f1f5f9;
        box-shadow: 2px 0 4px rgba(0,0,0,0.05);
    }
    .fresh-table th.sr-col-head {
        background: #0f172a;
        color: #ffffff;
    }
    .fresh-table tfoot tr {
        background-color: #fef3c7;
        font-weight: 700;
        border-top: 2px solid #f59e0b;
    }
    .fresh-table tfoot td {
        padding: 8px 9px;
        color: #78350f;
    }
    .badge-good {
        background-color: #dcfce7;
        color: #166534;
        padding: 2px 6px;
        border-radius: 10px;
        font-weight: 700;
        font-size: 11.5px;
    }
    .badge-mid {
        background-color: #fef9c3;
        color: #854d0e;
        padding: 2px 6px;
        border-radius: 10px;
        font-weight: 700;
        font-size: 11.5px;
    }
    .badge-low {
        background-color: #fee2e2;
        color: #991b1b;
        padding: 2px 6px;
        border-radius: 10px;
        font-weight: 700;
        font-size: 11.5px;
    }
    .shortfall-txt { color: #dc2626; font-weight: 600; }
    .order-txt { color: #0369a1; font-weight: 600; }
    .sales-txt { color: #15803d; font-weight: 600; }
    .grand-txt { color: #4338ca; font-weight: 700; }

    /* মোবাইল স্ক্রিনে ২×২ ছোট ও কম উচ্চতার বক্স */
    @media (max-width: 768px) {
        .block-container {
            padding-top: 0.9rem !important;
            padding-left: 0.5rem !important;
            padding-right: 0.5rem !important;
            padding-bottom: 1.2rem !important;
        }
        h1 {
            font-size: 1.15rem !important;
            line-height: 1.25 !important;
            margin-bottom: 0.35rem !important;
        }
        h2, h3, .stSubheader {
            font-size: 0.95rem !important;
            margin-top: 0.25rem !important;
            margin-bottom: 0.35rem !important;
        }
        .kpi-grid {
            grid-template-columns: repeat(2, 1fr);
            gap: 6px;
        }
        .kpi-box {
            padding: 5px 7px;
            border-radius: 7px;
        }
        .kpi-title {
            font-size: 10px;
        }
        .kpi-val {
            font-size: 12.5px;
        }
        .kpi-sub {
            font-size: 9.5px;
        }
        .fresh-table {
            font-size: 11px;
        }
        .fresh-table th {
            padding: 6px 6px;
            font-size: 10.5px;
        }
        .fresh-table td, .fresh-table tfoot td {
            padding: 5px 6px;
        }
        .badge-good, .badge-mid, .badge-low {
            font-size: 10px;
            padding: 1px 5px;
        }
        button[data-baseweb="tab"] {
            padding-left: 6px !important;
            padding-right: 6px !important;
            font-size: 11px !important;
        }
    }
</style>
""",
    unsafe_allow_html=True,
)

LOCAL_BACKUP_FILE = "sales_data.json"

DEFAULT_DATA = {
    "rates": {"pen": 5.0, "stationery": 4.0, "khata": 200000.0},
    "srs": ["আল-আমিন", "নাজমুল", "তাইজুল", "কামরুল", "মোয়াজ্জেম", "মামুন"],
    "monthly_targets": {
        "আল-আমিন": {"pen": 20000, "stationery": 15000, "khata": 2.5},
        "নাজমুল": {"pen": 18000, "stationery": 12000, "khata": 2.0},
        "তাইজুল": {"pen": 22000, "stationery": 16000, "khata": 3.0},
        "কামরুল": {"pen": 15000, "stationery": 10000, "khata": 1.8},
        "মোয়াজ্জেম": {"pen": 19000, "stationery": 14000, "khata": 2.2},
        "মামুন": {"pen": 17000, "stationery": 13000, "khata": 2.0},
    },
    "daily_targets": {
        "আল-আমিন": {"pen": 800, "stationery": 600, "khata": 0.10},
        "নাজমুল": {"pen": 700, "stationery": 500, "khata": 0.08},
        "তাইজুল": {"pen": 850, "stationery": 650, "khata": 0.12},
        "কামরুল": {"pen": 600, "stationery": 400, "khata": 0.07},
        "মোয়াজ্জেম": {"pen": 750, "stationery": 550, "khata": 0.09},
        "মামুন": {"pen": 680, "stationery": 500, "khata": 0.08},
    },
    "records": [],
}


def get_gsheet_client():
    if "gcp_service_account" not in st.secrets or "sheet_url" not in st.secrets:
        return None, None
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_info(st.secrets["gcp_service_account"], scopes=scopes)
    client = gspread.authorize(creds)
    spreadsheet = client.open_by_url(st.secrets["sheet_url"])
    return client, spreadsheet


def ensure_sr_keys(d):
    default_m = {"pen": 15000, "stationery": 10000, "khata": 2.0}
    default_d = {"pen": 600, "stationery": 400, "khata": 0.08}
    d.setdefault("monthly_targets", {})
    d.setdefault("daily_targets", {})
    d.setdefault("records", [])
    for sr in d.get("srs", []):
        if sr not in d["monthly_targets"]:
            d["monthly_targets"][sr] = default_m.copy()
        if sr not in d["daily_targets"]:
            d["daily_targets"][sr] = default_d.copy()
    return d


def load_data():
    try:
        _, spreadsheet = get_gsheet_client()
        if spreadsheet is not None:
            try:
                ws_state = spreadsheet.worksheet("app_state")
                raw_json = ws_state.acell("A1").value
                if raw_json:
                    return ensure_sr_keys(json.loads(raw_json))
            except gspread.WorksheetNotFound:
                pass
    except Exception as e:
        st.warning(f"Google Sheet থেকে ডেটা লোড করতে সমস্যা হয়েছে: {e}")

    if os.path.exists(LOCAL_BACKUP_FILE):
        with open(LOCAL_BACKUP_FILE, "r", encoding="utf-8") as f:
            return ensure_sr_keys(json.load(f))
    return ensure_sr_keys(DEFAULT_DATA.copy())


def save_data(d):
    ensure_sr_keys(d)
    with open(LOCAL_BACKUP_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=4)

    try:
        _, spreadsheet = get_gsheet_client()
        if spreadsheet is not None:
            try:
                ws_state = spreadsheet.worksheet("app_state")
            except gspread.WorksheetNotFound:
                ws_state = spreadsheet.add_worksheet(title="app_state", rows=10, cols=5)
            ws_state.update("A1", [[json.dumps(d, ensure_ascii=False)]])
    except Exception as e:
        st.error(f"Google Sheets-এ সেভ করতে সমস্যা হয়েছে: {e}")


if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data
rates = data["rates"]


def calc_taka(pen, stat, khata):
    return (pen * rates["pen"]) + (stat * rates["stationery"]) + (khata * rates["khata"])


def add_sr(sr_name):
    sr_name = sr_name.strip()
    if not sr_name:
        return False, "এসআর-এর নাম খালি রাখা যাবে না।"
    if sr_name in data["srs"]:
        return False, f"'{sr_name}' ইতিমধ্যে তালিকায় আছেন।"
    data["srs"].append(sr_name)
    ensure_sr_keys(data)
    save_data(data)
    return True, f"নতুন এসআর '{sr_name}' সফলভাবে যোগ করা হয়েছে!"


def replace_or_delete_sr(old_name, new_name):
    new_name = new_name.strip()
    if not new_name:
        return False, "নতুন এসআর-এর নাম লিখুন।"
    if len(data["srs"]) <= 1 and new_name != old_name:
        return False, "কমপক্ষে ১ জন এসআর তালিকায় থাকতে হবে।"

    merged_count = 0
    for rec in data["records"]:
        if rec.get("sr") == old_name:
            rec["sr"] = new_name
            merged_count += 1

    old_m = data["monthly_targets"].pop(old_name, {"pen": 15000, "stationery": 10000, "khata": 2.0})
    old_d = data["daily_targets"].pop(old_name, {"pen": 600, "stationery": 400, "khata": 0.08})

    if new_name in data["srs"]:
        data["srs"] = [x for x in data["srs"] if x != old_name]
    else:
        data["srs"] = [new_name if x == old_name else x for x in data["srs"]]
        data["monthly_targets"][new_name] = old_m
        data["daily_targets"][new_name] = old_d

    ensure_sr_keys(data)
    save_data(data)
    return True, f"'{old_name}'-এর জায়গায় '{new_name}' বসানো হয়েছে এবং {merged_count}টি পুরনো রেকর্ড '{new_name}'-এর সাথে যুক্ত হয়েছে!"


def pct_badge(pct):
    if pct >= 80:
        cls = "badge-good"
    elif pct >= 50:
        cls = "badge-mid"
    else:
        cls = "badge-low"
    return f'<span class="{cls}">{pct:.1f}%</span>'


# --- সাইডবার ---
with st.sidebar:
    st.header("⚙️ সেটিংস ও কাস্টমাইজেশন")

    with st.expander("👤 এসআর ম্যানেজমেন্ট (অ্যাড / রিপ্লেস ও মার্জ)", expanded=True):
        sr_mode = st.radio(
            "অপশন নির্বাচন করুন",
            ["🔄 ডিলিট করে নতুন এসআর বসান (রেকর্ড যুক্ত হবে)", "➕ নতুন এসআর অ্যাড করুন"],
            horizontal=False,
        )

        if sr_mode.startswith("🔄"):
            target_to_remove = st.selectbox("যে এসআর-কে বাদ দেবেন", data["srs"], key="replace_old_sr")
            replacement_name = st.text_input(
                "তার জায়গায় যে নতুন এসআর-এর নাম বসবে",
                value="",
                placeholder="নতুন এসআর-এর নাম লিখুন",
                key="replace_new_sr",
            )
            st.caption("ℹ️ পুরনো এসআর-এর আগের সব অর্ডার, সেলস ও মেমো তথ্য নতুন এসআর-এর নামের সাথে যুক্ত হয়ে যাবে।")
            if st.button("✅ ডিলিট ও নতুন এসআর সেট করুন", key="btn_replace_sr", type="primary"):
                ok, msg = replace_or_delete_sr(target_to_remove, replacement_name)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.warning(msg)
        else:
            add_name = st.text_input("নতুন এসআর-এর নাম", placeholder="যেমন: সাগর / রাকিব", key="add_sr_input")
            if st.button("এসআর যোগ করুন", key="btn_add_sr", type="primary"):
                ok, msg = add_sr(add_name)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.warning(msg)

    with st.expander("💰 পণ্যের রেট পরিবর্তন করুন", expanded=False):
        pen_rate = st.number_input("কলম (প্রতি পিস ৳)", value=float(rates["pen"]), step=0.5)
        stat_rate = st.number_input("স্টেশনারি (প্রতি পিস ৳)", value=float(rates["stationery"]), step=0.5)
        khata_rate = st.number_input("খাতা (প্রতি টন ৳)", value=float(rates["khata"]), step=5000.0)
        if st.button("রেট আপডেট করুন"):
            data["rates"] = {"pen": pen_rate, "stationery": stat_rate, "khata": khata_rate}
            save_data(data)
            st.success("রেট আপডেট হয়েছে!")
            st.rerun()

    with st.expander("🎯 এসআর-দের মাসিক ও দৈনিক টার্গেট", expanded=False):
        selected_sr_target = st.selectbox("এসআর নির্বাচন করুন", data["srs"], key="target_sr")
        st.subheader("মাসিক টার্গেট")
        m_pen = st.number_input("মাসিক কলম (পিস)", value=int(data["monthly_targets"][selected_sr_target]["pen"]), step=500)
        m_stat = st.number_input("মাসিক স্টেশনারি (পিস)", value=int(data["monthly_targets"][selected_sr_target]["stationery"]), step=500)
        m_khata = st.number_input("মাসিক খাতা (টন)", value=float(data["monthly_targets"][selected_sr_target]["khata"]), step=0.1, format="%.3f")

        st.subheader("দৈনিক টার্গেট")
        d_pen = st.number_input("দৈনিক কলম (পিস)", value=int(data["daily_targets"][selected_sr_target]["pen"]), step=50)
        d_stat = st.number_input("দৈনিক স্টেশনারি (পিস)", value=int(data["daily_targets"][selected_sr_target]["stationery"]), step=50)
        d_khata = st.number_input("দৈনিক খাতা (টন)", value=float(data["daily_targets"][selected_sr_target]["khata"]), step=0.01, format="%.3f")

        if st.button("টার্গেট সেভ করুন"):
            data["monthly_targets"][selected_sr_target] = {"pen": m_pen, "stationery": m_stat, "khata": m_khata}
            data["daily_targets"][selected_sr_target] = {"pen": d_pen, "stationery": d_stat, "khata": d_khata}
            save_data(data)
            st.success(f"{selected_sr_target}-এর টার্গেট সেভ হয়েছে!")
            st.rerun()

    if "gcp_service_account" in st.secrets:
        st.success("☁️ Google Sheets কানেক্টেড (৬ মাসের ডেটা স্থায়ীভাবে সেভ হচ্ছে)")
    else:
        st.warning("⚠️ স্থায়ী ৬ মাসের ডেটার জন্য Streamlit Secrets-এ Google Sheet যুক্ত করুন।")

# --- মেইন হেডার ---
st.title(f"📊 ফ্রেশ সেলস ও টার্গেট ট্র্যাকার ({len(data['srs'])} জন এসআর)")

col_d1, col_d2 = st.columns(2)
selected_date = col_d1.date_input("তারিখ নির্বাচন করুন", datetime.today())

last_6_months = []
base_d = datetime.today().replace(day=1)
for i in range(6):
    y = base_d.year
    m = base_d.month - i
    while m <= 0:
        m += 12
        y -= 1
    last_6_months.append(f"{y:04d}-{m:02d}")

selected_month = col_d2.selectbox("মাসিক হিসাব দেখুন (বিগত ৬ মাস)", last_6_months, index=0)

date_str = selected_date.strftime("%Y-%m-%d")
yesterday_str = (selected_date - timedelta(days=1)).strftime("%Y-%m-%d")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🏠 ড্যাশবোর্ড",
    "✍️ এন্ট্রি",
    "👤 এসআর কার্ড",
    "📲 সামারি",
    "🗂️ ৬ মাসের লগ",
])

with tab1:
    st.subheader(f"সকল এসআর-এর হিসাব ({selected_month} | {date_str})")

    summary_rows = []
    html_rows = []

    total_m_target_tk = 0
    total_m_sales_tk = 0
    total_m_shortfall_tk = 0
    total_d_target_tk = 0
    total_d_order_tk = 0
    total_d_sales_tk = 0
    total_d_shortfall_tk = 0
    total_d_memos = 0
    total_grand_tk = 0

    for sr in data["srs"]:
        m_recs = [r for r in data["records"] if r["sr"] == sr and r["date"].startswith(selected_month) and r["type"] == "sales"]
        m_sales_tk = calc_taka(
            sum(r["pen"] for r in m_recs),
            sum(r["stationery"] for r in m_recs),
            sum(r["khata"] for r in m_recs),
        )
        mt = data["monthly_targets"][sr]
        m_target_tk = calc_taka(mt["pen"], mt["stationery"], mt["khata"])
        m_shortfall_tk = max(0, m_target_tk - m_sales_tk)
        m_ach_pct = (m_sales_tk / m_target_tk * 100) if m_target_tk > 0 else 0

        d_sales_recs = [r for r in data["records"] if r["sr"] == sr and r["date"] == date_str and r["type"] == "sales"]
        d_order_recs = [r for r in data["records"] if r["sr"] == sr and r["date"] == date_str and r["type"] == "order"]

        d_sales_tk = sum(calc_taka(r["pen"], r["stationery"], r["khata"]) for r in d_sales_recs)
        d_order_tk = sum(calc_taka(r["pen"], r["stationery"], r["khata"]) for r in d_order_recs)
        d_memos = sum(r["memo"] for r in d_order_recs) + sum(r["memo"] for r in d_sales_recs)

        dt = data["daily_targets"][sr]
        d_target_tk = calc_taka(dt["pen"], dt["stationery"], dt["khata"])
        d_shortfall_tk = max(0, d_target_tk - d_sales_tk)
        d_ach_pct = (d_sales_tk / d_target_tk * 100) if d_target_tk > 0 else 0

        grand_total_tk = m_sales_tk + d_order_tk

        total_m_target_tk += m_target_tk
        total_m_sales_tk += m_sales_tk
        total_m_shortfall_tk += m_shortfall_tk
        total_d_target_tk += d_target_tk
        total_d_order_tk += d_order_tk
        total_d_sales_tk += d_sales_tk
        total_d_shortfall_tk += d_shortfall_tk
        total_d_memos += d_memos
        total_grand_tk += grand_total_tk

        row_str = (
            f"<tr>"
            f'<td class="sr-col">{sr}</td>'
            f"<td>৳ {d_target_tk:,.0f}</td>"
            f'<td class="order-txt">৳ {d_order_tk:,.0f}</td>'
            f'<td class="sales-txt">৳ {d_sales_tk:,.0f}</td>'
            f'<td class="shortfall-txt">৳ {d_shortfall_tk:,.0f}</td>'
            f'<td style="text-align:center;">{d_memos} টি</td>'
            f'<td style="text-align:center;">{pct_badge(d_ach_pct)}</td>'
            f"<td>৳ {m_target_tk:,.0f}</td>"
            f'<td class="sales-txt">৳ {m_sales_tk:,.0f}</td>'
            f'<td class="shortfall-txt">৳ {m_shortfall_tk:,.0f}</td>'
            f'<td style="text-align:center;">{pct_badge(m_ach_pct)}</td>'
            f'<td class="grand-txt">৳ {grand_total_tk:,.0f}</td>'
            f"</tr>"
        )
        html_rows.append(row_str)

        summary_rows.append({
            "এসআর নাম": sr,
            "দৈনিক টার্গেট (৳)": round(d_target_tk),
            "আজকের অর্ডার (৳)": round(d_order_tk),
            "আজকের সেলস (৳)": round(d_sales_tk),
            "আজকের শর্টফল (৳)": round(d_shortfall_tk),
            "আজকের মেমো": d_memos,
            "আজকের অর্জন (%)": f"{d_ach_pct:.1f}%",
            "মাসিক টার্গেট (৳)": round(m_target_tk),
            "মাসিক সেলস (৳)": round(m_sales_tk),
            "মাসিক শর্টফল (৳)": round(m_shortfall_tk),
            "মাসিক অর্জন (%)": f"{m_ach_pct:.1f}%",
            "মোট টাকার হিসাব (৳)": round(grand_total_tk),
        })

    tot_d_ach = (total_d_sales_tk / total_d_target_tk * 100) if total_d_target_tk > 0 else 0
    tot_m_ach = (total_m_sales_tk / total_m_target_tk * 100) if total_m_target_tk > 0 else 0

    # ৪টি ছোট ও কম উচ্চতার বক্স
    kpi_html = (
        f'<div class="kpi-grid">'
        f'<div class="kpi-box"><div class="kpi-title">মোট মাসিক টার্গেট</div><div class="kpi-val">৳ {total_m_target_tk:,.0f}</div><div class="kpi-sub">{len(data["srs"])} জন এসআর</div></div>'
        f'<div class="kpi-box sales-box"><div class="kpi-title">মোট মাসিক সেলস</div><div class="kpi-val">৳ {total_m_sales_tk:,.0f}</div><div class="kpi-sub good">↑ {tot_m_ach:.1f}% অর্জন</div></div>'
        f'<div class="kpi-box short-box"><div class="kpi-title">মোট মাসিক শর্টফল</div><div class="kpi-val">৳ {total_m_shortfall_tk:,.0f}</div><div class="kpi-sub bad">বাকি টার্গেট</div></div>'
        f'<div class="kpi-box today-box"><div class="kpi-title">আজকের অর্ডার / সেলস</div><div class="kpi-val">৳ {total_d_order_tk:,.0f} / ৳ {total_d_sales_tk:,.0f}</div><div class="kpi-sub info">মেমো: {total_d_memos} টি</div></div>'
        f'</div>'
    )
    st.markdown(kpi_html, unsafe_allow_html=True)

    st.caption("📱 মোবাইলে সব কলাম দেখতে টেবিলের ভেতরে ডানে-বামে সোয়াইপ করুন।")

    rows_joined = "".join(html_rows)
    table_html = (
        f'<div class="table-wrapper">'
        f'<table class="fresh-table">'
        f"<thead><tr>"
        f'<th class="sr-col-head">এসআর নাম</th>'
        f"<th>দৈনিক টার্গেট</th>"
        f"<th>আজকের অর্ডার</th>"
        f"<th>আজকের সেলস</th>"
        f"<th>আজকের শর্টফল</th>"
        f"<th>আজকের মেমো</th>"
        f"<th>আজকের অর্জন</th>"
        f"<th>মাসিক টার্গেট</th>"
        f"<th>মাসিক সেলস</th>"
        f"<th>মাসিক শর্টফল</th>"
        f"<th>মাসিক অর্জন %</th>"
        f"<th>মোট টাকার হিসাব</th>"
        f"</tr></thead>"
        f"<tbody>{rows_joined}</tbody>"
        f"<tfoot><tr>"
        f'<td class="sr-col">সর্বমোট ({len(data["srs"])} জন)</td>'
        f"<td>৳ {total_d_target_tk:,.0f}</td>"
        f"<td>৳ {total_d_order_tk:,.0f}</td>"
        f"<td>৳ {total_d_sales_tk:,.0f}</td>"
        f"<td>৳ {total_d_shortfall_tk:,.0f}</td>"
        f'<td style="text-align:center;">{total_d_memos} টি</td>'
        f'<td style="text-align:center;">{tot_d_ach:.1f}%</td>'
        f"<td>৳ {total_m_target_tk:,.0f}</td>"
        f"<td>৳ {total_m_sales_tk:,.0f}</td>"
        f"<td>৳ {total_m_shortfall_tk:,.0f}</td>"
        f'<td style="text-align:center;">{tot_m_ach:.1f}%</td>'
        f"<td>৳ {total_grand_tk:,.0f}</td>"
        f"</tr></tfoot>"
        f"</table></div>"
    )
    st.markdown(table_html, unsafe_allow_html=True)

    df_summary = pd.DataFrame(summary_rows)
    csv_data = df_summary.to_csv(index=False).encode("utf-8-sig")
    st.download_button("📥 রিপোর্ট CSV ব্যাকআপ ডাউনলোড করুন", data=csv_data, file_name=f"fresh_report_{selected_month}_{date_str}.csv", mime="text/csv")

with tab2:
    st.subheader("দৈনিক অর্ডার এবং ডেলিভারি সেলস এন্ট্রি")
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("### ১. নতুন এন্ট্রি দিন")
        entry_sr = st.selectbox("বিক্রয় প্রতিনিধি (SR)", data["srs"], key="entry_sr")
        entry_type = st.radio("এন্ট্রির ধরন", ["আজকের নতুন অর্ডার (Order)", "আজকের ডেলিভারি সেলস (Sales)"], horizontal=True)
        type_code = "order" if "Order" in entry_type else "sales"

        c_in1, c_in2 = st.columns(2)
        e_pen = c_in1.number_input("কলম (পিস)", min_value=0, step=10)
        e_stat = c_in2.number_input("স্টেশনারি (পিস)", min_value=0, step=10)

        c_in3, c_in4 = st.columns(2)
        e_khata = c_in3.number_input("খাতা (টন - যেমন 0.05)", min_value=0.0, step=0.005, format="%.3f")
        e_memo = c_in4.number_input("মেমো সংখ্যা", min_value=0, step=1)

        preview_tk = calc_taka(e_pen, e_stat, e_khata)
        st.info(f"💰 আনুমানিক মূল্য: **৳ {preview_tk:,.2f}** (খাতা: ৳ {e_khata * rates['khata']:,.0f})")

        if st.button("✅ হিসাব সেভ করুন", type="primary"):
            data["records"].append({
                "date": date_str,
                "sr": entry_sr,
                "type": type_code,
                "pen": e_pen,
                "stationery": e_stat,
                "khata": e_khata,
                "memo": e_memo,
            })
            save_data(data)
            st.success(f"{entry_sr}-এর {entry_type} সফলভাবে সেভ হয়েছে!")
            st.rerun()

    with col_right:
        st.markdown("### ২. গতকালের অর্ডার → আজকের সেলস কনভার্সন")
        st.write(f"গতকালের (**{yesterday_str}**) অর্ডারকৃত পণ্যগুলো সরাসরি আজকের (**{date_str}**) ডেলিভারি সেলস হিসেবে যুক্ত করুন:")

        y_orders = [r for r in data["records"] if r["date"] == yesterday_str and r["type"] == "order"]
        if y_orders:
            df_y = pd.DataFrame(y_orders)
            st.dataframe(df_y[["sr", "pen", "stationery", "khata", "memo"]], use_container_width=True, hide_index=True)
            if st.button("🔄 গতকালের সব অর্ডার আজকের সেলসে কনভার্ট করুন"):
                for r in y_orders:
                    data["records"].append({
                        "date": date_str,
                        "sr": r["sr"],
                        "type": "sales",
                        "pen": r["pen"],
                        "stationery": r["stationery"],
                        "khata": r["khata"],
                        "memo": r["memo"],
                    })
                save_data(data)
                st.success("গতকালের সকল অর্ডার আজকের সেলস হিসেবে যোগ হয়েছে!")
                st.rerun()
        else:
            st.warning(f"গতকাল ({yesterday_str}) কোনো অর্ডার এন্ট্রি পাওয়া যায়নি।")

with tab3:
    st.subheader("ব্যক্তিগত এসআর পারফরম্যান্স রিপোর্ট কার্ড")
    chosen_sr = st.selectbox("যার রিপোর্ট দেখতে চান তাকে নির্বাচন করুন", data["srs"], key="indiv_sr")

    d_ord = [r for r in data["records"] if r["sr"] == chosen_sr and r["date"] == date_str and r["type"] == "order"]
    d_sal = [r for r in data["records"] if r["sr"] == chosen_sr and r["date"] == date_str and r["type"] == "sales"]
    m_sal = [r for r in data["records"] if r["sr"] == chosen_sr and r["date"].startswith(selected_month) and r["type"] == "sales"]

    dt = data["daily_targets"][chosen_sr]
    mt = data["monthly_targets"][chosen_sr]

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(f"#### 📅 দৈনিক হিসাব ({date_str})")
        d_pen_s = sum(r["pen"] for r in d_sal)
        d_stat_s = sum(r["stationery"] for r in d_sal)
        d_khata_s = sum(r["khata"] for r in d_sal)

        d_pen_o = sum(r["pen"] for r in d_ord)
        d_stat_o = sum(r["stationery"] for r in d_ord)
        d_khata_o = sum(r["khata"] for r in d_ord)

        df_indiv_d = pd.DataFrame({
            "পণ্য": ["কলম (পিস)", "স্টেশনারি (পিস)", "খাতা (টন)"],
            "দৈনিক টার্গেট": [dt["pen"], dt["stationery"], dt["khata"]],
            "আজকের অর্ডার": [d_pen_o, d_stat_o, d_khata_o],
            "আজকের সেলস": [d_pen_s, d_stat_s, d_khata_s],
            "দৈনিক শর্টফল": [
                max(0, dt["pen"] - d_pen_s),
                max(0, dt["stationery"] - d_stat_s),
                round(max(0.0, dt["khata"] - d_khata_s), 3),
            ],
        })
        st.table(df_indiv_d)

    with col_b:
        st.markdown(f"#### 📆 মাসিক হিসাব ({selected_month})")
        m_pen_s = sum(r["pen"] for r in m_sal)
        m_stat_s = sum(r["stationery"] for r in m_sal)
        m_khata_s = sum(r["khata"] for r in m_sal)

        df_indiv_m = pd.DataFrame({
            "পণ্য": ["কলম (পিস)", "স্টেশনারি (পিস)", "খাতা (টন)"],
            "মাসিক টার্গেট": [mt["pen"], mt["stationery"], mt["khata"]],
            "মাসিক অর্জন (সেলস)": [m_pen_s, m_stat_s, round(m_khata_s, 3)],
            "মাসিক শর্টফল": [
                max(0, mt["pen"] - m_pen_s),
                max(0, mt["stationery"] - m_stat_s),
                round(max(0.0, mt["khata"] - m_khata_s), 3),
            ],
        })
        st.table(df_indiv_m)

with tab4:
    st.subheader("📲 হোয়াটসঅ্যাপ গ্রুপে শেয়ার করার সামারি রিপোর্ট")
    c_noon, c_eve = st.columns(2)

    with c_noon:
        st.markdown("### ☀️ দুপুরের হাফ সামারি (Half Summary)")
        noon_lines = [f"*ফ্রেশ সেলস টিম - দুপুরের হাফ সামারি*", f"তারিখ: {selected_date.strftime('%d/%m/%Y')}", "-" * 30]
        tot_n_ord, tot_n_memo = 0, 0
        for sr in data["srs"]:
            ords = [r for r in data["records"] if r["sr"] == sr and r["date"] == date_str and r["type"] == "order"]
            tk = sum(calc_taka(r["pen"], r["stationery"], r["khata"]) for r in ords)
            mm = sum(r["memo"] for r in ords)
            tot_n_ord += tk
            tot_n_memo += mm
            noon_lines.append(f"• {sr}: অর্ডার ৳{tk:,.0f} | মেমো: {mm}টি")
        noon_lines.append("-" * 30)
        noon_lines.append(f"*মোট দুপুরের অর্ডার: ৳{tot_n_ord:,.0f} (মেমো: {tot_n_memo}টি)*")
        st.text_area("কপি করে হোয়াটসঅ্যাপে দিন:", value="\n".join(noon_lines), height=280)

    with c_eve:
        st.markdown("### 🌆 বিকেলের ফুল সামারি (Full Summary)")
        eve_lines = [f"*ফ্রেশ সেলস টিম - বিকেলের ফুল সামারি*", f"তারিখ: {selected_date.strftime('%d/%m/%Y')}", "-" * 30]
        tot_e_ord, tot_e_sal, tot_e_memo = 0, 0, 0
        for sr in data["srs"]:
            ords = [r for r in data["records"] if r["sr"] == sr and r["date"] == date_str and r["type"] == "order"]
            sals = [r for r in data["records"] if r["sr"] == sr and r["date"] == date_str and r["type"] == "sales"]
            o_tk = sum(calc_taka(r["pen"], r["stationery"], r["khata"]) for r in ords)
            s_tk = sum(calc_taka(r["pen"], r["stationery"], r["khata"]) for r in sals)
            mm = sum(r["memo"] for r in ords) + sum(r["memo"] for r in sals)
            tot_e_ord += o_tk
            tot_e_sal += s_tk
            tot_e_memo += mm
            eve_lines.append(f"• {sr}: সেলস ৳{s_tk:,.0f} | অর্ডার ৳{o_tk:,.0f} | মেমো: {mm}")
        eve_lines.append("-" * 30)
        eve_lines.append(f"*মোট আজকের সেলস: ৳{tot_e_sal:,.0f}*")
        eve_lines.append(f"*মোট আজকের অর্ডার: ৳{tot_e_ord:,.0f}*")
        eve_lines.append(f"*মোট মেমো: {tot_e_memo}টি*")
        st.text_area("কপি করে হোয়াটসঅ্যাপে দিন:", value="\n".join(eve_lines), height=280)

with tab5:
    st.subheader("🗂️ বিগত ৬ মাসের এন্ট্রি লগ")
    six_month_recs = [r for r in data["records"] if r.get("date", "")[:7] in last_6_months]
    if six_month_recs:
        df_hist = pd.DataFrame(six_month_recs)
        df_hist["টাকা (৳)"] = df_hist.apply(lambda row: round(calc_taka(row["pen"], row["stationery"], row["khata"]), 2), axis=1)
        st.dataframe(df_hist, use_container_width=True, hide_index=True)
        hist_csv = df_hist.to_csv(index=False).encode("utf-8-sig")
        st.download_button("📥 বিগত ৬ মাসের সম্পূর্ণ ডেটা CSV ডাউনলোড করুন", data=hist_csv, file_name="fresh_6_months_history.csv", mime="text/csv")
    else:
        st.info("এখনো কোনো রেকর্ড এন্ট্রি করা হয়নি।")
