#!/usr/bin/env bash
set -euo pipefail

mkdir -p /lab/resultados

echo "=== ETAPA 2A: Extração Simulada com unshadow (/etc/passwd + /etc/shadow) ==="
unshadow /lab/dados/passwd_simulado /lab/dados/shadow_simulado > /lab/dados/hashes_unshadow.txt
echo "[OK] Arquivo gerado: /lab/dados/hashes_unshadow.txt"
head -n 3 /lab/dados/hashes_unshadow.txt
echo ""

echo "=== ETAPA 2B: Identificação de Hashes Desconhecidos com hashid ==="
hashid /lab/dados/hashes_vazados.txt | tee /lab/resultados/02_hashid.txt
echo ""
echo "[OK] Resultado salvo em /lab/resultados/02_hashid.txt"
