---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-quadro-modulo-linha
commit: 7aad1a8ac3e755127585e0f3cd1795eda0b712d9
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: a troca da linha do cartão muda de arquivo (v052, PR 2111)

- ci: 7aad1a8ac3e755127585e0f3cd1795eda0b712d9 verde

afrouxamento real: não · `linha_movida` e `secao_de_destino` só mudam de arquivo e ganham o prefixo `fc.`; nenhuma recusa, aviso ou asserção sai, as condições movidas seguem sob mutante no módulo (as 4 isentas apontam para eles) e o módulo está sob o prefixo protegido `bin/forge_check_`

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `movimento` igual na base e no head | 195 chamadas em 13 estados do quadro | coluna com e sem linhas, seção ausente, cartão já no destino, coluna no limite | passou |
| `anotar` igual na base e no head | 52 chamadas de `forge-check anotar` e 13 de `ao_anotar` | pedido ausente, destino ausente, cartão de erro já aberto | passou |
| a função movida responde igual | 20.000 entradas geradas, chamada direta | texto vazio, sem seção, linha curta, `topo` 0 e além do fim | passou |
| os testes do item passam | 198 testes | n/a | passou |
| os mutantes novos e os que mudaram de arquivo morrem | registro dos jobs `mutação (specs do diff)` | cada condição movida | passou |

## Cenários e resultado real

### Comparação lado a lado
Base `4718069b0a4568a75293eea36ccfe6a0b447c9bf` contra o head, cada lado a partir de um projeto de mentira novo, no mesmo caminho. Comparados código de saída, stdout, stderr e os arquivos do projeto (conteúdo, link e modo), com a hora normalizada.

| Grupo | Chamadas | Códigos de saída | Quadro mudou | Diferenças |
|---|---|---|---|---|
| `forge-check movimento` | 195 | 0: 107, 1: 88 | 98 | 0 |
| `forge-check anotar` | 52 | 0: 39, 2: 13 | 0 | 0 |
| `forge_erros.ao_anotar` | 13 | 0: 13 | 12 | 0 |

Nenhuma chamada deixou traceback. `forge-check anotar` não toca o quadro. Quem usa `linha_movida` além do `movimento` é `ao_anotar`, que hoje só os testes chamam, por isso ele entrou na comparação à parte.

Limite de WIP: o `movimento` de 2 cartões para "Em andamento" já ocupada sai com 0 nos dois lados, e o `forge-check kanban` seguinte reprova com a mesma saída (R-WIP).

### Testes
- `python3 -m unittest -q tests.test_sobreposicao_quadro tests.test_forge_erros tests.test_forge_mutante.ConferirTodas tests.test_forge.SaidaSanitizada`: 198 testes, OK.
- `bin/forge-mutante --cobertura --base 4718069b0a4568a75293eea36ccfe6a0b447c9bf`: rc=0.

### Mutação (CI deste head, merge na base `4718069b`)
Nenhuma mutação rodou nesta máquina. Nos 6 jobs `mutação (specs do diff)`: 40 mutantes `morreu`, nenhum sobrevivente nem sem veredito. Deles, 23 são deste diff: 5 novos e 18 que mudaram de `bin/forge-check` para `bin/forge_check_quadro.py` (AE2 a AE8, AE21, AE28, AE31, AE32, AE35 a AE39, e M1 e M4 do `--topo`), com os mesmos ids e o trecho só com o prefixo `fc.`.

```
spec: tests/mutantes/v052-quadro-modulo-linha.json
M1 · morreu · bin/forge_check_quadro.py:71
M2 · morreu · bin/forge_check_quadro.py:83
M3 · morreu · bin/forge_check_quadro.py:90
M4 · morreu · bin/forge_check_quadro.py:90
M5 · morreu · bin/forge_check_quadro.py:94
```

### Vermelho
`bin/forge-testes --vermelho 4718069b0a4568a75293eea36ccfe6a0b447c9bf --modulos test_sobreposicao_quadro`, saída 1, como se espera de uma mudança de lugar:

```
vermelho: base=4718069b0a45 head=7aad1a8ac3e7 módulos=test_sobreposicao_quadro (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge_check_quadro.py, changelog.d/v052-quadro-modulo-linha.md, docs/indice-forge.md
contagem: não prova (passa na base)=102
nenhum teste prova a mudança.
```

Os 2 testes novos (linha antes da primeira seção; nome de seção fora de título) não são de correção nem de regra nova; a prova deles é a mutação (M2 e M5).

Permissões e acessibilidade: n/a (linha de comando, sem tela; a rodada local foi como root, e o CI roda sem root).

## Sondas
- S1 · cópia de bin/ sem o módulo do quadro, movimento · espera: recusa sem gravar · obtido: saída 2 sem gravar, igual na base
- S2 · a mesma cópia, forge-check anotar · espera: grava o pedido · obtido: saída 0, igual na base
- S3 · a mesma cópia, ao_anotar · espera: quadro íntegro · obtido: saída 2 e quadro intacto; na base movia o cartão
