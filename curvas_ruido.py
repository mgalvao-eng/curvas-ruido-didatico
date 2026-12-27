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
    print(f"Exemplo geométrico: {area_simplificada(1000, 500, 200):.2f} km²")
    # RBAC 161, Tabela C-1, Classe 4 (4.001 a 7.000 movimentos anuais)
    print(f"PBZR Classe 4, 65 dB: {area_simplificada(1000, 700, 500):.2f} km²")
    print(f"PBZR Classe 4, 75 dB: {area_simplificada(1000, 550, 160):.2f} km²")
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
    fig, eixos = plt.subplots(4, 1, figsize=(12, 11), sharex=True)
    for ax, (nome, (vd, vn, fator)) in zip(eixos, cenarios.items()):
        Z = dnl(energia * fator, vd, vn)   # fator: energia média da frota
        areas = [area_km2(Z, n, passo) for n in NIVEIS]
        print(f"{nome:18s}", "  ".join(f"{n} dB: {a:5.2f} km²" for n, a in zip(NIVEIS, areas)))
        borda = np.concatenate([Z[0], Z[-1], Z[:, 0], Z[:, -1]])
        if borda.max() >= NIVEIS[0]:
            print("  Atenção: a curva saiu do mapa; aumente a malha.")
        ax.contourf(X, Y, Z, levels=[NIVEIS[0], NIVEIS[1], 200], colors=["#DBEAFE", "#60A5FA"])
        ax.plot([0, PISTA], [0, 0], color="black", lw=3)
        ax.set_title(f"{nome}  |  65 dB: {areas[0]:.2f} km²  |  75 dB: {areas[1]:.2f} km²".replace(".", ","))
        ax.set_aspect("equal")
        ax.set_ylabel("m")
    eixos[-1].set_xlabel("distância ao longo do eixo da pista (m)")
    fig.suptitle("Demonstração didática com valores fictícios (não é PEZR)")
    fig.tight_layout()
    fig.savefig("curvas_ruido.png", dpi=150)
    plt.show()
