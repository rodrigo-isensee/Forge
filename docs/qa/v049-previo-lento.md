---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-previo-lento
commit: cbe095f559d1b38aff8311ae8bb24ae4a0308c0f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: v049, PR 1841, conferência do head rápida com o mesmo veredito (E1.4150)

- ci: cbe095f559d1b38aff8311ae8bb24ae4a0308c0f verde

afrouxamento real: nenhum. O filtro só tira candidatas da lista das conferidas que poderiam liberar o head, e a conferência só libera quando uma candidata passa: tirar candidata não cria aprovação. A classificação extraída para `codigo_pelo_nome` só acrescenta condição ao arquivo leve e não mudou nenhuma classe na comparação abaixo.

Sem defeito. Sem `## Achados`.

## Antes e depois em heads reais
Antes: `bin/`, `hooks/` e `.claude-plugin/` de `e83d54cd5`. Depois: `cbe095f55`. Mesmo head, mesma base e mesmo texto do registro do pedido nos dois lados. Em cada caso foram comparados as violações, o stdout, o stderr, e os avisos e o rc de `conferencia_do_head` com e sem `previo`.

| Caso | Head (pedido) | Base | Chamadas a `git()` antes / depois | Subprocessos antes / depois | Segundos antes / depois | rc sem `--previo` | Saída e avisos |
|---|---|---|---|---|---|---|---|
| H1, aprovado, com merge da base | v052 `4de9dab58806` | `0b8d1cae409e` | 7 / 10 | 8 / 11 | 0,3 / 0,8 | 0 | idênticos |
| H2, recusado, com merge da base | v052 `8dfeb4a22c7c` | `33c06a63093e` | 6692 / 8 | 6693 / 9 | 162,6 / 0,6 | 1 | idênticos |
| H3, recusado, com merge da base | v052 `18a2211537b3` | `28c421b344da` | 6725 / 12 | 6726 / 13 | 139,1 / 1,0 | 1 | idênticos |
| H4, aprovado, com merge da base | v049 `669b25e11b71` | `899c03fe04a7` | 65 / 68 | 66 / 69 | 1,0 / 1,7 | 0 | idênticos |
| H5, recusado, sem merge | v049 `c2f4b854b0b5` | `fbf5a307f60c` | 64249 / 23 | 64250 / 24 | 1850,8 / 0,9 | 1 | idênticos |
| H6, aprovado, com merge da base | v049 `94958ce0d86d` | `55b82ef6f1d6` | 31 / 34 | 32 / 35 | 0,7 / 1,2 | 0 | idênticos |
| H7, recusado, head deste PR | v049 `cbe095f559d1` | `e83d54cd57ab` | 52529 / 4 | 52530 / 5 | 1462,7 / 0,5 | 1 | idênticos |

- A contagem de subprocessos é a prova; os segundos variam com a carga (média de 1 min entre 6 e 14 nas leituras; o `cpu.pressure` do cgroup não existe nesta máquina) e não sustentam veredito.
- Head que uma conferida cobre custa 3 chamadas a mais (H1, H4, H6). Head recusado por código cai de milhares de chamadas para menos de 30.
- A medição chama a função da conferência, não o `pr --previo` inteiro, com o caminho do registro fixado igual nos dois lados.

## Outras comparações
- `classes_do_intervalo` antes e depois em 120 merges reais (1238 arquivos): 0 diferenças; nenhum arquivo `codigo_pelo_nome` saiu com classe diferente de `codigo`.
- Bordas em repositório temporário, filtro contra o caminho inteiro, todas com o mesmo veredito: arquivo apagado, renome para `docs/`, mudança só de modo, aceite `.json` de outro pedido, só arquivos livres, commit vazio, conferida própria com merge da base, conferida na ponta nova da base, bases cruzadas (com e sem código depois) e merge que descarta a base (`-s ours`).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: mesma saída, avisos e rc | H1 a H7 | aprovado, recusado, com e sem merge da base | passou |
| CA-2: menos subprocessos, sem crescer com as conferidas da base | H2, H3, H5, H7; `test_o_numero_de_chamadas_ao_git_nao_cresce_com_as_conferidas_da_base` | 1 e 8 conferidas | passou |
| CA-3: nenhum controle mais fraco | bordas acima; `test_o_veredito_e_o_do_caminho_inteiro`; `test_a_conferida_da_propria_branch_segue_comparada` | conferida da base e da branch | passou |
| CA-4: sem head, sem base ou com git que falha, caminho inteiro | `test_sem_head_sem_base_ou_com_o_git_que_falha_ficam_todas` | falha fechada | passou |

## Execução local
- `python3 -m unittest tests.test_previo_lento`: 5 testes, OK.
- `python3 -m unittest tests.test_pre_envio_brief` (o outro arquivo que cita `linhas_da_conferencia`): 40 testes, OK.
- A suíte inteira é a do CI (linha `ci:`).

## Vermelho antes do verde
`bin/forge-testes --vermelho e83d54cd57abccd1eb4a476bf0047c33490b4e6e --modulos test_previo_lento`, rc 0:

```
vermelho: base=e83d54cd57ab head=cbe095f559d1 módulos=test_previo_lento (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-previo-lento.md
mantidos no HEAD: tests/mutantes/v049-previo-lento.json, tests/test_previo_lento.py
contagem: prova (API ausente)=5
```

Os 5 testes caem na base por API ausente; a prova de comportamento é a tabela de antes e depois.

## Mutação
- Rodada do CI (check `mutação (specs do diff)`, sobre a ref de merge `28b7922aca08`): os 12 mutantes de `tests/mutantes/v049-previo-lento.json` morreram. Nada foi repetido localmente.
- `bin/forge-mutante --cobertura --base e83d54cd57abccd1eb4a476bf0047c33490b4e6e`: as 7 condições mudadas saem `coberta`, rc 0.
- A linha de `codigo_pelo_nome` com o sufixo de texto e o prefixo `_` (`bin/forge-check:823`) faz parte de uma condição coberta, sem mutante próprio. Dois mutantes do QA nela, em cópia descartável (tirar o sufixo; tirar o prefixo), morreram em `test_o_nome_que_nunca_e_leve`.
