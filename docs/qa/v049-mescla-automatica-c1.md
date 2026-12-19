---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c1
commit: fd05f7e231dc98524fc3a26de9e38974d0454bcf
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049-mescla-automatica-c1 (revalidação, E1.2713, PR 1584)

- ci: fd05f7e231dc98524fc3a26de9e38974d0454bcf verde via f03c804e3999b3c5cf61cd3089d96b3ff8a830e6

O run do `fd05f7e` foi cancelado pelo envio de outro parecer (só `bateria` e `bateria (pareceres)` ficaram vermelhos, os que esperam o parecer). O run do descendente `f03c804` fechou `success` em todos os jobs (suíte 1/10 a 10/10, instalação, catraca e conferência, as três specs de mutação); o diff `fd05f7e..f03c804` é só `docs/security/` (G3.7).

afrouxamento real: não (o delta só estreita a elegibilidade e acrescenta testes; nenhuma guarda sai).

## Delta lido (`forge-check parecer delta`, intervalo `8e777c5..fd05f7e`)
`bin/forge-fechar` (título inteiro testado no `--jq`), `tests/test_fechar.py` (fake do `gh` com `automatico_json` passando pelo `jq` real), `tests/test_fechar_automatico.py`, specs `v049-mescla-automatica-c1.json` (guarda do título reescrita) e `-3.json` (três mutantes novos).

## Achados
- A1 (recomendado) bin/forge-fechar:2605 · `bin/forge-fechar` fora da PROTEGIDOS da catraca segue como no parecer anterior; está na lista do 2º corte do corpo do PR (conferido): cobrar antes de o disparo ligar.

## Achados anteriores → delta
| Achado | Evidência | Resultado |
|---|---|---|
| QA A2 (corpo dizia "protegido") | corpo do PR agora diz sensível, não protegido, e o rótulo vai com o disparo | fechado |
| QA A3 (frase da recusa) | `test_base_fora_da_develop_recusa` afirma `base fora do fluxo: origin/homolog`; vermelho contra `be2df20`: prova (asserção) | fechado |
| Review A1 (falha da leitura do diff no 3c) | `test_diff_que_nao_le_para_sem_merge` (`diff.renames` inválido); dois mutantes novos mortos (bin/forge-fechar:2629 e :2625); prova contra `be2df20` | fechado |
| Segurança A1 (título de várias linhas) | `test_citacao_na_2a_linha_do_titulo_tambem_para` e `test_titulo_de_varias_linhas_sem_a_citacao_segue` (jq real); mutante novo morto (bin/forge-fechar:2608) | fechado |
| Review A3 e QA A1 | no corpo do PR, "Ficam para o 2º corte" (RB4 1º item e PROTEGIDOS) | adiados, declarados |

## Critério → teste → resultado (só o delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| RB4/CA12: citação na 2ª linha do título para | `test_citacao_na_2a_linha_do_titulo_tambem_para` | título multilinha, caixa mista | passou (cai na base) |
| RB4: título multilinha sem citação segue (sem falso positivo) | `test_titulo_de_varias_linhas_sem_a_citacao_segue` | título multilinha | passou (cai em `be2df20`) |
| RB3 (parte): leitura do diff que falha para sem merge | `test_diff_que_nao_le_para_sem_merge` | git do diff com erro | passou (cai em `be2df20`; mutantes de bin/forge-fechar:2629 e :2625) |
| RB8: base fora da develop recusa, com a frase | `test_base_fora_da_develop_recusa` | `origin/homolog` | passou (cai em `be2df20`) |

## Cenários e resultado real
- `python3 -m unittest tests.test_fechar_automatico tests.test_fechar`: 133 testes, OK.
- Vermelho contra `be2df20` (`bin/forge-testes --vermelho be2df20d09a79fefc01341d57f568abc902fcfd5 --modulos test_fechar_automatico`): `vermelho: base=be2df20d09a7 head=fd05f7e231dc`; `contagem: não prova (passa na base)=1; prova (asserção)=16` (o 1 é o controle sem a opção). Contra `8e777c5` só `test_citacao_na_2a_linha_do_titulo_tambem_para` cai: as demais guardas já existiam ali, e os testes novos de A1 e A3 são provados pelos mutantes.
- Mutação do delta: `bin/forge-mutante` nas três specs, `--base 8e777c5598c86c34823a0a1a648f6b45a33b1cf3 --processos 2`: `base=8e777c5598c86c34823a0a1a648f6b45a33b1cf3 … rev=fd05f7e231dc98524fc3a26de9e38974d0454bcf`; 21 mutantes, todos `morreu` (guardas novas em bin/forge-fechar:2608, :2625 e :2629); nenhum sobrevivente nem sem veredito.
- Sem E2E, tela ou rede real: acessibilidade e janela de carga não se aplicam.
