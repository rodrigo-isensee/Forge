---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pq-entrega-forge-check-do-head
commit: 5d1f0429eb767c5a0073c983fa0dcdc128fe9561
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1189, PR 1364, cartão PQ-ENTREGA-COM-FORGE-CHECK-VIGENTE)

Escopo lido: diff c6f8567d..5d1f0429 (bin/forge-check, bin/forge-testes, tests/test_pq_entrega_do_head.py, tests/apoio_volta_unica.py, tests/provas/v0479-corpus-custo.md, tests/mutantes/v049-pq-entrega-do-head.json, changelog.d/v049-pq-entrega-forge-check-do-head.md) e o corpo do PR 1364. Classe C (bin/forge-check, sensível da catraca).

## Achados
- A1 (recomendado) bin/forge-check:11464 · no brief de código a linha `- arquivos:` sai PREENCHER e o PQ só lê o texto da etapa; o `brief selar` (corrigir_derivados, :11707) não recalcula o prefixo. Item com o conferente só nas `- arquivos:` segue o vigente; corpo e changelog dizem que vale para os dois. Cartão: recalcular no selar.
- A2 (recomendado) bin/forge-check:12155 · `re.match(r"\s*forge-check entrega\b")` não aceita `bin/`; o PQ do head sai no conferente como "não reexecutada (comando fora da lista permitida)" em vez de "ok (é esta conferência)". Veredito igual (teste 4 fixa), mas a linha engana. Cartão: aceitar `(?:bin/)?`.

## Parecer
Aprovado.

- **Requisito.** `forge_check_da_entrega` (bin/forge-check:11167-11175) devolve `bin/forge-check` só com as duas condições (Forge e o conferente citado); a regex recusa os parecidos (`stacks/x/bin/forge-check`, `bin/forge-checklist`, `bin/forge_run.pyc`). Aplicada no `montar_brief` (:11464) e no `gerar_volta` (:5716, lendo o Entregar anterior com a `- arquivos:` e os achados novos). Até 150 linhas: 19 linhas de código em bin/.
- **Interpretação do "gêmeo do brief mensagem".** Conferida e aceita: `brief mensagem --entrega` (`mensagem_de_entrega`, :10808) só imprime o cabeçalho ao conferente, sem linha `forge-check entrega`; os únicos geradores do PQ do autor no código são :5716 (`gerar --volta`) e :11465 (`brief gerar` de código). O gêmeo que monta o mesmo PQ é o `gerar --volta`.
- **Conferência.** A regex de `corrigir_derivados` (:11717, `\bforge-check entrega\b`) casa também com `bin/forge-check entrega`, então o selar segue corrigindo `--base-sha` e `--desde`. A conferência não roda o PQ novo (fora da lista do `reexecutar-provas`) e não reprova por ele (teste 4); só o texto da linha muda (A2).
- **Medida do corpus dos hooks.** Conferida no log do CI citado (run 48334088510, job 148410484404, parte 3/10, head d0b8b952): `interpretador 7173848, acima do teto de 7173295`, subprocessos 6816. 7173848 - 460 = 7173388; 7173388 - 7172835 = +553 (+0,008%); +23222 (+0,325%) sobre 7150166, dentro do +0,5% das ordens. No head 5d1f0429 a parte 3/10 passa com a medida nova.
- **Testes e mutantes.** `python3 -m unittest tests.test_pq_entrega_do_head`: 8 testes OK. `bin/forge-mutante --cobertura --base c6f8567d`: rc=0, linhas 11175 (M1) e 11464 (M4) cobertas. A rodada dos mutantes foi recusada pela carga (load1/nproc 1.00 no teto 0.75; nada executado); vale o log do autor em d0b8b952, cujo bin/ é igual ao do head (o delta d0b8b952..5d1f0429 só toca tests/apoio_volta_unica.py e a prova): M1, M2, M3 e M4 morreram (M4 por erro do teste declarado sob o mutante, o KeyError que a guarda evita), rc=0.
- **Commits e PR.** Conventional Commits em português, um por mudança; fragmento em changelog.d; corpo com critério de reversão e medida; a catraca espera o rótulo do dono (bin/forge-check).
- ci: 5d1f0429eb767c5a0073c983fa0dcdc128fe9561 verde
