---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-escopo-lote
commit: 4e08ca8ab0c3e4816748d403d0e7ef39fcfa48d4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1204, lote I-212 e ENTREGA-ANEXO-ARQUIVOS-DO-PORTAO)

Etapa E1.341, rodada 2: revalidação da volta 1 (H3, `R-REVIEW`). A rodada 1 (E1.333, reprovada por A1 sobre `55392f8f`) está no histórico do git deste arquivo.

- ci: 4e08ca8ab0c3e4816748d403d0e7ef39fcfa48d4 verde

O `gh pr checks 1204` no head 4e08ca8a (run 47475283518, `headSha` igual, `success`) está verde: suíte 10/10, instalação, bateria (passos, python 3.14, verificações longas), catraca (conferência) e teto de pulados. Seguem fora só `bateria (espera parecer)`, `catraca (espera rótulo)` e `catraca`, que dependem do parecer e do rótulo.

## Delta lido
`forge-check parecer delta docs/reviews/v049-entrega-escopo-lote.md`, intervalo `55392f8f..4e08ca8a`, domínio código e testes: `bin/forge-check` (docstring da `entrega` na linha 123 e `anexo_do_brief_do_portao`, `em_subpasta`, `na_raiz`, `arquivos_do_brief`, `coberto_pelos_arquivos` e `commit_do_portao` nas linhas 3833 a 3892), `tests/test_conferencia_dois_pedidos.py` (7 testes novos e o helper `portao` com `arquivos=None`), `tests/mutantes/v049-entrega-escopo-lote-2.json` e `-3.json`, e `changelog.d/v049-entrega-escopo-lote.md`. O resto da branch foi lido na rodada 1, e o critério é o mesmo, sem `critério mudou:`.

## Parecer
Aprovado. A1 da rodada 1 está fechado: `arquivos_do_brief` lê só a linha `- arquivos:` do Entregar do brief do portão, e um brief sem essa linha não ancora nada. A sonda S1 da rodada 1 virou o teste `test_brief_do_portao_sem_arquivos_nao_ancora_o_codigo_citado` (rc=1, fora do declarado), e `test_brief_do_portao_sem_arquivos_nao_ancora_o_anexo_citado` cobre o mesmo caso com o modelo de ameaças.

O código novo de A2 e A3 da segurança está correto:
- `em_subpasta` limita o anexo a uma subpasta da pasta do tipo do portão. Assim, o oráculo declarado no `arquivos:` segue fora, mesmo gravado junto do parecer (S2 e A2).
- `commit_do_portao` exige que o commit traga um arquivo na raiz da pasta do tipo e mude só ele e o que a linha `arquivos:` cobre, sem merge. Um commit só do modelo de ameaças segue fora (S4 e A3).
- O git que falha continua sem isentar: com `cod` diferente de zero, `traz_o_parecer` fica falso.

A docstring da `entrega` e o fragmento descrevem a regra nova com as mesmas palavras do código.

Verificação feita aqui:
- `python3 -m unittest tests.test_conferencia_dois_pedidos.AnexoDoBriefDoPortao`: 15 testes, OK.
- Mutantes da spec, rodados à mão, um por vez, com `--processos 1`: EA-M2, EA-M5, EA-M6 e EA-M7 (`-2.json`) e EA-M10 a EA-M14 (`-3.json`) morreram todos. Há um mutante por guarda mudada.

O delta tem cerca de 35 linhas de código, dentro do teto H1. O commit `4e08ca8a` está em Conventional Commits e cita a etapa.
