---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-testes-chamada-sem-git-herdado
commit: 81dec581a4384572656563a3302285dc85d0376e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049, quatro chamadas a ferramenta sem o `GIT_*` herdado (E1.3779, PR 1711)

Primeira rodada, sobre `f67f69b2..81dec581`: quatro testes com `env=sem_git_herdado()`, um teste novo e o fragmento. O head `44380c34` só acrescenta os pareceres de review e de segurança. Não sou o autor.

- ci: 81dec581a4384572656563a3302285dc85d0376e verde

Lido nos check-runs desse sha (run 51552578716): suíte nas 10 partes, instalação, mutação das specs do diff, verificações longas, teto de pulados e catraca em `success`. Não rodei a suíte inteira.

**afrouxamento real: não.** Nenhum assert, trava, exceção, pulo ou teto sai ou afrouxa. O diff acrescenta um teste e reduz o que as quatro chamadas herdam.

## Critério → teste → resultado
O teste novo é `test_ambiente_git.RepositorioHerdado.test_ferramenta_chamada_pelo_teste_nao_recebe_o_repositorio_herdado`.

| Critério (E1.3599) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: `parecer delta` não recebe o `GIT_DIR` herdado | subteste de `test_parecer_conteudo` | `GIT_DIR` de isca | passou; cai sem o `env=` |
| CA-2: `transcricao verificar` idem | subteste de `test_comportamento` | idem | passou; cai sem o `env=` |
| CA-3: `brief selar --help` idem | subteste de `test_aq1_texto` | idem | passou; cai sem o `env=` |
| CA-4: simulação da bancada idem | subteste de `test_bancada` | idem | passou; cai sem o `env=` |
| CA-5: as quatro seguem testando o mesmo | os quatro módulos, teste a teste, base e head | `n/a` | 53 testes, mesmo resultado |

## O teste novo cai na base pelo motivo certo? Sim
Com os quatro arquivos de volta a `f67f69b2` e o teste novo mantido (cópia descartável): `FAILED (failures=4)`, um por subteste, todos na mesma comparação.

```
[test_parecer_conteudo.ParecerDelta.test_so_o_diff_do_dominio]
AssertionError: Tuples differ: ({'<tmp>/isca/.git'}, 0) != ({'-'}, 0)
[test_comportamento.Comportamento.test_a_sessao_limpa_nao_dispara_nenhuma_regra]
AssertionError: Tuples differ: ({'<tmp>/isca/.git'}, 0) != ({'-'}, 0)
[test_aq1_texto.BriefSeguinte.test_o_comando_citado_pela_skill_existe]
AssertionError: Tuples differ: ({'<tmp>/isca/.git'}, 0) != ({'-'}, 0)
[test_bancada.Bancada.test_script_direto_roda_a_simulacao]
AssertionError: Tuples differ: ({'<tmp>/isca/.git'}, 0) != ({'-'}, 0)
```

O código de saída do teste citado é 0 nos quatro: a queda é só por a ferramenta ter recebido o `GIT_DIR` da isca, não por erro de carga nem por nome de teste errado. Tirando o `env=` de um arquivo por vez, cai só o subteste daquele arquivo, nas quatro vezes.

### `forge-testes --vermelho`: sai 1, e não serve de prova aqui
```
vermelho: base=f67f69b2170c head=44380c34caf9 módulos=test_ambiente_git (restrito por --modulos)
mantidos no HEAD: tests/test_ambiente_git.py, tests/test_aq1_texto.py, tests/test_bancada.py, tests/test_comportamento.py, tests/test_parecer_conteudo.py
contagem: não prova (passa na base)=34
nenhum teste prova a mudança.
```
A ferramenta mantém `tests/` no head, e a correção está toda em `tests/`: a "base" dela já leva os quatro `env=`. A prova do vermelho é a reversão manual acima.

## As quatro chamadas seguem testando o mesmo? Sim
- O diff não muda assert, argumento, `cwd`, `timeout` nem `stdin`: só acrescenta `env=` e os imports.
- `test_parecer_conteudo`, `test_comportamento`, `test_aq1_texto` e `test_bancada` rodados na base e no head: 53 testes, OK nos dois, com o mesmo resultado linha a linha.
- No head, com `GIT_DIR` e `GIT_WORK_TREE` de isca: nenhuma falha nem pulo; a ferramenta é chamada 4, 23, 1 e 1 vez (as 29 do corpo do PR), nenhuma com o `GIT_DIR`; a isca fica igual. Nesse caso o módulo `test_parecer_conteudo` entrou só pela classe `ParecerDelta`, a que usa a chamada mudada.

## Mutantes
Sem linha de produção nem de guarda mudada: `bin/forge-mutante --cobertura --base f67f69b2` sai 0 sem listar condição, e não há spec nova. A mutação manual é a retirada de cada `env=`, acima.

## Limites, sem achado novo
- O teste observa o `GIT_DIR` das chamadas por `subprocess.run` com `sys.executable`. Chamada que trocasse de função deixaria o conjunto vazio e o subteste cairia, então não passa por vazio.
- O alcance às quatro chamadas pelo nome está declarado no PR, e o restante da classe já é o A1 do parecer de review deste PR; não o repito.
- Acessibilidade, permissões e E2E: `n/a`, só teste.
