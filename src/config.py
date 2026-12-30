"""Central configuration: series codes, sample windows and paths.

Every SGS code below was checked against the series title published in the
Banco Central do Brasil open-data catalogue (dadosabertos.bcb.gov.br) on
2026-12-29. Note that in SGS, 21083 is *firms* (PJ) and 21084 is
*households* (PF) -- the opposite of what one might guess from the order.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"
TABLES = RESULTS / "tables"

SGS_URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados"
FOCUS_URL = ("https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/"
             "odata/ExpectativasMercadoSelic")
COPOM_HISTORY_URL = "https://www.bcb.gov.br/api/servico/sitebcb/historicotaxasjuros"

# --- SGS series -------------------------------------------------------------
# code: (short name, title as published by BCB)
SGS_SERIES = {
    432:   ("selic_target", "Taxa de juros - Meta Selic definida pelo Copom (daily, % p.a.)"),
    433:   ("ipca_mom", "IPCA - variacao mensal (%)"),
    24364: ("ibcbr_sa", "IBC-Br com ajuste sazonal (index)"),
    # lending rates (% p.a.)
    20714: ("rate_total", "Taxa media de juros das operacoes de credito - Total"),
    20715: ("rate_pj", "Taxa media de juros das operacoes de credito - Pessoas juridicas - Total"),
    20716: ("rate_pf", "Taxa media de juros das operacoes de credito - Pessoas fisicas - Total"),
    20718: ("rate_free_pj", "Taxa media de juros ... recursos livres - Pessoas juridicas - Total"),
    20740: ("rate_free_pf", "Taxa media de juros ... recursos livres - Pessoas fisicas - Total"),
    # new loans / concessoes (R$ million, nominal, not seasonally adjusted)
    20631: ("conc_total", "Concessoes de credito - Total"),
    20632: ("conc_pj", "Concessoes de credito - Pessoas juridicas - Total"),
    20633: ("conc_pf", "Concessoes de credito - Pessoas fisicas - Total"),
    20635: ("conc_free_pj", "Concessoes ... recursos livres - Pessoas juridicas - Total"),
    20662: ("conc_free_pf", "Concessoes ... recursos livres - Pessoas fisicas - Total"),
    # components of the BCB (2026) 'long-term free credit' groups
    20666: ("conc_pf_naoconsig", "Concessoes livres PF - Credito pessoal nao consignado"),
    20671: ("conc_pf_consig", "Concessoes livres PF - Credito pessoal consignado total"),
    20675: ("conc_pf_bens", "Concessoes livres PF - Aquisicao de bens total"),
    20678: ("conc_pf_arrend", "Concessoes livres PF - Arrendamento mercantil total"),
    20642: ("conc_pj_giro", "Concessoes livres PJ - Capital de giro total"),
    20641: ("conc_pj_giro_rot", "Concessoes livres PJ - Capital de giro rotativo (post-hoc sensitivity)"),
    20647: ("conc_pj_bens", "Concessoes livres PJ - Aquisicao de bens total"),
    20650: ("conc_pj_arrend", "Concessoes livres PJ - Arrendamento mercantil total"),
    # delinquency, % of the loan book more than 90 days overdue
    21082: ("delinq_total", "Inadimplencia da carteira de credito - Total"),
    21083: ("delinq_pj", "Inadimplencia da carteira de credito - Pessoas juridicas - Total"),
    21084: ("delinq_pf", "Inadimplencia da carteira de credito - Pessoas fisicas - Total"),
}

FETCH_START = "01/01/2009"          # dd/mm/yyyy, leaves room for lags
FETCH_END = "31/12/2026"

# --- samples (pre-registered in docs/design.md) ----------------------------
SAMPLE_START = "2011-03"            # first month of the estimation sample (shock dates)
MAIN_END = "2024-12"                # last month of *outcome* data in the main sample
EXTENDED_END = "2026-11"            # robustness: includes the 2025-26 period
BCB_REPLICATION_END = "2025-12"     # sample end used in the BCB (2026) box

HORIZONS = list(range(0, 25))       # h = 0..24 months
N_LAGS = 3                          # lags of each control
SHOCK_SCALE = 0.25                  # responses reported per +25 bp surprise

# Outcome blocks used in the main analysis
MAIN_OUTCOMES = {
    "rates": ["rate_total", "rate_pf", "rate_pj"],
    "concessions": ["lconc_total", "lconc_pf", "lconc_pj"],
    "delinquency": ["delinq_total", "delinq_pf", "delinq_pj"],
}
OUTCOME_LABELS = {
    "rate_total": "Lending rate, total (p.p.)",
    "rate_pf": "Lending rate, households (p.p.)",
    "rate_pj": "Lending rate, firms (p.p.)",
    "rate_free_pf": "Lending rate, free credit, households (p.p.)",
    "rate_free_pj": "Lending rate, free credit, firms (p.p.)",
    "lconc_total": "New loans, total (real, % = 100 x log)",
    "lconc_pf": "New loans, households (real, %)",
    "lconc_pj": "New loans, firms (real, %)",
    "lconc_free_pf": "New loans, free credit, households (real, %)",
    "lconc_free_pj": "New loans, free credit, firms (real, %)",
    "lconc_pf_long": "New loans, long-term free credit, households (real, %)",
    "lconc_pj_long": "New loans, long-term free credit, firms (real, %)",
    "delinq_total": "Delinquency 90+ days, total (p.p.)",
    "delinq_pf": "Delinquency 90+ days, households (p.p.)",
    "delinq_pj": "Delinquency 90+ days, firms (p.p.)",
}
