---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-prazo-do-git-vizinhos
commit: ab98566db316abffdf5aa7cc39e52ce242c4689b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, prazo do git na raiz do forge-testes e na spec do forge-mutante (E900.772, PR 1950)

Aprovado. Prazo estourado nos dois pontos da entrega sai 2, com uma linha e o motivo, sem rastro de erro; outro erro do git, pasta fora de repositório e o uso normal saem como na base.

- ci: ab98566db316abffdf5aa7cc39e52ce242c4689b verde

`gh pr checks 1950` nesse head: suíte (10 partes), mutação da spec do diff, catraca (conferência), instalação e teto de pulados passam; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

afrouxamento real: nenhum. Os dois casos passam de saída 1 para 2, ambas diferentes de zero. Quem lê esses códigos segue barrando: o pre-push e o CI tratam saída diferente de zero como falha, e `scripts/conferir-reversao.py` lê 2 como sem veredito, nunca como aprovado. Só o prazo ganha tratamento; os outros erros sobem como antes. O tempo limite do git não mudou.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Prazo na raiz (forge-testes) sai 2 com uma linha | `test_prazo_na_raiz_sai_2_com_o_motivo` e cenário real | limite de tempo do git | passou |
| Prazo na leitura da spec (forge-mutante) sai 2 com uma linha | `test_prazo_na_leitura_da_spec_no_commit_sai_2_com_o_motivo` e cenário real | limite de tempo do git | passou |
| Outro erro do git como antes | `test_outro_erro_e_fora_de_repositorio_na_raiz_como_hoje`, `test_outro_erro_na_leitura_da_spec_segue_como_hoje` e cenários | erro que não é prazo | passou |
| Pasta fora de repositório como antes | cenários reais nas duas ferramentas | n/a | passou |
| Uso normal não muda | `test_sem_estouro_igual_a_hoje` (nas duas classes) e cenários | n/a | passou |

## Cenários e resultado real
Repositório e pasta descartáveis. Um `git` falso no PATH afeta só o comando alvo: para o prazo, ele dorme além do limite de 60 s das ferramentas (prazo esperado de verdade, sem injetar a exceção); para outro erro, sai 128. Base é o `bin/` de `4f7a7f42e`.

| Cenário | Base | Head |
|---|---|---|
| forge-testes, prazo na raiz | 1, `fora de um repositório git (git rev-parse: não rodou (TimeoutExpired))` | 2, `forge-testes: git rev-parse: não rodou (TimeoutExpired); sem veredito.` |
| forge-testes, outro erro na raiz | 1, `fora de um repositório git (... saiu com 128)` | igual |
| forge-testes, fora de repositório | 1, mesma mensagem | igual |
| forge-testes `--listar`, uso normal | 0 | 0, mesma primeira linha |
| forge-mutante, prazo na leitura da spec | 1, rastro de 15 linhas com `RuntimeError` | 2, `forge-mutante: git show: não rodou (TimeoutExpired); sem veredito.` |
| forge-mutante, outro erro na leitura da spec | 2, recusa por árvore suja | igual |
| forge-mutante, outro erro na raiz | 2, `fora de um repositório git (... saiu com 128)` | igual |
| forge-mutante, fora de repositório | 2, mesma mensagem | igual |
| forge-mutante, árvore suja com spec diferente | 2, recusa antes de executar | igual |

Outro erro que impede o git de rodar (`OSError`) na leitura da spec segue com o erro cru e saída 1, coberto pelo teste do módulo; é o comportamento anterior.

Observado fora do diff, sem pedido de mudança: no forge-mutante, o prazo ao achar a raiz já saía 2 na base, mas a linha começa por `fora de um repositório git`, com o motivo entre parênteses.

## Teste
`python3 -B -m unittest tests.test_prazo_do_git_sem_veredito` no head: `Ran 13 tests in 28.711s`, `OK`. A suíte inteira é do CI.

Vermelho antes do verde, `bin/forge-testes --vermelho 4f7a7f42e8482faa09fdfb090115f3a3d33d7203 --modulos test_prazo_do_git_sem_veredito`:

```
vermelho: base=4f7a7f42e848 head=ab98566db316 módulos=test_prazo_do_git_sem_veredito (restrito por --modulos)
revertidos à base: bin/forge-mutante, bin/forge-testes, changelog.d/v052-prazo-do-git-vizinhos.md
mantidos no HEAD: tests/mutantes/v052-prazo-do-git-vizinhos.json, tests/test_prazo_do_git_sem_veredito.py
tests.test_prazo_do_git_sem_veredito.ForgeMutante.test_prazo_na_leitura_da_spec_no_commit_sai_2_com_o_motivo · H=ok · B=falha · prova (asserção)
tests.test_prazo_do_git_sem_veredito.ForgeTestes.test_prazo_na_raiz_sai_2_com_o_motivo · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=11; prova (asserção)=2
```

(As 11 linhas que passam na base são os casos de comportamento mantido e os da entrega anterior.)

## Mutação
`tests/mutantes/v052-prazo-do-git-vizinhos.json`: o check `mutação (specs do diff)` do CI passou neste head; não rodei localmente. `bin/forge-mutante --cobertura --base 4f7a7f42e8482faa09fdfb090115f3a3d33d7203` lista as duas linhas de guarda mudadas (`bin/forge-mutante:2117` e `bin/forge-testes:1797`) como cobertas, sem linha descoberta.
