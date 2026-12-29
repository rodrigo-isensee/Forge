---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-casa-das-deps
commit: bd02413a510b73888e6864191fde9836c67ba808
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v049, a cópia em subpasta usa a mesma casa de dependências (E1.4212, PR 1893)

Aprovado, sem achado. No projeto de teste, a cópia no primeiro nível e a cópia em subpasta usaram a mesma casa, e o `limpar` reconheceu as duas.

afrouxamento real: não. O destino continua preso à pasta das cópias pela mesma recusa; âncora, conferência da selagem e recusa de link não mudam. A casa passa a sair do projeto da pasta corrente, o mesmo que limita o destino. O ganho é a subpasta passar a ler o modelo já conferido.

- ci: bd02413a510b73888e6864191fde9836c67ba808 verde

`gh pr checks 1893` no head: verdes a suíte (10 partes), a instalação, o teto de pulados, a catraca e as duas specs de mutante do diff; pendente só `bateria (espera parecer)`.

## Plano e critério → teste → resultado
Critérios do cartão (E1.4186) e da etapa (E1.4212).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: a subpasta usa o `deps` e o `deps-espera` que o `deps --selar` lê | `EmSubpasta`, casos do projeto e do Forge; prova P-1 | um e dois níveis abaixo; no Forge, fora de `wt/` | passou |
| CA-2: o primeiro nível segue achando o modelo que já existia | prova P-2 | modelo promovido pelo programa da base; no Forge, pasta das cópias por link | passou |
| CA-3: nenhuma cópia usa a casa de outro lugar | `test_subpasta_por_link`, `test_copia_fora_da_pasta_das_copias`; P-1 (pedido feito de dentro de uma cópia) | link para dentro e para fora; destino fora | passou |
| CA-4: nome de controle como subpasta | `test_subpasta_com_nome_de_controle` | `.lixo`, `dono-*` | passou |
| CA-5: a limpeza reconhece as cópias dos dois níveis | prova P-3 | primeiro nível, um e dois abaixo | passou |

## Resultado real
- **Testes novos:** `python3 -m unittest tests.test_forge_copia_deps.EmSubpasta -v` no head: 5 testes, OK. Acessibilidade e permissões de usuário: não se aplicam.
- **Vermelho:** a mesma classe numa cópia descartável com `bin/forge-copia` de `28756934c`: os 5 testes caem. Quatro caem por asserção; `test_copia_fora_da_pasta_das_copias` cai por `TypeError`, porque a assinatura de `para_espera` mudou, então essa queda não prova o comportamento. Quem prova a fronteira dele é o mutante de `para_espera` na spec do pedido, morto no CI. Feito à mão, só com a classe (brief), sem `forge-testes --vermelho`.
- **P-1, casa comum:** projeto de teste com stack falsa, `cp` por blocos fingido e sem rede. Cópias em `wt/raso` e `wt/lote/fundo/a`: só existe `.forge/deps-espera`; depois do `deps --selar`, as cópias em `wt/raso2`, `wt/lote/b` e `wt/lote/fundo/c` vieram do modelo. A última foi pedida de dentro de outra cópia. Repetido na forma do Forge, com o mesmo resultado.
- **P-2, compatibilidade:** modelo promovido pelo programa da base; a cópia seguinte, com o programa do head, veio do modelo (projeto e Forge).
- **P-3, limpeza:** com a pasta instalada (ignorada pelo git) o `limpar` recusa as cinco, igual em todos os níveis. Sem ela e com um `gh` falso que dá o PR por mesclado, `limpar --seco` disse `sairia` e o `limpar` apagou as cinco; o modelo ficou. O `varrer --seco` lista só o primeiro nível e mostra a subpasta como `não é uma cópia git`; o diff não muda isso.
- **Mutantes:** a rodada é a do CI (`mutação (specs do diff)`, as duas specs, verdes). Conferi a lista contra o diff: as linhas de guarda mudadas (a casa em `casa_das_deps`, `do_modelo`, `para_espera` e `selar`) têm mutante. `bin/forge-mutante --cobertura --base 28756934c2ee1297a40d05eae43ea6ee6d75dcc9`:

```
base=28756934c2ee1297a40d05eae43ea6ee6d75dcc9 mb=28756934c2ee1297a40d05eae43ea6ee6d75dcc9 rev=bd02413a510b73888e6864191fde9836c67ba808
spec editada · tests/mutantes/v049-copia-selar-seco-6.json
rc=0
```

## Não verificado
- Ganho em disco com reflink real.
- Troca da identidade do projeto (`.forge/config.json` ou `.claude-plugin/`) no meio de uma instalação.
