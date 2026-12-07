---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-conflito
commit: 099c856076ec571eaf6a6e87f4ee52a6895e1184
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049-abrir-pr-conflito (E1.870)

Gatilhos: controle que analisa saída do git (catraca de abertura de PR), nome de arquivo vindo da branch exibido ao operador.

Diff lido: `399f3d81..099c8560` (`bin/forge-abrir-pr`, `tests/test_forge_abrir_pr.py`, `tests/mutantes/v049-abrir-pr-conflito.json`, fragmento do changelog). O commit seguinte (`82317aa9`) só traz o parecer de review.

Conferido e correto:
- `--end-of-options` antes de `<base> HEAD` (`bin/forge-abrir-pr:104`); a base passa antes por `base_da_entrega(..., so_a_pedida=True)` (`rev-parse --verify` de commit), então ref começando por traço sai rc 2 (teste `test_base_que_comeca_por_traco_nao_vira_opcao`).
- O merge-tree roda pelo `fc.git`, fora de `GIT_SEM_FILTRO`: filtros zerados e todo `merge.*.driver` da config trocado por `false` (`bin/forge-check:609`, `:637`); `.gitattributes` da branch não executa driver.
- Falha fechada: rc diferente de 0/1, ou rc 1 sem OID no 1.º campo, vira `não consegui provar o conflito` e nunca libera o PR (`bin/forge-abrir-pr:109-110`; teste `test_merge_tree_que_falha_nao_vira_conflito_e_nao_abre`). Tempo esgotado sobe exceção antes do `gh`: também não cria.
- `-z` sem citação; C0 e DEL viram `?`; corte em 5 com `(e mais N)`.

## Achados
- A1 (bloqueante) bin/forge-abrir-pr:52 · CONTROLE só cobre C0 e DEL: nome de arquivo com C1 (U+009B, CSI de 8 bits) passa intacto para a falta `conflito com <base>:` (S1), contra o requisito do E1.870 (sem caractere de controle). Correção: incluir a faixa 7f-9f, como forge-status:53 e forge-contador:19.
- A2 (recomendado) bin/forge-abrir-pr:111 · formato invisível (Cf, ex.: U+202E, inversão bidi) no nome também chega à falta (S1) e reordena o texto exibido. Correção: trocar por `?` os de `unicodedata.category(c) == "Cf"`, como bin/forge-check:6287.

## Sondas
- S1 · arquivo `a<U+009B>31mB<U+202E>C` em conflito, `conferir_conflito(fc, repo, "develop")` · espera: `a?31mB?C` na falta · obtido: U+009B e U+202E crus na falta

## Detalhe dos achados
A1: evidência `bin/forge-abrir-pr:52` e `:111`. Caminho: um commit da branch (autor agente sob injeção, ou a própria base) cria arquivo com C1 no nome e conflito; o operador roda `forge-abrir-pr` no terminal e recebe a sequência; em terminal que honra C1 o texto da falta pode ser escondido ou reescrito. Não libera PR (rc 1 segue), por isso severidade baixa, mas é o requisito literal da etapa. Esforço P. Dono: tech-lead (E1.846). Teste: acrescentar U+009B (e U+202E, A2) a um nome do `test_nomes_sem_controle_e_cortados_em_5` e afirmar que não aparecem no stdout.
A2: severidade baixa, esforço P, mesmo dono e mesma linha de saneamento.

Veredito também preso ao CI: no momento da leitura, `gh pr checks 1301` tinha a suíte (partes 1 a 10), `bateria (verificações longas)` e `bateria (python 3.14)` pendentes; o brief só aprova com tudo verde.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado: `tests.test_forge_abrir_pr.ConflitoComABase` (6 testes, OK) e a sonda S1 local; git 2.53.0. Suíte inteira e mutação grande ficam no CI.
