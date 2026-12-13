#!/usr/bin/env python3
"""
Etapa 1: Preparação da Massa de Testes Controlada e Experimento do Salt.
Gera exclusivamente credenciais fictícias em ambiente isolado para fins acadêmicos.
"""

import hashlib
import subprocess
from pathlib import Path
import bcrypt

BASE_DIR = Path("/lab/dados")
BASE_DIR.mkdir(parents=True, exist_ok=True)

# 5 usuários fictícios com perfis distintos de complexidade
USUARIOS = [
    ("alice", "dragon", "Comum de dicionário (rockyou)"),
    ("bruno", "123456", "Muito comum / numérica simples"),
    ("carla", "Senha123", "Variação previsível (palavra + dígitos)"),
    ("diego", "Ifpe26", "Padrão estruturado (?u?l?l?l?d?d)"),
    ("elena", "K9#mP2$vL8@qR5!xW3", "Forte aleatória (18 caracteres)"),
]

PIN_TESTE = ("pin_user", "482915", "PIN numérico de 6 dígitos (?d?d?d?d?d?d)")


def gerar_sha512_crypt(senha: str) -> str:
    """Gera hash SHA-512 crypt ($6$) com salt aleatório via openssl."""
    res = subprocess.run(
        ["openssl", "passwd", "-6", senha],
        capture_output=True,
        text=True,
        check=True,
    )
    return res.stdout.strip()


def gerar_bcrypt(senha: str, rounds: int) -> str:
    """Gera hash bcrypt ($2b$) com salt aleatório e fator de custo configurável."""
    salt = bcrypt.gensalt(rounds=rounds)
    return bcrypt.hashpw(senha.encode("utf-8"), salt).decode("utf-8")


def main() -> None:
    print("=== ETAPA 1: Geração da Massa de Testes (Credenciais Fictícias) ===\n")

    linhas_md5 = []
    linhas_sha1 = []
    linhas_passwd = []
    linhas_shadow = []
    linhas_bcrypt_10 = []
    linhas_bcrypt_14 = []

    uid = 1001
    for user, senha, perfil in USUARIOS:
        h_md5 = hashlib.md5(senha.encode()).hexdigest()
        h_sha1 = hashlib.sha1(senha.encode()).hexdigest()
        h_sha512 = gerar_sha512_crypt(senha)
        h_bc10 = gerar_bcrypt(senha, rounds=10)
        h_bc14 = gerar_bcrypt(senha, rounds=14)

        linhas_md5.append(f"{user}:{h_md5}")
        linhas_sha1.append(f"{user}:{h_sha1}")
        linhas_passwd.append(f"{user}:x:{uid}:{uid}:{perfil}:/home/{user}:/bin/bash")
        linhas_shadow.append(f"{user}:{h_sha512}:19900:0:99999:7:::")
        linhas_bcrypt_10.append(f"{user}:{h_bc10}")
        linhas_bcrypt_14.append(f"{user}:{h_bc14}")
        uid += 1
        print(f"[OK] Hashes gerados para '{user}' ({perfil})")

    # Salva arquivos de hashes por algoritmo
    (BASE_DIR / "hashes_md5.txt").write_text("\n".join(linhas_md5) + "\n")
    (BASE_DIR / "hashes_sha1.txt").write_text("\n".join(linhas_sha1) + "\n")
    (BASE_DIR / "passwd_simulado").write_text("\n".join(linhas_passwd) + "\n")
    (BASE_DIR / "shadow_simulado").write_text("\n".join(linhas_shadow) + "\n")
    (BASE_DIR / "hashes_bcrypt_10.txt").write_text("\n".join(linhas_bcrypt_10) + "\n")
    (BASE_DIR / "hashes_bcrypt_14.txt").write_text("\n".join(linhas_bcrypt_14) + "\n")

    # Arquivos específicos para ataque de máscara (Hashcat -a 3)
    pin_md5 = hashlib.md5(PIN_TESTE[1].encode()).hexdigest()
    (BASE_DIR / "hash_pin_md5.txt").write_text(f"{pin_md5}\n")

    diego_md5 = hashlib.md5("Ifpe26".encode()).hexdigest()
    (BASE_DIR / "hash_mascara_md5.txt").write_text(f"{diego_md5}\n")

    # Wordlist reduzida para demonstrar ataque baseado em regras
    palavras_base = ["senha", "futebol", "brasil", "aluno", "ifpe", "seguranca", "paulista"]
    (BASE_DIR / "base_regras.txt").write_text("\n".join(palavras_base) + "\n")

    # Arquivo "vazado" sem rótulo de algoritmo para a Etapa 2 (hashid)
    vazados = [
        linhas_md5[0].split(":", 1)[1],
        linhas_sha1[1].split(":", 1)[1],
        linhas_shadow[2].split(":")[1],
        linhas_bcrypt_10[0].split(":", 1)[1],
    ]
    (BASE_DIR / "hashes_vazados.txt").write_text("\n".join(vazados) + "\n")

    # Experimento específico do Salt: mesma senha em diferentes algoritmos
    senha_teste = "segredo2026"
    md5_a = hashlib.md5(senha_teste.encode()).hexdigest()
    md5_b = hashlib.md5(senha_teste.encode()).hexdigest()
    sha512_a = gerar_sha512_crypt(senha_teste)
    sha512_b = gerar_sha512_crypt(senha_teste)
    bc_a = gerar_bcrypt(senha_teste, rounds=10)
    bc_b = gerar_bcrypt(senha_teste, rounds=10)

    relatorio_salt = f"""=== EXPERIMENTO DO SALT (Mesma senha: '{senha_teste}') ===

1. MD5 sem salt (determinístico — VULNERÁVEL a Rainbow Tables e detecção de senhas iguais):
   Usuário A: {md5_a}
   Usuário B: {md5_b}
   Iguais?    {'SIM (risco crítico!)' if md5_a == md5_b else 'NÃO'}

2. SHA-512 crypt ($6$) com salt aleatório (/etc/shadow):
   Usuário A: {sha512_a}
   Usuário B: {sha512_b}
   Iguais?    {'SIM' if sha512_a == sha512_b else 'NÃO (cada hash tem salt único)'}

3. bcrypt ($2b$, custo 10) com salt aleatório:
   Usuário A: {bc_a}
   Usuário B: {bc_b}
   Iguais?    {'SIM' if bc_a == bc_b else 'NÃO (cada hash tem salt único)'}
"""
    (BASE_DIR / "experimento_salt.txt").write_text(relatorio_salt)
    print("\n" + relatorio_salt)
    print(f"Arquivos gerados com sucesso em: {BASE_DIR}")


if __name__ == "__main__":
    main()
