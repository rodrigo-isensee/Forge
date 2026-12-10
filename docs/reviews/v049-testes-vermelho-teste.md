---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-testes-vermelho-teste
commit: 72d3ed840988502fb070fc7f9b024cb21f26b609
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.924, PR 1312, entrega E1.923)

Instância diferente do autor. Diff lido: `436483d2..72d3ed84` (2 commits). `bin/forge-testes` tem 19 linhas no diff, abaixo do teto H1. O resto são testes, specs de mutante e o fragmento do changelog.

- ci: 72d3ed840988502fb070fc7f9b024cb21f26b609 verde

Linha acima lida em `gh pr checks 1312`. Estão verdes as 10 partes da suíte, a instalação (e2e), as baterias (passos, verificações longas, python 3.14, suíte verde) e as duas catracas. Pendente, só a `bateria (espera parecer)`, que espera este parecer.

## O que foi conferido
- **`M.Classe.teste` roda só aquele teste:** `NOME_DE_MODULO` (bin/forge-testes:152) aceita `.Classe.test<letras, dígitos e _>`. `CLASSE_NO_FIM` (:153) corta a classe e o teste para achar o arquivo do módulo. O nome vai ao `loadTestsFromName(f"tests.{modulo}")` nas duas cópias. `test_teste_pedido_roda_so_ele_e_da_o_veredito_dele` prova que sai uma linha só, sem o `U.test_u` da outra classe.
- **Nunca sai verde sem rodar:** quando o teste não existe, o loader devolve um `_FailedTest` e o id pedido fica fora do registro do HEAD. A guarda em :1166 marca `sem veredito` e o rc fica 2. O teste do caso inexistente prova isso.
- **Nome vindo de `--modulos`:** chega ao Python só por argv (`Popen` com lista, sem shell; :982) e ao caminho `trabalho/<lado>-<modulo>.jsonl` dentro do `mkdtemp`. O `fullmatch` em :1493 recusa antes de montar cópia qualquer caractere fora de `[A-Za-z0-9_.]`, `/`, `..` e partes a mais. O teste confere que o TMPDIR fica vazio e que não sai log em `t;rm`, `test_a/b`, `T..test_um`, `test_um.x`, `T.Outra` e `test_um;rm`.
- **`M.Classe` e o módulo inteiro iguais a antes:** a guarda nova só vale com `TESTE_NO_FIM`. `test_classe_e_modulo_inteiro_seguem_como_hoje` fixa os vereditos dos dois casos. A classe `Vermelho` de `tests/test_testes_tocados.py` segue no CI verde.
- **Ataques do lote G1:** os seis estão cobertos. O 1 e o 6 pelo teste do teste pedido, o 2 pelo inexistente, o 3 pelo teste de classe e módulo, o 4 por dois testes da mesma classe e o 5 pelo teste de nome fora da forma.
- **Testes do item:** `python3 -m unittest tests.test_forge_testes_vermelho_teste` deu 5 OK em 2,7 s. O subprocesso limpa `GIT_*` e `GH_TOKEN`, isola a config do git e chama o Python com `-I`.
- **Mutantes:**
  - `tests/mutantes/v049-testes-vermelho-teste.json` com `--processos 1`: 5 de 5 mortos, nas guardas :152, :153 e :1166.
  - Os mutantes reancorados das guardas de nome de módulo morreram em :152, em `tests/mutantes/v048-vermelho-por-classe.json` e em `tests/mutantes/vermelho-tests-evals.json`.
  - `--cobertura --base 436483d2` deixou a guarda :1166 coberta e nenhuma descoberta.
  - A reancoragem só segue o texto novo da expressão. A troca de cada mutante continua a mesma, sem afrouxar.
- Os itens do Entregar da E1.923 estão nos commits b93206e4 (código, teste, spec, fragmento) e 72d3ed84 (reancoragem).

## Parecer
Aprovado. `M.Classe.teste` roda e julga só o teste pedido. O teste ausente fica sem veredito (rc 2), e o nome fora da forma é recusado antes de qualquer cópia ou execução. O nome não chega a shell nem a caminho fora da pasta temporária da prova.
