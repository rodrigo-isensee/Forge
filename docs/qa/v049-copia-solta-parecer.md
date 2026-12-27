---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-parecer
commit: abcec2f22aaccb2550cd903562a942e8f48e0619
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-27
---
# QA: v049, o parecer já enviado não segura a cópia terminada (PR 1832, E1.4100)

Aprovado, com um achado recomendado. No delta, a cópia com parecer igual ao enviado segue saindo e a de histórico trocado fica, em clone e em worktree.

- ci: abcec2f22aaccb2550cd903562a942e8f48e0619 verde

No `gh pr checks 1832`, tudo passou fora a espera de parecer; os de push na develop e a cobertura informativa são pulados. A suíte não foi rodada de novo por inteiro.

## Achados
- A1 (recomendado) bin/forge-copia:1264 · a guarda nova não cobre uma configuração de ambiente incomum do git, ausente nesta máquina; nela sai um caso que a develop segura. Reproduzido só em pasta descartável; detalhe no relatório ao tech-lead. Pede cartão.

## Escopo desta volta
Delta de `5ca0eb4a` até `abcec2f2`: a função `historico_trocado()` e a sua chamada em `bin/forge-copia`, o fragmento do CHANGELOG, 4 testes e a terceira spec de mutantes. O parecer da rodada anterior (E1.4094, completo, sobre `5ca0eb4a`) vale para o resto.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Parecer igual ao enviado segue saindo | `ParecerPublicado` e sonda abaixo | clone e worktree, `limpar` e `varrer --apagar` | passou |
| Histórico trocado segura, e sem a troca sai | `HistoricoTrocado` (árvore trocada) | troca solta e empacotada | passou |
| Entrada que o git não lista segura | `HistoricoTrocado` (entrada quebrada) | worktree | passou |
| Pasta das trocas que não abre segura | `HistoricoTrocado` (sem leitura) | clone e worktree | passou |
| Falha do git ao listar segura | `HistoricoTrocado` (git que falha) | código de saída diferente de zero | passou |

`python3 -m unittest tests.test_forge_copia_gerados`: 41 testes, OK.

## Sonda em pasta descartável
Origin e `gh` de teste, três programas, `limpar` e `varrer --apagar`, iguais em clone e worktree. Cada cópia terminada tem um parecer igual a um arquivo já enviado.

| Cópia | develop `8037dc79` | `5ca0eb4a` | `abcec2f2` |
|---|---|---|---|
| sem troca | fica | apagada | apagada |
| árvore do HEAD trocada | fica | apagada | fica |

Na develop as duas já ficavam pelo parecer. Sem parecer na cópia, a develop também segura a de árvore trocada.

## `varrer --seco` na mesma hora (27/12, 02:54 a 02:57)
A partir do repositório principal, com cópia limpa de cada programa (`git archive`) e o ambiente sem mudança. Nada apagado.

| Programa | Sairiam | Ficam |
|---|---|---|
| develop `8037dc79` | 4 | 104 |
| `5ca0eb4a` | 31 | 77 |
| `abcec2f2` | 31 | 77 |

Comparadas entrada por entrada, as saídas de `5ca0eb4a` e de `abcec2f2` são iguais. As 4 da develop estão entre as 31. Nenhuma cópia real fica por histórico trocado. O sandbox negou um acesso de rede fora da lista durante a rodada; não liberei.

## O PR inteiro ainda solta algum caso fora da decisão do dono de 26/12 12:53?
- **Sim, um resíduo: o A1.** Depende de configuração que a ferramenta não grava e que não está presente aqui. Perde-se só objeto do git local, nenhum arquivo da cópia.
- Fora dele, não achei conteúdo não enviado que saia. Mudança, commit não enviado, stash e parecer diferente seguem segurando.
- Ponto de letra, mantido da rodada anterior: a comparação aceita qualquer arquivo comum do HEAD, não só um parecer. Nenhum byte se perde.

## Vermelho antes do verde
`forge-testes --vermelho 5ca0eb4afe7f95423455db76c2725984c5c63835 --modulos test_forge_copia_gerados`, rc=0:

```
vermelho: base=5ca0eb4afe7f head=abcec2f22aac módulos=test_forge_copia_gerados (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-solta-parecer.md, docs/qa/v049-copia-solta-parecer.md, docs/reviews/v049-copia-solta-parecer.md, docs/security/v049-copia-solta-parecer.md
contagem: não prova (passa na base)=37; prova (asserção)=3; prova (exceção)=1
```

As 4 provas são os 4 testes de `HistoricoTrocado`.

## Mutação
No CI deste commit, os três jobs de mutação passaram. O job de `tests/mutantes/v049-copia-solta-parecer-3.json` mostra os 5 mutantes da correção mortos (um deles por erro do teste sob o mutante).

`bin/forge-mutante --cobertura --base 5ca0eb4a`, rc=0: as duas linhas de guarda mudadas (`bin/forge-copia:1269` e `:1331`) têm mutante declarado. Não rodei os mutantes de novo na máquina.

## Não verificado
- Repositório sha256: sem teste.
- Nenhum `--apagar` nem `limpar` em cópia real, por ordem do brief.
