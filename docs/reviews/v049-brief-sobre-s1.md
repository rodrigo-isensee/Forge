---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-sobre-s1
commit: dee9a66b6afa25e7eab267c1759be2202137a10e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1857, PR 1440, GERADOR-BRIEF-SOBRE-BRANCH S-1, E1.1801)

Primeira rodada. `gh pr view 1440 --json headRefOid` = `90c1dd36`; depois de `dee9a66b` só o parecer de segurança (`docs/security/v049-brief-sobre-s1.md`), sem código novo. Classe C (`bin/forge-check` protegido, `bin/forge-testes`).

Contagem por severidade: bloqueante 0, recomendado 2.

## Escopo lido
`506a8c88..dee9a66b`: `bin/forge-check` (`SOBRE_DO_CABECALHO`, `ETAPAS_COM_SOBRE`, `reprova_do_sobre` e a chamada em `avaliar_brief`), `bin/forge-testes` (o módulo `test_brief_sobre` em `FORGE_CHECK`), `tests/test_brief_sobre.py`, `tests/mutantes/v049-brief-sobre-s1.json` e `-2.json`, `changelog.d/v049-brief-sobre-s1.md`.

- Faz o que o S-1 pede: só reprova (`(linha, True)`), nada gera; lista positiva de etapa (C8, A7), uma ocorrência na linha da `Branch:` (C8, A8), forma por `BRANCH_DO_ITEM` antes do `check-ref-format` (curto-circuito: o valor só chega ao git depois do `fullmatch`), refs com o prefixo `refs/remotes/origin/` e `--end-of-options` (`sha_do_commit`); toda falha de leitura (sem `origin/<Sobre>`, sem `origin/<Base:>`) reprova. Saída passa por `caminho_impresso`.
- Brief sem `Sobre:` não muda (CT-1 e o controle CT-8 do S-2).
- Tamanho (H1): 37 linhas em `bin/forge-check` e 1 em `bin/forge-testes`, dentro do teto; um comportamento.
- Guardas: 8 linhas de guarda, 11 mutantes declarados (as duas metades das condições compostas em separado), em duas specs de até 8.
- Segurança: cito o parecer `docs/security/v049-brief-sobre-s1.md` (aprovado no `dee9a66b`), sem refazer.

## Achados
- A1 (recomendado) tests/test_brief_sobre.py:162 · test_sobre_sem_origin_da_base_reprova confere só a linha do motivo, não o rc 1 do selar, como os outros casos de reprova; acrescentar o assertEqual(rc, 1)
- A2 (recomendado) bin/forge-check:11354 · com Etapa: ausente o motivo imprime "não em None"; trocar por "sem Etapa:" deixa a mensagem legível

## Sondas

## Verificação
- ci: dee9a66b6afa25e7eab267c1759be2202137a10e verde
- Run 49120394495 (CI) no `dee9a66b`, `completed success`: suíte 10/10, bateria (passos), bateria (pareceres), verificações longas, python 3.14, instalação, teto de pulados e `bateria (suíte verde, falta parecer)` `success`. Catraca 49120451285 `success`.
- Teste novo: `python3 -I tests/test_brief_sobre.py`: `Ran 13 tests ... OK`.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-brief-sobre-s1.json tests/mutantes/v049-brief-sobre-s1-2.json --processos 1`: os 11 mutantes das duas specs `morreu`, rc 0. `--cobertura --base 506a8c88 --rev dee9a66b`: as linhas 11344 a 11359 cobertas.

## Parecer
Aprovado. O S-1 acrescenta só uma reprovação ao selo e à conferência do brief, com lista positiva de etapa, forma validada antes do git e falha fechada; cada guarda tem teste do ramo de falha e mutante morto. Os dois recomendados viram cartão depois do merge. CI do head revisado verde.
