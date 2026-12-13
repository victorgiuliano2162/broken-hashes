# Laboratório Isolado — Quebra de Hashes de Senhas (Análise Offline)

**Instituição:** IFPE – Campus Paulista  
**Disciplina:** Segurança da Informação (2026.2) — Prof. Paulo Roger  
**Tema:** 1. Quebra de Hashes de Senhas (análise offline)

---

## Arquitetura do Laboratório

* **Ambiente isolado:** Container Docker baseado em `kalilinux/kali-rolling` executado com `network_mode: "none"` (sem qualquer acesso à rede externa em tempo de execução).
* **Ferramentas instaladas na imagem:** `john` (John the Ripper Jumbo), `hashcat` (via OpenCL em CPU com `pocl-opencl-icd`), `hashid`, `rockyou.txt`, `openssl`, `python3`, `bcrypt` e `matplotlib`.
* **Escopo ético:** 100% de credenciais fictícias geradas localmente em `lab/dados/`.

### Estrutura de Arquivos

```text
.
├── Dockerfile                                # Imagem Kali Linux com ferramentas offline
├── docker-compose.yml                        # Execução isolada (network_mode: none)
├── plano_de_implementa_o_quebra_de_hashes.md # Plano de implementação do projeto
├── README.md                                 # Este guia
└── lab/
    ├── executar_tudo.sh                      # Executa todas as etapas em sequência
    ├── scripts/
    │   ├── 01_gerar_hashes.py                # Massa de testes + experimento de salt
    │   ├── 02_identificar_e_unshadow.sh      # unshadow (/etc/passwd + /etc/shadow) + hashid
    │   ├── 03_executar_ataques_e_metricas.py # Dicionário, Regras, Máscara e Benchmarks
    │   └── 04_gerar_graficos.py              # Gera gráficos PNG (300 DPI) para os slides
    ├── dados/                                # Hashes fictícios e wordlists auxiliares
    └── resultados/                           # Métricas, tabela comparativa e gráficos PNG
        ├── tabela_comparativa.md
        ├── metricas.json
        ├── grafico_velocidade_hs.png
        └── grafico_tempo_rockyou.png
```

---

## Como Executar

### 1. Construir a imagem (apenas na primeira vez)
```bash
docker compose build
```

### 2. Rodar todo o laboratório em modo offline (isolado)
```bash
docker compose run --rm kali-lab bash /lab/executar_tudo.sh
```

### 3. Abrir um shell interativo no Kali isolado (ideal para demonstração ao vivo)
```bash
docker compose run --rm kali-lab bash
```

---

## Roteiro Rápido para Demonstração Ao Vivo (4 minutos)

Dentro do shell do container (`docker compose run --rm kali-lab bash`):

1. **Comprovar isolamento de rede:**
   ```bash
   ip addr
   ```
2. **Mostrar o efeito visual do *salt* (mesma senha em MD5 vs. SHA-512 e bcrypt):**
   ```bash
   cat /lab/dados/experimento_salt.txt
   ```
3. **Identificar hashes "vazados" sem saber o algoritmo:**
   ```bash
   hashid /lab/dados/hashes_vazados.txt
   ```
4. **Quebrar MD5 em menos de 1 segundo (dicionário `rockyou.txt`):**
   ```bash
   time john --format=raw-md5 --wordlist=/usr/share/wordlists/rockyou.txt --pot=/tmp/demo.pot /lab/dados/hashes_md5.txt
   ```
5. **Quebrar senhas previsíveis com Regras (`--rules=Jumbo`) a partir de 7 palavras simples:**
   ```bash
   cat /lab/dados/base_regras.txt
   time john --format=raw-sha1 --wordlist=/lab/dados/base_regras.txt --rules=Jumbo --pot=/tmp/demo2.pot /lab/dados/hashes_sha1.txt
   ```
6. **Quebrar PIN de 6 dígitos por Máscara/Força Bruta com Hashcat (`-a 3`):**
   ```bash
   hashcat -m 0 -a 3 /lab/dados/hash_pin_md5.txt ?d?d?d?d?d?d --potfile-disable --force
   ```
7. **Contrastar com `bcrypt` (custo 14):**
   ```bash
   john --format=bcrypt --wordlist=/lab/dados/rockyou_top500.txt --max-run-time=10 --pot=/tmp/demo3.pot /lab/dados/hashes_bcrypt_14.txt
   ```
   *(Mostra na prática que, enquanto MD5 testa ~92 milhões de hashes/s na CPU local, o bcrypt custo 14 fica em ~8 hashes/s — mais de 11 milhões de vezes mais lento).*
