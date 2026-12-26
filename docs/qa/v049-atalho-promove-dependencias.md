---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-atalho-promove-dependencias
commit: c9ce93d834234ee86efc3ed974ef8434c17f6a67
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: v049 (atalho promove a espera de dependências, PR 1820)

Aprovado. No brinquedo, com o atalho e a `forge-copia` do head e a stack de teste, a espera completa vira modelo sem ninguém rodar comando, ainda com a sessão aberta. A Métrica do cartão confere: esperas completas sem modelo de 1 (base) para 0 (head).

- ci: c9ce93d834234ee86efc3ed974ef8434c17f6a67 verde

Lido em `commits/<sha>/check-runs`: todos os jobs não pulados concluíram com sucesso, inclusive `bateria (pareceres)`, `catraca`, a suíte em 10 partes e as duas specs de mutantes.

## Achados

- A1 (recomendado) tests/test_jarvis_promove_dependencias.py:215 · O teste com a `forge-copia` de verdade não separa o laço do fechar: sem a chamada do laço, ele segue verde (reproduzido). A promoção pelo laço só é provada com a cópia falsa. Ver se o modelo existe antes de a sessão sair.

## Critério → teste → resultado
Os achados já registrados pelo review (sobra `.novo`) e pela segurança (teto do laço) não se repetem aqui.

Sem especificação com `CA-n`: os critérios são as promessas do cartão e do PR.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| P1 passada do laço promove | CT-01 | sessão aberta | passou |
| P2 fechar promove com o que sobrou do teto | CT-02 | teto de 1 e de 2 s | passou |
| P3 espera incompleta fica | CT-03 | sem `registro.json` | passou |
| P4 projeto sem espera não roda nem avisa | CT-04 | pasta ausente e vazia | passou |
| P5 `FORGE_LIMPEZA=0` desliga | CT-05 | desligado | passou |
| P6 o código da sessão não muda | CT-06, CT-07 | 0, 1, 7, 129, 130, 137 | passou |
| P7 falha fica no registro | CT-08 | trava ocupada | passou |
| P8 esperas completas sem modelo de 1 para 0 | CT-01 na base e no head | n/a | passou |
| P9 testes novos caem sem o código | vermelho antes do verde | n/a | passou |

## Cenários e resultado real
Brinquedo: a classe `DePontaAPonta` do head, com cenários do QA numa subclasse fora do repositório, `claude` e `sleep` falsos.

| CT | Cenário | Base | Head |
|---|---|---|---|
| CT-01 | o `claude` falso olha o modelo antes de sair | não existia; 1 pendente | existia; 0 pendentes; registro `promovida …` |
| CT-02 | `FORGE_LIMPEZA_TETO` 1 e 2, laço parado | 1 pendente | teto 1: não promove, 1 pendente, aviso de teto, rc 7 em 0,7 s; teto 2: promove, rc 7 em 1,2 s |
| CT-03 | espera sem `registro.json` | fica | fica, sem modelo, registro vazio |
| CT-04 | sem `deps-espera`; pasta vazia | nada | sem modelo e sem `promover-proj.log` |
| CT-05 | `FORGE_LIMPEZA=0` | 1 pendente | 1 pendente, sem registro, rc 7 |
| CT-06 | `claude` sai com 0, 1, 129, 130, espera reposta a cada vez | mesmo código | mesmo código; promoveu nas quatro |
| CT-07 | tmux simulado, `claude` sai 137 até o teto de reaberturas | rc 137 | rc 137 e modelo criado |
| CT-08 | `limpeza.trava` ocupada | 1 pendente | 1 pendente, rc 7, registro termina em `rc=2` |
| CT-09 | sem `.forge/wt` | 1 pendente | 1 pendente, sem registro (limite dito no PR) |

No brinquedo, o `--enviadas` sai com 2 por não haver `gh` nem credencial, na base e no head; o código da sessão foi o do `claude`.

Observado sem virar achado: o `promover-<projeto>.log` é reescrito a cada passada, então o `rc=<n>` de uma falha dura até a passada seguinte.

## Vermelho antes do verde
`python3 -m unittest tests.test_jarvis_promove_dependencias` no head: 14 testes, OK.

`bin/forge-testes --vermelho 001483881105502a589496723c1070a5a1880660 --modulos test_jarvis_promove_dependencias`:

```
vermelho: base=001483881105 head=2c16711cbe55 módulos=test_jarvis_promove_dependencias (restrito por --modulos)
revertidos à base: changelog.d/v049-atalho-promove-dependencias.md, docs/reviews/v049-atalho-promove-dependencias.md, docs/security/v049-atalho-promove-dependencias.md, scripts/jarvis
contagem: não prova (passa na base)=6; prova (asserção)=7; prova (exceção)=1
```

O head `2c16711` é o `Revisar-sha` mais os commits de parecer do review e da segurança. Os 6 que passam na base são testes de ausência (não chamar, não desligar); as guardas deles têm mutante.

## Mutantes
Localmente não rodaram: `bin/forge-mutante` recusou três vezes com "a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado". A evidência é o log dos dois jobs `mutação (specs do diff)` do CI no `Revisar-sha`:

```
base=001483881105502a589496723c1070a5a1880660 mb=001483881105502a589496723c1070a5a1880660 rev=1de74d3eba66c0caa403037727c1f06ccef8b42b
```

Os 15 mutantes de `tests/mutantes/v049-atalho-promove-dependencias.json` e `-2.json` morreram (linhas 187, 193, 221 a 225 e 234 de `scripts/jarvis`), nenhum sobrevivente.

`bin/forge-mutante --cobertura --base 001483881105502a589496723c1070a5a1880660`: as linhas 221 a 225 e 234 saem `coberta`. Conferido à mão: a 187 (fechar) também tem mutante.

## Carga
`cpu.pressure` não existe; `cpu.stat` do cgroup: início `usage_usec 24892329045`, `throttled_usec 9554707502`; fim `usage_usec 26823571742`, `throttled_usec 9934316876`. Não há medida de velocidade neste parecer.

## Não verificado
- Projeto real fora do sandbox, com `node_modules` do tamanho real, e o tempo da conferência contra o teto.
- Reflink: o `cp` é falso, como nos testes vizinhos.
