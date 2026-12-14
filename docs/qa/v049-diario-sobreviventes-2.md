---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-diario-sobreviventes-2
commit: a94cb1589c9b4b968d0d91e0abd6ce591f8177a8
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 diario-sobreviventes-2 (E1.2193, PR 1489)

PR só de testes (4 arquivos em `tests/`, 2 specs em `tests/mutantes/`, 1 fragmento de changelog); nenhum código de produção muda. A obrigação é a do pedido: cada um dos 6 sobreviventes do CI diário morre pelo teste novo, sem depender da máquina.

- ci: a94cb1589c9b4b968d0d91e0abd6ce591f8177a8 verde

`gh pr checks 1489` no head: tudo `pass` (suíte 10 partes, instalação, mutação das duas specs do diff, teto de pulados, catraca); pendentes só `bateria (espera parecer)` e o que espera o parecer.

## Achados

## Critério → teste → resultado
O pedido não tem `CA-n` de UX; as obrigações são os 6 sobreviventes (guarda em `arquivo:linha`).

| Obrigação (guarda) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `bin/forge-testes:641` (spec sem mutante ou sem teste não vira tupla vazia) | `MapaDosNovos.test_spec_sem_nenhum_teste_declarado_nao_tem_modulo_nenhum`, declarado na spec `v0457-testes-mapa.json` | vazio (sem mutante, sem teste) e caso bom | morreu |
| `bin/forge-vigiar-ci:180` (job de espera em andamento, sozinho, é fim de espera) | `VigiarCi.test_nome_de_espera_em_andamento_dele_mesmo_ja_e_fim_espera`, declarado na spec `v049-verde-conta-vigia-3.json` | exatamente 1 leitura do PR | morreu |
| `bin/forge-placar:322` (papel do brief só entra pela entrega) | `PorPapel.test_papel_do_brief_so_entra_pela_entrega` | veredito de brief aprovado vs entrega | morreu |
| `bin/forge_governanca.py:405` (git comum e cópia na lista de recusas; fora do git só a raiz) | `EsperaPorPortaoETokens.test_recusas_log_do_git_comum_e_o_da_copia_entram_na_lista` | dentro e fora do git | morreu |
| `bin/forge_governanca.py:522` (pasta de transcritos só se existe) | `EsperaPorPortaoETokens.test_transcritos_da_raiz_so_existe_com_a_pasta_na_casa_do_usuario` | pasta ausente e presente, casa trocada por mock | morreu |
| `bin/forge_governanca.py:626` (soma de tokens ignora item sem medida; sem nenhum, None) | `EsperaPorPortaoETokens.test_tokens_do_resumo_somam_os_itens_medidos_e_sem_nenhum_sao_none` | soma 12, e None (nunca 0) | morreu |

## Cenários e resultado real
Vermelho antes do verde, feito pela forma do mutante (o PR não muda produção, então teste novo passa na base e na head; a prova é o mutante). Na base `47d59984596a` (`--rev`), os quatro de governança e placar sobrevivem; na head `a94cb1589c9b`, morrem:

```
rev=47d59984596a  bin/forge-placar:322 · sobreviveu
rev=47d59984596a  bin/forge_governanca.py:405 · sobreviveu
rev=47d59984596a  bin/forge_governanca.py:522 · sobreviveu
rev=47d59984596a  bin/forge_governanca.py:626 · sobreviveu

rev=a94cb1589c9b  bin/forge-vigiar-ci:180 · morreu
rev=a94cb1589c9b  bin/forge-testes:641 · morreu
rev=a94cb1589c9b  bin/forge-placar:322 · morreu
rev=a94cb1589c9b  bin/forge_governanca.py:405 · morreu
rev=a94cb1589c9b  bin/forge_governanca.py:522 · morreu
rev=a94cb1589c9b  bin/forge_governanca.py:626 · morreu
```

Rodado com `bin/forge-mutante tests/mutantes/<spec>.json --ids <id>` nas 5 specs (as de governança e placar declaram o módulo inteiro, que agora inclui o teste novo; as duas do diff declaram o teste novo por nome). Os de vigia e mapa não foram rodados na base por mim: o sobrevivente na base é o reproduzido pelo autor e pela sonda E1.1950; aqui conferi só que morrem na head.

Sem dependência da máquina: o teste de transcritos troca a casa por mock (`Path.home`) e tem pasta ausente e presente; o de recusas usa `git init` próprio com ambiente sem manutenção e o ramo fora do git com `git` mockado; nenhum lê `~/.claude` nem `recusas.log` reais. Sem `skip`. Sem teste redundante: um por guarda. Spec do mapa e do vigia agora declaram o teste que mata (as guardas de `forge-vigiar-ci` e `forge-testes` não sobrevivem mais com o teste declarado).

Janela de carga: `forge-mutante` leu `load1/nproc 0.00 (teto 0.75)`, 12,8 GB livres, na rodada; a primeira tentativa recusou por carga 1.00 e foi repetida depois de esperar. `cpu.pressure` não existe no cgroup; `cpu.stat` no fim: `nr_throttled 147614`, `throttled_usec 14137779150` (inalterado entre as leituras do fim, sem leitura do início).

## Melhoria vista
Nenhuma além do já registrado.
