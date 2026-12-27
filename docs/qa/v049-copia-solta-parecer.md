---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-parecer
commit: 5ca0eb4afe7f95423455db76c2725984c5c63835
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: v049, o parecer já enviado não segura a cópia terminada (PR 1832, E1.4094)

Aprovado. Nenhuma cópia com trabalho não enviado saiu, nem na pasta descartável nem na conferência das cópias reais.

- ci: 5ca0eb4afe7f95423455db76c2725984c5c63835 verde

No `gh pr checks 1832`, tudo passou fora a espera de parecer; os de push na develop e a cobertura informativa são pulados. A suíte não foi rodada de novo por inteiro.

## Plano
- Caminho feliz: parecer igual ao enviado sai no `limpar` e no `varrer`, ignorado ou como arquivo novo.
- Bordas: um byte, fim de linha, 1 MiB, executável, alvo de link, nome, tipo e pasta fora da lista.
- Erros: link, FIFO, leitura que falha, árvore trocada por `git replace`, troca entre a conferência e o apagar.
- Permissão de apagar: commit não enviado, stash, mudança e índice seguem segurando.
- Acessibilidade: não se aplica (linha de comando, sem texto novo de saída).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Igual ao enviado sai | `test_p1_...` (3) e pasta descartável | ignorado, arquivo novo, executável, sombra | passou |
| Um byte diferente segura | `test_p2_...` (2) e pasta descartável | byte, `autocrlf`, atributo, link no HEAD | passou |
| Commit não enviado segura | `test_p3_...` e pasta descartável | HEAD fora da origem | passou |
| Só os quatro tipos | `test_p4_...` (2) e pasta descartável | nome, pasta, índice | passou |
| Link, FIFO e tamanho seguram | `test_p5_...` (3) | cada nível, FIFO, 1 MiB e 1 MiB + 1 | passou |
| Falha de leitura segura | `test_p6_...` | arquivo sem leitura, `ls-tree` com erro | passou |
| Prova refeita antes de apagar | `test_p7_...` | `limpar`, antes e depois do rename | passou |
| `git replace` não vale | `test_a9_...` | árvore trocada | passou |

## Métrica: `varrer --seco` na mesma hora (27/12, 02:08 a 02:10)
Rodado a partir do repositório principal, com cópia limpa de cada programa (`git archive`) e `SANDBOX_RUNTIME` mantida. Nada apagado.

| Programa | Sairiam | Ficam |
|---|---|---|
| develop `8037dc79` | 3 | 102 |
| `5ca0eb4a` | 30 | 75 |

O corpo do PR mediu 3 e 28 meia hora antes, com menos entradas. As 3 da develop seguem saindo.

## Conferência à parte das 27 cópias que passam a sair
Script próprio, só leitura: `ls-remote` do origin, `rev-list` numa cópia do QA contra as pontas de `refs/heads`, `refs/pull/*/head` e tags, `status --porcelain --ignored -uall`, `hash-object --no-filters` e `ls-tree`.

- 27 de 27 com o HEAD, e todo ref e reflog, alcançáveis de uma ponta do origin; são todas clones;
- nenhum stash; nenhuma entrada de status além de parecer, registros de `.forge/run/` e `.pyc` de `__pycache__`;
- 27 pareceres conferidos, todos iguais a um arquivo comum do HEAD, na pasta de parecer do tipo; 0 divergências.

## `--apagar` em pasta descartável (`$TMPDIR`, origin e `gh` de teste)
| Cópia | develop | `5ca0eb4a` |
|---|---|---|
| parecer igual ao enviado, ignorado | fica | apagada |
| parecer igual ao enviado, como arquivo novo | fica | apagada |
| um byte diferente | fica | fica |
| commit não enviado | fica | fica |
| outro arquivo em `.forge/pareceres` | fica | fica |
| stash | fica | fica |
| mudança em arquivo versionado | fica | fica |
| parecer vazio, com um arquivo vazio enviado que não é parecer | fica | apagada |

## A decisão do dono de 26/12 12:53: o código solta algo além do parecer idêntico ao enviado?
- **Em conteúdo, não:** só sai da conta o arquivo cujos bytes estão num arquivo comum da árvore do HEAD, e o HEAD segue exigido na origem.
- **Na letra, um ponto mais largo:** a comparação é com qualquer arquivo comum do HEAD, não só com um parecer (última linha da tabela). Perde-se o nome do rascunho, nenhum byte. É o que o corte 2 de `docs/kanban/corte-varrer-forge-ignorada-2612.md` pede; nas 27 cópias reais o caso não apareceu.
- "Na origem" continua sendo julgado pelos refs remotos locais, como na base para commit.
- O `--no-replace-objects` aperta a conferência em relação à base.

## Vermelho antes do verde
`bin/forge-testes --vermelho 8037dc791e5fb7ed7682d18b330afd0dc1c83555 --modulos test_forge_copia_gerados`, rc=0:

```
vermelho: base=8037dc791e5f head=5ca0eb4afe7f módulos=test_forge_copia_gerados (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-solta-parecer.md
contagem: não prova (passa na base)=27; prova (API ausente)=5; prova (asserção)=5
```

Os 37 testes do módulo passam no head. Os 4 testes novos que passam na base fixam o que já segurava.

## Mutação
No CI do PR (dois jobs de mutação, um por spec, verdes): os 16 mutantes das duas specs `tests/mutantes/v049-copia-solta-parecer*.json` morreram, nas linhas 167, 1239, 1240, 1247, 1248, 1251, 1253, 1256, 1260, 1301, 1309 e 1443 de `bin/forge-copia`. Não rodei de novo localmente (máquina carregada).

`bin/forge-mutante --cobertura --base 8037dc79`, rc=0:

```
coberta · bin/forge-copia:1248 · tests/mutantes/v049-copia-solta-parecer.json
coberta · bin/forge-copia:1260 · tests/mutantes/v049-copia-solta-parecer-2.json
coberta · bin/forge-copia:1309 · tests/mutantes/v049-copia-solta-parecer-2.json
```

(saída resumida: omiti os ids dos mutantes.)

## Não verificado
- Repositório sha256 (o sha não casa e a cópia fica): sem teste.
- Nenhum `--apagar` nem `limpar` em cópia real, por ordem do brief.
- A carga da máquina (load 14 a 18) não afeta veredito: nada aqui mede velocidade.
