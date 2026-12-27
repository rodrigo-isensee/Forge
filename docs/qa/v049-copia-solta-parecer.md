---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-parecer
commit: 5090eab749499aba55348d33f9eeb6e49f9d17cc
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: v049, o parecer já enviado não segura a cópia terminada (PR 1832, E1.4104)

Aprovado, sem achado aberto. O A1 da rodada anterior fechou. A cópia com enxerto e commit não enviado fica, e a cópia normal com parecer enviado segue saindo, em clone e em worktree.

- ci: 5090eab749499aba55348d33f9eeb6e49f9d17cc verde

No `gh pr checks 1832`, tudo passou fora a espera de parecer; os de push na develop e a cobertura informativa são pulados. A suíte não foi rodada de novo por inteiro.

## Escopo desta volta
Delta de `abcec2f2` até `5090eab7`: `historico_trocado()` e o motivo dela em `bin/forge-copia`, o cabeçalho, o fragmento do CHANGELOG, 2 testes e a terceira spec de mutantes. O parecer anterior vale para o resto.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: trocas em outro espaço do ambiente seguram | `HistoricoTrocado` (outro espaço) e sonda | ref solta e empacotada; valor vazio | passou |
| Enxerto com commit não enviado segura | `HistoricoTrocado` (enxerto) e sonda | arquivo padrão, caminho absoluto e relativo no ambiente | passou |
| Parecer igual ao enviado segue saindo | `ParecerPublicado` e sonda | clone e worktree, `limpar` e `varrer --apagar` | passou |
| Parecer diferente e commit não enviado seguram | `ParecerPublicado` e sonda | um byte; commit local; clone raso | passou |

`python3 -m unittest tests.test_forge_copia_gerados`: 43 testes, OK.

## Sonda em pasta descartável
Origin e `gh` de teste, três programas inteiros, `limpar` e `varrer --apagar`, em clone e worktree (quatro combinações por linha, iguais salvo onde dito). Há parecer igual a um arquivo enviado onde não se diz o contrário.

| Cópia | develop `8037dc79` | `abcec2f2` | `5090eab7` |
|---|---|---|---|
| normal | fica | sai | sai |
| sem parecer | sai | sai | sai |
| parecer diferente | fica | fica | fica |
| commit não enviado | fica | fica | fica |
| trocas em outro espaço (solta, empacotada, espaço fundo) | fica | sai | fica |
| enxerto com commit não enviado (três vias) | fica | sai no `limpar`, fica no `varrer` | fica |
| clone raso, tudo enviado | fica | sai | sai |
| clone raso pelo ambiente, tudo enviado | fica | sai | sai |
| clone raso, tudo enviado, sem parecer | sai | sai | sai |
| clone raso com commit não enviado | fica | fica | fica |

Nos enxertos, o aviso do git estava desligado na configuração do ambiente da sonda.

## `varrer --seco` na mesma hora (27/12, 06:55 a 07:00 UTC)
A partir do repositório principal, com cópia limpa de cada programa (`git archive`) e o ambiente sem mudança. Nada apagado.

| Programa | Sairiam | Ficam |
|---|---|---|
| `abcec2f2` | 31 | 80 |
| `5090eab7` | 31 | 80 |
| develop `8037dc79` | 4 | 107 |

As saídas de `abcec2f2` e de `5090eab7` são iguais, entrada por entrada. As 4 da develop estão entre as 31. Nenhuma cópia real fica por histórico trocado. O sandbox negou um destino de rede fora da lista durante a rodada; não liberei.

## O PR inteiro ainda solta algum caso fora da decisão do dono de 26/12 12:53?
- **Não achei nenhum.** O que sai a mais que na develop é a cópia cujo que resta é parecer com os mesmos bytes de um arquivo já enviado. Mudança, commit não enviado, stash e parecer diferente seguem segurando.
- **Clone raso, tudo enviado, com parecer publicado: está dentro.** Só restam pareceres iguais aos enviados; o raso não é um dos itens que a decisão manda segurar, e a develop já o solta sem parecer. Com commit não enviado, ele fica.
- Ponto de letra, mantido: a comparação aceita qualquer arquivo comum do HEAD, não só um parecer. Nenhum byte se perde.

## Vermelho antes do verde
`forge-testes --vermelho abcec2f22aaccb2550cd903562a942e8f48e0619 --modulos test_forge_copia_gerados`:

```
vermelho: base=abcec2f22aac head=5090eab74949 módulos=test_forge_copia_gerados (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-solta-parecer.md, docs/qa/v049-copia-solta-parecer.md, docs/reviews/v049-copia-solta-parecer.md, docs/security/v049-copia-solta-parecer.md
contagem: não prova (passa na base)=41; prova (asserção)=2
```

As 2 provas são os testes novos de `HistoricoTrocado`.

## Mutação
No CI deste commit, os três jobs de mutação passaram; o log do job de `tests/mutantes/v049-copia-solta-parecer-3.json` mostra os 7 mutantes mortos (um deles por erro do teste sob o mutante).

`bin/forge-mutante --cobertura --base abcec2f2`, rc=0: as duas linhas de guarda mudadas (`bin/forge-copia:1271` e `:1278`) têm mutante declarado. Não rodei os mutantes de novo na máquina.

## Não verificado
- Repositório sha256: sem teste.
- `varrer --enviadas` e `--entregues`: não sondados.
- Dado interno do git forjado à mão: não testado. O "não achei nenhum" acima vale para o uso normal do git.
- Nenhum `--apagar` nem `limpar` em cópia real, por ordem do brief.
