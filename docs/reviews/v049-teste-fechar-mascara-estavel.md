---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-fechar-mascara-estavel
commit: a783b1807ae6e71a8138fec0092068a1d6d33ed2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1221, PR 1368, defeito TESTE-FECHAR-MASCARA-GHU-INSTAVEL)

Diff 9e5c478d..a783b180: `tests/test_fechar_check_da_arvore.py` (+37/-1) e `changelog.d/v049-teste-fechar-mascara-estavel.md`. Só teste muda; `bin/forge-fechar` intocado, sem guarda de controle (classe C) no diff.

- ci: a783b1807ae6e71a8138fec0092068a1d6d33ed2 verde

`gh pr checks 1368` no head a783b180: todos `pass` (suíte 10/10, instalação, verificações longas, passos, catraca (conferência), teto de pulados, árvore já provada); `bateria (espera parecer)` pendente, que espera este parecer (PARECER-LE-O-CI).

## Achados
- A1 (recomendado) tests/test_fechar.py:1182 · Fora do diff: SEGREDOS não tem token gh[pousr]_ nu; apagar a regra de bin/forge-fechar:557 deixa os 3 testes de mascara verdes (os ghp_ dos testes vêm após token=, mascarados pela 556). Somar um caso ghp_ nu. Cartão.

## Parecer
Aprovado.

1. Escopo: faz o que o defeito pede e só isso; o `mascarar` fica. A regex `MASCARADO` (`gh[pousr]_|github_pat_`) é igual ao prefixo da regra de `bin/forge-fechar:557` e mais larga que ela (rejeita o prefixo mesmo sem caractere depois), logo conservadora. As outras regras do `mascarar` pedem `=`, `:`, espaço ou `://`, que o caminho comparado no log não forma.
2. O sorteio repetido não esconde vazamento do `mascarar`: o `mock.patch` vale só dentro do `setUp` de `CheckDaArvore`; os testes de vazamento ficam em `test_fechar.py` (`test_log_tambem_guarda_...`, `test_l2`, `test_l3`, `test_l5`), sem a troca, e passam (3 testes `-k mascara`, OK). O ponto fraco que existe é anterior ao diff (A1).
3. Limite de 20 sorteios: o trecho aleatório do `mkdtemp` tem 8 caracteres de 37; a chance de um sorteio formar `gh[pousr]_` é cerca de 5·6/37^4 ≈ 1,6e-5, e de 20 seguidos é desprezível. Só falha de vez se o próprio TMPDIR formar o token, e aí falha com mensagem que manda trocar o TMPDIR, sem oscilar.
4. Prova do teste novo (mutante, rodado aqui numa cópia por `git archive` do head): com o `with mock.patch...` do `setUp` trocado por `if True:`, `SorteioComToken` cai com `forge-check usado: /tmp/claude-0/fechar-ghu_***/fab/bin/forge-check` no log; no head, `python3 -I tests/test_fechar_check_da_arvore.py` roda 14 testes, OK.
5. Todos os caminhos comparados com o log no arquivo (`self.fab`, `self.caminho`, `fora`, `self.tmp / 'check'`) ficam sob `self.tmp`, logo todos herdam a correção; os outros arquivos que herdam `AmbienteFechar` comparam caminho com stdout ou stderr, que não são mascarados.
6. Legibilidade e commit: função curta com docstring, comentário do cabeçalho cita o defeito; um commit Conventional em português; fragmento do changelog no tipo Corrigido. PA-7 conferido: nenhum AR novo (AR-4 não se aplica: o teste novo roda no processo, sem subprocesso próprio).
