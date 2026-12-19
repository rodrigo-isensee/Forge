---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-limpar-worktree
commit: ac4892b422032f72ef641bcc1a6cecfc4b91d4c5
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049 (E1.2950, PR 1600, corte 1 do WORKTREE-REMOVE-LIMPAR-E-FECHAR)

## Achados
- A1 (bloqueante) tests/mutantes/v049-copia-limpar-worktree.json:1 · catraca (conferência) vermelha no ac4892b4 (R-QA): a guarda apagada bin/forge-copia:670(base), o returncode do `git worktree remove`, fica sem mutante nem isenta; declare-a em `isentas` com motivo (o ramo de falha passou ao `if fica` e ao `except OSError`)
- A2 (recomendado) bin/forge-copia:706 · o .lixo nasce em dirname(real); cópia aninhada abaixo de wt/ deixa a sobra de um rmtree falho num .lixo que o terminar_lixo do varrer --apagar não lê; cartão depois do merge
- A3 (recomendado) bin/forge-copia:712 · o limpar não pega a trava do varrer --apagar (travar, linha 1102): um terminar_lixo concorrente pode apagar no .lixo a pasta trocada antes de ela voltar ao nome; cartão depois do merge

## Sondas
- S1 · bin/forge-mutante --cobertura --base dd93e13f1457f6d8df2130c3a25dc02c361a9b7c (no ac4892b4) · espera: nenhuma linha apagada sem cobertura · obtido: apagada · bin/forge-copia:670(base) · subprocess.run([*g, 'worktree', 'remove', real]).returncode

## Parecer
Reprovado, só por A1. O código está correto e no escopo; a correção pedida é uma linha de spec, sem código.

O que confere:
- Comportamento: `apagar` grava o lstat da cópia antes da segunda conferência e `tirar_worktree` move a worktree pelo fd para o .lixo, compara dispositivo e inode com o conferido (link ou pasta trocada volta ao nome; sem volta, fica como `fica-*`, que o terminar_lixo nunca apaga) e só então faz o rmtree pelo fd e tira a administração pelo fd. Reaproveita `abrir_pasta`, `administracao` e `tirar_administracao` do varrer --apagar, sem mecanismo novo. Link trocado antes do lstat também não apaga o alvo: o rmtree pelo fd recusa link e sai 1.
- Testes: tests/test_forge_copia_limpar_worktree.py cobre o caminho feliz (sem `worktree remove` nem `prune` em nenhum argv, a branch fica), a troca por link antes da remoção, a troca que não volta ao nome, o link trocado no meio do rmtree, a administração que não aponta, a travada, o .lixo que é link e a cópia que some. Teste com subprocesso: o gh é falso (R-CUSTO).
- Guardas: cada guarda nova ou mudada tem mutante com teste do ramo de falha (tests/mutantes/v049-copia-limpar-worktree.json e as duas entradas realinhadas de tests/mutantes/v0479-limpeza-fim-item-2.json); a única falta é a apagada de A1.
- Tamanho: cerca de 48 linhas de código em bin/forge-copia e 2 em bin/forge-testes, dentro do H1.

Fora do brief (a julgar):
- bin/forge-testes: registro do test_forge_copia_limpar_worktree no FORGE_CHECK e no MAPA de bin/forge-copia; necessário para o módulo novo rodar no diff, e o tests/test_testes_tocados.py acompanha o MAPA. O conflito com os PRs 1579 e 1581 é de texto na mesma linha longa: quem chegar depois refaz o merge, sem mudar o patch.
- Realinhamento das guardas de bin/forge-copia em tests/mutantes/v0479-limpeza-fim-item-2.json (a do `if worktree:` e a do `if fica:`): o `de` antigo citava o `git worktree remove`, que saiu; o novo muta a mesma decisão e mantém os mesmos testes (worktree de PR fechado sai e a branch fica; travada sai 1).
- afrouxamento real: não. Nenhuma regra, invariante, teste ou mutante sai; os dois mutantes realinhados seguem com os mesmos testes, e a falta de A1 é de cobertura declarada, que a catraca barra.

Regras ferramenta (citadas, sem refazer): mutação das duas specs do diff verde no CI do PR; suíte de 10 partes verde; `bin/forge-mutante --cobertura` local, S1. Rodados aqui: `python3 -m unittest tests.test_forge_copia_limpar_worktree` (8 testes, OK) e `python3 -m unittest tests.test_forge_copia` (170 testes, OK).

CI do ac4892b422032f72ef641bcc1a6cecfc4b91d4c5: vermelho em `catraca (conferência)` (run 50505481935, a mensagem de R-QA de A1); o resto verde, fora os que esperam o parecer. Sem a linha de CI verde: não há.
