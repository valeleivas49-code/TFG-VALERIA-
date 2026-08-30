"""
Verificación de las cifras reportadas en el Avance 2 y en la tesis completa.

Recalcula desde cero cada número que aparece en el documento y lo compara con el
valor publicado. Si alguna cifra deja de coincidir —porque se editaron los datos,
cambió una librería o se tocó el cuaderno— el script lo dice y termina con código 1.

Uso:
    python verificar_resultados.py
"""

import sys
import re
import numpy as np
import pandas as pd
import scipy.stats as st
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor
import statsmodels.api as sm
import pingouin as pg

ARCHIVO = "respuestas_encuesta.xlsx"

DIMENSIONES = {
    "FIA": ["FIA1", "FIA2", "FIA3"],
    "CAP": ["CAP1", "CAP2", "CAP3"],
    "SEG": ["SEG1", "SEG2", "SEG3"],
    "EMP": ["EMP1", "EMP2", "EMP3"],
    "SAT": ["SAT1", "SAT2", "SAT3"],
}
ITEMS = [i for v in DIMENSIONES.values() for i in v]
PREDICTORES = ["FIA", "CAP", "SEG", "EMP"]


def cargar():
    crudo = pd.read_excel(ARCHIVO, sheet_name="Form Responses 1")
    cols = list(crudo.columns)
    nombres = (["timestamp", "elegible", "entidad", "canal", "edad", "sexo"]
               + ITEMS + ["abierta"])
    df = crudo.rename(columns=dict(zip(cols, nombres))).copy()

    n_bruto = len(df)
    df = df[df["elegible"].astype(str).str.strip().str.lower().str.startswith("s")].copy()

    for it in ITEMS:
        df[it] = df[it].map(lambda v: int(re.match(r"\s*([1-5])", str(v)).group(1))
                            if pd.notna(v) and re.match(r"\s*([1-5])", str(v)) else np.nan)

    for sigla, items in DIMENSIONES.items():
        df[sigla] = df[items].mean(axis=1)
    df["CALIDAD"] = df[[i for s, v in DIMENSIONES.items() if s != "SAT" for i in v]].mean(axis=1)

    df["canal_agr"] = np.where(df["canal"].isin(["Aplicación móvil", "Banca en línea"]),
                               "Digital exclusivo",
                               np.where(df["canal"] == "Varios por igual", "Mixto",
                                        "Asistido / presencial"))
    df["edad_agr"] = np.where(df["edad"].isin(["18-25", "26-35"]),
                              "Hasta 35 años", "36 años o más")
    return df, n_bruto


class Verificador:
    def __init__(self):
        self.fallos = 0
        self.total = 0

    def comprobar(self, etiqueta, publicado, calculado, tol=0.005):
        self.total += 1
        ok = abs(float(publicado) - float(calculado)) <= tol
        if not ok:
            self.fallos += 1
        marca = "ok  " if ok else "FALLA"
        print(f"  [{marca}] {etiqueta:<44} documento={publicado:<9} recalculado={round(float(calculado), 4)}")


def main():
    df, n_bruto = cargar()
    v = Verificador()

    print("\nMUESTRA")
    v.comprobar("respuestas recibidas", 209, n_bruto, 0)
    v.comprobar("muestra analítica (n)", 203, len(df), 0)
    v.comprobar("valores perdidos en los 15 ítems", 0, df[ITEMS].isna().sum().sum(), 0)
    v.comprobar("% banco privado", 60.1, (df.entidad == "Banco privado").mean() * 100, 0.1)
    v.comprobar("% banco público", 36.9, (df.entidad == "Banco público").mean() * 100, 0.1)
    v.comprobar("% canal digital", 77.3,
                df.canal.isin(["Aplicación móvil", "Banca en línea"]).mean() * 100, 0.1)
    v.comprobar("% canal asistido", 5.9,
                df.canal.isin(["Presencial (sucursal)", "Telefónico"]).mean() * 100, 0.1)
    v.comprobar("% menores de 36 años", 61.6,
                df.edad.isin(["18-25", "26-35"]).mean() * 100, 0.1)
    v.comprobar("% de 46 años o más", 19.2,
                df.edad.isin(["46-55", "56 o más"]).mean() * 100, 0.1)

    print("\nFIABILIDAD (alfa de Cronbach)")
    esperado_alfa = {"FIA": 0.805, "CAP": 0.819, "SEG": 0.865, "EMP": 0.839, "SAT": 0.848}
    for sigla, items in DIMENSIONES.items():
        v.comprobar(f"alfa {sigla}", esperado_alfa[sigla],
                    pg.cronbach_alpha(data=df[items])[0], 0.001)
    items_calidad = [i for s, val in DIMENSIONES.items() if s != "SAT" for i in val]
    v.comprobar("alfa calidad global (12 ítems)", 0.946,
                pg.cronbach_alpha(data=df[items_calidad])[0], 0.001)

    minimo_it = min(df[it].corr(df[[x for x in items if x != it]].mean(axis=1))
                    for items in DIMENSIONES.values() for it in items)
    v.comprobar("correlación ítem-total mínima", 0.606, minimo_it, 0.001)

    print("\nDESCRIPTIVOS")
    esperado_media = {"SEG": 3.84, "SAT": 3.82, "CAP": 3.71, "EMP": 3.70, "FIA": 3.69}
    for sigla, media in esperado_media.items():
        v.comprobar(f"media {sigla}", media, df[sigla].mean(), 0.005)
    v.comprobar("% satisfacción >= 4", 62.6, (df.SAT >= 4).mean() * 100, 0.1)
    v.comprobar("% satisfacción <= 3", 22.7, (df.SAT <= 3).mean() * 100, 0.1)
    v.comprobar("media ítem SEG3 (protección de datos)", 3.77, df.SEG3.mean(), 0.005)
    v.comprobar("media ítem SEG1 (seguridad transaccional)", 3.91, df.SEG1.mean(), 0.005)
    v.comprobar("media ítem CAP1 (rapidez, el más bajo)", 3.57, df.CAP1.mean(), 0.005)

    print("\nCORRELACIONES")
    esperado_r = {"SEG": 0.809, "EMP": 0.778, "CAP": 0.775, "FIA": 0.742, "CALIDAD": 0.848}
    for var, r in esperado_r.items():
        v.comprobar(f"r({var}, SAT)", r, df[var].corr(df["SAT"]), 0.001)

    print("\nREGRESIÓN MÚLTIPLE (HC3)")
    modelo = smf.ols("SAT ~ FIA + CAP + SEG + EMP", data=df).fit(cov_type="HC3")
    z = df[PREDICTORES + ["SAT"]].apply(lambda s: (s - s.mean()) / s.std())
    modelo_z = smf.ols("SAT ~ FIA + CAP + SEG + EMP", data=z).fit(cov_type="HC3")

    v.comprobar("R²", 0.726, modelo.rsquared, 0.001)
    v.comprobar("R² ajustado", 0.721, modelo.rsquared_adj, 0.001)
    v.comprobar("F(4, 198)", 60.50, modelo.fvalue, 0.05)
    for var, beta in {"SEG": 0.366, "CAP": 0.251, "EMP": 0.223, "FIA": 0.084}.items():
        v.comprobar(f"β {var}", beta, modelo_z.params[var], 0.001)
    v.comprobar("p de FIA (no significativo)", 0.177, modelo.pvalues["FIA"], 0.001)

    X = sm.add_constant(df[PREDICTORES])
    vif = [variance_inflation_factor(X.values, i) for i in range(1, X.shape[1])]
    v.comprobar("VIF máximo", 4.21, max(vif), 0.01)

    bp = sm.stats.diagnostic.het_breuschpagan(modelo.resid, modelo.model.exog)
    v.comprobar("Breusch-Pagan p (justifica HC3)", 0.023, bp[1], 0.001)

    print("\nCOMPARACIÓN DE GRUPOS (H5)")
    pub = df.loc[df.entidad == "Banco público", "SAT"]
    pri = df.loc[df.entidad == "Banco privado", "SAT"]
    t, p = st.ttest_ind(pub, pri, equal_var=False)
    v.comprobar("t público vs privado", 0.364, t, 0.005)
    v.comprobar("p público vs privado", 0.717, p, 0.005)

    grupos = [g["SAT"].values for _, g in df.groupby("canal_agr") if len(g) >= 10]
    f, p = st.f_oneway(*grupos)
    v.comprobar("F por canal", 1.403, f, 0.005)
    v.comprobar("p por canal", 0.248, p, 0.005)
    v.comprobar("media SAT canal asistido", 3.31,
                df[df.canal_agr == "Asistido / presencial"].SAT.mean(), 0.005)
    v.comprobar("media SAT canal digital", 3.87,
                df[df.canal_agr == "Digital exclusivo"].SAT.mean(), 0.005)

    print("\nSESGO DE MÉTODO COMÚN")
    autovalores = np.linalg.eigvalsh(np.corrcoef(df[ITEMS].values, rowvar=False))[::-1]
    v.comprobar("primer componente (% varianza)", 62.2,
                autovalores[0] / autovalores.sum() * 100, 0.1)
    v.comprobar("componentes con autovalor > 1", 1, (autovalores > 1).sum(), 0)

    print("\nPREGUNTA ABIERTA")
    abiertas = df["abierta"].dropna().astype(str).str.strip()
    v.comprobar("respuestas válidas", 67, (abiertas.str.len() > 2).sum(), 0)

    print("\n" + "=" * 78)
    if v.fallos:
        print(f"  {v.fallos} de {v.total} comprobaciones NO coinciden con el documento.")
        print("  Revisá los datos o el cuaderno antes de usar estas cifras.")
        print("=" * 78)
        return 1
    print(f"  Las {v.total} comprobaciones coinciden con lo reportado en el documento.")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
