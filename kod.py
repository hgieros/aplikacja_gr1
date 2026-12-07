import random
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import streamlit as st

# ==============================================================================
# KONFIGURACJA STRONY STREAMLIT
# ==============================================================================
st.set_page_config(
    page_title="Generator Świętego Mikołaja",
    page_icon="🎅",
    layout="centered"
)

# ==============================================================================
# STAŁE KOLORYSTYCZNE I PARAMETRY SCENY
# ==============================================================================
KOLOR_SNIEGU = "#F0F4F8"
KOLOR_CZERWONY = "#D32F2F"
KOLOR_BIALY = "#FFFFFF"
KOLOR_SKORY = "#FFCCBC"
KOLOR_CZARNY = "#1C1C1C"
KOLOR_ZLOTY = "#FFD700"
KOLOR_WORKA = "#8D5524"
KOLOR_WORKA_CIEMNY = "#6D3F18"

ZIARNO_LOSOWOSCI = 42  # Stałe ziarno zapewnia stabilny układ płatków śniegu


# ==============================================================================
# FUNKCJE RYSUJĄCE POSZCZEGÓLNE ELEMENTY SCENY
# ==============================================================================

def narysuj_choinke(ax, x, y, skala=1.0):
    """Rysuje prostą geometryczną choinkę z bombkami."""
    pien = patches.Rectangle(
        (x - 0.25 * skala, y), 0.5 * skala, 0.9 * skala,
        color="#5D4037", zorder=2
    )
    ax.add_patch(pien)

    kolory_bombek = ["#FF5252", "#FFD740", "#40C4FF", "#E040FB"]
    for i in range(3):
        szerokosc = (2.6 - i * 0.55) * skala
        wysokosc = 1.6 * skala
        podstawa_y = y + (0.7 + i * 1.05) * skala

        trojkat = patches.Polygon(
            [
                (x - szerokosc / 2, podstawa_y),
                (x + szerokosc / 2, podstawa_y),
                (x, podstawa_y + wysokosc)
            ],
            color="#1B5E20" if i % 2 == 0 else "#2E7D32",
            zorder=2
        )
        ax.add_patch(trojkat)

        if i < 2:
            for przesuniecie in [-0.45, 0.45]:
                bombka = patches.Circle(
                    (x + przesuniecie * szerokosc / 2, podstawa_y + 0.35 * skala),
                    0.13 * skala,
                    color=kolory_bombek[(i + (1 if przesuniecie > 0 else 0)) % len(kolory_bombek)],
                    zorder=3
                )
                ax.add_patch(bombka)


def narysuj_tlo(ax, kolor_tla):
    """Rysuje zimowe tło: niebo w wybranym kolorze, księżyc, zaspy i choinki."""
    ax.set_facecolor(kolor_tla)

    poswiata = patches.Circle((7.4, 7.5), 1.6, color="#FFF9C4", alpha=0.15, zorder=1)
    ksiezyc = patches.Circle((7.4, 7.5), 1.0, color="#FFF59D", zorder=1)
    ax.add_patch(poswiata)
    ax.add_patch(ksiezyc)

    x_teren = np.linspace(-10, 10, 300)
    y_teren = -5.5 + 0.45 * np.sin(x_teren * 0.35)
    ax.fill_between(x_teren, -10, y_teren, color=KOLOR_SNIEGU, zorder=2)

    choinki = [
        (-7.7, -5.8, 1.25),
        (-5.1, -5.4, 0.85),
        (8.2, -5.6, 0.95)
    ]
    for cx, cy, skala in choinki:
        narysuj_choinke(ax, cx, cy, skala)


def narysuj_prezent(ax, x, y, szer, wys, kolor_pudelka, kolor_wstazki, kokarda=True, zorder=6):
    """Rysuje pojedynczy prezent (prostokąt ze wstążką i kokardą)."""
    pudelko = patches.Rectangle(
        (x, y), szer, wys,
        facecolor=kolor_pudelka, edgecolor="#222222", linewidth=1, zorder=zorder
    )
    ax.add_patch(pudelko)

    wstazka_pion = patches.Rectangle(
        (x + szer * 0.42, y), szer * 0.16, wys,
        color=kolor_wstazki, zorder=zorder + 0.1
    )
    wstazka_poz = patches.Rectangle(
        (x, y + wys * 0.42), szer, wys * 0.16,
        color=kolor_wstazki, zorder=zorder + 0.1
    )
    ax.add_patch(wstazka_pion)
    ax.add_patch(wstazka_poz)

    if kokarda:
        lewa_petla = patches.Ellipse(
            (x + szer * 0.38, y + wys + 0.15), szer * 0.32, 0.28,
            angle=20, color=kolor_wstazki, zorder=zorder + 0.2
        )
        prawa_petla = patches.Ellipse(
            (x + szer * 0.62, y + wys + 0.15), szer * 0.32, 0.28,
            angle=-20, color=kolor_wstazki, zorder=zorder + 0.2
        )
        ax.add_patch(lewa_petla)
        ax.add_patch(prawa_petla)


def narysuj_worek_prezentow(ax, poziom_grzecznosci):
    """Rysuje worek oraz liczbę prezentów zależną od poziomu grzeczności (0-100%)."""
    # Główna bryła worka
    worek = patches.Ellipse(
        (5.1, -4.1), 4.6, 4.9, angle=-8,
        facecolor=KOLOR_WORKA, edgecolor=KOLOR_WORKA_CIEMNY, linewidth=2, zorder=5
    )
    ax.add_patch(worek)

    # Marszczona góra worka
    gora_worka = patches.Polygon(
        [(3.45, -1.75), (5.0, -2.05), (5.65, -0.55), (3.15, -0.4)],
        facecolor=KOLOR_WORKA, edgecolor=KOLOR_WORKA_CIEMNY, linewidth=1.8, zorder=5
    )
    ax.add_patch(gora_worka)

    # Złoty sznurek
    sznurek = patches.Polygon(
        [(3.4, -1.65), (5.05, -1.95), (5.0, -2.2), (3.35, -1.9)],
        color=KOLOR_ZLOTY, zorder=6
    )
    ax.add_patch(sznurek)

    # Pula 8 prezentów (kolejność gwarantuje poprawne piętrowanie pudełek)
    wszystkie_prezenty = [
        (3.45, -1.1, 1.05, 1.3, "#2E7D32", "#FFEB3B", True),    # 1. W worku (lewy)
        (4.35, -1.2, 1.0, 1.15, "#1976D2", "#FF5252", True),    # 2. W worku (prawy)
        (6.75, -6.5, 1.35, 1.2, "#7B1FA2", "#FFD700", False),   # 3. Obok worka (prawy dół)
        (2.05, -6.55, 1.1, 0.95, "#C62828", "#69F0AE", False),  # 4. Obok worka (lewy dół)
        (3.9, -0.45, 0.85, 0.9, "#F57C00", "#FFFFFF", True),    # 5. W worku (środek góra)
        (5.35, -6.65, 1.25, 1.0, "#00838F", "#FFD740", False),  # 6. Przed workiem
        (6.95, -5.3, 1.0, 0.9, "#AD1457", "#B2FF59", False),    # 7. Na prezencie #3
        (2.15, -5.6, 0.9, 0.85, "#283593", "#FF8A80", False)    # 8. Na prezencie #4
    ]

    # Obliczenie liczby prezentów na podstawie suwaka grzeczności
    liczba_prezentow = int(round((poziom_grzecznosci / 100.0) * len(wszystkie_prezenty)))

    # Warunek if: przy 0% grzeczności zamiast prezentów pojawia się bryłka węgla
    if liczba_prezentow == 0:
        wegiel = patches.Polygon(
            [(2.4, -6.5), (3.1, -6.55), (3.25, -6.1), (2.8, -5.85), (2.3, -6.15)],
            facecolor="#263238", edgecolor="#000000", linewidth=1.2, zorder=7
        )
        ax.add_patch(wegiel)
    else:
        for px, py, szer, wys, kol, wst, w_worku in wszystkie_prezenty[:liczba_prezentow]:
            warstwa = 4 if w_worku else 7
            narysuj_prezent(ax, px, py, szer, wys, kol, wst, kokarda=True, zorder=warstwa)

    return liczba_prezentow


def narysuj_wlosy(ax, cx, styl_wlosow, kolor_wlosow):
    """Rysuje włosy Mikołaja wystające spod czapki zgodnie z wybranym stylem."""
    if styl_wlosow == "Brak (pod czapką)":
        return

    # Krótkie pukle przy skroniach (wspólne dla stylu krótkiego i długiego)
    for strona in [-1, 1]:
        ax.add_patch(patches.Circle((cx + strona * 1.45, 2.55), 0.36, color=kolor_wlosow, zorder=9.5))
        ax.add_patch(patches.Circle((cx + strona * 1.55, 2.15), 0.34, color=kolor_wlosow, zorder=9.5))

    # Dodatkowe pasma opadające na ramiona dla długich włosów
    if styl_wlosow == "Długie (bujne)":
        for strona in [-1, 1]:
            for y_pasma in np.linspace(1.75, 0.35, 4):
                ax.add_patch(
                    patches.Circle((cx + strona * 1.6, y_pasma), 0.38, color=kolor_wlosow, zorder=8.5)
                )


def narysuj_brode(ax, cx, styl_brody, kolor_brody):
    """Rysuje zarost Mikołaja zgodnie z wybranym stylem (bujna, krótka, wąsy, brak)."""
    if styl_brody == "Bujna (klasyczna)":
        broda_baza = patches.Ellipse((cx, 0.65), 3.05, 2.8, color=kolor_brody, zorder=10)
        ax.add_patch(broda_baza)

        katy_brody = np.linspace(np.pi * 1.05, np.pi * 1.95, 9)
        for kat in katy_brody:
            bx = cx + 1.35 * np.cos(kat)
            by = 0.95 + 1.55 * np.sin(kat)
            ax.add_patch(patches.Circle((bx, by), 0.52, color=kolor_brody, zorder=10.5))

    elif styl_brody == "Krótka":
        broda_krotka = patches.Ellipse((cx, 1.0), 2.55, 1.75, color=kolor_brody, zorder=10)
        ax.add_patch(broda_krotka)

        katy_brody = np.linspace(np.pi * 1.1, np.pi * 1.9, 7)
        for kat in katy_brody:
            bx = cx + 1.1 * np.cos(kat)
            by = 1.1 + 0.95 * np.sin(kat)
            ax.add_patch(patches.Circle((bx, by), 0.38, color=kolor_brody, zorder=10.5))

    # Wąsy rysujemy dla wszystkich opcji poza całkowitym brakiem zarostu
    if styl_brody != "Brak (ogolony)":
        was_lewy = patches.Ellipse((cx - 0.55, 1.45), 1.25, 0.52, angle=15, color=kolor_brody, zorder=12)
        was_prawy = patches.Ellipse((cx + 0.55, 1.45), 1.25, 0.52, angle=-15, color=kolor_brody, zorder=12)
        ax.add_patch(was_lewy)
        ax.add_patch(was_prawy)


def narysuj_mikolaja(ax, styl_wlosow, styl_brody, kolor_wlosow_brody):
    """Rysuje Świętego Mikołaja z figur geometrycznych."""
    cx = -0.8

    # 1. Nogi i buty
    for przesuniecie in [-1.0, 0.7]:
        noga = patches.Rectangle(
            (cx + przesuniecie - 0.35, -6.3), 1.05, 2.1,
            color=KOLOR_CZERWONY, zorder=5
        )
        kierunek_buta = -0.15 if przesuniecie < 0 else 0.15
        but = patches.Ellipse(
            (cx + przesuniecie + 0.17 + kierunek_buta, -6.4), 1.65, 0.85,
            color=KOLOR_CZARNY, zorder=6
        )
        ax.add_patch(noga)
        ax.add_patch(but)

    # 2. Ręce, mankiety i rękawiczki
    lewa_reka = patches.Polygon(
        [(cx - 2.0, -0.3), (cx - 3.7, -2.0), (cx - 3.0, -2.7), (cx - 1.5, -1.2)],
        color=KOLOR_CZERWONY, zorder=6
    )
    prawa_reka = patches.Polygon(
        [(cx + 2.0, -0.3), (cx + 4.1, -1.3), (cx + 3.7, -2.1), (cx + 1.8, -1.3)],
        color=KOLOR_CZERWONY, zorder=6
    )
    ax.add_patch(lewa_reka)
    ax.add_patch(prawa_reka)

    dlonie = [
        ((cx - 3.35, -2.35), (cx - 3.7, -2.7)),
        ((cx + 3.9, -1.7), (cx + 4.35, -1.85))
    ]
    for mankiet_pos, rekawiczka_pos in dlonie:
        ax.add_patch(patches.Circle(mankiet_pos, 0.46, color=KOLOR_BIALY, zorder=7))
        ax.add_patch(patches.Circle(rekawiczka_pos, 0.44, color=KOLOR_CZARNY, zorder=8))

    # 3. Czerwony strój, obszycie, pas i guziki
    tulow = patches.Circle((cx, -1.9), 2.7, color=KOLOR_CZERWONY, zorder=7)
    ax.add_patch(tulow)

    for x_futro in np.linspace(cx - 2.15, cx + 2.15, 9):
        ax.add_patch(patches.Circle((x_futro, -4.4), 0.42, color=KOLOR_BIALY, zorder=8))

    pas = patches.Rectangle((cx - 2.7, -2.35), 5.4, 0.75, color=KOLOR_CZARNY, zorder=8)
    klamra_zew = patches.Rectangle((cx - 0.55, -2.45), 1.1, 0.95, color=KOLOR_ZLOTY, zorder=9)
    klamra_wew = patches.Rectangle((cx - 0.3, -2.2), 0.6, 0.45, color=KOLOR_CZARNY, zorder=9.1)
    ax.add_patch(pas)
    ax.add_patch(klamra_zew)
    ax.add_patch(klamra_wew)

    for y_guzik in [-1.3, -3.05, -3.7]:
        ax.add_patch(patches.Circle((cx, y_guzik), 0.16, color=KOLOR_CZARNY, zorder=9))

    # 4. Głowa i twarz
    glowa = patches.Circle((cx, 2.0), 1.5, color=KOLOR_SKORY, zorder=9)
    ax.add_patch(glowa)

    for strona in [-1, 1]:
        rumieniec = patches.Ellipse(
            (cx + strona * 0.95, 1.85), 0.5, 0.3,
            color="#F48FB1", alpha=0.55, zorder=10
        )
        oko = patches.Circle((cx + strona * 0.55, 2.32), 0.15, color=KOLOR_CZARNY, zorder=11)
        blysk = patches.Circle((cx + strona * 0.55 + 0.04, 2.37), 0.05, color=KOLOR_BIALY, zorder=11.1)
        ax.add_patch(rumieniec)
        ax.add_patch(oko)
        ax.add_patch(blysk)

    # 5. Włosy, broda, uśmiech i nos
    narysuj_wlosy(ax, cx, styl_wlosow, kolor_wlosow_brody)
    narysuj_brode(ax, cx, styl_brody, kolor_wlosow_brody)

    usmiech = patches.Arc(
        (cx, 1.25), 0.75, 0.45, angle=0, theta1=200, theta2=340,
        color="#C62828", linewidth=2.5, zorder=11
    )
    ax.add_patch(usmiech)

    nos = patches.Circle((cx, 1.78), 0.27, color="#E57373", zorder=13)
    ax.add_patch(nos)

    # 6. Czapka Mikołaja
    czapka = patches.Polygon(
        [(cx - 1.55, 3.05), (cx + 1.55, 3.05), (cx - 1.0, 6.4)],
        color=KOLOR_CZERWONY, zorder=11
    )
    ax.add_patch(czapka)

    for x_rant in np.linspace(cx - 1.5, cx + 1.5, 8):
        ax.add_patch(patches.Circle((x_rant, 3.05), 0.38, color=KOLOR_BIALY, zorder=12))

    pompon = patches.Circle((cx - 1.0, 6.4), 0.48, color=KOLOR_BIALY, zorder=12)
    ax.add_patch(pompon)


def narysuj_platki_sniegu(ax, liczba_platkow):
    """Rysuje płatki śniegu: mniejsze jako kółka, większe jako 6-ramienne gwiazdki."""
    random.seed(ZIARNO_LOSOWOSCI)

    for _ in range(liczba_platkow):
        sx = random.uniform(-9.8, 9.8)
        sy = random.uniform(-9.5, 9.5)
        rozmiar = random.uniform(0.06, 0.28)
        przezroczystosc = random.uniform(0.5, 0.95)

        if rozmiar > 0.19:
            for kat_stopnie in [0, 60, 120]:
                kat_rad = np.deg2rad(kat_stopnie)
                dx = rozmiar * np.cos(kat_rad)
                dy = rozmiar * np.sin(kat_rad)
                ax.plot(
                    [sx - dx, sx + dx], [sy - dy, sy + dy],
                    color=KOLOR_BIALY, linewidth=1.3, alpha=przezroczystosc, zorder=15
                )
        else:
            platek = patches.Circle(
                (sx, sy), rozmiar * 0.55,
                color=KOLOR_BIALY, alpha=przezroczystosc, zorder=15
            )
            ax.add_patch(platek)


def utworz_rysunek_mikolaja(
    imie,
    liczba_platkow,
    kolor_tla,
    styl_wlosow,
    styl_brody,
    kolor_wlosow_brody,
    poziom_grzecznosci
):
    """Składa wszystkie warstwy ilustracji i zwraca figurę Matplotlib oraz liczbę prezentów."""
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.set_xlim(-10, 10)
    ax.set_ylim(-10, 10)
    ax.set_aspect("equal")
    ax.axis("off")

    narysuj_tlo(ax, kolor_tla)
    liczba_prezentow = narysuj_worek_prezentow(ax, poziom_grzecznosci)
    narysuj_mikolaja(ax, styl_wlosow, styl_brody, kolor_wlosow_brody)
    narysuj_platki_sniegu(ax, liczba_platkow)

    if imie.strip():
        tytul = f"Wesołych Świąt, {imie.strip()}!"
    else:
        tytul = "Wesołych Świąt!"

    ax.set_title(tytul, fontsize=18, fontweight="bold", color="#1A237E", pad=12)
    plt.tight_layout()
    return fig, liczba_prezentow


# ==============================================================================
# INTERFEJS APLIKACJI STREAMLIT
# ==============================================================================
st.title("🎅 Personalizowany Święty Mikołaj")

st.sidebar.header("🎁 Życzenia i prezenty")
imie_uzytkownika = st.sidebar.text_input("Imię na kartce:", value="", placeholder="np. Kasia")
poziom_grzecznosci = st.sidebar.slider("Poziom grzeczności (%):", min_value=0, max_value=100, value=75, step=5)

st.sidebar.header("💇 Wygląd Mikołaja")
styl_wlosow = st.sidebar.selectbox(
    "Fryzura:",
    ["Krótkie (klasyczne)", "Długie (bujne)", "Brak (pod czapką)"]
)
styl_brody = st.sidebar.selectbox(
    "Styl brody:",
    ["Bujna (klasyczna)", "Krótka", "Tylko wąsy", "Brak (ogolony)"]
)
kolor_wlosow_brody = st.sidebar.color_picker("Kolor włosów i brody:", value="#FFFFFF")

st.sidebar.header("❄️ Sceneria")
liczba_platkow = st.sidebar.slider("Liczba płatków śniegu:", min_value=0, max_value=200, value=90, step=5)
kolor_tla = st.sidebar.color_picker("Kolor nieba:", value="#0B1D3A")

# Generowanie i wyświetlanie rysunku
figura, liczba_prezentow = utworz_rysunek_mikolaja(
    imie_uzytkownika,
    liczba_platkow,
    kolor_tla,
    styl_wlosow,
    styl_brody,
    kolor_wlosow_brody,
    poziom_grzecznosci
)
st.pyplot(figura)
plt.close(figura)

if liczba_prezentow == 0:
    st.warning("Poziom grzeczności wynosi 0% — Mikołaj zostawił tylko bryłkę węgla!")
else:
    st.info(f"Liczba prezentów przygotowanych przez Mikołaja: **{liczba_prezentow}**")
