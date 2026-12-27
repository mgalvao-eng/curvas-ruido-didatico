"""CIT0510, Aula 4. Demonstração didática de curvas de ruído.

NÃO é um PEZR. Os níveis sonoros, o decaimento com a distância, os perfis de
voo e os movimentos diários são VALORES FICTÍCIOS, escolhidos para ensino.
Um PEZR exige programa de modelagem e dados certificados das aeronaves.

Requisitos: numpy e matplotlib  (pip install numpy matplotlib)
Executar:   python curvas_ruido.py
"""
import numpy as np
import matplotlib.pyplot as plt

# ---------- 1. Dados que o aluno pode alterar ----------
PISTA = 2286.0            # m, comprimento de uma pista genérica
VOOS_DIA = 100            # movimentos das 7 h às 22 h (fictício)
VOOS_NOITE = 10           # movimentos das 22 h às 7 h (fictício)
SEL_REF = 95.0            # dB, nível de um voo a 300 m (fictício)
QUEDA = 15.0              # decaimento: SEL = SEL_REF - QUEDA*log10(d/300)
FRACAO_NOVA = 0.5         # parcela da frota renovada (fictício)
REDUCAO_NOVA = 5.0        # dB a menos no SEL da aeronave nova (fictício)
NIVEIS = (65, 75)         # curvas DNL desenhadas, em dB


# ---------- 2. Trajetórias (simplificadas, um só sentido de operação) ----------
def trajetorias():
    """Pontos (x, altura) das rotas, em metros. A pista vai de x=0 a x=PISTA."""
    x_dec = np.arange(0, 25000, 25.0)         # decolagem
    h_dec = np.maximum(0, x_dec - 1500) * 0.08
    x_pou = np.arange(-22000, 1500, 25.0)     # pouso, rampa de 3 graus
    h_pou = np.maximum(0, 15 - x_pou * np.tan(np.radians(3)))
    return (x_dec, h_dec), (x_pou, h_pou)


# ---------- 3. Ruído de um voo (SEL) em cada ponto do mapa ----------
def sel(X, Y, rota):
    d2_min = np.full(X.shape, np.inf)
    for x, h in zip(*rota):                   # menor distância até a rota
        np.minimum(d2_min, (X - x) ** 2 + Y ** 2 + h ** 2, out=d2_min)
    d = np.maximum(np.sqrt(d2_min), 30)
    return SEL_REF - QUEDA * np.log10(d / 300)


# ---------- 4. DNL: soma a energia de todos os voos em 24 h ----------
def energia_de_um_voo(X, Y):                  # metade decola, metade pousa
    dec, pou = trajetorias()
    return 0.5 * 10 ** (sel(X, Y, dec) / 10) + 0.5 * 10 ** (sel(X, Y, pou) / 10)


def dnl(energia, voos_dia, voos_noite):
    n_equivalente = voos_dia + 10 * voos_noite   # noite pesa 10 vezes (+10 dB)
    return 10 * np.log10(n_equivalente * energia / 86400)


def area_km2(Z, nivel, passo):
    return np.count_nonzero(Z >= nivel) * passo ** 2 / 1e6


# ---------- Curva simplificada do exercício (retângulo + círculo) ----------
def area_simplificada(pista, L, R):
    """Área em km². L: da cabeceira ao centro do semicírculo; R: raio."""
    return ((pista + 2 * L) * 2 * R + np.pi * R ** 2) / 1e6


# ---------- 5. Executar, medir e desenhar ----------
if __name__ == "__main__":
    def br(x):                                # número com vírgula decimal
        return f"{x:.2f}".replace(".", ",")

    print("CÁLCULO GEOMÉTRICO DO PBZR")
    for pista in (1000, PISTA):               # exemplo manual e pista da simulação
        print(f"  Pista de {pista:.0f} m")
        print(f"    Exemplo geométrico:    {br(area_simplificada(pista, 500, 200))} km²")
        # RBAC 161, Tabela C-1, Classe 4 (4.001 a 7.000 movimentos anuais)
        print(f"    PBZR Classe 4, 65 dB:  {br(area_simplificada(pista, 700, 500))} km²")
        print(f"    PBZR Classe 4, 75 dB:  {br(area_simplificada(pista, 550, 160))} km²")
    # Geometria normativa do PBZR (Classe 4)
    def contorno_pbzr(pista, L, R):
        t = np.linspace(-np.pi / 2, np.pi / 2, 100)
        x = np.concatenate([pista + L + R * np.cos(t), -L - R * np.cos(t)])
        y = np.concatenate([R * np.sin(t), -R * np.sin(t)])
        return x, y

    plt.rcParams.update({"font.size": 14})
    for pista_p, altura, arquivo in ((1000, 6.8, "pbzr_classe4.png"),
                                     (PISTA, 5.6, "pbzr_classe4_2286m.png")):
        fig_p, ax_p = plt.subplots(figsize=(12, altura))
        a65 = area_simplificada(pista_p, 700, 500)
        a75 = area_simplificada(pista_p, 550, 160)
        ax_p.fill(*contorno_pbzr(pista_p, 700, 500), color="#DBEAFE", label="Curva de 65 dB")
        ax_p.fill(*contorno_pbzr(pista_p, 550, 160), color="#60A5FA", label="Curva de 75 dB")
        ax_p.plot([0, pista_p], [0, 0], color="black", lw=4, label="Pista")

        def cota(p, q, texto, pos):               # seta dupla com o nome da medida
            ax_p.annotate("", xy=q, xytext=p,
                          arrowprops=dict(arrowstyle="<->", color="black", shrinkA=0, shrinkB=0))
            ax_p.text(*pos, texto, ha="center", va="center", fontsize=12)

        # à direita, as medidas de 65 dB; à esquerda, as de 75 dB
        cota((pista_p + 700, 0), (pista_p + 700, 500), "R = 500 m", (pista_p + 930, 300))
        cota((pista_p, -300), (pista_p + 700, -300), "L = 700 m", (pista_p + 350, -360))
        cota((-550, 0), (-550, 160), "R = 160 m", (-345, 90))
        cota((-550, -90), (0, -90), "L = 550 m", (-275, -225))
        ax_p.plot([pista_p + 700, -550], [0, 0], "ko", ms=5, label="Centro do semicírculo")
        for x in (0, pista_p):
            ax_p.plot([x, x], [-330 if x else -110, 175], color="black", lw=0.8, ls=":")
            ax_p.text(x, 205, "cabeceira", ha="center", fontsize=12)
        ax_p.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=4,
                    frameon=False, fontsize=12)
        ax_p.set_xlim(-1400, pista_p + 1400)                # escala ampliada
        ax_p.set_ylim(-700, 700)
        ax_p.set_aspect("equal")
        ax_p.set_title(f"PBZR Classe 4 (geometria normativa), pista de {pista_p:.0f} m\n"
                       f"65 dB: {br(a65)} km²  |  75 dB: {br(a75)} km²")
        ax_p.set_xlabel("distância ao longo do eixo da pista (m)")
        ax_p.set_ylabel("m")
        fig_p.tight_layout()
        fig_p.savefig(arquivo, dpi=150)

    print()
    print("SIMULAÇÃO COM VALORES FICTÍCIOS: 4 CENÁRIOS")
    print(f"  Pista genérica da simulação: {PISTA:.0f} m")
    passo = 30.0                              # resolução da malha, em m
    X, Y = np.meshgrid(np.arange(-15000, 18000, passo), np.arange(-2000, 2000, passo))
    energia = energia_de_um_voo(X, Y)
    cenarios = {
        "Base": (VOOS_DIA, VOOS_NOITE, 1.0),
        "Dobro de voos": (2 * VOOS_DIA, 2 * VOOS_NOITE, 1.0),
        "Noturnos de dia": (VOOS_DIA + VOOS_NOITE, 0, 1.0),
        "Renovação de frota": (VOOS_DIA, VOOS_NOITE,
                               1 - FRACAO_NOVA + FRACAO_NOVA * 10 ** (-REDUCAO_NOVA / 10)),
    }
    plt.rcParams.update({"font.size": 14})
    fig, eixos = plt.subplots(4, 1, figsize=(12, 12), sharex=True)
    for i, (ax, (nome, (vd, vn, fator))) in enumerate(zip(eixos, cenarios.items()), 1):
        Z = dnl(energia * fator, vd, vn)   # fator: energia média da frota
        areas = [area_km2(Z, n, passo) for n in NIVEIS]
        frota = "frota original" if fator == 1.0 else (
            f"{FRACAO_NOVA:.0%} dos voos com aeronave {REDUCAO_NOVA:g} dB mais silenciosa")
        print(f"\nCenário {i} de {len(cenarios)}: {nome}")
        print(f"  Voos: {vd} de dia e {vn} de noite; {frota}")
        print("  Áreas:", " | ".join(f"{n} dB: {br(a)} km²" for n, a in zip(NIVEIS, areas)))
        borda = np.concatenate([Z[0], Z[-1], Z[:, 0], Z[:, -1]])
        if borda.max() >= NIVEIS[0]:
            print("  Atenção: a curva saiu do mapa; aumente a malha.")
        ax.contourf(X, Y, Z, levels=[NIVEIS[0], NIVEIS[1], 200], colors=["#DBEAFE", "#60A5FA"])
        ax.plot([0, PISTA], [0, 0], color="black", lw=3)
        nota = "" if fator == 1.0 else f", {FRACAO_NOVA:.0%} com aeronave {REDUCAO_NOVA:g} dB mais silenciosa"
        ax.set_title(f"Cenário {i}: {nome} ({vd} dia, {vn} noite{nota})\n"
                     f"65 dB: {br(areas[0])} km²  |  75 dB: {br(areas[1])} km²")
        ax.set_aspect("equal")
        ax.set_ylabel("m")
    eixos[-1].set_xlabel("distância ao longo do eixo da pista (m)")
    fig.suptitle("Demonstração didática com valores fictícios (não é PEZR)")
    fig.tight_layout()
    fig.savefig("curvas_ruido.png", dpi=150)
    plt.show()
