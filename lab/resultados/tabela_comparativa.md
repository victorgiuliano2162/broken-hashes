# Resultados Comparativos — Quebra de Hashes (Análise Offline)

## Ambiente e Hardware de Execução

* **Processador (CPU):** 11th Gen Intel Core i5-1135G7 @ 2.40 GHz (4 núcleos físicos / 8 threads)
* **GPU Dedicada:** Nenhuma (execução 100% em CPU; Hashcat via OpenCL/pocl)
* **Memória RAM:** 23 GB (Host: CachyOS Linux)
* **Ambiente Isolado:** Container Docker `kalilinux/kali-rolling` com `network_mode: none` (sem rede externa)
* **Ferramentas:** John the Ripper 1.9.0-Jumbo-1, Hashcat 8.0.0, `hashid`, `openssl`, Python 3 (`bcrypt`)

## 1. Taxa de Tentativas por Segundo ($H/s$) na CPU Local

| Algoritmo | Taxa Média ($H/s$) | Tempo Estimado para `rockyou.txt` (14,3M senhas) |
| :--- | :---: | :---: |
| MD5 (sem salt) | 92,339,000.0 H/s | 0.16 segundos |
| SHA-1 (sem salt) | 68,431,000.0 H/s | 0.21 segundos |
| SHA-512 crypt ($6$, salt) | 10,638.0 H/s | 22.5 minutos |
| bcrypt ($2b$, custo 10) | 126.6 H/s | 1.3 dias |
| bcrypt ($2b$, custo 14) | 8.0 H/s | 20.7 dias |

## 2. Resultados dos Ataques Controlados

| Algoritmo | Salt / Custo | Técnica | Quebradas | Tempo (s) | Senhas Recuperadas |
| :--- | :--- | :--- | :---: | :---: | :--- |
| MD5 | Não / N/A | Dicionário (rockyou.txt) | 3 | 0.6s | `alice:dragon, bruno:123456, carla:Senha123` |
| SHA-1 | Não / N/A | Dicionário (rockyou.txt) | 3 | 0.71s | `alice:dragon, bruno:123456, carla:Senha123` |
| SHA-512 ($6$) | Sim / 5.000 rounds | Dicionário (top 2.000 rockyou, limite 15s) | 2 | 1.862s | `alice:dragon, bruno:123456` |
| bcrypt ($2b$) | Sim / custo 10 (2^10) | Dicionário (top 500 rockyou, limite 15s) | 2 | 11.876s | `alice:dragon, bruno:123456` |
| bcrypt ($2b$) | Sim / custo 14 (2^14) | Dicionário (top 500 rockyou, limite 15s) | 0 | 21.501s | `Nenhuma no limite` |
| SHA-1 | Não / N/A | Regras (base_regras.txt + Jumbo) | 2 | 0.14s | `carla:Senha123, diego:Ifpe26` |
| MD5 (PIN 6 dígitos) | Não / N/A | Força Bruta / Máscara (?d?d?d?d?d?d) | 1 | 3.723s | `6906b6b2f1e293c446d9ede65de5e306:482915` |
