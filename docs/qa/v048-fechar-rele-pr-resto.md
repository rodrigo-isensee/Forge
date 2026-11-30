---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-rele-pr-resto
commit: f82cd495d828cfb9307eba5c8d7acca911783b65
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 E14.702 (forge-fechar: dry-run sem origin/homolog e comando sugerido)

- ci: f82cd495d828cfb9307eba5c8d7acca911783b65 verde

Pedido de correção sem especificação UX: as obrigações são as duas do pedido (E14.702), sem `CA-n`.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O1: `--dry-run` sem a `origin/homolog` local para no 1c com o fetch que resolve, sem rodar o promover | `test_fechar.Fechar.test_1c_no_dry_run_sem_origin_homolog_para_com_mensagem_clara_sem_rodar_o_promover` | ref ausente (vazio) | passou; vermelho na base; mutante RR1 morreu |
| O1b: com a ref presente o 1c segue e cita o sha lido | `test_1c_no_dry_run_que_recusa_para_com_1_e_diz_a_homolog_lida` | ref presente | passou |
| O2: a parada da cópia principal sugere o clone D2 que o forge-copia aceita | `test_fechar_ci_topo.CopiaCerta.test_copia_principal_na_branch_para_antes_do_passo_1` | texto do comando sugerido | passou; vermelho na base; mutante RR2 morreu |
| O3: a busca da homolog que falha ainda avisa (ausência criada pelo teste) | `test_1c_busca_da_homolog_que_falha_avisa_e_o_promover_decide`, `test_fechar_gh_versao` (2 testes) | ausência explícita no ambiente | passou |

## Provas executadas (head f82cd495, cópia própria)
- CI do head: `gh pr checks 1051`, tudo verde (suíte em 5 partes, python 3.14, catraca, instalação); só `bateria (espera parecer)` pendente, que depende deste parecer.
- Vermelho (`bin/forge-testes --vermelho b8a052cdf4259a07c3fa9c9cdcc4ad5024152c80 --modulos test_fechar,test_fechar_ci_topo`, rc 0): `contagem: não prova (passa na base)=123; prova (asserção)=2`; os dois que provam são o do 1c sem homolog e o da cópia principal (H=ok, B=falha).
- Mutantes (`bin/forge-mutante tests/mutantes/v048-fechar-rele-pr-resto.json`): `forge-mutante: pedido=v048-fechar-rele-pr-resto rev=f82cd495d828 spec=7348498644ef…`; `RR1 · morreu · bin/forge-fechar:1851`; `RR2 · morreu · bin/forge-fechar:1947`. As duas guardas mudadas no diff (o `|| die` do 1c e a mensagem da parada) têm um mutante cada; `--cobertura` sai só `não coberto: bin/forge-fechar` (shell não se analisa, esperado).
- Logs do autor conferidos: o `pq6` (CI) bate com o `gh pr checks` do head e o `pq3` (pre-push dirigido) sai rc 0. O `mut-e14702.log` do autor era de outro pedido com `head=` colado por sed (já registrado pela segurança, ENTREGA-CONFERE-PEDIDO-E-REV-DO-MUTANTE) e fica fora da prova: vale a saída acima, rodada por mim no head. O `_tl466-mut.log` traz o mesmo resultado (rev f82cd495d828), sem divergência.

## Bordas
- Ambiente de teste mudado: o `setUp` cria a `origin/homolog` local (como num clone real) e os testes que dependem da ausência a apagam (`sem_homolog_local`, `update-ref -d`); nenhum teste enfraquecido.
- Sem acessibilidade nem E2E de UI (ferramenta de linha de comando).
