---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pr-reversao-modelo
commit: 4a131cb841532bb49ed307461413db167be8be91
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 PR-REVERSAO-E-CANO (modelo do PR, E1.1021)

- ci: 4a131cb841532bb49ed307461413db167be8be91 verde
- Lido nos check-runs do sha, fora `bateria (pareceres)`, `bateria` e `catraca`: todos success (suíte 1 a 10/10, instalação, teto de pulados).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Modelo traz as duas seções opcionais, cada uma com comentário de uma linha | `test_pull_request_modelo.ModeloDoPr.test_modelo_traz_as_duas_secoes_opcionais_com_comentario_de_uma_linha` | uma ocorrência por seção; comentário de linha única | passou; vermelho na base (prova por asserção) |
| Catraca não exige as seções novas (sem trava nova) | `test_catraca_nao_exige_as_secoes_novas` | modelo sem as novas e com elas dão zero violações | passou; passa na base por desenho (guarda de não regressão) |
| Catraca segue exigindo as obrigatórias | `test_catraca_segue_exigindo_as_obrigatorias` | modelo cru: 2 violações | passou; idem |
| forge-abrir-pr abre o PR com as seções vazias | `test_forge_abrir_pr.CorpoPeloModelo.test_modelo_do_forge_sem_texto_nas_secoes_opcionais_abre_o_pr` | seção vazia, sem o comentário no corpo | passou; vermelho na base (prova por asserção) |
| Sem trava nova: catraca, `templates/projeto/`, `tests/config.json` iguais à base | `git diff --stat` base..head | n/a | confirmado: só o modelo, o fragmento, 2 arquivos de teste |

## Cenários e resultado real
- Diff base 545340c1..4a131cb8: 4 arquivos (modelo do PR, fragmento do changelog, os dois testes). Sem guarda nova, sem mutante a declarar.
- `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 545340c1 --modulos test_pull_request_modelo`: `vermelho: base=545340c10540 head=4a131cb84153`; revertidos à base: `.github/pull_request_template.md`, `changelog.d/v049-pr-reversao-modelo.md`; contagem: não prova (passa na base)=2; prova (asserção)=1; nenhum teste cai no HEAD.
- `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 545340c1 --modulos test_forge_abrir_pr`: contagem: não prova (passa na base)=45; prova (asserção)=1 (o teste novo); nenhum cai no HEAD (47 testes em H=ok).
- Os dois testes de não regressão que passam na base são guardas do requisito "sem trava nova"; cada um nomeia a obrigação e o que o quebra (a catraca passar a exigir a seção). Aceito.
- Acessibilidade e E2E: n/a (modelo de texto do PR).
- A suíte inteira ficou no CI do PR.
