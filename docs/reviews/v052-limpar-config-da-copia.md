---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-config-da-copia
commit: cdcfcfa6d5bc39e0cb5e2be48405b39f032ab2cd
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, PR 1805 (E900.277, parecer da E900.419)

- ci: cdcfcfa6d5bc39e0cb5e2be48405b39f032ab2cd verde

## Achados
- A1 (bloqueante) tests/test_forge_copia_varrer.py:619 · a leitura nova da config vem antes do git que J4 e J5 exercitam, e eles passam sem a proteção: sem `core.fsmonitor=false` ou sem `log.showSignature=false` no BLINDADO, falham na develop e passam aqui. Pôr a config logo antes da `sujeira`, não no `uso_recente`.
- A2 (recomendado) bin/forge-copia:1579 · no `varrer`, o motivo de `core.hookspath` ainda traz o valor (reproduzido); só o `limpar` o corta, com `split(' = ')`. Tirar o valor na `config_da_copia` cobre os dois e dispensa o corte. Já era assim na develop.
- A3 (recomendado) docs/fechamento-integrador.md:27 · a lista do que deixa a worktree pendente (suja, travada, fora da pasta) não ganhou a config fora da lista, que agora dá código 3. Dizer também a saída: repetir o comando pendente não resolve enquanto a chave estiver no principal.
- A4 (recomendado) tests/test_forge_copia_varrer.py:755 · `recortadas` faz `yield` dentro do `subTest`: na falha, a conferência fica fora dele, o segundo caso não roda e saem erros de `GeneratorExit` (reproduzido em miniatura). Devolver os dados e abrir o `subTest` em cada teste.

## Sondas
- S1 · BLINDADO sem `core.fsmonitor=false`, `Apagar.test_j4_fsmonitor_regressao` · espera: falha, como na develop · obtido: passa
- S2 · BLINDADO sem `log.showSignature=false`, `Apagar.test_j5_assinatura_no_stash` · espera: falha, como na develop · obtido: passa
- S3 · BLINDADO sem `core.fsmonitor=false`, os dois testes de `limpeza_com_gancho` · espera: falha de um deles, como na develop · obtido: os dois passam

## Parecer
Reprovado por um bloqueante, só de teste. A decisão de reter ou soltar a cópia está certa, é pequena e fica do lado seguro; o texto do motivo tem parecer próprio da segurança.

afrouxamento real: não. Comparado com a develop, nenhuma cópia que ficava passa a sair, e o BLINDADO está intacto. O que se perdeu foi a prova de duas opções dele, e é isso que o A1 pede de volta.

### As perguntas do brief
**1. A conferência da config reaproveita a lista do `varrer`, sem segunda versão?** Sim. `config_fora` só chama `config_da_copia` e monta a frase; a lista permitida segue uma só. A sobra é o corte do valor feito no texto pronto (A2). No `varrer`, a config é lida uma vez a mais por cópia, custo pequeno.

**2. A remoção de worktree que saiu de `tests/test_fechar_git_neutro.py` era proteção ou só caminho feliz?** Era proteção, em parte.
- **O que se perdeu:** o `limpar` percorria todo o caminho até apagar com um `core.fsmonitor` no principal, e o teste caía sem a opção que o desliga. Agora ele para na config, e nenhum dos dois testes novos cai (S3).
- **O que não se perdeu:** os ganchos seguem provados no `limpar` por `test_a7_hook_da_copia_nunca_roda_no_limpar`, que cai sem a opção deles. A troca do resultado esperado (a worktree fica, código 3) é consequência correta da regra nova.
- **O conserto é o do A1:** o teste corrigido volta a provar a opção, sem precisar desfazer a divisão deste arquivo.

### Detalhe do A1
As duas opções seguem necessárias, como segunda barreira. O docstring de `na_avaliacao` diz que ali vale só o BLINDADO, mas o ponto em que ela grava a config ficou antes da leitura nova, e isso deixou de ser verdade.
- **Mutantes já declarados:** os das duas opções, em `tests/mutantes/v049-copia-varrer-apagar-5.json` e `tests/mutantes/v049-copia-varrer-apagar-6.json`, apontam só para esses dois testes e agora sobrevivem. O CI não acusa porque só roda as listas do diff.
- **Conserto medido:** com `antes={"sujeira": ...}` no lugar de `uso_recente`, os dois testes passam no código atual e caem sem a opção correspondente. São poucas linhas, só de teste.

### Provas
- **CI do commit revisado:** as 10 partes da suíte, a mutação da lista do PR, a instalação, as verificações longas e a catraca, todas verdes nos check-runs dele.
- **Rodado aqui:** `ConfigDaCopia`, `MarcaNoIndice` e `test_fechar_git_neutro` (75 testes, OK), e as sondas em árvores de brinquedo da develop e do commit revisado.
- **Tamanho:** 14 linhas somadas em `bin/forge-copia`, um comportamento só.
