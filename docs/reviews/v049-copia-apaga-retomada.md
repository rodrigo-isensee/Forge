---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-retomada
commit: d0b67f3668cebb213474f014e7005eedf0cd1208
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049, PR 1647 (P5b do COPIA-APAGA-AO-ENVIAR, M10)

Etapa E1.3233. Rodada 1 no head `c7fe23487`; esta revalidação, da volta E1.3243, no head `d0b67f366`. Diff `477548e93..d0b67f366`: `hooks/agentes.py` (dentro do H1), teste novo `tests/test_agentes_copia_some.py`, três fixtures `copia-some-*`, três specs de mutantes, `tests/test_agente_encerra.py` (a nova chave `briefs` no autor), `docs/hooks-fixtures.md` (derivado) e o fragmento do changelog.

## Sondas

## Parecer
Aprovado. Faz o que a E1.3218 pede: disparo (depois do selo, em `conferir_brief`) e retomada por `SendMessage` (antes da reserva) recusam por R-BRIEF quando a cópia do brief não existe, é atalho, não é topo de cópia do repositório (a pasta recriada pelo Write cai no git do quadro) ou está fora da `Branch:`; a mensagem manda `forge-check brief gerar --volta`. Brief de parecer, sem a frase ou sem a branch e erro de leitura liberam com registro, como o `brief_vencido`. Só lê o disco e o git local (ADR 0003, itens 1 e 2).

Desvio do brief, aceito: o hook não chama `copia_ja_criada` inteira e reaproveita só `repositorio_proprio` e a branch; a limpeza (`status --porcelain`) recusaria a retomada do autor com trabalho na própria cópia. A justificativa está no PR; a falta da conferência do origin aqui não muda o M10 (a cópia que sumiu) e fica para o parecer de segurança.

A chave nova `briefs` em `autores` não quebra o leitor do P5a (PR 1645, `retomaveis` em `bin/forge-copia` confere só `id`, `desde` e `escrita` e aceita chave extra). A retomada de autor gravado antes desta versão (sem `briefs`) passa sem conferência: transição aceitável.

### Revalidação (volta E1.3243)
Delta lido: `forge-check parecer delta docs/reviews/v049-copia-apaga-retomada.md`, intervalo `c7fe23487..d0b67f366`, no domínio `hooks/agentes.py`, `tests/test_agentes_copia_some.py`, `tests/mutantes/v049-copia-apaga-retomada.json` e `-3.json`. Nada fora dele foi relido.

- A1 da rodada 1 (`textos_do_autor`, `hooks/agentes.py:1048`) corrigido: o brief que o `ler_brief` recusa (None) fica de fora com `dados is not None and ...` e os demais briefs do autor seguem conferidos. O teste `Retomada.test_brief_recusado_pelo_leitor_nao_solta_os_demais` põe o brief grande antes do válido e espera a recusa.
- A1 da segurança: `recusar_retomada_sem_copia` passa `COPIA_DO_BRIEF` (casa "(novo)" e "(já criada)") a `recusa_da_copia`; o disparo segue no padrão `COPIA_JA_CRIADA`, porque a cópia "(novo)" o autor ainda cria (`Disparo.test_brief_novo_sem_a_copia_libera`). O parâmetro `forma` com padrão mantém as outras chamadas sem mudança. Testes da retomada "(novo)" com a cópia apagada (recusa) e presente (libera).
- Spec da guarda do hash (`tests/mutantes/v049-copia-apaga-retomada.json`) acompanhou a linha nova; duas guardas novas declaradas em `-3.json`.

Rodei `python3 -m unittest tests.test_agentes_copia_some` no head: 27 testes, OK. `bin/forge-mutante --cobertura --base c7fe23487`: guarda de `hooks/agentes.py:1048` coberta pelas duas specs. A mutação pela ferramenta não rodou (máquina acima do teto, load1/nproc 1.00); apliquei à mão as duas trocas novas de `-3.json` em cópias do head no scratchpad: a troca do padrão da retomada derruba `test_brief_novo_com_a_copia_apagada_recusa` e a retirada do `dados is not None` derruba `test_brief_recusado_pelo_leitor_nao_solta_os_demais` (FAILED nos dois). No CI, os três jobs `mutação (specs do diff)` verdes no head.

Commits: Conventional Commits em português, um comportamento por volta.

- ci: d0b67f3668cebb213474f014e7005eedf0cd1208 verde
run 50908989517 (CI) e 50908989762 (Catraca) concluídos com sucesso no head; pendente só `bateria (espera parecer)`.
