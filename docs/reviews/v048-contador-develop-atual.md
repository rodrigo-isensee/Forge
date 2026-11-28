---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-contador-develop-atual
commit: 4ef246e06962dac3df8757fde7c80033cb5f41ef
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 contador pela develop do GitHub (#973, CONTADOR-DEVELOP-DESATUALIZADA, E14.23)

Revalidação da volta 1, só o delta c82fac2c..4ef246e0 (Base-sha 9479650b). Delta lido pelo `forge-check parecer delta docs/reviews/v048-contador-develop-atual.md`: no domínio, bin/forge-contador, docs/indice-forge.md, tests/mutantes/v048-contador-develop-atual-2.json, tests/test_forge_contador.py e tests/test_forge_status_estado.py; `revalida: sim`. Código no delta: 6 linhas em bin/forge-contador (H1 folgado).

- ci: 4ef246e06962dac3df8757fde7c80033cb5f41ef verde
- ferramenta: `bin/forge-mutante --processos 1` nos três mutantes novos de tests/mutantes/v048-contador-develop-atual-2.json: morreram o do nome exato (bin/forge-contador:45, `endswith` no lugar de `==`), o do erro sem a develop real (bin/forge-contador:46) e o do corte em 120 (bin/forge_estado.py:166). `--cobertura --base c82fac2c`: as guardas novas cobertas; `--conferir --base c82fac2c`: trechos no lugar.
- testes do diff: `python3 -m unittest tests.test_forge_contador tests.test_forge_status_estado tests.test_ambiente_git`: 81 OK.

## O que conferi
- A1 do review anterior: tests/test_forge_contador.py:220 chama `remoto_sem_manutencao(self.remoto)` logo após o `clone --bare`; `tests.test_ambiente_git` verde neste clone e a suíte 3/5 verde no CI do head.
- A1 da segurança (sondas S1/S2): `ref_padrao` lê todas as linhas do `ls-remote` e só aceita o nome exato `refs/heads/develop`; a isca `refs/heads/a/refs/heads/develop`, listada antes, não conta (`test_ramo_que_termina_em_refs_heads_develop_nao_e_a_develop`, git real e remoto bare local). Só com a isca o `--exit-code` passa, o sha fica vazio e sai com 2, sem número e com o motivo (`test_so_a_isca_sem_a_develop_e_erro_claro`). Falso nenhum (checklist 12). Segurança é do `security-engineer` (R-SEGURANCA), citada e não refeita.
- A2 do review e A1 do QA: `test_motivo_longo_do_fetch_chega_ate_o_passe_ref` usa a mensagem real do fetch que falha e prova que o `passe --ref` chega ao status; o mutante do corte em 120 morre.
- A3 do review: docstring de bin/forge-contador:2 e docs/indice-forge.md:16 dizem "Lê a rede e pode buscar a develop do origin"; o "Só leitura" do contador sumiu dos dois.
- Commits do delta: três, um por achado, Conventional Commits em português com a etapa.

## Parecer
Aprovado. Os três achados do review anterior, o A1 da segurança e o A1 do QA estão resolvidos no delta, com teste de comportamento e mutante para cada guarda nova; o CI do head está verde fora os checks que esperam parecer ou rótulo.
