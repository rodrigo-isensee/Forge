---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-teste-pasta-neutra
commit: bbac7cc01b1cc28caac522ffe1e210acb629a6e6
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, E900.1339 (PR 2036, teste da pasta neutra)

Classe T: o diff muda só `tests/test_forge_git.py`, uma spec de mutação e o fragmento do changelog. Nenhum código de produção mudou.

afrouxamento real: não. A asserção é a mesma; o valor conferido vem do mesmo `bin/forge_git.py`, numa carga própria com o HOME de quem roda o módulo, e um teste novo cobre a ordem que caía.

- ci: bbac7cc01b1cc28caac522ffe1e210acb629a6e6 verde
Lido no `gh pr checks 2036`: as 10 partes, o teto de pulados, a mutação da spec do diff, a instalação e a catraca passaram; pendentes só `bateria (suíte verde, falta parecer)` e `pareceres`, que esperam este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: a queda some com o conserto | CT-01 | módulo importado antes, com HOME temporário | passou |
| CA-2: passa sozinho, na ordem inversa e com outro HOME | CT-02, CT-03, CT-04 | ordem de carga e HOME | passou |
| CA-3: o teste novo cai com a leitura antiga | CT-05 | leitura do processo no lugar da carga própria | passou |
| CA-4: a pasta neutra fora da temporária segue provada | CT-06 | pasta gravável pelo agente | passou (CI) |

## Cenários e resultado real
- CT-01: os dois módulos num processo, um carregado e rodado por vez (como a parte da suíte no CI), `test_autoria_clone` e depois `test_forge_git`.
  - Base `6405e8434`: `test_pasta_neutra_fora_do_tmpdir_do_agente` caiu (`AssertionError: True is not false`; 24 testes, 1 falha), com `forge_git.PASTA_NEUTRA` debaixo da temporária.
  - Head: 30 e 25 testes, `OK`, com o `forge_git` do processo ainda apontando para a temporária.
  - `python3 -m unittest tests.test_autoria_clone tests.test_forge_git` na base passa (54 testes): os dois módulos são importados antes de qualquer teste, então essa forma não repete a queda.
- CT-02: `python3 -m unittest tests.test_forge_git` no head: 25 testes, `OK`.
- CT-03: ordem inversa (`test_forge_git`, depois `test_autoria_clone`), um por vez: 25 e 30 testes, `OK`.
- CT-04: `HOME=/casa-qa-inexistente python3 -m unittest tests.test_forge_git`: 25 testes, `OK`.
- CT-05: cópia do head fora da árvore, com `NEUTRA_REAL = forge_git.PASTA_NEUTRA`: `OrdemDosModulos.test_pasta_neutra_nao_depende_de_quem_importou_antes` caiu (`AssertionError: 1 != 0`).
- CT-06: mutação. Aqui o `forge-mutante tests/mutantes/v052-teste-pasta-neutra.json` não rodou (semáforo saiu 3, máquina acima do teto). No CI, o job `mutação (specs do diff)` do mesmo sha passou (check-run 163618371925); ele roda o `forge-mutante` com `--base` e reprova mutante sobrevivente ou rodada sem mutante.

## Vermelho antes do verde
`forge-testes --vermelho 6405e843401b0e7b7f8ed76587f17d6d5440ac37 --modulos test_forge_git`:

```
vermelho: base=6405e843401b head=bbac7cc01b1c módulos=test_forge_git (restrito por --modulos)
revertidos à base: changelog.d/v052-teste-pasta-neutra.md
mantidos no HEAD: tests/mutantes/v052-teste-pasta-neutra.json, tests/test_forge_git.py
contagem: não prova (passa na base)=25
nenhum teste prova a mudança.
```

Esperado aqui: o conserto está no próprio módulo de teste, que o comando mantém no HEAD, e rodar um módulo só não repete a ordem. A prova da correção é a queda na base (CT-01) e a da guarda nova é o CT-05.
