---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pesos-nome-do-pacote
commit: 5d59c8d952387a1b9bd3c7c63c6c5d0bffe8e649
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049 (PR 1419, módulo de pacote pelo último nome, E1.1660)

1ª rodada, head 5d59c8d9, dois commits sobre a base c47babc8 (1b5d1b9b, E1.1648; 5d59c8d9, E1.1672). Diff inteiro lido: `scripts/pesos-do-ci.py` (docstring `:15-16`, `nome_no_plano` `:124-131`, `ler_anotacao` `:152-155`), o teste novo em `tests/test_pesos_do_ci.py:111`, `tests/mutantes/v049-pesos-nome-do-pacote.json` (PN-M1 a PN-M6), o M19 de `tests/mutantes/v047-ci-rapido-2.json:69-70` e o fragmento do changelog. Nenhum workflow, hook nem filtro de execução muda (os hunks do script são só os três acima). CI do head (run 49029593270): suíte 1 a 10, instalação, passos, verificações longas, teto de pulados, catraca e catraca (conferência) verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

- ci: 5d59c8d952387a1b9bd3c7c63c6c5d0bffe8e649 verde

## Gatilhos
Gatilhos: controle do Forge (leitor de anotações do CI que regera os pesos das partes da suíte, sensível da catraca)

## Achados

## Sondas

## Detalhe dos achados
Ataques do brief, cada um com sonda em fixtura descartável (cópia do head fora da árvore de revisão, `ler_anotacao` e o plano real de 466 unidades):

- **Anotação de PR ou de fork:** não explorável. `execucao_valida`, `execucao_de_pr_valida`, `pr_unico_valido`, `perna_valida` e `coletar` não mudam (diff `-U0`: hunks só em `:15`, `:124-131`, `:152`, `:155`). Sonda: execução `pull_request` com head de fork → False; PR não mesclado → False; perna de PR lida como perna da develop → None.
- **Nome com `..`, barra, `:`, unicode, ponto final ou vazio:** não explorável. `UNIDADE.fullmatch` (`:46`, ASCII, 1 a 200) roda antes de `nome_no_plano` (`:152`); `..test_x`, `evals/test_x`, `evals:test_x`, `test_` com letra cirílica, `test_x.` e `""` → anotação None. Mesmo `..` dentro do alfabeto não casa: o último nome de um candidato (`rsplit(".", 1)[-1]`) nunca tem ponto, e o nome exato precisa estar no plano.
- **Último nome com dois donos:** não explorável. `:131` exige `len(donos) == 1`; sonda com `evals.test_x` e `outro.test_x` no plano → None (falha fechada). No plano real, nenhum último nome alcançável tem dois donos.
- **Classe ou teste escolhe módulo:** não explorável no plano. `:130` exclui o candidato com segmento anterior começando por `test`; como os módulos só entram por `test*.py` (`scripts/suite-partes.py:100`), toda classe e todo teste do plano têm esse segmento. Sonda: `Classe` e `test_z` contra `evals.test_y.Classe` e `test_b.Classe.test_z` → None. Só uma unidade sintética fora da descoberta (`pkg.mod.Classe`) casaria; ela não existe no plano. No plano real os únicos alcançáveis pelo último nome são `evals.test_erros_por_papel`, `evals.test_placar` e `evals.test_regressao_forma`, sem colisão com nome exato.
- **Peso acima de TETO_S ou não finito:** não explorável. `:153` mantém tipo, `isfinite` e `[0, TETO_S]`; 900.5, infinito, NaN, -1 e booleano → None.
- **Anotação envenenada:** não explorável. Um nome sem dono no meio de nomes válidos devolve None em `:154` antes de qualquer escrita em `coletar`, que só faz `update` com anotação inteira (`:206-208`). Observado, sem achado: `{"evals.test_x": 1, "test_x": 900}` na mesma anotação grava só o último valor (900) em `evals.test_x`; quem escreve essa anotação já passou pelo filtro da execução e podia gravar 900 direto, então não há capacidade nova, e o teto segue valendo.

Prova: `tests.test_pesos_do_ci` 33 testes OK no head; `bin/forge-mutante` da spec nova, PN-M1 a PN-M6 morreram (`:127`, `:130`, `:131`, `:153`, `:152`, `:130`); o M19 atualizado da `v047-ci-rapido-2` morreu (`:152`), com o `de` único no arquivo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do código no head, sondas locais na fixtura, teste do módulo e mutantes da spec; suíte inteira pelo CI do head. Faltam no PATH gitleaks, zizmor, semgrep e osv-scanner (lacuna); o delta não traz segredo, dependência nem workflow.
