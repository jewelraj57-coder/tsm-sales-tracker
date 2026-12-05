import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime, timedelta

# পেজ কনফিগারেশন
st.set_page_config(page_title="ফ্রেশ সেলস ও টার্গেট ট্র্যাকার", page_icon="📊", layout="wide")

# লোকাল ডেটা সেভ করার ফাইল (সেশন চলাকালীন ডেটা ধরে রাখার জন্য)
DATA_FILE = "sales_data.json"

# ডিফল্ট সেটিংস ও ডেটা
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
    "records": []  # প্রতিটি এন্ট্রি: date, sr, type (order/sales), pen, stationery, khata, memo
}

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return DEFAULT_DATA

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data
rates = data["rates"]

def calc_taka(pen, stat, khata):
    return (pen * rates["pen"]) + (stat * rates["stationery"]) + (khata * rates["khata"])

# --- সাইডবার: রেট ও টার্গেট সেটিংস ---
with st.sidebar:
    st.header("⚙️ রেট ও কাস্টমাইজেশন")
    with st.expander("পণ্যের রেট পরিবর্তন করুন", expanded=False):
        pen_rate = st.number_input("কলম (প্রতি পিস ৳)", value=float(rates["pen"]), step=0.5)
        stat_rate = st.number_input("স্টেশনারি (প্রতি পিস ৳)", value=float(rates["stationery"]), step=0.5)
        khata_rate = st.number_input("খাতা (প্রতি টন ৳)", value=float(rates["khata"]), step=5000.0)
        if st.button("রেট আপডেট করুন"):
            data["rates"] = {"pen": pen_rate, "stationery": stat_rate, "khata": khata_rate}
            save_data(data)
            st.success("রেট আপডেট হয়েছে!")
            st.rerun()

    with st.expander("এসআর-দের মাসিক ও দৈনিক টার্গেট সেট করুন"):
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

    st.info("💡 নোট: Streamlit Cloud ফ্রি হোস্টিংয়ে অ্যাপ রিস্টার্ট হলে সাময়িক ডেটা রিসেট হতে পারে। স্থায়ী ব্যাকআপের জন্য ড্যাশবোর্ড থেকে CSV ডাউনলোড করে রাখুন।")

# --- মেইন হেডার ---
st.title("📊 ফ্রেশ সেলস ও টার্গেট ট্র্যাকার (TSO ড্যাশবোর্ড)")
selected_date = st.date_input("তারিখ নির্বাচন করুন", datetime.today())
date_str = selected_date.strftime("%Y-%m-%d")
yesterday_str = (selected_date - timedelta(days=1)).strftime("%Y-%m-%d")
current_month_prefix = selected_date.strftime("%Y-%m")

# ট্যাব তৈরি
tab1, tab2, tab3, tab4 = st.tabs([
    "🏠 মাসিক ও দৈনিক ড্যাশবোর্ড", 
    "✍️ অর্ডার ও সেলস এন্ট্রি", 
    "👤 একক এসআর রিপোর্ট কার্ড", 
    "📲 দুপুর ও বিকেলের সামারি"
])

# --- ট্যাব ১: মাসিক ও দৈনিক ড্যাশবোর্ড ---
with tab1:
    st.subheader(f"সকল এসআর-এর সামগ্রিক হিসাব ({selected_date.strftime('%d %B, %Y')})")
    
    summary_rows = []
    total_m_target_tk = 0
    total_m_sales_tk = 0
    total_d_target_tk = 0
    total_d_sales_tk = 0
    total_d_order_tk = 0
    total_d_memos = 0

    for sr in data["srs"]:
        # মাসিক সেলস হিসাব
        m_recs = [r for r in data["records"] if r["sr"] == sr and r["date"].startswith(current_month_prefix) and r["type"] == "sales"]
        m_pen_s = sum(r["pen"] for r in m_recs)
        m_stat_s = sum(r["stationery"] for r in m_recs)
        m_khata_s = sum(r["khata"] for r in m_recs)
        m_sales_tk = calc_taka(m_pen_s, m_stat_s, m_khata_s)

        mt = data["monthly_targets"][sr]
        m_target_tk = calc_taka(mt["pen"], mt["stationery"], mt["khata"])
        m_shortfall_tk = max(0, m_target_tk - m_sales_tk)
        m_ach_pct = (m_sales_tk / m_target_tk * 100) if m_target_tk > 0 else 0

        # দৈনিক সেলস ও অর্ডার হিসাব
        d_sales_recs = [r for r in data["records"] if r["sr"] == sr and r["date"] == date_str and r["type"] == "sales"]
        d_order_recs = [r for r in data["records"] if r["sr"] == sr and r["date"] == date_str and r["type"] == "order"]

        d_sales_tk = sum(calc_taka(r["pen"], r["stationery"], r["khata"]) for r in d_sales_recs)
        d_order_tk = sum(calc_taka(r["pen"], r["stationery"], r["khata"]) for r in d_order_recs)
        d_memos = sum(r["memo"] for r in d_order_recs) + sum(r["memo"] for r in d_sales_recs)

        dt = data["daily_targets"][sr]
        d_target_tk = calc_taka(dt["pen"], dt["stationery"], dt["khata"])
        d_shortfall_tk = max(0, d_target_tk - d_sales_tk)

        total_m_target_tk += m_target_tk
        total_m_sales_tk += m_sales_tk
        total_d_target_tk += d_target_tk
        total_d_sales_tk += d_sales_tk
        total_d_order_tk += d_order_tk
        total_d_memos += d_memos

        summary_rows.append({
            "এসআর নাম": sr,
            "মাসিক টার্গেট (৳)": round(m_target_tk),
            "মাসিক সেলস (৳)": round(m_sales_tk),
            "মাসিক অর্জন (%)": f"{m_ach_pct:.1f}%",
            "মাসিক শর্টফল (৳)": round(m_shortfall_tk),
            "দৈনিক টার্গেট (৳)": round(d_target_tk),
            "আজকের অর্ডার (৳)": round(d_order_tk),
            "আজকের সেলস (৳)": round(d_sales_tk),
            "দৈনিক শর্টফল (৳)": round(d_shortfall_tk),
            "মেমো সংখ্যা": d_memos
        })

    # টপ KPI কার্ডস
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("মোট মাসিক টার্গেট", f"৳ {total_m_target_tk:,.0f}")
    m_total_pct = (total_m_sales_tk / total_m_target_tk * 100) if total_m_target_tk > 0 else 0
    c2.metric("মোট মাসিক সেলস", f"৳ {total_m_sales_tk:,.0f}", f"{m_total_pct:.1f}% অর্জন")
    c3.metric("মোট মাসিক শর্টফল", f"৳ {max(0, total_m_target_tk - total_m_sales_tk):,.0f}", delta_color="inverse")
    c4.metric("আজকের অর্ডার / সেলস", f"৳ {total_d_order_tk:,.0f} / ৳ {total_d_sales_tk:,.0f}", f"মোট মেমো: {total_d_memos}")

    st.divider()
    df_summary = pd.DataFrame(summary_rows)
    st.dataframe(df_summary, use_container_width=True, hide_index=True)

    # ব্যাকআপ ডাউনলোড বাটন
    csv_data = df_summary.to_csv(index=False).encode('utf-8-sig')
    st.download_button("📥 আজকের রিপোর্ট CSV ডাউনলোড করুন", data=csv_data, file_name=f"fresh_report_{date_str}.csv", mime="text/csv")

# --- ট্যাব ২: অর্ডার ও সেলস এন্ট্রি ---
with tab2:
    st.subheader("দৈনিক অর্ডার এবং ডেলিভারি সেলস এন্ট্রি")
    
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown("### ১. নতুন এন্ট্রি দিন")
        entry_sr = st.selectbox("বিক্রয় প্রতিনিধি (SR)", data["srs"], key="entry_sr")
        entry_type = st.radio("এন্ট্রির ধরন", ["আজকের নতুন অর্ডার (Order)", "আজকের ডেলিভারি সেলস (Sales)"], horizontal=True)
        type_code = "order" if "Order" in entry_type else "sales"
        
        e_pen = st.number_input("কলম (পিস)", min_value=0, step=10)
        e_stat = st.number_input("স্টেশনারি (পিস)", min_value=0, step=10)
        e_khata = st.number_input("খাতা (টন - যেমন 0.05 বা 0.125)", min_value=0.0, step=0.005, format="%.3f")
        e_memo = st.number_input("মেমো সংখ্যা", min_value=0, step=1)
        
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
                "memo": e_memo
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
                        "memo": r["memo"]
                    })
                save_data(data)
                st.success("গতকালের সকল অর্ডার আজকের সেলস হিসেবে যোগ হয়েছে!")
                st.rerun()
        else:
            st.warning(f"গতকাল ({yesterday_str}) কোনো অর্ডার এন্ট্রি পাওয়া যায়নি।")

# --- ট্যাব ৩: একক এসআর রিপোর্ট কার্ড ---
with tab3:
    st.subheader("ব্যক্তিগত এসআর পারফরম্যান্স রিপোর্ট কার্ড")
    chosen_sr = st.selectbox("যার রিপোর্ট দেখতে চান তাকে নির্বাচন করুন", data["srs"], key="indiv_sr")
    
    # দৈনিক ও মাসিক বিস্তারিত হিসাব
    d_ord = [r for r in data["records"] if r["sr"] == chosen_sr and r["date"] == date_str and r["type"] == "order"]
    d_sal = [r for r in data["records"] if r["sr"] == chosen_sr and r["date"] == date_str and r["type"] == "sales"]
    m_sal = [r for r in data["records"] if r["sr"] == chosen_sr and r["date"].startswith(current_month_prefix) and r["type"] == "sales"]
    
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
                round(max(0.0, dt["khata"] - d_khata_s), 3)
            ]
        })
        st.table(df_indiv_d)

    with col_b:
        st.markdown(f"#### 📆 মাসিক হিসাব ({current_month_prefix})")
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
                round(max(0.0, mt["khata"] - m_khata_s), 3)
            ]
        })
        st.table(df_indiv_m)

# --- ট্যাব ৪: দুপুর ও বিকেলের সামারি ---
with tab4:
    st.subheader("📲 হোয়াটসঅ্যাপ গ্রুপে শেয়ার করার সামারি রিপোর্ট")
    
    c_noon, c_eve = st.columns(2)
    
    with c_noon:
        st.markdown("### ☀️ দুপুরের হাফ সামারি (Half Summary)")
        noon_lines = [f"*ফ্রেশ সেলস টিম - দুপুরের হাফ সামারি*", f"তারিখ: {selected_date.strftime('%d/%m/%Y')}", "-"*30]
        tot_n_ord, tot_n_memo = 0, 0
        for sr in data["srs"]:
            ords = [r for r in data["records"] if r["sr"] == sr and r["date"] == date_str and r["type"] == "order"]
            tk = sum(calc_taka(r["pen"], r["stationery"], r["khata"]) for r in ords)
            mm = sum(r["memo"] for r in ords)
            tot_n_ord += tk
            tot_n_memo += mm
            noon_lines.append(f"• {sr}: অর্ডার ৳{tk:,.0f} | মেমো: {mm}টি")
        noon_lines.append("-"*30)
        noon_lines.append(f"*মোট দুপুরের অর্ডার: ৳{tot_n_ord:,.0f} (মেমো: {tot_n_memo}টি)*")
        noon_text = "\n".join(noon_lines)
        st.text_area("কপি করে হোয়াটসঅ্যাপে দিন:", value=noon_text, height=280)

    with c_eve:
        st.markdown("### 🌆 বিকেলের ফুল সামারি (Full Summary)")
        eve_lines = [f"*ফ্রেশ সেলস টিম - বিকেলের ফুল সামারি*", f"তারিখ: {selected_date.strftime('%d/%m/%Y')}", "-"*30]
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
        eve_lines.append("-"*30)
        eve_lines.append(f"*মোট আজকের সেলস: ৳{tot_e_sal:,.0f}*")
        eve_lines.append(f"*মোট আজকের অর্ডার: ৳{tot_e_ord:,.0f}*")
        eve_lines.append(f"*মোট মেমো: {tot_e_memo}টি*")
        eve_text = "\n".join(eve_lines)
        st.text_area("কপি করে হোয়াটসঅ্যাপে দিন:", value=eve_text, height=280)
