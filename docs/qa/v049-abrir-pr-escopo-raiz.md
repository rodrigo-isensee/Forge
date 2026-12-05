---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-escopo-raiz
commit: 8b6dbd91d9761b7faa6142c765c6d80f531106e8
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 abrir-pr-escopo-raiz (PR 1221)

- ci: 8b6dbd91d9761b7faa6142c765c6d80f531106e8 verde
- suíte: 8b6dbd91d9761b7faa6142c765c6d80f531106e8 rc=0 módulos=tests.test_forge_abrir_pr (37 testes, OK)

CI do PR 1221 no head: `gh pr checks 1221` com tudo `pass` (bateria, parte 1 a 10 da suíte, catraca, teto de pulados, instalação); só `skipping` as tarefas de push na develop.

Escopo: `fora_do_brief` em `bin/forge-abrir-pr` passa a raiz, `HEAD` e o merge-base ao `escopo_declarado`, como o `forge-check entrega`; valem a spec de outro pedido realinhada e o caso `tests/hooks/<pasta>/` que o teste declarado lê.

## Critério → teste → resultado
| Critério (ataque do autor) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sonda da E1.454: spec realinhada e caso lido criam o rascunho | RealinhadoComoNoEntrega.test_sonda_da_e1_454_spec_realinhada_e_caso_lido_criam_o_rascunho | spec existente na base com mesmos mutantes; pasta lida pelo teste declarado | passou |
| A1 spec nova só no head segue falta (base é o merge-base) | RealinhadoComoNoEntrega.test_spec_nova_de_outro_pedido_e_caso_de_outra_pasta_seguem_faltas | spec ausente no merge-base | passou |
| A2 caso de pasta que o teste não lê segue falta | mesmo teste | `tests/hooks/outra/` | passou |
| A3 a A5 (isenção do dono, derivados, pareceres) | ArquivosDoBrief e ForaDoBriefDireto herdados (37 testes do módulo) | caminhos aceitos sem mudança | passou |
| git que falha não isenta | sonda minha (abaixo) | raiz inexistente | passou |
| merge-base vazio | sonda minha; `main` sai antes (`cod_mb`) | mb vazio | passou |

## Vermelho antes do verde (`forge-testes --vermelho 181afe19 --modulos tests.test_forge_abrir_pr`)
Rodei na minha cópia. Nenhum teste caiu no HEAD (`H=ok` em todos). Um prova: `test_sonda_da_e1_454_spec_realinhada_e_caso_lido_criam_o_rascunho · H=ok · B=falha · prova (asserção)`. `contagem: não prova (passa na base)=36; prova (asserção)=1`.
O segundo teste novo (`test_spec_nova_de_outro_pedido_...`) passa na base por desenho: é contrapeso que impede o aceite largo demais; quem o prova é o mutante M1 (CI).

## Sondas de borda (a mão, sem alterar o código)
`escopo_declarado` com raiz inexistente e mb `abc`, com mb vazio e com mb `HEAD`: a spec de outro pedido, o caso de hook e a spec nova saem `None` (falta); `lib.py` declarado segue aceito. Falha fechada.
Corpus de pasta que o teste declarado não lê: coberto por A2, só a pasta lida entra.

## Mutação
Não rodei mutante (a máquina não roda). `bin/forge-mutante --cobertura --base 181afe19`: rc=0, sem linha de guarda descoberta; a spec `tests/mutantes/v049-abrir-pr-escopo-raiz.json` declara M1 (merge-base trocado por HEAD) e M2 (raiz trocada por None), cada um com o teste que deve cair. A rodada de M1 e M2 fica para o CI.
