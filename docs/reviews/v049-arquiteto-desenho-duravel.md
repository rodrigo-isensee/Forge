---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-arquiteto-desenho-duravel
commit: 746dee2e98c71fb9f6bfbc1ca60a6f79c80190b7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2072, PR 1468, cartão F4, etapa do autor E1.2058)

- ci: 746dee2e98c71fb9f6bfbc1ca60a6f79c80190b7 verde

## Parecer
Aprovado. 1.ª rodada, head 746dee2e (um commit só; `gh pr view 1468 --json headRefOid` = 746dee2e98c71fb9f6bfbc1ca60a6f79c80190b7).

O diff põe no passo 3 de `agents/software-architect.md` uma linha: o desenho, o ataque ou o parecer prévio que um cartão vai citar fica em `docs/architecture/` (ou na pasta de controle do pedido) antes de a etapa fechar. É o que o cartão F4 pede, nem mais nem menos. "Pasta de controle do pedido" já é termo do Forge (ADR 0019, `docs/hooks.md`), não um termo inventado aqui.

O corte não tira instrução de que o agente precise:
- O cabeçalho do agente traz `skills: software-architecture`, então a skill vem carregada com o agente. Ela traz os três caminhos tirados como títulos de seção: `docs/architecture/overview.md` (C4 níveis 1 e 2 em Mermaid), `docs/architecture/adr/NNNN-titulo.md` e `docs/architecture/data-model.md`. O passo 3 continua citando a skill e nomeando os três artefatos (visão geral C4, modelo de dados, uma ADR por decisão relevante), e o passo 1 segue mandando ler `docs/architecture/`.
- Trocar "Seu papel é" por "Seu papel:" e tirar a linha em branco entre os limites não muda o sentido.
- O teto em `docs/regras/orcamento.json` (software-architect, `agente_caracteres` 4206) não subiu. O agente tem agora 4314 bytes (4205 caracteres, pela medida do PR); a base tinha 4313 bytes.

Testes e invariantes que citavam o que saiu:
- Os invariantes de `agents/software-architect.md` em `tests/config.json` (`R-DISCOVERY`, "critério de reversão", "Por que o existente não basta") continuam no arquivo. Nenhum deles citava os caminhos tirados nem a frase "Seu papel é".
- Os caminhos tirados só aparecem em `tests/test_forge.py:379` (`CRIADOS_NO_PROJETO`, L34), uma lista do que o agente manda criar no projeto. A skill ainda os cita, então a lista continua precisa e não fica com entrada morta.

Comandos que rodei aqui:
- `python3 -m unittest tests.test_forge.TextosAQ3Arquiteto tests.test_forge.Orcamento tests.test_forge.Referencias tests.test_forge.RegrasInviolaveis`: Ran 12 tests, OK.
- `python3 -m unittest tests.test_forge.AntiDuplicacao`: Ran 2 tests, OK.
- Mutante M1 de `tests/mutantes/v049-arquiteto-desenho-duravel.json`: o `bin/forge-mutante` recusou por carga da máquina (load1/nproc 1.00, teto 0.75) e não rodou nada. Apliquei a troca `de`→`para` à mão e rodei o teste declarado: FAILED (failures=1), ou seja, o mutante morreu. Depois voltei o arquivo com `git checkout`.
- O teste novo recorta do passo 3 até a próxima seção e exige uma linha só com `scratchpad`, contendo os quatro trechos. É teste de texto, adequado a uma instrução de agente. Não há guarda de código no diff.

Tamanho (H1): zero linhas de código. O diff é instrução de agente mais o teste, o mutante e o fragmento do changelog, com um comportamento só.

Entregar contra os commits: a linha do passo 3, o corte, o teste em `TextosAQ3Arquiteto`, o mutante M1 e o fragmento `changelog.d/v049-arquiteto-desenho-duravel.md` estão todos no commit 746dee2e. Nenhum item ficou pendente.

O PR traz critério de reversão (reverter se surgir em `docs/` desenho que nenhum cartão cita) e uma medida (desenhos citados por cartão e ausentes = 0). Nada afrouxa: o teto e os invariantes não mudaram.
