---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-rele-status
commit: c6c9927cb24e5ff0ad77868a5799291eb3451fee
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: PR 1833, a limpeza decide pelo estado da cópia no instante de apagar (v049 E1.4112)

Aprovado. O achado bloqueante da rodada anterior (head c88b351c) está resolvido: no cenário que reprovou, o head volta a segurar, como a develop. A cópia terminada e íntegra segue saindo. Volta conferida de 3a0767bf até c6c9927c.

- ci: c6c9927cb24e5ff0ad77868a5799291eb3451fee verde

Lido no head antes dos commits de parecer dos outros portões: tudo concluído e verde, só o `bateria (espera parecer)` pendente.

## Achados

- A2 (recomendado) tests/test_forge_copia_rele_status.py:1 · contra a base da develop, o `forge-testes --vermelho` deste módulo saiu "sem veredito" na 1.ª rodada (não repetido); contra o head anterior da volta, dá veredito.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nada que a develop segura passa a sair | CT-04 e CT-05 | erro de leitura do histórico, estado local | passou |
| Cópia terminada e íntegra segue saindo | CT-02 | sem dano e sem escrita | passou |
| Escrita durante a última consulta fica | módulo do pedido (CI e vermelho abaixo) | escrita no intervalo | passou |
| `varrer --seco` igual e dentro do limite de tempo | CT-03 | 119 linhas, 20% do pedido | passou, margem curta |

## Cenários e resultado real

Tudo que apaga rodou só em pasta descartável, com `gh` falso. Na cópia real, só `varrer --seco`.

**CT-04.** A sonda da rodada anterior, em clone e worktree, no `limpar` e no `varrer --apagar`: a develop segura as quatro combinações, o head anterior apagava as quatro e este head segura as quatro.

**CT-02.** Cópia terminada e íntegra, apagando de verdade: sai nas quatro combinações, na develop e no head.

**CT-05.** Comparação develop x head, só em simulação (`limpar --seco`, `varrer --seco` e `varrer --enviadas --seco`), em clone e worktree, com a cópia íntegra, com o índice de commits alterado de várias formas e com trabalho local: 336 comparações, nenhuma em que a develop segura e o head solta. Resposta à pergunta do pedido: **não** achei cópia que a develop segura e este head solta; o PR só segura mais no que foi medido, e não pede rótulo. É o alcance das sondas, não uma prova para todo estado possível.

**CT-03.** Três rodadas alternadas no repositório real, mesmas 119 linhas nas duas versões (34 sairiam, 84 ficam), nenhuma diferente.

| Rodada | develop (total, CPU) | head (total, CPU) | Total |
|---|---|---|---|
| 1 | 110,2 s, 33,6 s | 122,6 s, 49,0 s | +11,3% |
| 2 | 102,7 s, 33,4 s | 122,4 s, 49,6 s | +19,2% |
| 3 | 101,5 s, 34,0 s | 116,3 s, 49,0 s | +14,6% |

Julgamento dos +15%: aceito. A média medida aqui é +15,0%, e as três rodadas ficaram abaixo de 20%, uma delas a menos de 1 ponto do limite. A CPU subiu de 44% a 49%. A folga é curta: outra leitura a mais no mesmo caminho pede nova medida.

Janela de carga, pelo `usage_usec` do `cpu.stat` do cgroup (início, fim da develop, fim do head): rodada 1, 216992170228, 217355548260, 217729583576; rodada 2, 217729699316, 217928798255, 218089949705; rodada 3, 218089977877, 218172793684, 218267546861. O estrangulamento não foi lido por rodada; o contador do cgroup já passava de 479 mil períodos estrangulados no começo da sessão.

Na rodada de tempo, o sandbox relatou um destino de rede bloqueado, sem dizer qual. Nada foi liberado, e as listas das duas versões saíram iguais.

## Vermelho, testes afetados e mutantes

```
vermelho: base=3a0767bf233c head=c6c9927cb24e módulos=test_forge_copia_rele_status (restrito por --modulos)
revertidos à base: bin/forge-copia
mantidos no HEAD: tests/mutantes/v049-copia-rele-status-2.json, tests/mutantes/v049-copia-rele-status.json, tests/test_forge_copia_rele_status.py
test_erro_do_indice_so_na_primeira_lista_de_commits_segura · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=13; prova (asserção)=1
```

- No head, os 14 testes do módulo passam (coluna H acima).
- Mutantes: não rodados aqui (máquina carregada, ordem do brief); no CI do head, os `mutação (specs do diff)` das duas specs do pedido estão verdes. `forge-mutante --cobertura --base 3a0767bf` dá a condição mudada como coberta ("declarado, não provado").
- A segunda leitura (`bin/forge-copia:1192`) não tem mutante próprio. Conferido à mão numa cópia descartável: tirar dela o índice derruba 12 casos do módulo.
