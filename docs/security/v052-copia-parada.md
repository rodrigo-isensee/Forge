---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-parada
commit: e7aebb99b93eb3ca3050f15ca04b9ee9f04cba0d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1316 (PR 2030, volta 1)

Aprovado. Os dois bloqueantes da rodada anterior fecharam, com prova. Fica uma recomendação de arrumação, sem caminho de ataque.

Gatilhos: nenhum da lista (`R-SEGURANCA`).

Lido: só o delta de `503e7170f62d2cee9c15870f2581bee48f479954` a `e7aebb99b93eb3ca3050f15ca04b9ee9f04cba0d`.

- ci: e7aebb99b93eb3ca3050f15ca04b9ee9f04cba0d verde

## Achados
- A3 (recomendado) bin/forge-copia:501 · não explorável: só a trava é fechada na saída da criação; os descritores das pastas de cima (:440) e do registro (:610) ficam abertos até a ferramenta sair. Os filhos não os herdam. Fechar os três no mesmo `finally`, sem somar linha.

## Sondas

## Detalhe dos achados
- **A1 fechado.** Cada pasta de cima fica aberta desde a criação (`bin/forge-copia:440`) e só sai se ainda é a mesma (`bin/forge-copia:476`).
  - S1 e S2 da rodada anterior, repetidas em clone e em worktree com os três sinais: a pasta refeita e a pasta de fora ficam. O caso novo, em que só a pasta do meio é refeita, também fica.
  - Teste no repositório: `test_a_pasta_de_cima_que_outro_refez_fica`. O mutante que tira a conferência morre no CI.
  - Resta o instante entre a conferência e o `rmdir`, já declarado na rodada anterior; só alcança pasta vazia.
- **A2 fechado.** A guarda que faz a parada esperar o git do registro aponta agora para `test_worktree_parada_em_cada_ponto`. O job de `tests/mutantes/v052-copia-criacao-desfaz.json` está verde no CI do commit revisado.
- **A3, severidade informativa.** Esforço P. Dono: autor do `bin/forge-copia`.
  - Medido no processo: depois do bloco da criação, as pastas de cima seguem abertas no sucesso, na recusa e na parada. O do registro, por leitura.
  - Sem ataque: a ferramenta faz uma criação por execução e o sistema fecha tudo quando ela sai. O programa de instalação, em clone e em worktree, não recebeu nenhum desses descritores.

## Respostas às perguntas
1. **Descritores fechados em toda saída?** Pela ferramenta, não (A3); pelo fim do processo, sim. Não vazam para os filhos.
2. **O comando da versão só alcança o que é desta chamada?** Sim (`bin/forge-copia:735`), medido sem terminal. O processo que ele abriu sai nos três sinais, e um vizinho em sessão própria segue vivo. No SIGTERM, um vizinho no mesmo grupo da ferramenta também segue vivo. Com terminal, por leitura, vale o limite já declarado: só o filho direto.

## Há afrouxamento real de controle?
**afrouxamento real: não.** O delta só acrescenta uma conferência antes de apagar e leva mais um comando para a parada. Risco: nenhum novo.

## Provas
- `tests.test_copia_parada`: 22 testes, `OK`.
- Cinco sondas próprias, em repositórios e processos fictícios. Duas falharam na primeira rodada por erro da própria sonda; corrigidas, passaram.
- Suíte e mutação: só no CI, verdes no commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, as sondas e o teste do diff.
