---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-git-neutro
commit: 6b64779827c99ceccd8a1f92630ac7e2885859eb
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049 (o hook `salvar` não abre repositório aninhado, PR 1730)

Etapa E1.3859, sobre a entrega das E1.3676, E1.3698 e E1.3903. Aprovado, com um recomendado que não devolve. Os dois do review não se repetem aqui: não achei neles perda de trabalho.

- ci: 6b64779827c99ceccd8a1f92630ac7e2885859eb verde
Run 51600577159: suíte 1 a 10, instalação, verificações longas e as três rodadas de mutação concluídas com sucesso.

## Achados
- A1 (recomendado) hooks/salvar.py:128 · Aninhado com `ignore = all` no `.gitmodules` e sem registro na config da cópia: a troca de commit dele passa a entrar no commit WIP; na base, não entrava. Reproduzido com o hook inteiro. Nada se perde; o commit leva um caminho a mais.

## Sobre o achado
A opção passada ao `git status` vale no lugar do `ignore` do `.gitmodules`. O alcance é estreito e o commit é local. O fragmento do changelog e o PR dizem que o que era salvo segue salvo, o que continua verdade; o que muda é o que passa a ser salvo a mais.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.3676: nenhum passo abre o aninhado | os testes do módulo com a isca armada | aninhado no escopo, fora dele e acima de um caminho | passou |
| E1.3676: o que era salvo segue salvo | `test_trabalho_comum_segue_salvo`, `test_aninhado_novo_no_indice_segue_salvo`, `test_troca_de_commit_do_aninhado_segue_salva`, comparação base e head | mudado, apagado, novo, link | passou |
| E1.3698: sem nada a gravar, sem commit e sem erro | `test_nada_a_gravar_com_aninhado_no_escopo` e `..._fora_do_escopo` | escopo sem diferença | passou |
| E1.3698: erro do git segue sendo erro | `test_conferencia_com_erro_nao_chega_ao_commit`, `test_saida_1_do_add_ou_do_commit_e_erro`, `test_indice_ilegivel_nao_chega_ao_add` | códigos 1, 128 e sinal | passou |

## Uso real: o trabalho continua salvo?
Comparei o `salvar.py` da base (45234fbe7) com o do head em repositórios de brinquedo, com submódulo declarado em `.gitmodules`, chamando as funções do hook na ordem do `principal`. Foram 17 cenários.

| Cenário | Base → head |
|---|---|
| projeto limpo | sem commit nos dois; o head grava a linha do aninhado no `salvar.log` |
| limpo, só o conteúdo do submódulo sujo | sem commit nos dois; a base registrava erro, o head grava a linha |
| arquivo mudado; apagado na pasta; virado link; novo já no índice | igual, salvo |
| arquivo novo fora do índice junto de um mudado | igual: só o mudado entra |
| pasta ignorada junto de um mudado | igual: só o mudado entra |
| submódulo sujo junto de um mudado | commit igual; o head passa a contar 1 arquivo, e não 2 |
| submódulo com commit novo, sozinho ou com arquivo mudado | igual, salvo |
| submódulo apagado; desregistrado com arquivo mudado | igual |
| outros dois cenários de operação feita direto no índice | resultado igual ao da base |
| `ignore = all` com commit novo, com e sem arquivo mudado | difere (A1) |

O arquivo novo fora do índice não era salvo antes e segue não sendo: é a regra do hook (ADR 0003 item 2). As condições para o hook agir (brief, cópia, config permitida, branch) não mudaram; os cenários com submódulo valem para a cópia que passa por elas.

## Vermelho antes do verde
`bin/forge-testes --vermelho 45234fbe7c148a22d4f57503f0fb3c8f0f16cdab --modulos test_salvar_git_neutro`, com a árvore no head da branch (depois do `Revisar-sha`, só pareceres):

```
vermelho: base=45234fbe7c14 head=66f67f133c9c módulos=test_salvar_git_neutro (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-salvar-git-neutro.md, docs/reviews/v049-salvar-git-neutro.md, docs/security/v049-salvar-git-neutro.md, hooks/salvar.py
contagem: não prova (passa na base)=2; prova (API ausente)=1; prova (asserção)=10; prova (exceção)=1
```

Os dois que passam na base são de não regressão (`test_trabalho_comum_segue_salvo` e `test_saida_1_do_add_ou_do_commit_e_erro`), como o PR declara. Nenhum cai no head.

No head, `tests.test_hooks.SalvarAoParar`, `tests.test_salvar_clone_forge_copia` e `tests.test_salvar_git_neutro`: 50 testes, OK.

## Mutantes
`bin/forge-mutante --cobertura --base 45234fbe7c148a22d4f57503f0fb3c8f0f16cdab`: as nove linhas de condição mudadas em `hooks/salvar.py` (140, 142, 149, 155, 162, 167, 169, 186 e 188) saem `coberta`. A rodada é a do CI, nas três listas de `tests/mutantes/v049-salvar-git-neutro*.json`, verdes no head; não a repeti aqui, por ordem do brief.

## Há afrouxamento real?
afrouxamento real: não. Nenhuma recusa nem guarda do hook saiu, e nenhum teste, mutante ou invariante foi removido ou enfraquecido. A1 amplia o que o commit leva num caso estreito, sem retirar proteção.

## Não verificado
Outra versão do git além da 2.53. A suíte inteira e a mutação ficaram no CI.
