#!/usr/bin/env python3
"""
Etapa 3 e 4: Execução dos Ataques Offline (Dicionário, Regras e Força Bruta/Máscara)
e Coleta Objetiva de Métricas (H/s e tempo de quebra).
"""

import json
import re
import subprocess
import time
from pathlib import Path

DADOS = Path("/lab/dados")
RESULTADOS = Path("/lab/resultados")
RESULTADOS.mkdir(parents=True, exist_ok=True)
ROCKYOU = Path("/usr/share/wordlists/rockyou.txt")


def criar_top_rockyou(destino: Path, linhas: int) -> None:
    """Cria uma fatia das N senhas mais comuns da rockyou.txt para testes controlados em KDFs lentos."""
    with ROCKYOU.open("rb") as src, destino.open("wb") as dst:
        for i, line in enumerate(src):
            if i >= linhas:
                break
            dst.write(line)


def rodar_cmd(cmd: list[str], timeout: int = 120) -> tuple[str, str, float, int]:
    """Executa comando e retorna (stdout, stderr, duracao_s, returncode)."""
    t0 = time.perf_counter()
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    dt = time.perf_counter() - t0
    return proc.stdout, proc.stderr, dt, proc.returncode


def parse_john_speed(output: str) -> float:
    """Extrai a taxa de hashes por segundo (c/s) da saída do `john --test`."""
    # Exemplo: "Raw:	18432K c/s real, 2310K c/s virtual" ou "Many salts: 4521 c/s real"
    matches = re.findall(r"([\d\.]+)\s*([KMG]?)\s*c/s\s+real", output)
    if not matches:
        return 0.0
    val_str, unit = matches[0]
    val = float(val_str)
    mult = {"": 1.0, "K": 1e3, "M": 1e6, "G": 1e9}.get(unit, 1.0)
    return val * mult


def benchmark_john(fmt: str, seconds: int = 3) -> float:
    """Mede a taxa real em H/s no hardware atual via John the Ripper."""
    out, err, _, _ = rodar_cmd(["john", f"--format={fmt}", f"--test={seconds}"])
    return parse_john_speed(out + "\n" + err)


def benchmark_bcrypt_cost(rounds: int, iteracoes: int = 20) -> float:
    """Mede a taxa exata em H/s para bcrypt com fator de custo específico (1 thread * n_cpus)."""
    import os
    import bcrypt

    senha = b"benchmark_password"
    salt = bcrypt.gensalt(rounds=rounds)
    t0 = time.perf_counter()
    for _ in range(iteracoes):
        bcrypt.hashpw(senha, salt)
    dt = time.perf_counter() - t0
    single_thread_hs = iteracoes / dt
    cpus = os.cpu_count() or 1
    return single_thread_hs * cpus


def limpar_pot() -> None:
    pot = Path("/lab/resultados/temp.pot")
    if pot.exists():
        pot.unlink()


def executar_john(fmt: str, wordlist: Path, hashfile: Path, extra_args: list[str] | None = None) -> dict:
    limpar_pot()
    pot = "/lab/resultados/temp.pot"
    cmd = ["john", f"--format={fmt}", f"--wordlist={wordlist}", f"--pot={pot}"]
    if extra_args:
        cmd.extend(extra_args)
    cmd.append(str(hashfile))

    out, err, dt, rc = rodar_cmd(cmd)
    show_out, _, _, _ = rodar_cmd(["john", "--show", f"--format={fmt}", f"--pot={pot}", str(hashfile)])

    quebradas = []
    for line in show_out.splitlines():
        if ":" in line and not line.endswith("password hashes cracked, 0 left") and "password hash" not in line:
            quebradas.append(line.strip())

    return {
        "comando": " ".join(cmd),
        "tempo_s": round(dt, 3),
        "quebradas": quebradas,
        "total_quebradas": len(quebradas),
        "stdout_tail": "\n".join((out + "\n" + err).splitlines()[-8:]),
    }


def main() -> None:
    print("=== ETAPA 3: Execução dos Ataques Offline e Benchmarks ===\n")

    top_500 = DADOS / "rockyou_top500.txt"
    top_2000 = DADOS / "rockyou_top2000.txt"
    criar_top_rockyou(top_500, 500)
    criar_top_rockyou(top_2000, 2000)

    print("[1/4] Medindo taxa de hashes por segundo (H/s) na CPU local...")
    velocidades = {
        "MD5 (sem salt)": benchmark_john("raw-md5", seconds=3),
        "SHA-1 (sem salt)": benchmark_john("raw-sha1", seconds=3),
        "SHA-512 crypt ($6$, salt)": benchmark_john("sha512crypt", seconds=3),
        "bcrypt ($2b$, custo 10)": benchmark_bcrypt_cost(rounds=10, iteracoes=15),
        "bcrypt ($2b$, custo 14)": benchmark_bcrypt_cost(rounds=14, iteracoes=3),
    }
    for alg, hs in velocidades.items():
        print(f"   - {alg:28s}: {hs:,.1f} H/s")

    ataques = []

    print("\n[2/4] Executando Ataques de Dicionário (John the Ripper)...")
    res_md5 = executar_john("raw-md5", ROCKYOU, DADOS / "hashes_md5.txt")
    ataques.append({
        "algoritmo": "MD5",
        "salt_custo": "Não / N/A",
        "tecnica": "Dicionário (rockyou.txt)",
        "hs": velocidades["MD5 (sem salt)"],
        **res_md5,
    })
    print(f"   - MD5 (rockyou.txt): {res_md5['total_quebradas']}/5 quebradas em {res_md5['tempo_s']}s")

    res_sha1 = executar_john("raw-sha1", ROCKYOU, DADOS / "hashes_sha1.txt")
    ataques.append({
        "algoritmo": "SHA-1",
        "salt_custo": "Não / N/A",
        "tecnica": "Dicionário (rockyou.txt)",
        "hs": velocidades["SHA-1 (sem salt)"],
        **res_sha1,
    })
    print(f"   - SHA-1 (rockyou.txt): {res_sha1['total_quebradas']}/5 quebradas em {res_sha1['tempo_s']}s")

    res_sha512 = executar_john("sha512crypt", top_2000, DADOS / "hashes_unshadow.txt", ["--max-run-time=15"])
    ataques.append({
        "algoritmo": "SHA-512 ($6$)",
        "salt_custo": "Sim / 5.000 rounds",
        "tecnica": "Dicionário (top 2.000 rockyou, limite 15s)",
        "hs": velocidades["SHA-512 crypt ($6$, salt)"],
        **res_sha512,
    })
    print(f"   - SHA-512 ($6$) (top 2000, max 15s): {res_sha512['total_quebradas']}/5 quebradas em {res_sha512['tempo_s']}s")

    res_bc10 = executar_john("bcrypt", top_500, DADOS / "hashes_bcrypt_10.txt", ["--max-run-time=15"])
    ataques.append({
        "algoritmo": "bcrypt ($2b$)",
        "salt_custo": "Sim / custo 10 (2^10)",
        "tecnica": "Dicionário (top 500 rockyou, limite 15s)",
        "hs": velocidades["bcrypt ($2b$, custo 10)"],
        **res_bc10,
    })
    print(f"   - bcrypt custo 10 (top 500, max 15s): {res_bc10['total_quebradas']}/5 quebradas em {res_bc10['tempo_s']}s")

    res_bc14 = executar_john("bcrypt", top_500, DADOS / "hashes_bcrypt_14.txt", ["--max-run-time=15"])
    ataques.append({
        "algoritmo": "bcrypt ($2b$)",
        "salt_custo": "Sim / custo 14 (2^14)",
        "tecnica": "Dicionário (top 500 rockyou, limite 15s)",
        "hs": velocidades["bcrypt ($2b$, custo 14)"],
        **res_bc14,
    })
    print(f"   - bcrypt custo 14 (top 500, max 15s): {res_bc14['total_quebradas']}/5 quebradas em {res_bc14['tempo_s']}s")

    print("\n[3/4] Executando Ataque Baseado em Regras (John --rules=Jumbo)...")
    res_regras = executar_john("raw-sha1", DADOS / "base_regras.txt", DADOS / "hashes_sha1.txt", ["--rules=Jumbo"])
    ataques.append({
        "algoritmo": "SHA-1",
        "salt_custo": "Não / N/A",
        "tecnica": "Regras (base_regras.txt + Jumbo)",
        "hs": velocidades["SHA-1 (sem salt)"],
        **res_regras,
    })
    print(f"   - SHA-1 (regras Jumbo): {res_regras['total_quebradas']}/5 quebradas em {res_regras['tempo_s']}s -> {res_regras['quebradas']}")

    print("\n[4/4] Executando Ataque de Força Bruta / Máscara (Hashcat -a 3)...")
    hc_out_file = RESULTADOS / "hashcat_pin_out.txt"
    if hc_out_file.exists():
        hc_out_file.unlink()
    hc_cmd_pin = [
        "hashcat", "-m", "0", "-a", "3",
        str(DADOS / "hash_pin_md5.txt"), "?d?d?d?d?d?d",
        "--potfile-disable", "--force", "--quiet",
        "--outfile", str(hc_out_file),
    ]
    hc_out, hc_err, hc_dt, hc_rc = rodar_cmd(hc_cmd_pin, timeout=60)
    pin_quebrado = (RESULTADOS / "hashcat_pin_out.txt").read_text().strip() if (RESULTADOS / "hashcat_pin_out.txt").exists() else ""
    ataques.append({
        "algoritmo": "MD5 (PIN 6 dígitos)",
        "salt_custo": "Não / N/A",
        "tecnica": "Força Bruta / Máscara (?d?d?d?d?d?d)",
        "hs": velocidades["MD5 (sem salt)"],
        "comando": " ".join(hc_cmd_pin),
        "tempo_s": round(hc_dt, 3),
        "quebradas": [pin_quebrado] if pin_quebrado else [],
        "total_quebradas": 1 if pin_quebrado else 0,
        "stdout_tail": "\n".join((hc_out + "\n" + hc_err).splitlines()[-6:]),
    })
    print(f"   - Hashcat MD5 PIN (?d*6): {'QUEBRADO (' + pin_quebrado + ')' if pin_quebrado else 'não quebrado'} em {hc_dt:.3f}s")

    # Coletar informações básicas de hardware do ambiente
    cpu_model = "Desconhecido"
    cpu_threads = 0
    try:
        lscpu_out, _, _, _ = rodar_cmd(["lscpu"])
        for line in lscpu_out.splitlines():
            if line.startswith("Model name:"):
                cpu_model = line.split(":", 1)[1].strip()
            elif line.startswith("CPU(s):"):
                cpu_threads = int(line.split(":", 1)[1].strip())
    except Exception:
        pass

    # Salvar JSON completo
    payload = {
        "ambiente_hardware": {
            "cpu": cpu_model,
            "threads": cpu_threads,
            "gpu_dedicada": "Nenhuma (execução em CPU / OpenCL pocl)",
            "isolamento": "Docker kalilinux/kali-rolling (network_mode: none)",
        },
        "velocidades_hs": velocidades,
        "ataques": ataques,
    }
    (RESULTADOS / "metricas.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False))

    # Gerar tabela comparativa em Markdown
    linhas_md = [
        "# Resultados Comparativos — Quebra de Hashes (Análise Offline)\n",
        "## Ambiente e Hardware de Execução\n",
        f"* **Processador (CPU):** {cpu_model} ({cpu_threads} threads)",
        "* **GPU Dedicada:** Nenhuma (execução 100% em CPU; Hashcat via OpenCL/pocl)",
        "* **Ambiente Isolado:** Container Docker `kalilinux/kali-rolling` com `network_mode: none`\n",
        "## 1. Taxa de Tentativas por Segundo ($H/s$) na CPU Local\n",
        "| Algoritmo | Taxa Média ($H/s$) | Tempo Estimado para `rockyou.txt` (14,3M senhas) |",
        "| :--- | :---: | :---: |",
    ]
    total_rockyou = 14_344_391
    for alg, hs in velocidades.items():
        if hs > 0:
            seg = total_rockyou / hs
            if seg < 60:
                est = f"{seg:.2f} segundos"
            elif seg < 3600:
                est = f"{seg / 60:.1f} minutos"
            elif seg < 86400:
                est = f"{seg / 3600:.1f} horas"
            else:
                est = f"{seg / 86400:.1f} dias"
        else:
            est = "N/A"
        linhas_md.append(f"| {alg} | {hs:,.1f} H/s | {est} |")

    linhas_md.extend([
        "\n## 2. Resultados dos Ataques Controlados\n",
        "| Algoritmo | Salt / Custo | Técnica | Quebradas | Tempo (s) | Senhas Recuperadas |",
        "| :--- | :--- | :--- | :---: | :---: | :--- |",
    ])
    for a in ataques:
        senhas_str = ", ".join(a["quebradas"]) if a["quebradas"] else "Nenhuma no limite"
        linhas_md.append(
            f"| {a['algoritmo']} | {a['salt_custo']} | {a['tecnica']} | {a['total_quebradas']} | {a['tempo_s']}s | `{senhas_str}` |"
        )

    (RESULTADOS / "tabela_comparativa.md").write_text("\n".join(linhas_md) + "\n")
    print(f"\n[OK] Métricas salvas em {RESULTADOS / 'metricas.json'} e {RESULTADOS / 'tabela_comparativa.md'}")


if __name__ == "__main__":
    main()
