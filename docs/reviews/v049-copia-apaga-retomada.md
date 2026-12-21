---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-retomada
commit: c7fe234870f5487d5ebce97636445db15ee22584
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049, PR 1647 (P5b do COPIA-APAGA-AO-ENVIAR, M10)

Etapa E1.3233. Diff `477548e93..c7fe23487`: `hooks/agentes.py` (+67 -3, dentro do H1), teste novo `tests/test_agentes_copia_some.py`, três fixtures `copia-some-*`, três specs de mutantes, `tests/test_agente_encerra.py` (a nova chave `briefs` no autor), `docs/hooks-fixtures.md` (derivado) e o fragmento do changelog.

## Achados
- A1 (recomendado) hooks/agentes.py:1047 · `textos_do_autor`: um brief do autor que o `ler_brief` recusa (None) levanta TypeError no hash e a retomada perde a conferência dos outros briefs do mesmo autor; pular o None por brief (`if dados and ...`) mantém a conferência dos demais.

## Sondas

## Parecer
Aprovado. Faz o que a E1.3218 pede: disparo (depois do selo, em `conferir_brief`) e retomada por `SendMessage` (antes da reserva) recusam por R-BRIEF quando a cópia "já criada" do brief não existe, é atalho, não é topo de cópia do repositório (a pasta recriada pelo Write cai no git do quadro) ou está fora da `Branch:`; a mensagem manda `forge-check brief gerar --volta`. Brief de parecer, sem a frase ou sem a branch e erro de leitura liberam com registro, como o `brief_vencido`. Só lê o disco e o git local (ADR 0003, itens 1 e 2).

Desvio do brief, aceito: o hook não chama `copia_ja_criada` inteira e reaproveita só `repositorio_proprio` e a branch; a limpeza (`status --porcelain`) recusaria a retomada do autor com trabalho na própria cópia. A justificativa está no PR; a falta da conferência do origin aqui não muda o M10 (a cópia que sumiu) e fica para o parecer de segurança.

A chave nova `briefs` em `autores` não quebra o leitor do P5a (PR 1645, `retomaveis` em `bin/forge-copia` confere só `id`, `desde` e `escrita` e aceita chave extra). A retomada de autor gravado antes desta versão (sem `briefs`) passa sem conferência: transição aceitável.

Testes cobrem os casos (a) a (g) do brief e mais atalho, pasta recriada, cópia suja na branch, brief trocado, outro autor e sem selo; os ramos de erro rodam no processo com falso e os de comportamento em subprocesso com `python3 -I` e ambiente limpo. Rodei `python3 -m unittest tests.test_agentes_copia_some tests.test_agente_encerra`: 51 testes, OK. `bin/forge-mutante --cobertura --base 477548e93`: toda guarda mudada coberta por mutante declarado. A mutação local não rodou (semáforo da máquina acima do teto, load1/nproc 1.00); cito a do CI: os três jobs `mutação (specs do diff)` das specs `tests/mutantes/v049-copia-apaga-retomada.json`, `-2.json` e `-3.json` verdes.

Commits: dois, Conventional Commits em português, um comportamento (a correção da mensagem no segundo).

- ci: c7fe234870f5487d5ebce97636445db15ee22584 verde
run 50894059454 (CI) e 50894059402 (Catraca) concluídos com sucesso no Revisar-sha.
