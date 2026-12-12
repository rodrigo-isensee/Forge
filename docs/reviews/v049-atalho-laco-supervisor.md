---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atalho-laco-supervisor
commit: 519becb3e2574b64c1a08980e5cfeff1f1d04d93
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-12
---
# Review: v049 (E1.1633, PR 1416, BP3 S1 laço supervisor do atalho)

- ci: 519becb3e2574b64c1a08980e5cfeff1f1d04d93 verde

Base 8f45ded7 (Base-sha do brief). Diff lido inteiro: `scripts/jarvis` (+32 −1), `tests/test_sessao_automatica.py` (+72), `README.md` (1 linha), `changelog.d/v049-atalho-laco-supervisor.md`. CI do head (run 49017385133): todos verdes, fora `bateria (espera parecer)`, que espera o parecer. Classe C (`forge-check classe`: sensível da catraca, `scripts/jarvis`).

## Achados
- A1 (bloqueante) scripts/jarvis:113 · `forge-mutante --cobertura --base 8f45ded7` dá "texto sem mutante" nesta guarda (praticas.md, guarda mudada tem mutante declarado e morto); `if false ||` (tmux ausente supervisiona) sobrevive aos 27 testes (S1). Spec em tests/mutantes/ e teste com PATH sem tmux.
- A2 (recomendado) scripts/jarvis:127 · janela de 30 min sem teste: `-lt 1800` trocado por `-lt 60` sobrevive (S2). Um `date` falso no PATH (o laço lê `date +%s`) prova a janela vencendo e não vencendo sem relógio real.
- A3 (recomendado) scripts/jarvis:124 · borda 128 sem teste: `-lt 128` trocado por `-lt 129` sobrevive (S3); 128 deixaria de reabrir. Pôr 128 no teste de reabertura.

## Sondas
- S1 · scripts/jarvis:113 `if [ -z "${TMUX:-}" ] ||` trocado por `if false ||`, `python3 -m unittest tests.test_sessao_automatica` · espera: FAILED · obtido: OK (27 testes)
- S2 · scripts/jarvis:127 `-lt 1800 ]` trocado por `-lt 60 ]`, mesma classe · espera: FAILED · obtido: OK
- S3 · scripts/jarvis:124 `"$rc" -lt 128 ]` trocado por `"$rc" -lt 129 ]`, mesma classe · espera: FAILED · obtido: OK

## Parecer
Reprovado por A1. O código faz o que o brief 856 e a proposta (3.1 item 2, linha S1) pedem, nem mais nem menos, e a leitura não acha defeito:
- Só reabre com 128 ou mais fora 129 e 130 (`:124`); reabre com o mesmo `"${args[@]}"`, que já traz `--continue` (`:49`, `:123`); espera de 10 s com validação inteira (`:115-116`); teto de 3 reaberturas na janela de 1800 s (`:125-135`); registro com `|| true` e `2>/dev/null`, com o nome do projeto sem espaço nem quebra de linha (`:117-120`).
- `--sem-tmux` e fora do tmux seguem o `exec claude` de hoje (`:113`). `args` não muda: `--permission-mode auto`, sandbox, `--remote-control`, Telegram e doutor iguais; nada que hoje recusa passa a passar (R-DECISAO). Saída normal devolve o mesmo código que o `exec` devolvia.
- `bash -n` rc 0; `shellcheck scripts/jarvis` rc 0, sem aviso. `set -u` com array vazio tratado (`${a[@]+...}`). Tamanho (H1): 32 linhas de código em `scripts/jarvis`, um comportamento.

A1: a premissa do PR ("Shell não tem spec; `bin/forge-mutante` só cobre Python") não vale. O `--cobertura` roda sobre `scripts/jarvis` e aponta a linha 113, e o `bin/forge-fechar`, bash, tem specs (por exemplo `tests/mutantes/fechar-esperar-rotulo.json`). A guarda da linha 113 é o caso que o PR deixou sem teste (tmux ausente): é a única que leva ao laço fora do tmux, e o requisito "fora do tmux segue o `exec claude`" fica sem prova. Correção: `tests/mutantes/v049-atalho-laco-supervisor.json` com um mutante por linha de guarda (113, 116, 119, 124, 127, 130) e, para a 113, um teste com PATH só com os comandos que o script usa (sem tmux, `TMUX` vazio, `claude` falso saindo 137): uma abertura, sem `quedas.log`. Decisão do brief sobre os dois casos sem teste: tmux ausente é bloqueante (a ferramenta da regra o aponta e o teste é barato); janela de 30 min vencendo fica recomendado (A2): a leitura confere o valor e o `-lt 0` morre no teste do teto, mas o `date` falso a cobre sem relógio.

Mutação à mão, uma por vez, num clone do head, com `tests.test_sessao_automatica`: morrem `-lt 128`→`-lt 1` e `-lt 0`, 129→999, 130→999, `sem_tmux = 1`→`= 9`, `-ge 3`→`-ge 4`, `-lt 1800`→`-lt 0`, sem o `|| true` do registro e `-z TMUX`→`-n TMUX`; sobrevivem as três das sondas. A guarda da espera (`:116`) é o A1 do QA e entra na spec do A1.

AR conferidos (PA-7): AR-1 volta aqui (guardas sem mutante declarado, A1); AR-2 (ramo de falha do registro tem teste de comportamento); AR-4 (o teste fixa `TMUX`, `XDG_STATE_HOME` e a espera; só o PATH herda o tmux da máquina, A1); AR-5 e AR-6 sem ocorrência.
