---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-protocolo-vazio
commit: d894238a451f6a43304117b662fabe7683cf7a29
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 protocolo vazio (E14.283, PR 995, volta 1, delta até d894238a)

- ci: d894238a451f6a43304117b662fabe7683cf7a29 verde (`gh pr checks`: suítes 1/5 a 5/5, passos, python 3.14, verificações longas, instalação, árvore provada, teto de pulados e `bateria (pareceres)`/`espera parecer`: pass; run 46246762767 no head)

Delta lido por `forge-check parecer delta` (7e09b1b8..d894238a): hooks/conformidade.py, tests/test_conformidade_pareceres.py, os dois JSON de mutantes, docs/hooks.md e o fragmento. Fora do delta, o resto da 1ª rodada não foi relido. Fica de fora, por decisão do brief, a segunda camada para git sem `GIT_NO_LAZY_FETCH`.

## Critério → teste → resultado
| Critério (reprovação da 1ª rodada) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: alias.remote-<nome> não roda no clone parcial | `ParecerDeItem(+NoForge).test_alias_do_helper_nao_roda_no_clone_parcial` | nome do transporte vazio e `none`, sem nada no PATH | passou; falha na base |
| A2: mutante que remove a correção real morre por asserção | `C1B2-PROTOCOLO-VAZIO-M1` | `GIT_NO_LAZY_FETCH` no `SEM_PROTOCOLO` | morreu |
| A3: texto, comentário e changelog descrevem o mecanismo final | leitura do diff | n/a | alinhado (docs/hooks.md, docstrings, fragmento, guarda do M32) |

## Cenários e resultado real
- Vermelho (`bin/forge-testes --vermelho a25d07abb --modulos tests.test_conformidade_pareceres`): `vermelho: base=a25d07abb9cf head=d894238a451f`; revertidos à base: hooks/conformidade.py, docs/hooks.md, fragmento e pareceres; `ParecerDeItem.test_alias_do_helper_nao_roda_no_clone_parcial · H=ok · B=falha · prova (asserção)`, idem `ParecerDeItemNoForge`, mais o par do teste `none`; contagem: não prova (passa na base)=48; prova (asserção)=4.
- Mutante: `bin/forge-mutante tests/mutantes/v048-protocolo-vazio.json` deu `forge-mutante: pedido=v048 rev=d894238a451f ...` e `C1B2-PROTOCOLO-VAZIO-M1 · morreu · hooks/conformidade.py:316` (sem `(erro)`: morreu por asserção do teste do alias). Um mutante para a única linha de guarda mudada: coberto.
- O teste do alias percorre `vcs` vazio e `none` (subTest), cobrindo as duas sondas S1 e S2 que o A1 reproduziu; git local 2.43.0.
