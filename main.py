"""AquaBasket - Su Sepeti (Streamlit sürümü)

Çalıştırmak için:
    pip install -r requirements.txt
    streamlit run app.py
"""
import random
from datetime import datetime

import streamlit as st

# ---------------------------------------------------------------------------
# Ürünler: (id, emoji, kategori, litre, ad)
# Değerler Water Footprint Network ortalamalarına dayanan yaklaşık değerlerdir.
# ---------------------------------------------------------------------------
PRODUCTS = [
    ("tshirt", "👕", "Giyim", 2720, "Pamuklu tişört"),
    ("jeans", "👖", "Giyim", 8000, "Kot pantolon"),
    ("shoes", "👞", "Giyim", 8000, "Deri ayakkabı"),
    ("burger", "🍔", "Gıda", 2400, "Hamburger"),
    ("pizza", "🍕", "Gıda", 1260, "Pizza (Margherita)"),
    ("choc", "🍫", "Gıda", 1700, "Çikolata (100 g)"),
    ("cheese", "🧀", "Gıda", 500, "Peynir (100 g)"),
    ("rice", "🍚", "Gıda", 2500, "Pirinç (1 kg)"),
    ("egg", "🥚", "Gıda", 196, "Yumurta (1 adet)"),
    ("banana", "🍌", "Gıda", 160, "Muz (1 adet)"),
    ("apple", "🍎", "Gıda", 125, "Elma (1 adet)"),
    ("bread", "🍞", "Gıda", 40, "Ekmek (1 dilim)"),
    ("tomato", "🍅", "Gıda", 13, "Domates (1 adet)"),
    ("coffee", "☕", "İçecek", 140, "Kahve (1 fincan)"),
    ("milk", "🥛", "İçecek", 255, "Süt (1 bardak)"),
    ("oj", "🧃", "İçecek", 200, "Portakal suyu (1 bardak)"),
    ("tea", "🍵", "İçecek", 30, "Çay (1 fincan)"),
    ("phone", "📱", "Diğer", 12760, "Akıllı telefon"),
    ("paper", "📄", "Diğer", 10, "A4 kâğıt (1 yaprak)"),
]
BY_ID = {p[0]: p for p in PRODUCTS}
DAILY_FOOTPRINT = 3800  # ortalama bir insanın günlük su ayak izi (L)


def fmt(n: float) -> str:
    """5260 -> '5.260' (Türkçe binlik ayracı)."""
    return f"{round(n):,}".replace(",", ".")


# ---------------------------------------------------------------------------
# Durum (state)
# ---------------------------------------------------------------------------
st.set_page_config(page_title="AquaBasket", page_icon="💧", layout="centered")

if "screen" not in st.session_state:
    st.session_state.screen = "welcome"
if "basket" not in st.session_state:
    st.session_state.basket = {}  # {urun_id: adet}
if "receipt" not in st.session_state:
    st.session_state.receipt = None


def go(screen: str):
    st.session_state.screen = screen


def change_qty(pid: str, delta: int):
    q = st.session_state.basket.get(pid, 0) + delta
    if q <= 0:
        st.session_state.basket.pop(pid, None)
    else:
        st.session_state.basket[pid] = min(q, 99)


def remove(pid: str):
    st.session_state.basket.pop(pid, None)


def basket_lines():
    return [(BY_ID[pid], q) for pid, q in st.session_state.basket.items() if q > 0]


def basket_total() -> int:
    return sum(p[3] * q for p, q in basket_lines())


def basket_count() -> int:
    return sum(q for _, q in basket_lines())


def checkout():
    st.session_state.receipt = {
        "no": random.randint(100000, 999999),
        "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "lines": [(p[0], q) for p, q in basket_lines()],
    }
    go("receipt")


def new_shopping():
    st.session_state.basket = {}
    st.session_state.receipt = None
    go("shop")


# ---------------------------------------------------------------------------
# Biraz stil
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .big-total {font-size: 2rem; font-weight: 800; color: #0a6ea8;}
    .liters {font-size: 1.3rem; font-weight: 700; color: #0a6ea8;}
    .emoji {font-size: 2.6rem; text-align: center;}
    .receipt {
        background: #fffdf7; color: #1d2327; font-family: monospace;
        padding: 22px 20px; max-width: 380px; margin: 0 auto;
        box-shadow: 0 10px 28px rgba(0,0,0,.18); border-radius: 4px;
    }
    .receipt .row {display: flex; justify-content: space-between; gap: 10px;}
    .receipt .dash {border-top: 1px dashed #888; margin: 10px 0;}
    .receipt .center {text-align: center;}
    .receipt .total {font-size: 1.4rem; font-weight: 700;}
    </style>
    """,
    unsafe_allow_html=True,
)


def total_bar():
    """Her ekranın üstünde görünen canlı toplam."""
    tot = basket_total()
    st.progress(min(tot / DAILY_FOOTPRINT, 1.0),
                text=f"💧 Toplam su ayak izi: {fmt(tot)} L · {basket_count()} ürün")


# ---------------------------------------------------------------------------
# Ekran 1 - Welcome
# ---------------------------------------------------------------------------
def welcome_page():
    st.markdown("<div class='emoji' style='font-size:5rem'>💧🧺</div>", unsafe_allow_html=True)
    st.markdown("<h1 style='text-align:center;color:#07466e'>AquaBasket</h1>", unsafe_allow_html=True)
    st.markdown(
        "<h4 style='text-align:center'>Do you know how much water is hidden in your shopping basket?</h4>",
        unsafe_allow_html=True,
    )
    st.write(
        "Ürünleri sepetine ekle, fiyat yerine **litre cinsinden su ayak izini** gör. "
        "Alışverişi bitirince sana bir **su fişi** verelim."
    )

    with st.container(border=True):
        st.caption("ÖRNEK SEPET")
        example = [("tshirt", 1), ("burger", 1), ("coffee", 1)]
        for pid, q in example:
            p = BY_ID[pid]
            c1, c2 = st.columns([3, 1])
            c1.write(f"{p[1]} {q} × {p[4]}")
            c2.write(f"{fmt(p[3] * q)} L")
        c1, c2 = st.columns([3, 1])
        c1.markdown("**Toplam**")
        c2.markdown(f"**{fmt(sum(BY_ID[i][3] * q for i, q in example))} L**")

    st.button("Start Shopping →", type="primary", use_container_width=True,
              on_click=go, args=("shop",))


# ---------------------------------------------------------------------------
# Ekran 2 - Shopping
# ---------------------------------------------------------------------------
def shopping_page():
    top1, top2 = st.columns([3, 1])
    top1.title("🛒 Mağaza")
    top2.button(f"🧺 Sepetim ({basket_count()})", on_click=go, args=("basket",),
                use_container_width=True)
    total_bar()

    query = st.text_input("Ürün ara", placeholder="Ürün ara…", label_visibility="collapsed")
    category = st.radio("Kategori", ["Tümü", "Gıda", "İçecek", "Giyim", "Diğer"],
                        horizontal=True, label_visibility="collapsed")

    items = [p for p in PRODUCTS
             if (category == "Tümü" or p[2] == category)
             and query.lower() in p[4].lower()]
    if not items:
        st.info("Bu aramayla eşleşen ürün yok.")
        return

    cols = st.columns(2)
    for i, (pid, emoji, cat, liters, name) in enumerate(items):
        with cols[i % 2].container(border=True):
            st.markdown(f"<div class='emoji'>{emoji}</div>", unsafe_allow_html=True)
            st.markdown(f"**{name}**  \n<small>{cat}</small>", unsafe_allow_html=True)
            st.markdown(f"<div class='liters'>💧 {fmt(liters)} L</div>", unsafe_allow_html=True)
            q = st.session_state.basket.get(pid, 0)
            b1, b2, b3 = st.columns([1, 1, 1])
            b1.button("−", key=f"dec_{pid}", on_click=change_qty, args=(pid, -1),
                      disabled=q == 0, use_container_width=True)
            b2.markdown(f"<div style='text-align:center;font-weight:700;padding-top:6px'>{q}</div>",
                        unsafe_allow_html=True)
            b3.button("+", key=f"inc_{pid}", on_click=change_qty, args=(pid, 1),
                      use_container_width=True)


# ---------------------------------------------------------------------------
# Ekran 3 - My Basket
# ---------------------------------------------------------------------------
def basket_page():
    top1, top2 = st.columns([3, 1])
    top1.title("🧺 Sepetim")
    top2.button("← Mağaza", on_click=go, args=("shop",), use_container_width=True)

    lines = sorted(basket_lines(), key=lambda x: x[0][3] * x[1], reverse=True)
    if not lines:
        st.info("Sepetin boş. Mağazadan ürün ekledikçe su ayak izin burada birikecek.")
        st.button("Mağazaya git", type="primary", on_click=go, args=("shop",))
        return

    for p, q in lines:
        pid, emoji, cat, liters, name = p
        with st.container(border=True):
            c1, c2, c3, c4, c5, c6 = st.columns([1, 4, 1, 1, 1, 2])
            c1.markdown(f"<div style='font-size:2rem'>{emoji}</div>", unsafe_allow_html=True)
            c2.markdown(f"**{name}**  \n{fmt(liters)} L × {q}")
            c3.button("−", key=f"bdec_{pid}", on_click=change_qty, args=(pid, -1))
            c4.markdown(f"<div style='padding-top:6px;font-weight:700'>{q}</div>", unsafe_allow_html=True)
            c5.button("+", key=f"binc_{pid}", on_click=change_qty, args=(pid, 1))
            c6.markdown(f"<div class='liters'>{fmt(liters * q)} L</div>", unsafe_allow_html=True)
            c6.button("Çıkar", key=f"del_{pid}", on_click=remove, args=(pid,))

    tot = basket_total()
    st.markdown(f"Toplam su ayak izi<br><span class='big-total'>{fmt(tot)} L</span>",
                unsafe_allow_html=True)

    # Kategoriye göre dağılım
    by_cat = {}
    for p, q in lines:
        by_cat[p[2]] = by_cat.get(p[2], 0) + p[3] * q
    st.caption("KATEGORİYE GÖRE")
    st.bar_chart(by_cat, horizontal=True, y_label="", x_label="Litre")

    top_p, top_q = lines[0]
    pct = round(top_p[3] * top_q / tot * 100)
    st.info(f"En çok su tüketen ürün: **{top_p[4]}** (toplamın %{pct}'i). "
            "Bunu azaltmak en büyük farkı yaratır.")
    st.info(f"Bu sepet, ortalama bir insanın **{tot / DAILY_FOOTPRINT:.1f}** günlük "
            "su ayak izine eşit.".replace(".", ",", 1))

    st.button("🧾 Checkout", type="primary", use_container_width=True, on_click=checkout)


# ---------------------------------------------------------------------------
# Ekran 4 - Water Receipt
# ---------------------------------------------------------------------------
def receipt_page():
    r = st.session_state.receipt
    if not r:
        go("basket")
        st.rerun()

    lines = [(BY_ID[pid], q) for pid, q in r["lines"]]
    tot = sum(p[3] * q for p, q in lines)
    count = sum(q for _, q in lines)

    rows = "".join(
        f"<div class='row'><span>{q} × {p[4]}</span><span>{fmt(p[3] * q)} L</span></div>"
        for p, q in lines
    )
    equivalents = [
        ("🚿", "duş (8 dk)", tot / 65),
        ("🧴", "pet şişe (1,5 L)", tot / 1.5),
        ("🛁", "dolu küvet", tot / 150),
        ("🥤", "günlük içme suyu (2 L)", tot / 2),
    ]
    eq_rows = "".join(
        f"<div class='row'><span>{icon} {label}</span><b>{fmt(v)}</b></div>"
        for icon, label, v in equivalents
    )
    barcode = "".join(
        f"<span style='display:inline-block;width:{random.Random(r['no'] + i).randint(1, 3)}px;"
        f"height:42px;background:#1d2327;margin-right:2px'></span>"
        for i in range(40)
    )

    st.markdown(
        f"""
        <div class="receipt">
          <div class="center" style="font-size:2rem">💧</div>
          <div class="center" style="font-size:1.3rem;font-weight:700;letter-spacing:.12em">AQUABASKET</div>
          <div class="center">SU FİŞİ</div>
          <div class="dash"></div>
          <div class="row"><span>Fiş No</span><span>#{r['no']}</span></div>
          <div class="row"><span>Tarih</span><span>{r['date']}</span></div>
          <div class="dash"></div>
          {rows}
          <div class="dash"></div>
          <div class="row"><span>{count} kalem ürün</span><span></span></div>
          <div class="row" style="align-items:baseline"><b>TOPLAM SU</b><span class="total">{fmt(tot)} L</span></div>
          <div class="dash"></div>
          <div>BU KADAR SU ŞUNA EŞİT:</div>
          {eq_rows}
          <div class="dash"></div>
          <div class="center"><b>Suyu koru, geleceği koru.</b></div>
          <div class="center" style="margin-top:8px">{barcode}</div>
          <div class="center">{' '.join(str(r['no']))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")
    c1, c2 = st.columns(2)
    c1.button("Sepeti Düzenle", on_click=go, args=("basket",), use_container_width=True)
    c2.button("Yeni Alışveriş", type="primary", on_click=new_shopping, use_container_width=True)
    st.caption("Değerler Water Footprint Network ortalamalarına dayanan yaklaşık değerlerdir.")


# ---------------------------------------------------------------------------
# Yönlendirme
# ---------------------------------------------------------------------------
PAGES = {
    "welcome": welcome_page,
    "shop": shopping_page,
    "basket": basket_page,
    "receipt": receipt_page,
}
PAGES[st.session_state.screen]()
