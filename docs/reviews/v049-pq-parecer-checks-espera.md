---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pq-parecer-checks-espera
commit: 4625350a1f497db648c7d2dafa82e0d1554588d2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1120, PR 1353, cartão PQ-PARECER-CHECKS-DE-ESPERA)

- ci: 4625350a1f497db648c7d2dafa82e0d1554588d2 verde

## Escopo lido
Diff `319b4983..4625350a` (um commit): `bin/forge-check` (`linha_do_ci_do_parecer`, 2 linhas de texto e 1 comentário), `bin/forge-testes` (módulo novo no mapa `FORGE_CHECK`), `tests/test_pq_parecer_checks_espera.py` (novo), `tests/test_pre_envio_brief.py:113` (asserção reescrita), `tests/mutantes/v049-pq-parecer-checks-espera.json`, fragmento em `changelog.d/`. Código: 4 linhas, dentro do teto (H1). Nenhuma guarda (`if`, `return` de erro) mudou: só o texto devolvido no ramo com PR.

## Pergunta do brief: o texto novo deixa check de verdade pendente passar? Afrouxa regra?
Não. Fundamentos:
- A exclusão é a constante `FORA_DA_LINHA_DO_CI` (bin/forge-check:2509), a mesma que a linha G3 (`LINHA_LE_O_CI`, já presente no mesmo brief), o `PQ_DO_CI` do autor e a nota do esqueleto do parecer já usam: o PQ passa a dizer o que o G3 já mandava, sem exclusão nova.
- Os nomes são exatos (`bateria (pareceres)`, `bateria`, `catraca`); no PR 1353 os jobs reais seguem exigidos pelo texto: as 10 partes da suíte, `bateria (passos)`, `bateria (verificações longas)`, `bateria (python 3.14)`, `instalação (python 3.14)`, `teto de pulados`, `catraca (conferência)`. O único job real excluído é `bateria (pareceres)`, que depende do próprio parecer, como no G3.
- O merge não muda: o agregador `bateria`, a `catraca` e a proteção da branch seguem exigindo tudo, e o `forge-fechar` não foi tocado.
- Na máquina, nada muda: `conferir_provas` não reexecutava o PQ `(cmd)` com `gh` (fora da lista do `reexecutar-provas`, saída "não reexecutada", sem reprovar) e trata o `(pr)` como estado do GitHub, também sem reprovar. O `forge-check pr` segue recusando aprovado sem a linha `- ci:`.
- Mantém "check pendente ou vermelho não aprova" (guardado pela spec de mutantes do pedido). Formas sem PR e sem `gh` iguais (teste 4 do módulo novo).
O rótulo do dono que a catraca pede vem só por tocar `bin/forge-check`; pelo mérito, não há afrouxamento.

## Verificações
- Testes do delta, um por vez, `FORGE_SUITE_PROCS=1`: `tests.test_pq_parecer_checks_espera` (4 OK) e `tests.test_pre_envio_brief.Gerar.test_parecer_com_pr_so_aprova_com_o_ci_do_head_verde` (OK).
- Mutantes do pedido (`tests/mutantes/v049-pq-parecer-checks-espera.json`): os 3 morrem (bin/forge-check:11242 e 11243).
- Asserção reescrita em `tests/test_pre_envio_brief.py:113`: ainda mata o mutante de `tests/mutantes/mp1311-pre-envio-fabrica.json` que troca o `if pr:` da bin/forge-check:11239 por `if False:` (rodado: morreu). Com o ramo desligado sai a linha genérica sem `no head · espera: concluídos e verdes`, e a asserção cai.
- `forge-mutante --cobertura --base 319b4983` e `--conferir --base 319b4983`: sem condição nova sem mutante; trechos das specs no lugar.
- Nenhuma outra referência ao texto antigo no gerador; as de `tests/test_selo_e_entrega.py` são briefs de amostra e seguem válidas.
- CI do PR 1353 no head 4625350a: tudo `pass` fora os status de espera `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes por desenho.

## Achados
- A1 (recomendado) bin/forge-check:11242 · Lido ao pé da letra o PQ ainda não fecha: no PR 1353 os pendentes são os status `bateria (espera parecer)` e `catraca (espera rótulo)`, fora da lista; `bateria` e `catraca` exatos nem aparecem. O `FORA_DA_ENTREGA` (12091) já os inclui; citar os dois no texto do parecer.

## Parecer
Aprovado. Faz o que o cartão pede (o PQ de CI do parecer deixa o `rc=0` impossível e pede os checks concluídos e verdes fora dos de espera, pela constante), sem exclusão nova nem efeito no merge, com teste de comportamento e mutantes mortos. O A1 é recomendação de texto (a parte entre parênteses, "que esperam o parecer ou o rótulo", já cobre os status de espera na leitura de quem revisa) e vira cartão depois do merge.
