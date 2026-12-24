---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-ancora-orfa
commit: fee165d2c56a998e778a0ca89f0b285bf0f7f4e1
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-24
---
# QA: v049-copia-ancora-orfa (E1.3727, PR 1707)

## Para o dono: o teste apagado
**afrouxamento real: sim**

`Promover.test_p2_7_ancora_existente_nao_e_trocada` exigia que a chave com âncora não recebesse outro modelo, mesmo com o modelo ausente. Neste head ela recebe, e a âncora não é comparada com o conteúdo que entra. Confirmado por sonda própria, no head e na base: a base recusa; o head promove, e o conteúdo diferente chega à cópia nova. Nenhum teste novo guarda essa garantia.

- **O que é intencional:** apagar a âncora órfã e promover de novo está no desenho (P2.7 e P4.5 de `ataques-copia-leve-l6a-2112.md`). O defeito é promover conteúdo diferente do que a âncora guardava.
- **O que limita o alcance:** o `deps --selar` roda só fora do sandbox, não achei chamada dele em `scripts/` nem em `hooks/`, e exige quem grave em `deps-espera`. Com o modelo no lugar, a troca é recusada. A decisão D2 aceita alteração coerente antes da primeira promoção, não depois da âncora.
- **Saída:** comparar a âncora com a lista conferida antes de apagar (igual: promove; diferente: recusa), ou o aceite escrito do dono. A comparação não foi testada por mim; instalação que varie de uma para outra pode manter a chave presa.

O review disse "não" e a segurança disse "sim"; esta conclusão é a do QA, pelo código.

- ci: fee165d2c56a998e778a0ca89f0b285bf0f7f4e1 verde

## Achados
- A1 (bloqueante) bin/forge-copia:903 · a âncora órfã sai sem comparar com a espera: chave já selada aceita conteúdo diferente (base recusa, head promove); fere o "não afrouxa" da E1.3550 e o "não troca: imutável" de docs/arquitetura/copia-leve-disco.md:325.
- A2 (recomendado) bin/forge-copia:1044 · com .manifesto.novo presa e duas esperas da chave, o --seco diz "apagaria a âncora órfã" nas duas; a execução apaga e diz só na primeira. Só o texto diverge; sem teste do caso.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.3550: âncora sem modelo sai e a espera promove | `AncoraOrfa.test_modelo_apagado_pelo_agente_a_chave_promove_de_novo` | modelo apagado | passou |
| Com o modelo no lugar, a âncora fica | `test_modelo_presente_nao_perde_a_ancora`, `test_modelo_que_some_depois_da_olhada_nao_troca_a_ancora` | pasta, vazia, link, quebrado, arquivo | passou |
| Espera recusada não apaga a âncora | `test_espera_recusada_pela_conferencia_nao_apaga_a_ancora` | esquema, ilegível, em escrita, nome | passou |
| Só o nome de 64 hex sai, sem seguir link | `test_so_o_nome_de_ancora_sai`, `test_ancora_que_e_link_perde_so_o_nome`, `test_deps_que_e_link_nao_leva_a_apagar_nada` | 63, 65, maiúscula, caminho, link | passou |
| Falha ao apagar não promove | `test_ancora_que_nao_sai_nao_promove` | EACCES, pasta | passou |
| `--seco` diz o mesmo que a execução | `test_seco_diz_e_nao_apaga`, `Promover.test_seco_preve_o_que_ja_existe`, sonda | duas esperas | 1 divergência (A2) |
| E1.3550: "não afrouxa" | sonda no head e na base | chave já selada | **falhou** (A1) |

## Cenários e resultado real

### Os 7 testes que caem no código anterior
`bin/forge-testes --vermelho 5b9de9bec049b4c2dbe1da91ad17ba3533bfb911 --modulos test_forge_copia_deps`, rc=0. HEAD da rodada: `b7687f264`, que difere do `commit:` só pelo parecer do review.

```
vermelho: base=5b9de9bec049 head=b7687f2644eb módulos=test_forge_copia_deps (restrito por --modulos)
AncoraOrfa.test_ancora_apagada_e_dita_quando_a_promocao_falha · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_ancora_que_e_link_perde_so_o_nome · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_ancora_que_nao_sai_nao_promove · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_modelo_apagado_pelo_agente_a_chave_promove_de_novo · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_morte_entre_apagar_e_promover_deixa_a_chave_promovivel · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_seco_diz_e_nao_apaga · H=ok · B=falha · prova (asserção)
AncoraOrfa.test_so_o_nome_de_ancora_sai · H=ok · B=erro · prova (API ausente)
Promover.test_seco_preve_o_que_ja_existe · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=137; prova (API ausente)=1; prova (asserção)=7
```

A afirmação do PR confere: 7 dos 11 da classe caem e 4 passam na base. Um dos 7 (`test_so_o_nome_de_ancora_sai`) cai só porque a função não existe lá.

### `--seco` contra a execução
Sonda descartável do QA, mesma árvore, primeiro o `--seco` e depois a execução.

| Caso | Resultado |
|---|---|
| sem âncora; órfã arquivo sem `deps`; órfã FIFO | igual |
| âncora pasta, com uma e com duas esperas | igual |
| modelo presente | igual |
| duas esperas boas; espera ruim antes da boa | igual |
| `.manifesto.novo` presa, uma espera | igual |
| `.manifesto.novo` presa, duas esperas | diverge (A2) |
| falha por permissão (EACCES) | não sondado; o PR declara que o `--seco` não prevê |

A âncora que é link está em `test_ancora_que_e_link_perde_so_o_nome`.

### Captura de erro nova
O diff de `bin/` não cria `except` nem `suppress`. O `raise IsADirectoryError` novo cai na captura já existente de `selar_esperas` e tem teste e mutante (`tests/mutantes/v049-copia-ancora-orfa-2.json`, `bin/forge-copia:900`). O erro do `unlink` tem teste e o mutante que o engole (`:903`).

### Mutantes
A rodada local não executou (rc=2, `CPU estrangulada no cgroup`, em todas as tentativas). A evidência é o log dos dois jobs do CI no `commit:`, `rev=c2e18701be5f`:

- `tests/mutantes/v049-copia-ancora-orfa.json`: 8 de 8 morreram (`bin/forge-copia:897`, `:899`, `:903`; um deles por erro do teste sob o mutante).
- `tests/mutantes/v049-copia-ancora-orfa-2.json`: 8 de 8 morreram (`:900`, `:903`, `:1044`, `:1066`).

`bin/forge-mutante --cobertura --base 5b9de9bec049b4c2dbe1da91ad17ba3533bfb911`, rc=0: `coberta` em `bin/forge-copia:897`, `:899`, `:900`, `:957` e `:1044`. As seis specs vizinhas editadas passaram no CI.

### CI no `commit:`
Check-runs de `fee165d2`: suíte (10 partes), teto de pulados, mutação (8 specs), bateria e instalação verdes. Vermelhos só `catraca` e `catraca (conferência)`. `python3 tests/catraca.py --base 5b9de9be` local acusa só o teste apagado.

### Não verificado
Rodada real do `deps --selar` fora do sandbox. Acessibilidade e E2E não se aplicam. O defeito não ganhou arquivo em `docs/qa/bugs/`: esta entrega é só o parecer. O passo a passo do A1 não fica aqui, porque o repositório é público.
