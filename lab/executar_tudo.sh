#!/usr/bin/env bash
set -euo pipefail

echo "================================================================="
echo "  LABORATÓRIO ISOLADO — QUEBRA DE HASHES DE SENHAS (OFFLINE)"
echo "  Verificando isolamento de rede..."
echo "================================================================="
ip addr 2>/dev/null | grep -E "inet " || echo "Apenas interface loopback ativa (rede externa desabilitada)."
echo ""

python3 /lab/scripts/01_gerar_hashes.py
echo ""
bash /lab/scripts/02_identificar_e_unshadow.sh
echo ""
python3 /lab/scripts/03_executar_ataques_e_metricas.py
echo ""
python3 /lab/scripts/04_gerar_graficos.py

echo ""
echo "================================================================="
echo "  EXECUÇÃO CONCLUÍDA! Resultados disponíveis em /lab/resultados/"
echo "================================================================="
