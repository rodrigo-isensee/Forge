---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-pedido-uma-fonte
commit: ce2e22fd76bd78a3134cf3e6a88cde873bed5e6e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 (BRIEF-PEDIDO-UMA-FONTE, PR 1614)

Código testado: ce2e22fd76bd78a3134cf3e6a88cde873bed5e6e (Base-sha c59d4c9bf070bba8eccd3024abcdcb3a4402f61f). Diff: uma linha em `bin/forge-check` (o `Pedido:` do cabeçalho passa a sair de `id_impresso`, o `id:` do arquivo), a lista `FORGE_CHECK` de `bin/forge-testes`, o fragmento de changelog, 1 módulo de teste e 1 spec de mutantes. Sem `docs/ux` nem contrato de API: o critério vem da etapa E1.3034 do pedido. Segurança não é deste parecer.

- ci: ce2e22fd76bd78a3134cf3e6a88cde873bed5e6e verde
`gh pr checks 1614` no head: 23 pass, 5 skipping (jobs só de push na develop), 2 pending (`bateria (espera parecer)` e `catraca (espera rótulo)`, os excluídos); nenhum fail. Inclui `mutação (specs do diff)` e as 10 partes da suíte.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: com o argumento diferente do `id:`, o `Pedido:` é o `id:` e bate com o `comece por` | tests.test_brief_pedido_uma_fonte.PedidoDeUmaFonte.test_id_diferente_do_argumento_vale_o_id | argumento ≠ `id:` | passou; cai na base |
| CA-2: `id:` fora da forma sai `PREENCHER`, nunca o argumento nem o id cru | tests.test_brief_pedido_uma_fonte.PedidoDeUmaFonte.test_id_fora_da_forma_sai_preencher_e_nao_o_argumento | crase no id (forma insegura) | passou; cai na base |
| CA-3: id igual ao argumento não muda | tests.test_brief_pedido_uma_fonte.PedidoDeUmaFonte.test_id_igual_ao_argumento_segue_igual | regressão do caso comum | passou; não cai na base (esperado: guarda de regressão, não prova a correção) |

## Execução
- `python3 -m unittest tests.test_brief_pedido_uma_fonte`: 3 testes, OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho c59d4c9bf070bba8eccd3024abcdcb3a4402f61f --modulos test_brief_pedido_uma_fonte` deu `vermelho: base=c59d4c9bf070 head=ce2e22fd76bd`; reverteu `bin/forge-check`, `bin/forge-testes` e o changelog; contagem: `prova (asserção)=2`, `não prova (passa na base)=1` (o CA-3, o de regressão).
- Mutantes: `bin/forge-mutante --cobertura --base c59d4c9b...` não lista condição sem mutante (a única linha de código mudada, `bin/forge-check:12175`, tem M1 e M2 na spec). A rodada local de `bin/forge-mutante tests/mutantes/v049-brief-pedido-uma-fonte.json` não rodou: "semáforo da máquina saiu 3 ... load1/nproc 1.00 no teto 0.75" (duas tentativas, nada executado; vale como não rodada). Evidência no lugar: o check-run `mutação (specs do diff) (tests/mutantes/v049-brief-pedido-uma-fonte.json)` passou no mesmo sha.
- Janela de carga: sem `cpu.pressure` no cgroup; `cpu.stat` no fim da rodada: `nr_throttled 263651` de `nr_periods 681225` (acumulado desde o início do cgroup, sem leitura do início). A suíte não foi rodada aqui (vale o CI do mesmo sha), por isso a janela não condiciona o veredito.
- Fora do diff conferido: `docs/engineering/achados-recorrentes.md` (PA-7) lido; nenhuma classe repetida deste pedido.

## Pergunta do brief: um `id:` forjado engana o selo?
Experimento no head, com o gerador real (`BriefComum.gerar`, arquivo `p.md`, `id:` variado):
| `id:` no arquivo | `Pedido:` | `comece por` |
|---|---|---|
| `v048` (forma válida, de outro pedido) | `v048` | `proximo v048` |
| `p-REV` | `p-REV` | `proximo p-REV` |
| `-lote`, `p$(id)`, `../p`, crase | `PREENCHER` | `proximo PREENCHER` |
| `p\nPedido: v1`, `p x` | `p` (só o 1.º token, `\S+`) | `proximo p` |

Conclusão:
- O `id:` forjado muda o `Pedido:`, mas o mesmo valor já guiava o resto do brief (`comece por`, `decisões:`, `forge-fechar`) e a conferência do PR (`id_do_pedido_no_texto`, `forge-check:3636`, e `forge-check:3368`). Antes, o `Pedido:` vinha do argumento e destoava do restante; agora as seis leituras concordam. O selo (sha256 do brief) cobre o texto emitido e a conferência compara com o mesmo `id:`: nada engana o selo por incoerência.
- Forma insegura (crase, `$()`, `..`, `-` inicial, espaço, quebra de linha) não passa: vira `PREENCHER` ou o 1.º token; sem injeção de linha `Pedido:` extra.
- Resíduo, anterior ao diff: um `id:` de forma válida que aponta outro pedido (`v048` num `v049.md`) leva o brief inteiro para esse pedido, sem erro. Nenhuma checagem iguala `id:` ao nome do arquivo. Exige editar o arquivo do pedido (do dono ou do Jarvis, versionado e visto no PR), a mesma confiança que as `decisões:` e as `## Etapas` já pedem; o diff não o cria nem o aumenta.
- Afrouxamento real: não há. A mudança só estreita (o `Pedido:` ganha a mesma guarda `valor_de_shell_seguro` do resto); nenhuma regra, teste ou invariante foi removido ou enfraquecido, e a lista `FORGE_CHECK` só ganhou o módulo novo.

## Cenários não cobertos (registro)
- Pedido sem linha `id:`: o `pedido_id` cai no nome do arquivo (`forge-check:12144`); o teste do autor não o exercita, mas o caminho não mudou.
