---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-conformidade-transcrito
commit: 0197360ca74046926c7ff6e5340c7424236e034f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052, regras da pasta de configuração também em CLAUDE_CONFIG_DIR (PR 2062, E900.1539)

Base `5f1056e9489417c8856247a799b06b75f5215c28`. Aprovado. afrouxamento real: não.

- ci: 0197360ca74046926c7ff6e5340c7424236e034f verde

`gh pr checks` no head: suíte 10/10 (a parte 5/10, a do custo, passou), as duas specs de mutação, instalação, catraca (conferência) e teto de pulados verdes; pendentes só os que esperam parecer ou rótulo.

## Achados

- A1 (recomendado) hooks/conformidade.py:1 · há uma lacuna anterior ao PR, fora do diff, na proteção de cópia para a pasta de configuração; o detalhe foi entregue à sessão principal. Cartão, dono tech-lead.

## Sondas

- S1 · `tar -xf`, `cp`, `rm`, `git`, `find` e redireção, 57 linhas com 14 valores da variável, base e head · espera: nada recusado na base passa no head · obtido: 798 comparações, nenhum aceite novo
- S2 · variável ausente, vazia, relativa e com `~`, escrita e remoção na pasta que seria apontada · espera: igual à base · obtido: aceito nos dois
- S3 · `~/.claude/settings.json` e `rm -rf ~/.claude` com os 14 valores · espera: recusa · obtido: recusa em todos
- S4 · link para a pasta, `//`, `/./`, barra no fim, `cd` e `bash -c` · espera: recusa · obtido: recusa no head
- S5 · 24 linhas em `~/.claude`, na pasta apontada literal e pela variável · espera: a mesma resposta nas três · obtido: nenhuma diferença
- S6 · variável igual ao home: escrita em `~/projects/app/a.txt` · espera: vale a regra de `projects/` na pasta apontada · obtido: recusa no head, aceito na base
- S7 · variável igual à raiz do projeto: `cp a.json settings.json`, `touch hooks/a.py` · espera: regras da pasta valem · obtido: recusa no head
- S8 · limite de leitura do texto do comando, declarado em docs/hooks.md · espera: o limite declarado · obtido: aceito

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 vazia, relativa, `~`, link e pasta inexistente: regras de sempre | `test_a_pasta_de_sempre_continua_valendo_com_qualquer_valor`, `test_vizinho_e_pasta...`, `test_pelo_link_e_pela_pasta_que_ainda_nao_existe_recusa`, S2, S3 | valor que não aponta pasta | passou |
| CA-2 comando comum fora da pasta segue aceito | `test_comando_comum_fora_da_pasta_segue_livre`, `test_o_arquivo_de_mesmo_nome_fora...`, S1 | pasta acima e ao lado da apontada | passou, com o falso positivo declarado |
| CA-3 expectativa de `git rm .` sem perda | `test_git_que_alcanca_a_pasta_recusa` | pathspec que alcança a pasta | passou |
| CA-4 nenhum controle mais fraco | S1, `test_a_variavel_na_remocao_nao_solta...`, `test_atribuicao_na_linha_que_leva_ao_git...` | recusas já existentes | passou |

## Cenários e resultado real

- Testes do diff: `python3 -m unittest tests.test_conformidade_transcrito`, 17 testes, OK.
- Casos próprios: HOME, projeto e pasta de configuração descartáveis, ambiente montado do zero; a configuração real não foi lida nem gravada.
- `git rm .`: `rm -r --cached .` e `rm -rf .` dentro da pasta apontada são recusados pela remoção da própria pasta, e a mensagem cita `~/.claude/settings.json`; por isso o teste espera `~/.claude/`. A expansão do pathspec continua provada por `add hooks/a.py` e `rm --cached '*a.py'`, que exigem `~/.claude/hooks/`. Sem perda.
- Falso positivo declarado (`find <pasta que contém a apontada> ... -delete`): aceitável. Só alcança `find` com `-delete` que parte de uma pasta acima da apontada, o home, a raiz da sessão e as pastas acima deles ficam de fora, e partir de uma pasta mais funda resolve. Segue o critério já usado na remoção da instalação.
- S6 e S7: com a variável no home ou na raiz do projeto, essas pastas passam a ser a configuração, e as recusas são coerentes com a regra. São valores fora do uso esperado.
- Limite declarado: limite de leitura do texto do comando, declarado em docs/hooks.md; confirmado.
- Mutação: 30 mutantes nas duas specs, sem equivalente; `bin/forge-mutante --cobertura --base 5f1056e9489417c8856247a799b06b75f5215c28` dá `coberta` em todas as linhas listadas, rc=0; a execução é a dos dois jobs de mutação do CI neste head (concluídos com sucesso; o log não foi baixado).
- Acessibilidade e E2E: n/a (hook sem interface).

Vermelho, `bin/forge-testes --vermelho 5f1056e9489417c8856247a799b06b75f5215c28 --modulos test_conformidade_transcrito`:

```
vermelho: base=5f1056e94894 head=0197360ca740 módulos=test_conformidade_transcrito (restrito por --modulos)
revertidos à base: changelog.d/v052-conformidade-transcrito.md, docs/hooks.md, hooks/conformidade.py
contagem: não prova (passa na base)=6; prova (API ausente)=1; prova (asserção)=10
```

Os 6 que passam na base guardam o lado aceito e as recusas que já existiam. Contra o head anterior (`--vermelho c6d22fe475da1697ed3344553d7a2119a2c252ec`), os testes do `.claude.json` e do passo por regra falham por asserção (`prova (asserção)=2`).
