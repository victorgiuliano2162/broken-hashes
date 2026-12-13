# Plano de Implementação: Quebra de Hashes de Senhas (Análise Offline)

**Instituição:** IFPE – Campus Paulista  
**Disciplina:** Segurança da Informação (2026.2)  
**Professor:** Paulo Roger  
**Atividade:** Projeto – 2ª Unidade  
**Tema Escolhido:** 1. Quebra de Hashes de Senhas (análise offline)

---

## 1. Visão Geral e Escopo Ético

### 1.1 Objetivo da Atividade
Demonstrar, por meio de uma Prova de Conceito (PoC) segura e controlada em laboratório isolado, como credenciais armazenadas na forma de *hashes* podem ser recuperadas em ataques offline, evidenciando o impacto crítico da escolha do algoritmo criptográfico, do uso de *salt* e da complexidade das senhas na proteção de dados.

### 1.2 Conformidade e Ambiente Isolado
Em estrita conformidade com as diretrizes do projeto:
* Todos os testes serão realizados exclusivamente em **máquina virtual local e isolada** (sem interface de rede externa ativa durante os testes).
* Serão utilizadas **apenas credenciais fictícias** e arquivos de *hash* gerados localmente para fins acadêmicos, sem qualquer interação com sistemas ou bases de dados reais.

---

## 2. Alinhamento com os Critérios de Avaliação

Para atender integralmente aos requisitos propostos no documento da 2ª unidade, o projeto está dividido em quatro pilares avaliativos:

1. **Prova de Conceito (PoC) Controlada:** Extração simulada de hashes de um ambiente de teste, identificação dos formatos e execução de três modalidades de ataque (dicionário, regras e força bruta).
2. **Análise Comparativa (Métricas):** Medição objetiva do tempo de recuperação entre algoritmos legados/rápidos (MD5, SHA-1) e algoritmos modernos/adaptativos (SHA-512 com *salt*, bcrypt), além da demonstração prática do efeito do *salt* contra tabelas pré-computadas e hashes idênticos.
3. **Identificação de Vulnerabilidades e Riscos:** Mapeamento dos riscos associados ao vazamento de bancos de dados contendo hashes mal protegidos (ex.: *credential stuffing* em outros serviços, comprometimento de contas administrativas).
4. **Proposta de Contramedidas:** Apresentação de soluções técnicas (migração de algoritmos, fator de custo, *pepper*) e organizacionais (políticas de senhas, MFA, gestão de incidentes).

---

## 3. Cronograma de Execução

| Data | Marco da Disciplina | Entregável / Ação Planejada |
| :--- | :--- | :--- |
| **23/11/2026** | Definição dos temas | Escolha oficial do Tema 1 (*Quebra de Hashes de Senhas*). |
| **24/11/2026** | Acompanhamento (Discussão) | Validação do escopo, ferramentas (John/Hashcat) e cenários de teste com o professor. |
| **30/11/2026** | **Acompanhamento – Metodologia** | Apresentação do referencial teórico (funções hash, *salt*, ataques offline) e demonstração da estrutura do laboratório montado. |
| **01/12/2026** | **Acompanhamento – Prévia 1** | Execução inicial dos testes com MD5 e SHA-1; coleta dos primeiros tempos de quebra. |
| **07/12/2026** | **Acompanhamento – Prévia 2** | Conclusão dos testes comparativos (com *salt* e `bcrypt`), consolidação dos gráficos de desempenho e revisão dos slides. |
| **14/12 a 22/12** | **Apresentação dos Projetos** | Apresentação final para a turma com demonstração prática (ao vivo ou gravada em vídeo como contingência) e entrega da documentação. |

---

## 4. Arquitetura do Laboratório e Ferramentas

* **Sistema Operacional do Laboratório:** VM Kali Linux (2 vCPUs, 4 GB RAM, placa de rede em modo *Host-Only* ou desconectada).
* **Ferramentas de Análise e Quebra:**
  * `hash-identifier` / `hashid`: para identificação preliminar da estrutura dos hashes.
  * **John the Ripper (JtR):** para ataques baseados em dicionário, regras de mutação (*word mangling*) e extração via utilitário `unshadow`.
  * **Hashcat:** para comparação de desempenho e ataques baseados em máscara/força bruta.
  * **Wordlist:** `rockyou.txt` (nativa no Kali Linux em `/usr/share/wordlists/rockyou.txt.gz`).
* **Utilitários de Geração de Massa de Testes:** `openssl`, `mkpasswd` e scripts simples em Python (`hashlib` e biblioteca `bcrypt`).

---

## 5. Roteiro Metodológico (Passo a Passo)

### Etapa 1: Preparação da Massa de Testes e Extração Simulada
Criar um conjunto controlado de 5 usuários fictícios com diferentes perfis de senha (senha comum de dicionário, senha com variação simples como `Senha123!`, e senha forte aleatória) e gerar seus respectivos hashes nos seguintes formatos:
1. **MD5 puro** (sem *salt* — cenário legado vulnerável).
2. **SHA-1 puro** (sem *salt* — cenário legado vulnerável).
3. **SHA-512 com *salt* (`$6$`)** (padrão Linux `/etc/shadow`, demonstrando a extração combinando `/etc/passwd` e `/etc/shadow` via `unshadow`).
4. **bcrypt (`$2b$`)** com diferentes fatores de custo (*work factor* $10$ vs. $14$).

> **Experimento específico do *Salt*:** Gerar dois hashes MD5 para a *mesma* senha (produzindo strings idênticas) e comparar com dois hashes SHA-512/`bcrypt` com *salts* aleatórios distintos para a *mesma* senha (produzindo strings completamente diferentes).

### Etapa 2: Identificação dos Hashes
Simular o cenário em que o analista recebe um arquivo vazado (`hashes_vazados.txt`) sem saber o algoritmo utilizado:
* Executar `hashid hashes_vazados.txt` para classificar cada assinatura pelo tamanho em bits e prefixos identificadores.

### Etapa 3: Execução dos Ataques Offline
Aplicar progressivamente três técnicas de recuperação, registrando o tempo de execução (`time`) para cada uma:

1. **Ataque de Dicionário:**
   * Uso direto da wordlist `rockyou.txt` contra os hashes MD5, SHA-1 e `bcrypt`.
   * *Comando exemplo (John):* `john --format=raw-md5 --wordlist=/usr/share/wordlists/rockyou.txt hashes_md5.txt`
2. **Ataque Baseado em Regras (Rule-based):**
   * Aplicação de mutações automáticas (substituição de letras por números, adição de sufixos como `2026` ou `!`, capitalização) sobre uma wordlist reduzida para capturar senhas previsíveis que não estão literalmente no dicionário.
   * *Comando exemplo (John):* `john --format=raw-sha1 --wordlist=base.txt --rules=Best64 hashes_sha1.txt`
3. **Ataque de Força Bruta / Máscara:**
   * Teste exaustivo de combinações de caracteres em um espaço reduzido (ex.: PIN numérico de 6 dígitos ou padrão `?u?l?l?l?d?d`) para ilustrar o crescimento exponencial do tempo conforme o aumento do comprimento da senha.
   * *Comando exemplo (Hashcat):* `hashcat -m 0 -a 3 hashes_md5.txt ?d?d?d?d?d?d`

### Etapa 4: Consolidação das Métricas
Preencher uma tabela comparativa para apresentação em sala contendo:
* Algoritmo testado;
* Presença de *salt* e fator de custo;
* Técnica que obteve sucesso;
* Taxa de hashes por segundo ($H/s$) e tempo total decorrido até a quebra.

---

## 6. Vulnerabilidades, Riscos e Contramedidas

### 6.1 Riscos Identificados
* **Uso de algoritmos de propósito geral (MD5, SHA-1, SHA-256 puro):** Projetados para velocidade de verificação de integridade, permitem bilhões de tentativas por segundo em hardware moderno.
* **Ausência de *Salt*:** Permite identificar usuários que compartilham a mesma senha e viabiliza o uso de *Rainbow Tables* pré-computadas.
* **Senhas previsíveis:** Mesmo algoritmos robustos sucumbem se a senha do usuário estiver entre as mais comuns de vazamentos públicos.

### 6.2 Contramedidas Propostas

#### Contramedidas Técnicas
* **Adoção de Funções de Derivação de Chave (KDFs) resistentes a GPU/ASIC:** Substituir MD5/SHA por **Argon2id** (recomendação atual da OWASP), **bcrypt** ou **scrypt**.
* **Uso obrigatório de *Salt* criptograficamente seguro:** Gerar um *salt* único e aleatório (mínimo de 128 bits) para cada credencial armazenada.
* **Calibração do Fator de Custo (*Work Factor*):** Ajustar parâmetros de memória e iterações para que cada verificação leve entre $250\text{ ms}$ e $500\text{ ms}$ no servidor de autenticação (imperceptível no login legítimo, mas impeditivo para ataques em massa).
* **Implementação de *Pepper*:** Adicionar um segredo global armazenado fora do banco de dados (ex.: em HSM ou cofre de segredos) antes do cálculo do hash.

#### Contramedidas Organizacionais
* **Política de Senhas baseada em Comprimento e Entropia (NIST SP 800-63B):** Priorizar frases-senha longas (*passphrases*) em vez de regras complexas curtas que induzem padrões previsíveis.
* **Bloqueio de Senhas Comprometidas:** Validar novas senhas no momento do cadastro contra listas conhecidas de vazamentos (*Have I Been Pwned API* / k-Anonymity).
* **Autenticação Multifator (MFA):** Garantir que, mesmo diante da quebra offline de uma senha vazada, o atacante não consiga acessar a conta sem o segundo fator.

---

## 7. Roteiro da Apresentação Final (10 a 15 minutos)

1. **Contextualização (2 min):** O que é análise offline de hashes e por que vazamentos de banco de dados expõem senhas.
2. **Metodologia e Ambiente (2 min):** Arquitetura da VM isolada, ferramentas utilizadas e estrutura dos testes criados.
3. **Demonstração Prática (4 min):** Execução controlada quebrando MD5/SHA-1 em segundos versus a resistência do `bcrypt` com *salt* (ter gravação de backup pronta para evitar imprevistos).
4. **Resultados Comparativos (2 min):** Tabela/gráfico mostrando tempos de quebra e o efeito visual do *salt* em senhas iguais.
5. **Contramedidas e Conclusão (3 min):** Recomendações práticas baseadas na OWASP e NIST para desenvolvedores e administradores de sistemas.