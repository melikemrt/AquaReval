"""AquaBasket - Su Sepeti / Water Basket (Streamlit, TR + EN)

Çalıştırmak için / To run:
    pip install -r requirements.txt
    streamlit run main.py
"""
import random
from datetime import datetime
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import streamlit as st

# ---------------------------------------------------------------------------
# ANKET / SURVEY
# Google Forms "önceden doldurulmuş bağlantı"yı buraya yapıştır.
# Bağlantıyı alırken 1. soruya 1234, 2. soruya deneme yazılmış olmalı.
# Boş bırakılırsa fişte anket butonu görünmez.
# ---------------------------------------------------------------------------
SURVEY_PREFILL_LINK = "https://docs.google.com/forms/d/e/1FAIpQLSfdVBhw5iWBmaZSPFNSewegy8wdhB6TDlXejTNLp22gDkFaBw/viewform?usp=pp_url&entry.2103734416=1234&entry.488770651=deneme"
PLACEHOLDER_TOTAL = "1234"
PLACEHOLDER_ITEMS = "deneme"

# ---------------------------------------------------------------------------
# Ürünler / Products: (id, emoji, kategori, litre, Türkçe ad, English name)
# Water Footprint Network ortalamalarına dayanan yaklaşık değerler.
# ---------------------------------------------------------------------------
PRODUCTS = [
    ("tshirt", "👕", "clothes", 2720, "Pamuklu tişört", "Cotton T-shirt"),
    ("jeans", "👖", "clothes", 8000, "Kot pantolon", "Pair of jeans"),
    ("shoes", "👞", "clothes", 8000, "Deri ayakkabı", "Leather shoes"),
    ("burger", "🍔", "food", 2400, "Hamburger", "Hamburger"),
    ("pizza", "🍕", "food", 1260, "Pizza (Margherita)", "Pizza (Margherita)"),
    ("choc", "🍫", "food", 1700, "Çikolata (100 g)", "Chocolate (100 g)"),
    ("cheese", "🧀", "food", 500, "Peynir (100 g)", "Cheese (100 g)"),
    ("rice", "🍚", "food", 2500, "Pirinç (1 kg)", "Rice (1 kg)"),
    ("egg", "🥚", "food", 196, "Yumurta (1 adet)", "Egg (1 piece)"),
    ("banana", "🍌", "food", 160, "Muz (1 adet)", "Banana (1 piece)"),
    ("apple", "🍎", "food", 125, "Elma (1 adet)", "Apple (1 piece)"),
    ("bread", "🍞", "food", 40, "Ekmek (1 dilim)", "Bread (1 slice)"),
    ("tomato", "🍅", "food", 13, "Domates (1 adet)", "Tomato (1 piece)"),
    ("coffee", "☕", "drinks", 140, "Kahve (1 fincan)", "Coffee (1 cup)"),
    ("milk", "🥛", "drinks", 255, "Süt (1 bardak)", "Milk (1 glass)"),
    ("oj", "🧃", "drinks", 200, "Portakal suyu (1 bardak)", "Orange juice (1 glass)"),
    ("tea", "🍵", "drinks", 30, "Çay (1 fincan)", "Tea (1 cup)"),
    ("phone", "📱", "other", 12760, "Akıllı telefon", "Smartphone"),
    ("paper", "📄", "other", 10, "A4 kâğıt (1 yaprak)", "A4 paper (1 sheet)"),
]
BY_ID = {p[0]: p for p in PRODUCTS}
DAILY_FOOTPRINT = 3800  # ortalama bir insanın günlük su ayak izi (L) / average daily footprint per person

# ---------------------------------------------------------------------------
# Metinler / Texts
# ---------------------------------------------------------------------------
TEXT = {
    "tr": {
        "tagline": "Alışveriş sepetinde ne kadar su saklı, biliyor musun?",
        "intro": "Ürünleri sepetine ekle, fiyat yerine **litre cinsinden su ayak izini** gör. "
                 "Alışverişi bitirince sana bir **su fişi** verelim.",
        "example": "ÖRNEK SEPET", "total": "Toplam", "start": "Alışverişe Başla →",
        "shop": "🛒 Mağaza", "basket": "🧺 Sepetim", "search": "Ürün ara…",
        "all": "Tümü", "food": "Gıda", "drinks": "İçecek", "clothes": "Giyim", "other": "Diğer",
        "no_results": "Bu aramayla eşleşen ürün yok.",
        "bar": "💧 Toplam su ayak izi: {total} L · {count} ürün",
        "back_shop": "← Mağaza",
        "empty": "Sepetin boş. Mağazadan ürün ekledikçe su ayak izin burada birikecek.",
        "go_shop": "Mağazaya git", "remove": "Çıkar",
        "basket_total": "Toplam su ayak izi", "by_cat": "KATEGORİYE GÖRE", "litres": "Litre",
        "biggest": "En çok su tüketen ürün: **{name}** (toplamın %{pct}'i). Bunu azaltmak en büyük farkı yaratır.",
        "days": "Bu sepet, ortalama bir insanın **{days}** günlük su ayak izine eşit.",
        "checkout": "🧾 Checkout",
        "receipt": "SU FİŞİ", "receipt_no": "Fiş No", "date": "Tarih", "items": "{n} kalem ürün",
        "total_water": "TOPLAM SU", "equals": "BU KADAR SU ŞUNA EŞİT:",
        "shower": "duş (8 dk)", "bottle": "pet şişe (1,5 L)", "bath": "dolu küvet",
        "drink": "günlük içme suyu (2 L)", "thanks": "Suyu koru, geleceği koru.",
        "edit": "Sepeti Düzenle", "new": "Yeni Alışveriş", "survey": "📝 Anketi Doldur",
        "survey_hint": "Fişindeki bilgiler ankete otomatik yazılacak, sadece birkaç soruyu cevaplaman yeterli.",
        "source": "Değerler Water Footprint Network ortalamalarına dayanan yaklaşık değerlerdir.",
    },
    "en": {
        "tagline": "Do you know how much water is hidden in your shopping basket?",
        "intro": "Add products to your basket and see their **water footprint in litres** instead of a price. "
                 "When you check out, you get a **water receipt**.",
        "example": "EXAMPLE BASKET", "total": "Total", "start": "Start Shopping →",
        "shop": "🛒 Shop", "basket": "🧺 My Basket", "search": "Search products…",
        "all": "All", "food": "Food", "drinks": "Drinks", "clothes": "Clothes", "other": "Other",
        "no_results": "No products match this search.",
        "bar": "💧 Total water footprint: {total} L · {count} items",
        "back_shop": "← Shop",
        "empty": "Your basket is empty. Add products from the shop and your water footprint will add up here.",
        "go_shop": "Go to shop", "remove": "Remove",
        "basket_total": "Total water footprint", "by_cat": "BY CATEGORY", "litres": "Litres",
        "biggest": "Your thirstiest item: **{name}** ({pct}% of the total). Cutting this one makes the biggest difference.",
        "days": "This basket equals **{days}** days of an average person's water footprint.",
        "checkout": "🧾 Checkout",
        "receipt": "WATER RECEIPT", "receipt_no": "Receipt No", "date": "Date", "items": "{n} items",
        "total_water": "TOTAL WATER", "equals": "THAT MUCH WATER EQUALS:",
        "shower": "showers (8 min)", "bottle": "bottles (1.5 L)", "bath": "full bathtubs",
        "drink": "days of drinking water (2 L)", "thanks": "Save water, save the future.",
        "edit": "Edit Basket", "new": "New Shopping", "survey": "📝 Fill in the Survey",
        "survey_hint": "Your receipt details are filled in for you. Just answer a few questions.",
        "source": "Approximate values based on Water Footprint Network averages.",
    },
}

# ---------------------------------------------------------------------------
# Durum / State
# ---------------------------------------------------------------------------
st.set_page_config(page_title="AquaBasket", page_icon="💧", layout="centered")

st.session_state.setdefault("screen", "welcome")
st.session_state.setdefault("basket", {})  # {product_id: qty}
st.session_state.setdefault("receipt", None)
st.session_state.setdefault("lang_ui", "TR")


def lang() -> str:
    return st.session_state.lang_ui.lower()


def t(key: str, **kwargs) -> str:
    text = TEXT[lang()][key]
    return text.format(**kwargs) if kwargs else text


def pname(p) -> str:
    return p[4] if lang() == "tr" else p[5]


def fmt(n: float) -> str:
    """TR: 5.260   EN: 5,260"""
    s = f"{round(n):,}"
    return s.replace(",", ".") if lang() == "tr" else s


def fmt1(n: float) -> str:
    s = f"{n:.1f}"
    return s.replace(".", ",") if lang() == "tr" else s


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


def survey_link(total: int, items_text: str) -> str:
    """Önceden doldurulmuş form bağlantısındaki örnek değerleri gerçek değerlerle değiştirir."""
    if not SURVEY_PREFILL_LINK.strip():
        return ""
    parts = urlsplit(SURVEY_PREFILL_LINK.strip())
    params = []
    for key, value in parse_qsl(parts.query, keep_blank_values=True):
        if value == PLACEHOLDER_TOTAL:
            value = str(total)
        elif value == PLACEHOLDER_ITEMS:
            value = items_text
        params.append((key, value))
    return urlunsplit(parts._replace(query=urlencode(params)))


# ---------------------------------------------------------------------------
# Stil / Style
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


def language_switch():
    """Her ekranın en üstündeki TR / EN seçimi."""
    _, right = st.columns([4, 1])
    right.radio("Language", ["TR", "EN"], key="lang_ui", horizontal=True,
                label_visibility="collapsed")


def total_bar():
    tot = basket_total()
    st.progress(min(tot / DAILY_FOOTPRINT, 1.0),
                text=t("bar", total=fmt(tot), count=basket_count()))


# ---------------------------------------------------------------------------
# Ekran 1 - Welcome
# ---------------------------------------------------------------------------
def welcome_page():
    st.markdown("<div class='emoji' style='font-size:5rem'>💧🧺</div>", unsafe_allow_html=True)
    st.markdown("<h1 style='text-align:center;color:#07466e'>AquaBasket</h1>", unsafe_allow_html=True)
    st.markdown(f"<h4 style='text-align:center'>{t('tagline')}</h4>", unsafe_allow_html=True)
    st.write(t("intro"))

    with st.container(border=True):
        st.caption(t("example"))
        example = [("tshirt", 1), ("burger", 1), ("coffee", 1)]
        for pid, q in example:
            p = BY_ID[pid]
            c1, c2 = st.columns([3, 1])
            c1.write(f"{p[1]} {q} × {pname(p)}")
            c2.write(f"{fmt(p[3] * q)} L")
        c1, c2 = st.columns([3, 1])
        c1.markdown(f"**{t('total')}**")
        c2.markdown(f"**{fmt(sum(BY_ID[i][3] * q for i, q in example))} L**")

    st.button(t("start"), type="primary", use_container_width=True, on_click=go, args=("shop",))


# ---------------------------------------------------------------------------
# Ekran 2 - Shopping
# ---------------------------------------------------------------------------
def shopping_page():
    top1, top2 = st.columns([3, 1])
    top1.title(t("shop"))
    top2.button(f"{t('basket')} ({basket_count()})", on_click=go, args=("basket",),
                use_container_width=True)
    total_bar()

    query = st.text_input(t("search"), placeholder=t("search"), label_visibility="collapsed")
    cats = ["all", "food", "drinks", "clothes", "other"]
    labels = [t(c) for c in cats]
    chosen = st.radio("Category", labels, horizontal=True, label_visibility="collapsed")
    category = cats[labels.index(chosen)]

    items = [p for p in PRODUCTS
             if (category == "all" or p[2] == category)
             and query.lower() in pname(p).lower()]
    if not items:
        st.info(t("no_results"))
        return

    cols = st.columns(2)
    for i, p in enumerate(items):
        pid, emoji, cat, liters = p[0], p[1], p[2], p[3]
        with cols[i % 2].container(border=True):
            st.markdown(f"<div class='emoji'>{emoji}</div>", unsafe_allow_html=True)
            st.markdown(f"**{pname(p)}**  \n<small>{t(cat)}</small>", unsafe_allow_html=True)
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
    top1.title(t("basket"))
    top2.button(t("back_shop"), on_click=go, args=("shop",), use_container_width=True)

    lines = sorted(basket_lines(), key=lambda x: x[0][3] * x[1], reverse=True)
    if not lines:
        st.info(t("empty"))
        st.button(t("go_shop"), type="primary", on_click=go, args=("shop",))
        return

    for p, q in lines:
        pid, emoji, liters = p[0], p[1], p[3]
        with st.container(border=True):
            c1, c2, c3, c4, c5, c6 = st.columns([1, 4, 1, 1, 1, 2])
            c1.markdown(f"<div style='font-size:2rem'>{emoji}</div>", unsafe_allow_html=True)
            c2.markdown(f"**{pname(p)}**  \n{fmt(liters)} L × {q}")
            c3.button("−", key=f"bdec_{pid}", on_click=change_qty, args=(pid, -1))
            c4.markdown(f"<div style='padding-top:6px;font-weight:700'>{q}</div>", unsafe_allow_html=True)
            c5.button("+", key=f"binc_{pid}", on_click=change_qty, args=(pid, 1))
            c6.markdown(f"<div class='liters'>{fmt(liters * q)} L</div>", unsafe_allow_html=True)
            c6.button(t("remove"), key=f"del_{pid}", on_click=remove, args=(pid,))

    tot = basket_total()
    st.markdown(f"{t('basket_total')}<br><span class='big-total'>{fmt(tot)} L</span>",
                unsafe_allow_html=True)

    by_cat = {}
    for p, q in lines:
        label = t(p[2])
        by_cat[label] = by_cat.get(label, 0) + p[3] * q
    st.caption(t("by_cat"))
    st.bar_chart(by_cat, horizontal=True, y_label="", x_label=t("litres"))

    top_p, top_q = lines[0]
    st.info(t("biggest", name=pname(top_p), pct=round(top_p[3] * top_q / tot * 100)))
    st.info(t("days", days=fmt1(tot / DAILY_FOOTPRINT)))

    st.button(t("checkout"), type="primary", use_container_width=True, on_click=checkout)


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
        f"<div class='row'><span>{q} × {pname(p)}</span><span>{fmt(p[3] * q)} L</span></div>"
        for p, q in lines
    )
    equivalents = [
        ("🚿", t("shower"), tot / 65),
        ("🧴", t("bottle"), tot / 1.5),
        ("🛁", t("bath"), tot / 150),
        ("🥤", t("drink"), tot / 2),
    ]
    eq_rows = "".join(
        f"<div class='row'><span>{icon} {label}</span><b>{fmt(v)}</b></div>"
        for icon, label, v in equivalents
    )
    rng = random.Random(r["no"])
    barcode = "".join(
        f"<span style='display:inline-block;width:{rng.randint(1, 3)}px;"
        f"height:42px;background:#1d2327;margin-right:2px'></span>"
        for _ in range(40)
    )

    st.markdown(
        f"""
        <div class="receipt">
          <div class="center" style="font-size:2rem">💧</div>
          <div class="center" style="font-size:1.3rem;font-weight:700;letter-spacing:.12em">AQUABASKET</div>
          <div class="center">{t('receipt')}</div>
          <div class="dash"></div>
          <div class="row"><span>{t('receipt_no')}</span><span>#{r['no']}</span></div>
          <div class="row"><span>{t('date')}</span><span>{r['date']}</span></div>
          <div class="dash"></div>
          {rows}
          <div class="dash"></div>
          <div class="row"><span>{t('items', n=count)}</span><span></span></div>
          <div class="row" style="align-items:baseline"><b>{t('total_water')}</b><span class="total">{fmt(tot)} L</span></div>
          <div class="dash"></div>
          <div>{t('equals')}</div>
          {eq_rows}
          <div class="dash"></div>
          <div class="center"><b>{t('thanks')}</b></div>
          <div class="center" style="margin-top:8px">{barcode}</div>
          <div class="center">{' '.join(str(r['no']))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")

    # Anket butonu: ürün listesi her zaman İngilizce gönderilir, tablo tek dilde kalsın diye.
    items_text = ", ".join(f"{q}x {p[5]}" for p, q in lines)
    link = survey_link(tot, items_text)
    if link:
        st.link_button(t("survey"), link, type="primary", use_container_width=True)
        st.caption(t("survey_hint"))

    c1, c2 = st.columns(2)
    c1.button(t("edit"), on_click=go, args=("basket",), use_container_width=True)
    c2.button(t("new"), on_click=new_shopping, use_container_width=True,
              type="secondary" if link else "primary")
    st.caption(t("source"))


# ---------------------------------------------------------------------------
# Yönlendirme / Routing
# ---------------------------------------------------------------------------
language_switch()
{
    "welcome": welcome_page,
    "shop": shopping_page,
    "basket": basket_page,
    "receipt": receipt_page,
}[st.session_state.screen]()
