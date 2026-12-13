#!/usr/bin/env python3
"""
Etapa 4: Geração dos gráficos comparativos (PNG 300 DPI) para a apresentação.
"""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

RESULTADOS = Path("/lab/resultados")


def formatar_hs(val: float) -> str:
    if val >= 1e6:
        return f"{val / 1e6:.2f}M H/s"
    if val >= 1e3:
        return f"{val / 1e3:.1f}K H/s"
    return f"{val:.1f} H/s"


def formatar_tempo(seg: float) -> str:
    if seg < 60:
        return f"{seg:.2f} s"
    if seg < 3600:
        return f"{seg / 60:.1f} min"
    if seg < 86400:
        return f"{seg / 3600:.1f} h"
    return f"{seg / 86400:.1f} dias"


def main() -> None:
    data = json.loads((RESULTADOS / "metricas.json").read_text())
    velocidades = data["velocidades_hs"]

    labels = list(velocidades.keys())
    valores = [max(v, 0.1) for v in velocidades.values()]
    cores = ["#d62728", "#ff7f0e", "#1f77b4", "#2ca02c", "#006400"]

    # Gráfico 1: Hashes por segundo (escala logarítmica)
    plt.figure(figsize=(10, 5.5))
    bars = plt.barh(labels[::-1], valores[::-1], color=cores[::-1], edgecolor="black", alpha=0.88)
    plt.xscale("log")
    plt.xlabel("Taxa de Tentativas por Segundo — H/s (Escala Logarítmica)", fontsize=11, fontweight="bold")
    plt.title("Desempenho de Quebra Offline por Algoritmo (CPU Local — Ambiente Isolado)", fontsize=13, fontweight="bold", pad=12)
    plt.grid(axis="x", linestyle="--", alpha=0.5)

    for bar, val in zip(bars, valores[::-1]):
        plt.text(
            val * 1.18,
            bar.get_y() + bar.get_height() / 2,
            formatar_hs(val),
            va="center",
            fontsize=10,
            fontweight="bold",
        )

    plt.xlim(right=max(valores) * 15)
    plt.tight_layout()
    out1 = RESULTADOS / "grafico_velocidade_hs.png"
    plt.savefig(out1, dpi=300)
    plt.close()

    # Gráfico 2: Tempo estimado para testar toda a rockyou.txt (14.344.391 senhas)
    total_rockyou = 14_344_391
    tempos_seg = [total_rockyou / v for v in valores]

    plt.figure(figsize=(10, 5.5))
    bars2 = plt.barh(labels[::-1], tempos_seg[::-1], color=cores[::-1], edgecolor="black", alpha=0.88)
    plt.xscale("log")
    plt.xlabel("Tempo Estimado em Segundos (Escala Logarítmica)", fontsize=11, fontweight="bold")
    plt.title("Tempo Estimado para Testar Toda a Wordlist rockyou.txt (14,3 Milhões de Senhas)", fontsize=13, fontweight="bold", pad=12)
    plt.grid(axis="x", linestyle="--", alpha=0.5)

    for bar, seg in zip(bars2, tempos_seg[::-1]):
        plt.text(
            seg * 1.18,
            bar.get_y() + bar.get_height() / 2,
            formatar_tempo(seg),
            va="center",
            fontsize=10,
            fontweight="bold",
        )

    plt.xlim(right=max(tempos_seg) * 20)
    plt.tight_layout()
    out2 = RESULTADOS / "grafico_tempo_rockyou.png"
    plt.savefig(out2, dpi=300)
    plt.close()

    print(f"[OK] Gráficos gerados:\n  - {out1}\n  - {out2}")


if __name__ == "__main__":
    main()
