---
tipo: qa
contrato: 1
pedido: release-0.50.9
branch: melhoria/release-0.50.9
commit: a5e93b0ab244345f48caccf2b3c6822962d31315
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-27
---
# QA: release-0.50.9 (leva contra a main)

**Aprovado.** Os 23 PRs juntos passam no CI do head, a seção 0.50.9 não promete o que não foi entregue, o projeto novo e a atualização da 0.50.8 funcionaram. A volta pelo comando `forge voltar-versao` não foi ensaiada à mão (ver Limites); vale a suíte do CI.

afrouxamento real: sim

- ci: a5e93b0ab244345f48caccf2b3c6822962d31315 verde

Run 52113848133 do head revisado: 20 jobs verdes e 5 pulados.

## Achados
- A1 (recomendado) CHANGELOG.md:7 · a seção 0.50.9 (notas da release) não traz o aviso do corpo do PR: no fechar, a limpeza só olha uso recente, e agora solta mais cópias; nem o conselho de ver `varrer --seco` antes. Quem atualiza sozinho não lê o corpo do PR.

## Regras afrouxadas na versão (contra a main)
| PR | O que afrouxa | Ordem do dono |
|---|---|---|
| #1742 | a conferência da árvore nos testes deixa de reprovar em nove situações listadas no PR | 26/12 18:14 |
| #1807 | o agente tira do rascunho o PR de promoção para a homolog, com a conferência aprovada | 25/12 22:14 |
| #1824 | a limpeza solta a cópia terminada com os registros de `.forge/run/`, que se perdem | 26/12 12:53 |
| #1832 | a limpeza solta a cópia terminada com rascunho de parecer igual a arquivo já enviado | 26/12 12:53 |

As ordens estão citadas no corpo do PR 1838 e no pedido. `tests/catraca.py --modo regras --base origin/main` acusou sete violações, todas `R-CONFORMIDADE`, como o corpo descreve, e listou 13 testes com valor esperado trocado, os mesmos da tabela do corpo. Olhei as linhas removidas desses testes: acompanham as mudanças descritas. Nenhum `skip` novo (as linhas com `skip` no diff são nomes de teste de `skip-worktree`).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E2.2-1: a leva contra a main, os 23 PRs juntos | CT-01 | vários PRs no mesmo arquivo | passou (CI) |
| E2.2-2: a seção 0.50.9 diz só o que foi entregue | CT-02 | promessa sem efeito | passou (A1 é omissão) |
| E2.2-3: projeto novo | CT-03 | pasta vazia | passou |
| E2.2-4: atualização da 0.50.8 | CT-04 | projeto gerado pela 0.50.8 | passou |
| E2.2-5: a volta | CT-05 | recusa dentro do Claude | parcial: só CI |
| E2.2-6: limpeza nova na primeira abertura | CT-06 | cópias reais, só leitura | passou |

## Cenários e resultado real
- CT-01: CI do head verde. `scripts/conferir-release.py --base origin/main`: base 0.50.8, release 0.50.9, sem fragmento pendente.
- CT-02: li a seção contra o diff do código (`forge-copia`, atalhos, `forge-init`, sempre-atual, hooks). Os temas dos 23 PRs têm entrada; promoção com teto de 60 s no laço, `FORGE_LIMPEZA=0`, espera religada e as recusas novas batem com o código.
- CT-03: `forge-init` do head em repositório vazio: 39 criados, `.forge/versao` 0.50.9.
- CT-04: projeto gerado pelo `forge-init` da v0.50.8; `forge-upgrade --simular` e depois `forge-upgrade` do head: branch `forge/upgrade-0.50.9`, só `.forge/versao` mudou. Sem migração nova nem modelo mudado.
- CT-05: voltar à branch anterior devolve `.forge/versao` 0.50.8, com a árvore limpa. Os testes `tests/test_voltar_versao*.py` passaram na suíte do CI.
- CT-06: `forge-copia varrer --seco` na mesma pasta real de cópias: a 0.50.8 diz 0 sairiam e 136 ficam; a 0.50.9 diz 72 sairiam e 64 ficam; nada apagado. Nas 72, o `git status --ignored` (fora o bytecode) mostra só rascunhos de parecer e `.forge/run/` (`testes.log`, `erros.log`, `.gitignore`). É o efeito pedido pelo dono; a perda dos registros está declarada.
- Compatibilidade na volta (por leitura do diff): a 0.50.8, com `deps --selar` à mão, recusaria o `.gitignore` novo de `deps-espera` como nome fora do padrão e o deixaria lá; sem perda.

## Limites
- `forge atualizar` e `forge voltar-versao` se recusam dentro do Claude; não retirei a variável. Ponta a ponta por esses dois comandos não foi ensaiado.
- O cenário montado de cópias descartáveis para o `--seco` foi recusado por hook (troca do `HOME` na linha) e não rodou; a guarda de cada caso que segura vale pelos testes do CI.
- Não rodei suíte nem mutação (valem as do CI). Sessão real do Claude, atalho com tmux e `--apagar` em cópia real não foram exercitados.
- Os PRs 1836 e 1837 estão fora da versão por ordem do dono e não contam como falta.
- Acessibilidade: não se aplica (ferramenta de terminal).
