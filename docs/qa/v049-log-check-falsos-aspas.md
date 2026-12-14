---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-log-check-falsos-aspas
commit: 76c8b27c6a4a88cb407ed0f5430932f3d29d2590
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (E1.2085, PR 1471, falsos chmod e check-lento com caminho entre aspas)

1.ª rodada: diff inteiro d0bece24..76c8b27c (`tests/test_fechar_log_check.py`, `changelog.d/v049-log-check-falsos-aspas.md`), um commit. Sem especificação de UX nem contrato de API: a obrigação é a do cartão E1.2080 (o chmod falso e o check-lento falso do teste não podem depender de o TMPDIR do ambiente não ter espaço). Nenhum código de produção mudou (`bin/forge-fechar` intacto), então não há linha de guarda a declarar nem spec de mutantes do autor.

- ci: 76c8b27c6a4a88cb407ed0f5430932f3d29d2590 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O registro do chmod falso vai por shlex.quote e o nome dele tem espaço | `FecharLogCheck.test_o_chmod_da_pasta_do_log_age_sobre_a_pasta_ja_aberta_e_nao_sobre_o_caminho` | espaço no caminho do registro, com TMPDIR sem espaço | passou; sem o quote o teste cai (mutante do chmod, abaixo) |
| O check-lento falso passa a pasta do alvo por shlex.quote e a pasta (não o nome) tem espaço | `FecharLogCheck.test_fechamento_grava_uma_linha_subida_por_passo_e_a_do_6_com_merged` (usa `check_lento`) | espaço na pasta do check | passou; sem o quote o teste cai (mutante do check-lento, abaixo) |
| O teste não depende do TMPDIR do ambiente | módulo inteiro com TMPDIR sem e com espaço | TMPDIR do ambiente | passou nos dois; teste da base cai só com espaço |
| Os outros testes do módulo não regridem | `tests.test_fechar_log_check` inteiro | n/a | 12 testes OK |

## Cenários e resultado real
- Módulo no head, na cópia de QA, TMPDIR sem espaço: `Ran 12 tests`, `OK`. Com TMPDIR de nome com espaço (`tmp com espaço`): `Ran 12 tests`, `OK`.
- Vermelho antes do verde pelo forge-testes: não rodou. `bin/forge-testes --vermelho d0bece244f347d873c37767209c624abc02ecba6 --modulos test_fechar_log_check` ficou na fila da trava de tarefa pesada em duas tentativas (`R-TETO`: posição 1 após 240 s, tarefa de outra sessão há 18 min) e o hook o recusou antes de iniciar. O resultado esperado, pela mudança só de teste sem código de produção, é "nenhum teste prova" (a base roda o teste novo e passa), como no parecer irmão do mktemp; por isso a prova do vermelho foi à mão, abaixo, e este item fica registrado como não rodado, nunca como aprovado.
- Vermelho à mão, teste da base (`git checkout d0bece24 -- tests/test_fechar_log_check.py` numa cópia descartável): com TMPDIR sem espaço, `Ran 12 tests`, `OK` (falso verde, o defeito do cartão); com TMPDIR com espaço, `FAILED (failures=1, errors=1)` (o erro do chmod e a falha do `subida` do check-lento). O teste do head, no mesmo TMPDIR com espaço, passa os 12.
- Mutantes à mão, em Python com `PYTHONDONTWRITEBYTECODE=1` (sem `sed -i`), cada um numa cópia descartável do clone, restaurada com `git checkout` entre um e outro; o forge-mutante não se aplica a arquivo de teste. O troca é de uma ocorrência exata (afirmada antes de gravar):
  - Mutante do chmod: `{shlex.quote(str(registro))}` trocado por `{registro}` (linha 105). Com TMPDIR sem espaço: `ERROR: test_o_chmod_da_pasta_do_log_age_sobre_a_pasta_ja_aberta_e_nao_sobre_o_caminho`, `FAILED (errors=1)`. Com TMPDIR com espaço: o mesmo erro, `FAILED (errors=1)`. Morreu nos dois.
  - Mutante do check-lento: `{shlex.quote(str(alvo))}` trocado por `{alvo}` (linha 165). Com TMPDIR sem espaço: `FAIL: test_fechamento_grava_uma_linha_subida_por_passo_e_a_do_6_com_merged`, `FAILED (failures=1)`. Com TMPDIR com espaço: a mesma falha. Morreu nos dois.
  - Os dois morrem com TMPDIR sem espaço, que é o que o cartão pedia: o espaço vem do nome do registro e da pasta do alvo, não do ambiente.
- Bordas lidas: o nome do registro tem espaço mas o `exec` do check-lento usa a pasta com espaço e o alvo `check` sem espaço, então um mutante que só tira as aspas quebra o `exec` e não "roda o check por acaso"; `shutil.copy2` leva o modo executável do check; `alvo.parent.mkdir()` sem `exist_ok` roda uma vez por teste, em `self.tmp` novo. As três linhas de falsos com f-string do módulo (73, 105, 165) usam shlex.quote; nenhum outro falso do módulo ou de `tests/test_fechar.py` embute caminho em f-string.
- Duplicação: `python3 -m unittest tests.test_forge.AntiDuplicacao` (sem `-I`): `Ran 2 tests`, `OK`. Fragmento do changelog presente; nada de projeto de origem (R-NEUTRO) nem custo (R-CUSTO).
- Janela de carga e acessibilidade: não se aplicam (sem E2E nem medida de velocidade).
- Suíte inteira: não rerrodada; vale o CI do head, todo verde fora `bateria (espera parecer)`, que espera este parecer (R-QA).
