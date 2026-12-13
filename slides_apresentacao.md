---
marp: true
theme: default
paginate: true
---

# Quebra de Hashes de Senhas
### Análise Offline, Vulnerabilidades e Contramedidas

**IFPE – Campus Paulista**  
Segurança da Informação (2026.2) — Prof. Paulo Roger

<!--
Nota de fala:
- Apresentação do tema: análise offline de hashes de senhas.
- Objetivo: entender conceitos, ver exemplos práticos, testar em laboratório isolado e discutir como se defender.
-->

---

## 1. Conceito: O que é uma Função Hash?

* Transforma qualquer entrada em uma assinatura de tamanho fixo
* **Mão única:** não existe "descriptografar" um hash
* **Determinística:** mesma entrada → mesma saída (sem *salt*)
* **Uso em autenticação:** o sistema armazena o hash, não a senha em texto claro

<!--
Nota de fala:
- Se não dá para reverter um hash, como ele é "quebrado"?
- Por tentativa e erro: o atacante gera hashes de senhas candidatas até encontrar uma saída idêntica.
-->

---

## 2. Conceito: Ataque Online vs. Offline

| Aspecto | Ataque Online | Ataque Offline |
| :--- | :--- | :--- |
| **Alvo** | Tela de login / servidor | Arquivo de hashes vazado |
| **Limitações** | Rate limit, bloqueio, MFA | **Apenas o hardware do atacante** |
| **Velocidade** | Tentativas por segundo | **Milhões ou bilhões por segundo** |

<!--
Nota de fala:
- No ataque offline, o atacante já possui o dump do banco ou /etc/shadow.
- Não existe bloqueio de conta nem limite de tentativas: tudo depende da velocidade do algoritmo.
-->

---

## 3. Conceito: Salt e Fator de Custo (KDF)

* **Hash rápido (MD5, SHA-1):** criado para integridade de arquivos, **não** para senhas
* **Salt:** valor aleatório e único adicionado a cada senha antes do hash
  * Impede hashes iguais para senhas iguais
  * Inviabiliza *Rainbow Tables* pré-computadas
* **KDF adaptativa (`bcrypt`, `Argon2id`):** deliberadamente lenta
  * **Fator de custo (*work factor*):** ajusta o esforço computacional ($2^{\text{custo}}$)

<!--
Nota de fala:
- Para o usuário legítimo, esperar 200ms no login é imperceptível.
- Para um atacante testando milhões de senhas, 200ms por tentativa torna o ataque inviável.
-->

---

## 4. Exemplo Prático: O Efeito do Salt

Mesma senha (`segredo2026`) para dois usuários diferentes:

* **MD5 (sem salt) — saídas idênticas:**
  * Usuário A: `acb111c15c8acede98ca64780f0890c5`
  * Usuário B: `acb111c15c8acede98ca64780f0890c5`

* **bcrypt (`$2b$`, custo 10) — saídas totalmente distintas:**
  * Usuário A: `$2b$10$GA4PTgdFLr8rppxXluX0g.tM8w2BoZR...`
  * Usuário B: `$2b$10$fmY/Hhs0/OqGYEEdqMNjAOxziEKSKc8...`

<!--
Nota de fala:
- No MD5 sem salt, se dois usuários têm a mesma senha, o atacante descobre imediatamente.
- No bcrypt (e no SHA-512 do Linux), cada hash carrega seu próprio salt único.
-->

---

## 5. Exemplos de Técnicas de Ataque Offline

1. **Dicionário:** testa listas de senhas vazadas (ex.: `rockyou.txt` — 14,3M senhas)
2. **Baseado em Regras:** aplica mutações automáticas em palavras comuns
   * Ex.: `senha` → `Senha123` | `ifpe` → `Ifpe26`
3. **Força Bruta / Máscara:** testa padrões estruturados exaustivamente
   * Ex.: PIN numérico de 6 dígitos (`?d?d?d?d?d?d` = 1 milhão de combinações)

<!--
Nota de fala:
- Atacantes raramente usam força bruta pura do zero.
- A progressão real é: dicionário → regras → máscaras direcionadas.
-->

---

## 6. Aplicação: Arquitetura e Hardware do Laboratório

* **Isolamento ético:** Container Docker `kalilinux/kali-rolling` com `network_mode: none` (100% offline)
* **Dados:** 5 usuários fictícios com diferentes perfis de senha
* **Ferramentas:** `unshadow`, `hashid`, John the Ripper, Hashcat, Python (`bcrypt`)

**Hardware utilizado na execução (sem GPU dedicada):**
* **CPU:** Intel Core i5-1135G7 @ 2.40 GHz (4 núcleos / 8 threads)
* **RAM:** 23 GB (Host Linux)
* **Aceleração:** 100% CPU (Hashcat via OpenCL `pocl`)

<!--
Nota de fala:
- Importante destacar: nenhum hardware especial ou GPU foi usado.
- Mesmo em um notebook comum com i5, os algoritmos fracos caem em menos de 1 segundo.
-->

---

## 7. Aplicação: Velocidade Medida ($H/s$) na CPU Local

| Algoritmo | Taxa Média ($H/s$) | Tempo p/ `rockyou.txt` (14,3M) |
| :--- | :---: | :---: |
| **MD5** (sem salt) | 92.339.000 H/s | **0,16 segundos** |
| **SHA-1** (sem salt) | 68.431.000 H/s | **0,21 segundos** |
| **SHA-512 crypt (`$6$`)** | 10.638 H/s | **22,5 minutos** |
| **bcrypt** (custo 10) | 126,6 H/s | **1,3 dias** |
| **bcrypt** (custo 14) | 8,0 H/s | **20,7 dias** |

> `bcrypt` (custo 14) foi **11,5 milhões de vezes mais lento** que MD5 na mesma CPU.

<!--
Nota de fala:
- Opcional: se quiser usar 1 gráfico visual aqui ou no próximo slide, inserir `lab/resultados/grafico_velocidade_hs.png`.
- Note o salto de custo 10 para custo 14: 2^4 = 16x mais lento (de 126,6 H/s para 8,0 H/s).
-->

---

## 8. Aplicação: Resultados dos Ataques Controlados

| Técnica | Algoritmo | Resultado | Tempo |
| :--- | :--- | :--- | :---: |
| **Dicionário** (`rockyou.txt`) | MD5 / SHA-1 | 3/5 quebradas (`dragon`, `123456`, `Senha123`) | **0,6s – 0,7s** |
| **Regras** (`Jumbo` + 7 palavras) | SHA-1 | 2/5 quebradas (`Senha123`, `Ifpe26`) | **0,14s** |
| **Máscara** (`?d?d?d?d?d?d`) | MD5 (PIN) | Quebrado (`482915`) | **3,72s** |
| **Dicionário** (top 500, 15s) | `bcrypt` (custo 10) | 2/5 quebradas (`dragon`, `123456`) | **11,88s** |
| **Dicionário** (top 500, 15s) | `bcrypt` (custo 14) | **0/5 quebradas** | **> 21s** |

* **Senha forte (`elena` — 18 caracteres aleatórios):** **0 quebras** em todos os testes.

<!--
Nota de fala:
- Destaque crucial: mesmo no bcrypt custo 10, senhas no topo de vazamentos (`123456`, `dragon`) ainda caíram!
- Algoritmo forte + senha forte funcionam juntos.
-->

---

## 9. Demonstração Prática (Ao Vivo)

Execução controlada no container isolado:

1. Comprovação de isolamento (`ip addr`)
2. Experimento do *salt* (`experimento_salt.txt`)
3. Identificação de hashes (`hashid`)
4. Quebra de MD5 em < 1s vs. resistência do `bcrypt` custo 14

<!--
Nota de fala:
- Seguir o roteiro de 4 minutos documentado no README.md.
-->

---

## 10. Vulnerabilidades e Estratégias de Tratamento (Técnicas)

| Vulnerabilidade Identificada | Estratégia de Tratamento |
| :--- | :--- |
| **Hashes rápidos (MD5, SHA-1, SHA-256 puro)** | Migrar para KDFs resistentes a GPU: **Argon2id** (OWASP), **bcrypt** ou **scrypt** |
| **Ausência de *salt*** | Gerar *salt* aleatório único (≥ 128 bits) por credencial |
| **Custo computacional baixo** | Calibrar *work factor* para ~250–500 ms por verificação no servidor |
| **Vazamento total do banco de dados** | Aplicar ***pepper*** (segredo armazenado fora do BD, ex.: cofre/HSM) |

<!--
Nota de fala:
- Cada vulnerabilidade observada no laboratório tem uma resposta técnica direta.
- Em sistemas legados, a migração pode ser feita gradualmente no próximo login do usuário (re-hash transparente).
-->

---

## 11. Vulnerabilidades e Estratégias de Tratamento (Organizacionais)

| Vulnerabilidade Identificada | Estratégia de Tratamento |
| :--- | :--- |
| **Senhas comuns / previsíveis (`Senha123`)** | Política baseada em comprimento/frases-senha (**NIST SP 800-63B**) |
| **Uso de senhas já vazadas (`dragon`, `123456`)** | Bloqueio no cadastro via listas de vazamentos (*Have I Been Pwned* / k-Anonymity) |
| **Reutilização de credenciais (*credential stuffing*)** | **Autenticação Multifator (MFA)** obrigatória e uso de gerenciadores de senhas |
| **Falta de resposta a vazamentos** | Plano de incidentes: rotação forçada de senhas e invalidação de sessões |

<!--
Nota de fala:
- Segurança de credenciais não é só código: exige política clara e camadas extras como MFA.
- Mesmo que uma senha vaze e seja quebrada offline, o MFA impede o acesso à conta.
-->

---

## 12. Conclusão

* Algoritmos legados (MD5/SHA-1) são quebrados em **fração de segundo**, mesmo sem GPU
* **Salt único + KDF adaptativa** multiplicam o custo do atacante em milhões de vezes
* Algoritmo forte não salva senha trivial — segurança depende de **algoritmo + entropia + MFA**

### Perguntas?
