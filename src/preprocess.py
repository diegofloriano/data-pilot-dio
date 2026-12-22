from pathlib import Path
import unicodedata

import pandas as pd

RAW_DATA_PATH = Path("data/sales.csv")
PROCESSED_DATA_PATH = Path("data_processed/sales_clean.csv")


def _normalize_text(value: str) -> str:
    text = unicodedata.normalize("NFKD", str(value))
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return text.strip().lower()


def preprocess_sales(
    input_path: Path = RAW_DATA_PATH,
    output_path: Path = PROCESSED_DATA_PATH,
) -> pd.DataFrame:
    if not input_path.exists():
        raise FileNotFoundError(
            f"Arquivo bruto não encontrado em '{input_path}'. "
            "Coloque o sales.csv dentro da pasta 'data/'."
        )

    df = pd.read_csv(input_path)
    df.columns = [col.strip().lower() for col in df.columns]

    print("--- Diagnóstico Inicial ---")
    print(df.head())
    print(f"Dimensões iniciais: {df.shape}")
    print(df.dtypes)
    print("-" * 30)

    # Conversão de datas e remoção de registros com data inválida
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df = df.dropna(subset=["data"]).copy()

    # Feature de ano-mês (ex: 2025-07)
    df["mes"] = df["data"].dt.to_period("M").astype(str)

    # Padronização de texto
    df["status"] = df["status"].fillna("").map(_normalize_text)
    for text_col, fallback in (
        ("categoria", "Sem categoria"),
        ("cidade", "Não informada"),
        ("produto", "Sem produto"),
        ("canal", "Não informado"),
    ):
        if text_col in df.columns:
            df[text_col] = df[text_col].fillna(fallback).astype(str).str.strip()

    # Garantia de tipos numéricos
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0)
    df["preco_unitario"] = pd.to_numeric(df["preco_unitario"], errors="coerce").fillna(0.0)

    # Remoção de duplicados e cálculo da receita
    df = df.drop_duplicates().copy()
    df["receita"] = df["quantidade"] * df["preco_unitario"]

    # Exportação
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, sep=";", decimal=",")

    print(f"\n[Sucesso] Dado limpo salvo em '{output_path}' ({len(df)} linhas).")
    return df


if __name__ == "__main__":
    preprocess_sales()
