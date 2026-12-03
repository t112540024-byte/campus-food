import streamlit as st
import json
import database
from cart import Cart
import order

# 初始化資料庫
database.init_db()

if "cart" not in st.session_state:
    st.session_state.cart = Cart()

st.set_page_config(page_title="智慧學餐快速點餐系統", page_icon="🍱", layout="wide")

# 自訂圓角卡片與按鈕 CSS
st.markdown("""
    <style>
    .stButton>button {
        border-radius: 10px;
        font-weight: bold;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 15px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        background-color: #FFFFFF;
    }
    </style>
""", unsafe_allow_html=True)

# 餐點圖片與描述對照表
ITEM_DETAILS = {
    "招牌雞腿飯": ("🍗", "現炸酥脆大雞腿搭配三樣季節時蔬", "https://images.unsplash.com/photo-1626082927389-6cd097cdc6ec?w=500&q=80"),
    "香酥排骨飯": ("🥩", "古早味秘製醃料厚切排骨，外酥內嫩", "https://images.unsplash.com/photo-1604908176997-125f25cc6f3d?w=500&q=80"),
    "牛肉起司堡": ("🍔", "100% 純牛肉漢堡排搭配濃郁切達起司", "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=500&q=80"),
    "日式豬排丼": ("🍛", "金黃炸豬排淋上滑嫩蛋汁與特製丼飯醬", "https://images.unsplash.com/photo-1580476262798-bddd9f4b7369?w=500&q=80"),
    "古早味紅茶": ("🧋", "決明子麥香紅茶，清涼解膩（微糖少冰）", "https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=500&q=80"),
}

# 頂部橫幅 Banner
st.markdown("""
    <div style="background: linear-gradient(90deg, #FF6B35 0%, #FF9F1C 100%);
                padding: 24px; border-radius: 16px; color: white; margin-bottom: 20px;">
        <h1 style="margin:0; color: white;">🍱 智慧學餐快速點餐系統</h1>
        <p style="margin:5px 0 0 0; font-size: 16px; opacity: 0.95;">
            免排隊線上預訂 ｜ 客製化加料 ｜ 備餐進度即時追蹤
        </p>
    </div>
""", unsafe_allow_html=True)

# 側邊欄導覽
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3448/3448609.png", width=80)
    st.title("功能導覽")
    page = st.radio("請選擇服務項目", ["🛒 學生線上點餐", "🔍 查詢取餐進度", "👨‍🍳 店家後台管理"])
    st.divider()
    cart_count = sum(i["qty"] for i in st.session_state.cart.items)
    st.metric(label="🛍️ 購物車目前餐點數", value=f"{cart_count} 份", delta=f"${st.session_state.cart.get_total()}")

# ==========================================
# 頁面 1：學生線上點餐
# ==========================================
if page == "🛒 學生線上點餐":
    left_col, right_col = st.columns([2.2, 1], gap="large")

    with left_col:
        st.subheader("🔥 今日精選菜單")
        menu_items = database.get_all_menu()

        cols = st.columns(2)
        for idx, (item_id, name, price, stock) in enumerate(menu_items):
            emoji, desc, img_url = ITEM_DETAILS.get(
                name,
                ("🍽️", "現點現做美味餐點", "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=500&q=80")
            )

            with cols[idx % 2]:
                with st.container(border=True):
                    st.image(img_url, use_container_width=True)
                    st.markdown(f"### {emoji} {name}")
                    st.caption(desc)

                    c_price, c_stock = st.columns(2)
                    c_price.markdown(f"#### **`${price}`**")
                    if stock > 0:
                        c_stock.markdown(f"<p style='text-align:right; color:#2EC4B6; font-weight:bold;'>剩餘 {stock} 份</p>", unsafe_allow_html=True)
                    else:
                        c_stock.markdown("<p style='text-align:right; color:#E71D36; font-weight:bold;'>❌ 已售完</p>", unsafe_allow_html=True)

                    if stock > 0:
                        with st.expander("➕ 選擇數量與客製化加料"):
                            qty = st.number_input("購買數量", min_value=1, max_value=stock, value=1, key=f"qty_{item_id}")
                            add_cheese = st.checkbox("🧀 加起司 (+$10)", key=f"c_{item_id}")
                            add_large = st.checkbox("🍚 份量加大 (+$15)", key=f"l_{item_id}")

                            if st.button("加入購物車", key=f"btn_{item_id}", use_container_width=True, type="primary"):
                                opts = []
                                if add_cheese:
                                    opts.append("1")
                                if add_large:
                                    opts.append("2")
                                if st.session_state.cart.add_item(item_id, qty, opts):
                                    st.toast(f"✅ 已將 {name} x{qty} 加入購物車！", icon="🛒")
                                    st.rerun()

    with right_col:
        with st.container(border=True):
            st.subheader("🛍️ 我的購物車")
            cart = st.session_state.cart

            if not cart.items:
                st.info("尚未選購餐點，請從左側點擊加入！")
            else:
                for idx, item in enumerate(cart.items):
                    opt_str = f" `{', '.join(item['options'])}`" if item["options"] else ""
                    c1, c2 = st.columns([4, 1])
                    c1.markdown(f"**{item['name']}** x{item['qty']}{opt_str}  \n小計：**${item['subtotal']}**")
                    if c2.button("🗑️", key=f"del_{idx}", help="移除此項目"):
                        cart.remove_item(idx)
                        st.rerun()
                    st.divider()

                st.metric("應付總金額", f"${cart.get_total()}")
                if st.button("🚀 確認送出訂單", type="primary", use_container_width=True):
                    pickup_num = order.create_order(cart)
                    if pickup_num:
                        st.balloons()
                        st.success(f"🎉 下單成功！請記住您的取餐號碼：\n# 🎫 {pickup_num}")

# ==========================================
# 頁面 2：查詢取餐進度
# ==========================================
elif page == "🔍 查詢取餐進度":
    st.subheader("🎫 即時取餐進度追蹤")
    with st.container(border=True):
        col_in, col_btn = st.columns([3, 1])
        pickup_input = col_in.text_input("請輸入取餐號碼", placeholder="例如：A1130-384", label_visibility="collapsed").strip().upper()
        search_clicked = col_btn.button("🔍 查詢進度", type="primary", use_container_width=True)

        if search_clicked and pickup_input:
            result = database.get_order_by_pickup(pickup_input)
            if not result:
                st.error("❌ 找不到此取餐號碼，請確認是否輸入正確。")
            else:
                _, number, items_json, total_price, status = result
                st.divider()

                progress_map = {"已接單": 33, "備餐中": 66, "可取餐": 100, "已完成": 100, "已取消": 0}
                st.markdown(f"### 取餐號碼：`{number}` ｜ 目前狀態：**【 {status} 】**")
                st.progress(progress_map.get(status, 0))

                if status == "可取餐":
                    st.success("🔔 您的餐點已經準備好囉！請前往取餐櫃台領取！")
                elif status == "備餐中":
                    st.warning("👨‍🍳 廚房正在為您現做餐點，請稍候片刻...")

                items = json.loads(items_json)
                for i in items:
                    opt_str = f" ({', '.join(i['options'])})" if i["options"] else ""
                    st.write(f"• {i['name']}{opt_str} x{i['qty']} — **${i['subtotal']}**")
                st.markdown(f"#### 💰 總金額：`${total_price}`")

# ==========================================
# 頁面 3：店家後台管理
# ==========================================
elif page == "👨‍🍳 店家後台管理":
    st.subheader("📊 店家營運與接單看板")
    orders = database.get_all_orders()

    total_revenue = sum(o[3] for o in orders if o[4] != "已取消")
    pending_count = sum(1 for o in orders if o[4] in ["已接單", "備餐中"])
    m1, m2, m3 = st.columns(3)
    m1.metric("📋 累積總訂單數", f"{len(orders)} 筆")
    m2.metric("🔥 待製作餐點訂單", f"{pending_count} 筆")
    m3.metric("💵 今日總營業額", f"${total_revenue}")

    st.divider()

    if not orders:
        st.info("目前尚無任何顧客訂單。")
    else:
        for oid, number, items_json, total, status in orders:
            with st.container(border=True):
                c1, c2, c3 = st.columns([2, 2, 1])
                c1.markdown(f"#### 🎫 `{number}` (訂單 #{oid})")
                items = json.loads(items_json)
                for i in items:
                    opt_str = f" ({', '.join(i['options'])})" if i["options"] else ""
                    c1.write(f"• {i['name']}{opt_str} x{i['qty']}")

                status_list = ["已接單", "備餐中", "可取餐", "已完成", "已取消"]
                new_status = c2.selectbox("更新製作進度", status_list, index=status_list.index(status), key=f"st_{oid}")
                c2.caption(f"訂單金額：**${total}**")

                c3.write("")
                c3.write("")
                if c3.button("儲存狀態", key=f"upd_{oid}", type="primary", use_container_width=True):
                    database.update_order_status(oid, new_status)
                    st.toast(f"✅ 訂單 {number} 已更新為【{new_status}】！")
                    st.rerun()