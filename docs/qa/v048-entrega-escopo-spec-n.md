---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-escopo-spec-n
commit: 0f1092fa81f6ac9ccf9685edf39b3b8f86e1c611
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 ENTREGA-ESCOPO-SPEC-N-E-REALINHADOS (E14.571, classe C, volta 1, delta 04fd5508..0f1092fa)

Delta lido com `forge-check parecer delta` (domínio: `bin/forge-check`, `bin/forge-testes`, `tests/test_forge_check_entrega.py` e as duas specs de mutante). O head remoto 08400e4c só soma pareceres de review e segurança sobre 0f1092fa.

- ci: 0f1092fa81f6ac9ccf9685edf39b3b8f86e1c611 verde via 08400e4c7e3d30f2d3caab62088aee0a3faeab8e (o run de 0f1092fa foi substituído pelo do descendente, cujo diff é só docs/reviews/ e docs/security/; no descendente todos os checks passam, fora `bateria (pareceres)` e `bateria`, que esperam parecer)

## Achados
- A1 (recomendado) bin/forge-check:11022 · `le_a_pasta_de_casos` ainda aceita o texto `tests/hooks` em comentário ou string: `le_a_pasta_de_casos('# ver tests/hooks\nx="parecer"', 'parecer')` devolve True; é o A1 aberto da segurança (E14.572), cuja decisão vale

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Spec `<slug>-N.json` conta com `<slug>.json` declarado | `PelaConferencia.test_spec_n_do_slug_declarado_conta_como_declarada` | `-N` de slug declarado | passou (falha na base) |
| Spec `-N` de outro slug segue fora | `PelaConferencia.test_spec_n_de_outro_slug_segue_fora`; `Realinhados.test_sem_raiz_e_head_so_vale_a_spec_n` (`x-a.json`) | outro slug; sufixo não numérico | passou (o 1º passa também na base: guarda negativa, M1) |
| Fragmento apagado pela marca (branch `marca-*`, CHANGELOG declarado, ausente no head) | `Realinhados.test_fragmento_apagado_pela_marca_conta_com_o_changelog_declarado` | fragmento que segue no head; subpasta | passou (M3, M4) |
| Fora da marca ou sem CHANGELOG declarado, nada isenta | `Realinhados.test_fragmento_apagado_fora_da_marca_ou_sem_changelog_segue_fora` | branch comum; CHANGELOG não declarado | passou |
| Sem `raiz` e `head` o git não isenta | `Realinhados.test_sem_raiz_e_head_so_vale_a_spec_n` | raiz e head ausentes | passou (M2) |
| Caso `tests/hooks/<pasta>/*.json` do teste declarado que lê a pasta | `PelaConferencia.test_caso_do_teste_declarado_conta_e_o_de_outra_pasta_segue_fora`; `Realinhados.test_caso_de_teste_que_le_todas_as_pastas`; `Realinhados.test_le_a_pasta_de_casos` | outra pasta; subpasta; `*/*.json` | passou (M5, M7) |
| Teste não declarado, que não lê a pasta ou lê outra: segue fora | `Realinhados.test_caso_de_teste_que_nao_le_a_pasta_ou_nao_declarado_segue_fora` | 4 negativos | passou (M6, M8) |
| CI do head verde | `gh pr checks` | n/a | verde (ver `ci:`) |
| Caso de hook só com teste que aponta para `tests/hooks` (texto, `"tests" / "hooks"`, `__file__` com um `.parent`) | `Realinhados.test_le_a_pasta_de_casos`; `Realinhados.test_hooks_que_nao_e_a_pasta_dos_casos_segue_fora` | `"hooks"` sozinho; `RAIZ / "hooks"` | passou (M7, M10); comentário com o texto ainda isenta (A1) |
| O git que falha não isenta o fragmento | `Realinhados.test_git_que_falha_nao_isenta_o_fragmento` | git rc != 0 com saída vazia | passou (M4, M9) |

## Execução
- Vermelho: `bin/forge-testes --vermelho 5beee0a5511c59eb7b4cebea3d71989920584e8e --modulos test_forge_check_entrega` · rc=0 · `vermelho: base=5beee0a5511c head=0f1092fa81f6 módulos=test_forge_check_entrega`; prova (asserção)=8, prova (API ausente)=2 (`test_le_a_pasta_de_casos`, `test_hooks_que_nao_e_a_pasta_dos_casos_segue_fora`), não prova=1 (a guarda negativa `test_spec_n_de_outro_slug_segue_fora`, coberta por M1). O A2 da rodada 1 está resolvido: nenhum sem veredito.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-entrega-escopo-spec-n.json tests/mutantes/v048-entrega-escopo-spec-n-2.json --processos 2` · `rev=0f1092fa81f6`, M1 a M10 `morreu` (M2 por `(erro)` com o controle verde), rc=0.
- Cobertura: `bin/forge-mutante --cobertura --base 5beee0a5511c59eb7b4cebea3d71989920584e8e` · as 8 linhas de guarda mudadas (11003, 11005, 11007, 11009, 11010, 11011, 11013, 11022) têm mutante.
- Corpus (A1 da rodada 1): `python3 -m unittest tests.test_hooks_volta_corpus.CorpusDaVoltaUnica tests.test_testes_tocados` em 0f1092fa · Ran 224 tests, OK (skipped=1, sandbox sem /proc do outro namespace); no CI a parte 4/5 passa. SPEC_N e CASO_DE_HOOK viram texto e `MEDIDA_DO_CORPUS` não mudou.
- Mapa do forge-testes: `test_forge_check_entrega` entra em `FORGE_CHECK` (uma linha), e o módulo roda no vermelho acima.
- Não rodei a suíte inteira (é do CI do PR).
