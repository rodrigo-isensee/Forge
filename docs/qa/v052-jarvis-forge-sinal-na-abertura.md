---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-jarvis-forge-sinal-na-abertura
commit: e167bd4ebb9e0e3e7fe0166b632f7174a854f46e
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-26
---
# QA: v052 (PR 1811, sinal na abertura do `jarvis-forge`)

Etapa E900.456, primeira rodada. Reprovado por um bloqueante no teste: a mutação do ramo sem token não tem resultado estável no CI. A correção do atalho fez o que promete em tudo o que foi medido.

- ci: e167bd4ebb9e0e3e7fe0166b632f7174a854f46e verde

Rodada 51898008048, a do head de código. A linha registra o que houve nesse commit; a estabilidade é o A1.

## Achados
- A1 (bloqueante) tests/test_jarvis_forge_sinal.py:206 · O mutante do ramo sem token não é estável: mesmo código, CI morreu (51898008048), sobreviveu (51899997052) e morreu (51901618577). Dê a cada ramo amostra suficiente ou force o instante do sinal, e prove em rodadas repetidas.
- A2 (recomendado) tests/test_jarvis_forge_sinal.py:227 · O teto de 45 s corta a amostra sem mínimo: uma rodada parou em 101 de 120 voltas e passou; o total só aparece se houver resto. Exija um mínimo de voltas por ramo ou imprima sempre o total.

## Respostas ao brief
- **Abrir, sair, Ctrl+C e código de saída seguem iguais, com e sem token?** Sim. Sonda com 22 cenários no atalho da base e no do head, saídas iguais: `claude` sai com 0, 3 e 130; morre de INT, TERM, HUP e KILL (130, 143, 129, 137); trata o Ctrl+C e sai com 0 ou 7; ignora o Ctrl+C (5); sem permissão de execução (126). Em todos a limpeza do fim rodou e nada sobrou. Nos casos de saída, os argumentos são os mesmos, o `claude` é filho direto do atalho e só recebe o token quando há token.
- **O corpo do PR é honesto sobre o que sobra?** Sim. Ele declara o `claude` que ainda pode ficar aberto, o laço de fundo, a causa desconhecida e o Ctrl+C no instante da abertura. Medido abaixo: o Ctrl+C melhorou e não zerou. O corpo não fala da instabilidade da mutação (A1), achada depois.
- **O teste novo é estável em rodadas seguidas?** No código certo, sim: 15 rodadas seguidas verdes, 9 de 9, duas com um `claude` deixado aberto (dentro do limite de 3). Contra o defeito só no ramo sem token, não: A1.
- **Há afrouxamento real?** Não. Nenhuma guarda, regra ou teste saiu; em `tests/mutantes/v049-limpeza-jarvis-forge.json` só o trecho de origem acompanha a linha nova.

## Critério → teste → resultado
O pedido não tem `CA-n`; os critérios são as obrigações do brief e do E900.405.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sinal na abertura não deixa sessão | `test_hup_e_term_na_criacao_do_claude_nao_deixam_a_sessao_aberta` e sonda | instante da criação do processo | passou |
| A guarda é provada nos dois ramos | mutantes da especificação nova, no CI | ramo sem token | falhou (A1) |
| Código de saída igual | `test_codigo_do_claude_e_o_do_atalho_com_e_sem_token` e sonda | 0, erro, sinal, 126, 127 | passou |
| Ctrl+C com o `claude` aberto | `test_int_com_o_claude_aberto_segue_a_sessao_e_fecha_como_antes` e sonda | tratado, ignorado | passou |
| Sinal durante o `gh` | `test_hup_e_term_durante_o_gh_saem_na_hora_sem_abrir_o_claude`, `test_int_durante_o_gh_nao_abre_o_claude` | antes da abertura | passou |
| Token só no `claude` | `test_token_so_no_claude` | com e sem token | passou |

## Cenários e resultado real

### Sinal no instante da abertura (amostra do próprio teste, sem parar no primeiro defeito)
| Atalho | Sinal | Voltas | Atalho esperou o `claude` | `claude` aberto sem o atalho | Laço |
|---|---|---|---|---|---|
| base, com token | HUP, TERM | 200 | 20 | 6 | 0 |
| base, sem token | HUP, TERM | 200 | 13 | 8 | 1 |
| head, com token | HUP, TERM | 200 | 0 | 0 | 0 |
| head, sem token | HUP, TERM | 200 | 0 | 0 | 0 |
| subshell retirado só sem token, ramo sem token | HUP, TERM | 200 | 18 | 19 | 1 |
| base, com e sem token | INT | 300 | 34 | 10 | 5 |
| head, com token | INT | 150 | 12 | 0 | 0 |
| head, sem token | INT | 150 | 1 | 0 | 0 |

O teste não cobre o INT neste instante; o limite está declarado no corpo do PR e não é achado.

### A1
Log da rodada 51899997052: `M6 · sobreviveu · scripts/jarvis-forge:500`; nas outras duas, `M6 · morreu`. Nesta máquina, o mesmo mutante faz o atalho esperar em 18 de 200 voltas, o que o mataria em quase toda rodada: a taxa depende da máquina, e rodada local verde não prova a correção do teste.

### Vermelho antes do verde
```
vermelho: base=fa77f4ce556b head=5358e8bf0aa9 módulos=test_jarvis_forge_sinal (restrito por --modulos)
revertidos à base: changelog.d/v052-jarvis-forge-sinal-na-abertura.md, docs/reviews/v052-jarvis-forge-sinal-na-abertura.md, docs/security/v052-jarvis-forge-sinal-na-abertura.md, scripts/jarvis-forge
mantidos no HEAD: tests/mutantes/v049-limpeza-jarvis-forge.json, tests/mutantes/v052-jarvis-forge-sinal-na-abertura.json, tests/test_jarvis_forge_sinal.py
tests.test_jarvis_forge_sinal.SinalNaAbertura.test_hup_e_term_na_criacao_do_claude_nao_deixam_a_sessao_aberta · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=8; prova (asserção)=1
```
Os 8 que passam na base guardam o comportamento que não podia mudar. O head do comando difere do `commit:` só por pareceres.

### Mutantes
A rodada local não executou: três tentativas recusadas (`CPU estrangulada no cgroup. Nada foi executado`). Vale o CI. Na rodada 51898008048, os 6 da especificação nova e os 8 de `v049-limpeza-jarvis-forge` morreram (`base=fa77f4ce556b7a2ccfbcb5fc84dc6878fa6bb3af`). Cobertura local:

```
coberta · scripts/jarvis-forge:500 · tests/mutantes/v049-limpeza-jarvis-forge.json:M2
coberta · scripts/jarvis-forge:500 · tests/mutantes/v052-jarvis-forge-sinal-na-abertura.json:M1
coberta · scripts/jarvis-forge:500 · tests/mutantes/v052-jarvis-forge-sinal-na-abertura.json:M3
coberta · scripts/jarvis-forge:500 · tests/mutantes/v052-jarvis-forge-sinal-na-abertura.json:M6
```

### Janela de carga (`cpu.stat` do cgroup)
| Momento | usage_usec | nr_throttled | throttled_usec |
|---|---|---|---|
| início | 442530382 | 185 | 21369989 |
| fim das sondas | 9091219371 | 21383 | 8082651810 |

### Limites
Não medido com o `claude` real, tmux nem terminal de verdade; o Ctrl+C foi simulado pelo sinal no grupo. A acessibilidade não se aplica.
