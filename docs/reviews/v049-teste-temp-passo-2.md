---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-temp-passo-2
commit: cf92ca1bc7c30fccfc3bc88291da19d03b3c17f6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (TESTE-TEMPORARIOS-NA-RAIZ-DA-COPIA, passo 2; E1.1111, PR 1351)

- ci: cf92ca1bc7c30fccfc3bc88291da19d03b3c17f6 verde

## Escopo lido
Diff `684ba709..cf92ca1b`: `tests/modelo_git.py` (+18, a função `desviar_temporarios_da_copia` e a chamada na carga), `tests/test_teste_temp_fora_da_copia.py` (classe `DesvioNaCarga` e o ajuste da medida `TmpdirNaRaizDeVerdade`), `tests/mutantes/v049-teste-temp-passo-2.json` e o fragmento `changelog.d/v049-teste-temp-passo-2.md`. Código de controle: 18 linhas, dentro do teto (H1).

## Verificações
- **No CI não age.** A função só muda algo quando `tempfile.gettempdir()` resolvido é a raiz da cópia ou está abaixo dela. Nenhum workflow em `.github/` define `TMPDIR` para a suíte (o único uso é o `${TMPDIR:-/tmp}` de `espera.yml`); no runner o `gettempdir()` é `/tmp`, fora do checkout, e a função devolve `None` sem tocar em `tempfile.tempdir` nem em `os.environ`. O ataque A3 (TMPDIR fora da cópia) prova isso: o `mkdtemp`, o `TemporaryDirectory`, o `TMPDIR` herdado e o `gettempdir()` do filho ficam todos na pasta original.
- **Testes de controle (hooks, catraca).** Fora do sandbox, nada muda (item acima). Dentro dele, só muda o TMPDIR padrão do processo da suíte e dos filhos, e para uma pasta gravável fora da cópia (`pasta_temporaria_base`); os testes que fixam um TMPDIR próprio (`test_ci_local`, `test_fechar_log_check`, `test_forge_mutante_log_branch`, `test_comparar` com `mock.patch.dict` etc.) montam o `env` ou fazem o patch depois da carga e continuam valendo. Os módulos que importam `modelo_git` (`test_hooks`, `test_forge`, `test_atualizar`, `test_ambiente_git`) só passam a criar temporários fora da cópia. O CI verde no head, com as 10 partes da suíte, confirma.
- **Ajuste da medida do PR 1349.** Com o desvio na carga, a medida `test_modelos_e_pasta_temporaria_fora_da_raiz` passaria sem exercitar `pasta_temporaria_base`; o ajuste volta `tempfile.tempdir` a `None` e o `TMPDIR` à raiz depois do import, e `_pasta_dos_modelos` é preguiçosa (monta na primeira chamada), então a base ainda precisa desviar sozinha. Não enfraquece: o mutante que tira o `dir=pasta_temporaria_base()` de `pasta_temporaria` (`tests/mutantes/v049-teste-temp-fora-da-copia.json`, `tests/modelo_git.py:56`) morreu no head.
- **Mutantes do item** (`tests/mutantes/v049-teste-temp-passo-2.json`): as 6 guardas (condição de raiz e de subpasta em `tests/modelo_git.py:43`, o `resolve` do link em `:42`, a troca do `tempfile.tempdir` em `:46`, a do `TMPDIR` em `:47` e a chamada na carga em `:50`) morreram com `bin/forge-mutante`, rev `cf92ca1bc7c3`. A spec do PR 1349 também roda inteira com todos mortos.
- **Testes do delta:** `python3 -m unittest tests.test_teste_temp_fora_da_copia` com `FORGE_SUITE_PROCS=1`: 13 testes, OK.
- **Afrouxa regra?** Não. Nenhum invariante de `tests/config.json`, regra com ID, hook ou a catraca foi tocado; a mudança fica no apoio de testes e restringe onde os temporários nascem.
- **Commits:** um commit, Conventional Commits em português, com o fragmento de changelog.

## Parecer
Aprovado. O desvio na carga resolve o passo 2 sem trocar as cerca de 300 chamadas uma a uma, não age quando o TMPDIR está fora da cópia (o caso do CI), e os ataques A1 a A4 e os mutantes cobrem cada guarda.
