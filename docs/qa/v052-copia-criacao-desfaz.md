---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: a29105be75a0744108e4e84ac9febdd40a498777
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-30
---
# QA: v052, a criação de cópia parada no meio (E900.1261, PR 2010, volta 4)

Aprovado. Com os hooks desligados a cópia volta a ser criada, o hook que é link recebe o próprio nome e a parada no meio segue sem sobra. Uma ressalva de texto (A7): chamado de subpasta, o `$0` não é letra por letra o do git puro. Delta revisto: `0463cbc28..a29105be7`.

- ci: a29105be75a0744108e4e84ac9febdd40a498777 verde
<!-- gh pr checks 2010: as 10 partes da suíte e as specs de mutantes do diff em pass; em aberto só a espera do parecer. -->
afrouxamento real: não. Nenhuma recusa nem conferência existente fica mais fraca. Muda só a montagem do caminho do `post-checkout`; o hook continua o do repositório de quem chamou.

## Achados
- A6 (recomendado) bin/forge-copia:368 · com terminal, SIGTERM só na ferramenta mata o filho direto e não o neto: hook que deixa um processo a gravar pelo caminho inteiro recria o destino depois do desfazer. Segue do parecer anterior; a função não mudou.
- A7 (recomendado) bin/forge-copia:235 · de subpasta, com pasta de hooks padrão ou relativa, o `$0` traz `sub/../` (git puro: sem). Mesmo arquivo, nome e pasta; corte textual do `$0` acha outra raiz. No head 0463cbc28, padrão e `.hk` vinham iguais ao git.

## Delta (CT-09)
Repositório e HOME descartáveis; o hook grava `$0`, argumentos, pasta atual e pasta do `$0`. `git worktree add` puro contra o head, na raiz, em subpasta e em sub-subpasta: 17 configurações, 51 cenários. Git 2.53.0.

Configurações: padrão; `/dev/null`; vazio; relativa (`.hk`, `./.hk/`, com espaço e metacaracteres); relativa sem hook (duas); absoluta (simples e com espaço); pasta que é link (relativa e absoluta); link quebrado de pasta; hook que é link; hook link quebrado; hook que é diretório; hook que sai 7.

| Pedido | Resultado |
|---|---|
| hooks desligados | igual ao puro nos 3 lugares: cópia criada, rc 0, sem hook. Em 0463cbc28 saía 1 e nada ficava |
| qual hook roda, argumentos, pasta | igual ao puro nos 51 |
| `$0` na raiz | igual ao puro em todas as configurações que rodam hook |
| `$0` com pasta absoluta | igual ao puro nos 3 lugares |
| `$0` de subpasta, padrão ou relativa | difere só pelo `sub/../` (A7); o `cd` na pasta do `$0` chega ao mesmo lugar |
| hook link e pasta link | o `$0` guarda o nome do link, como o git; em 0463cbc28 vinha o alvo |
| sem hook (links quebrados, pasta sem hook) | nenhum roda, nas duas |
| hook que é diretório ou sai com erro | o head sai 1 e não deixa pasta nem branch; o puro sai 1 ou 7 e deixa o que deixa. Mesmo rc e mesma limpeza de 0463cbc28 |

## A7: passos, esperado e obtido
Severidade: baixa. Dono: `tech-lead`. Vira cartão. Não bloqueia: o arquivo que roda, o nome e a pasta a que o `$0` leva são os do git.

1. num repositório com `core.hooksPath=.hk` e uma subpasta `sub`, um `post-checkout` que grava `$0` e `basename "${0%/.hk/*}"`;
2. de `sub`, `git worktree add` e depois a criação por worktree do forge-copia.

Esperado, como no git: `<repo>/.hk/post-checkout` e o nome do repositório. Obtido: `<repo>/sub/../.hk/post-checkout`, e o mesmo corte dá `..`. O mesmo `sub/../` ocorre sem `core.hooksPath` (`<repo>/sub/../.git/hooks/post-checkout`). O teste do módulo não vê a diferença porque compara o nome do `$0` e a pasta já resolvida.

## A6
Não reproduzido de novo nesta volta: passos no parecer anterior (commit 4deb8f42b). Severidade baixa, destino E900.1030.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: parados por sinal, criar e clonar não deixam nada pela metade, e repetir funciona | testes de parada do módulo (amostra, sem as 80 rodadas) | momento do sinal | passou (A6 recomendado) |
| CA-2: o que já existia fica | testes `SoODesta` | destino não vazio | passou |
| CA-3: duas criações no mesmo destino | testes `DuasNoMesmoDestino` | concorrência | passou |
| CA-4: o hook do projeto é chamado como o git chama | CT-09 e `HookDaCriacao` | pasta de hooks e de chamada | passou com ressalva (A7) |
| CA-5: os testes novos provam o conserto | vermelho abaixo | base sem o conserto | passou |
| CA-6: com os hooks desligados a cópia é criada | CT-09 e o teste novo | `/dev/null`, vazio | passou |

## Testes e mutação
`python3 -m unittest -q tests.test_copia_criacao_desfaz` no head: `Ran 47 tests`, `OK`.

Vermelho, manual, numa cópia descartável do head com o `bin/forge-copia` de 0463cbc28, classe `HookDaCriacao`: `Ran 7 tests`, `FAILED (failures=3)`.

```
FAIL: test_com_os_hooks_desligados_a_copia_nasce_como_no_git
      AssertionError: Tuples differ: (1, False) != (0, False)
FAIL: test_o_hook_que_e_um_link_recebe_o_proprio_nome (pasta relativa e absoluta)
      AssertionError: Lists differ: ['nome despacho'] != ['nome post-checkout']
```

Mutantes: a rodada é a do CI, verde no head. `bin/forge-mutante --cobertura --base 0463cbc28` não lista condição descoberta. Acessibilidade fora do escopo (não há tela).
