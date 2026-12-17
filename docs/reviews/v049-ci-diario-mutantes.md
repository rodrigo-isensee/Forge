---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ci-diario-mutantes
commit: a0d80dc3b4ed8b4f9e2577a5d96014d23ad03df7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049, PR 1553 (E1.2466; spec tests/mutantes/m15-provas-gera.json)

Escopo: só a spec `tests/mutantes/m15-provas-gera.json` aponta os dois mutantes da guarda do `provas gerar` (comando recusado não lê a espera; espera recusada sai fora) para onde ela mora depois do refactor FILA-31 F6 (7e47a633), com o mesmo `para`, sem afrouxar mutante. Diff da base `dac4e3ba`: 2 arquivos, a spec e o fragmento `changelog.d/v049-ci-diario-mutantes.md`; nenhum código.

## Achados
- A1 (recomendado) tests/mutantes/m15-provas-gera.json:76 · os dois mutantes corrigidos repetem os de tests/mutantes/v0455-f6.json:26 e :36 (mesmo arquivo, de, para e teste); o diário roda a mesma mutação duas vezes. Cartão: um só dono da guarda, sem tirar cobertura.

## Parecer
Aprovado. O que conferi:

- **Guarda "comando recusado não lê a espera"** (spec, linha 76): o `de` antigo (`espera = None if motivo else espera_do_script`) ainda existe em `bin/forge-check:12700`, mas na conferência de entrega, que o teste declarado (`ProvasGerar`) não exercita: por isso sobrevivia. O novo `de` (`return None if motivo else espera_do_script`) tem ocorrência única em `bin/forge-check:7891` (`espera_da_pq`, chamada por `bin/forge_provas.py:32`). O `para` troca a mesma condição por `False`: mesma mutação, não afrouxa.
- **Guarda "espera recusada pelo ler_espera sai fora"** (spec, linha 86): `arquivo` passa a `bin/forge_provas.py`; `de` e `para` inalterados; `if motivo or espera is None:` tem ocorrência única em `bin/forge_provas.py:33`, no laço do `provas gerar`.
- Rodei só esses dois mutantes, no head, com `bin/forge-mutante tests/mutantes/m15-provas-gera.json --ids <os dois> --processos 1`: morreram os dois, em `bin/forge-check:7891` e `bin/forge_provas.py:33`.
- `bin/forge-mutante --conferir --base dac4e3ba…` → "conferidas: o trecho de cada spec do diff está no lugar" (rc 0); `--cobertura` → só "spec editada", nenhuma condição de código sem mutante (o diff não tem código).
- Commits: um `fix(mutantes)` com a spec e um `docs(changelog)` com o fragmento, Conventional Commits em português, com o ID da etapa. O fragmento descreve a correção sem exagero.
- CI do head: `mutação (specs do diff) (tests/mutantes/m15-provas-gera.json)` verde, suíte 10/10, instalação e verificações longas verdes; pendente só `bateria (espera parecer)`.

- ci: a0d80dc3b4ed8b4f9e2577a5d96014d23ad03df7 verde
