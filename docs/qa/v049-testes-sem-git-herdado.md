---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-testes-sem-git-herdado
commit: f93329197968f9f4a747e721bff63bcef5a5663e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049 (E1.3499, PR 1693)

## Parecer
Aprovado. `sem_manutencao` tira as variáveis de repositório do git herdadas, mantém o valor que o teste define, e os ataques caem sem o conserto e passam no head. Há um achado recomendado, anterior a esta entrega.

Afrouxamento real: não. O diff não remove asserção, regra, trava nem teto; a única linha trocada no teste é a de `import`.

- ci: f93329197968f9f4a747e721bff63bcef5a5663e verde

Run 51441900443 do head: suíte em 10 partes, instalação, teto de pulados, catraca e mutação da spec do diff com sucesso.

## Achados
- A1 (recomendado) tests/apoio_carga_dirigida.py:39 · carga de todos os módulos estoura os 120 s sem bytecode em disco (PYTHONDONTWRITEBYTECODE=1), na base e no head; por isso o `forge-testes --vermelho` deste módulo sai com rc=1. É recorrência do tempo fixo nessa carga; vira cartão.

## Critério → teste → resultado
| Critério | Teste (`tests/test_ambiente_git.py`, `RepositorioHerdado`) | Fronteira protegida | Resultado |
|---|---|---|---|
| Variável herdada não grava no repositório de quem roda | os 6 casos de commit com isca (diretório, índice, árvore, objetos, diretório comum e diretório com árvore) | isca igual byte a byte | passou; caem sem o conserto |
| Métrica: variáveis de repositório tiradas | `test_toda_variavel_de_repositorio_herdada_sai_e_a_configuracao_fica` | a lista inteira; a configuração fica | passou; cai sem o conserto |
| A lista cobre a do git | `test_lista_cobre_a_do_git_fora_a_configuracao` | git instalado e `GIT_NAMESPACE` | passou |
| O valor definido pelo teste continua | `test_valor_definido_pelo_teste_depois_da_carga_continua` | com e sem herdado | passou |
| Valor vazio sem herança continua | `test_valor_vazio_definido_pelo_teste_continua_se_nada_foi_herdado` | vazio | passou |

## Ataques: caem na base, passam no head
No head, `python3 -m unittest tests.test_ambiente_git` na cópia: 33 testes, OK.

O `bin/forge-testes --vermelho 698e92a8abb33cac3d5fbea2ba5c47507a043fd8 --modulos test_ambiente_git` marca os 10 testes novos como `prova (API ausente)`: na base falta `REPOSITORIO`, e o módulo não carrega. Isso não mostra o comportamento. Por isso rodei a classe nova contra o `tests/ambiente_git.py` da base acrescido só da tupla `REPOSITORIO`, numa cópia descartável:

```
FAIL: test_git_common_dir_herdado_nao_recebe_ref
FAIL: test_git_dir_e_work_tree_herdados_juntos
FAIL: test_git_dir_herdado_termina_sem_commit_na_isca
FAIL: test_git_index_file_herdado_nao_grava_o_indice_da_isca
FAIL: test_git_object_directory_herdado_nao_recebe_objeto
FAIL: test_git_work_tree_herdado_nao_troca_a_arvore
FAIL: test_toda_variavel_de_repositorio_herdada_sai_e_a_configuracao_fica
Ran 10 tests
FAILED (failures=7)
```

Os outros 3 não dependem do conserto, como o PR declara.

Saída do `--vermelho`, sem as linhas `herdada da base` e `prova (API ausente)` (rc=1, igual nas duas rodadas que fiz):

```
vermelho: base=698e92a8abb3 head=4b4336465faf módulos=test_ambiente_git (restrito por --modulos)
revertidos à base: changelog.d/v049-testes-sem-git-herdado.md, docs/reviews/v049-testes-sem-git-herdado.md, tests/ambiente_git.py
mantidos no HEAD: tests/mutantes/v049-testes-sem-git-herdado.json, tests/test_ambiente_git.py
tests.test_ambiente_git.ModoDirigido.test_todo_modulo_de_tests_carrega_como_tests_modulo · H=erro · B=erro · falha da entrega (regressão ou sem veredito)
há teste que falha no HEAD (a etiqueta não libera nada).
```

O `head=4b4336465faf` é o do brief mais o commit do parecer de review.

Essa linha não é regressão da entrega (A1):

- na cópia de trabalho, com bytecode, o módulo inteiro passa no head (33 testes, 79 s) e o teste sozinho leva 16 s;
- com `PYTHONDONTWRITEBYTECODE=1` e sem `__pycache__`, como na cópia do `--vermelho`, o teste estoura os 120 s no head e também na árvore da base (`TimeoutExpired` nas duas);
- no CI do head, a suíte passa.

## Mutantes
No log do job 158961265085 (run 51441900443), os 5 mutantes de `tests/mutantes/v049-testes-sem-git-herdado.json` morreram. No head anterior (run 51439006263), o da guarda de `tests/ambiente_git.py:32` saiu sem veredito, o que o commit `test(testes)` corrigiu.

`bin/forge-mutante --cobertura --base 698e92a8abb33cac3d5fbea2ba5c47507a043fd8` sai com rc=1: aponta `tests/ambiente_git.py:32` (`nome in os.environ`) como sem mutante, porque a troca declarada para a linha sai do nó da condição. A linha tem mutante declarado, que morre. Para a condição em si, somei um: `if nome in os.environ` trocado por `if False`, numa cópia descartável, derruba 7 dos 10 testes novos. Não há lacuna de prova, e o pedido não é de controle.

## Não verificado
A suíte inteira e a mutação da spec não foram refeitas aqui: valem as do CI.
