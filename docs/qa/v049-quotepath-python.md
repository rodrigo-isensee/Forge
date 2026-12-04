---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-quotepath-python
commit: 4383d34aef99d11b9cf4b213e877281d8457c085
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 quotepath python (E1.155)

- ci: 4383d34aef99d11b9cf4b213e877281d8457c085 verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nome acentuado (.py e .md) chega real ao ruff e ao mypy | `test_python_quotepath.NomeAcentuadoPython.test_nome_acentuado_chega_como_esta_ao_ruff_e_ao_mypy` (core.quotePath=true na config do projeto; `src/ação.py`, `docs/método.md`) | acento fora de ASCII; o `.md` não vai à ferramenta | passou |
| Lista vazia não pula a conferência | `PrePushLocalSoMudados.test_sem_arquivo_mudado_nenhuma_ferramenta_roda` e `test_so_apagou_arquivo_confere_o_projeto_inteiro` (existentes, rodaram no head) | lista vazia, só apagado | passou |
| Nome com aspa ou quebra de linha barra o envio | `ProntoFalhaFechado.test_git_diff_que_falha_barra_sem_rodar_ferramenta` (git falso agora falha também com `-c` antes do subcomando) e prova manual abaixo | aspa, quebra de linha, falha do git | passou |

## Cenários e resultado real
- Diff lido: `stacks/python/pronto.md` só acrescenta `-c core.quotePath=false` a cada `git diff`; os mutantes v048 só acompanham o texto novo.
- Prova manual (repo em `$TMPDIR`, `git -c core.quotePath=false diff --cached --name-only --line-prefix=./ -- "*.py"`): `./"a\"b.py"` e `./"n\nl.py"` seguem entre aspas (a ferramenta não acha o arquivo e barra); `./é.py` sai real.
- Testes rodados à mão (carga abaixo de 8): `python3 -m unittest tests.test_python_quotepath tests.test_prepush_k152.ProntoFalhaFechado tests.test_prepush_k152.PrePushLocalSoMudados`: 8 testes, OK.
- Vermelho antes do verde:
```
vermelho: base=e89da3bc2e2f head=4383d34aef99 módulos=test_python_quotepath (restrito por --modulos)
tests.test_python_quotepath.NomeAcentuadoPython.test_nome_acentuado_chega_como_esta_ao_ruff_e_ao_mypy · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=1
```
- Mutantes (`bin/forge-mutante tests/mutantes/v049-quotepath-python.json`, 3 mutantes, um por lista: ruff check, ruff format e mypy; as demais ocorrências de `-c core.quotePath=false` só leem vazio ou apagado e não decidem nome):
```
M1 · morreu · stacks/python/pronto.md:7
M2 · morreu · stacks/python/pronto.md:7
M3 · morreu · stacks/python/pronto.md:7
```
- CI do head: `gh pr checks 1174` todo verde (suíte 1 a 10 de 10, instalação, pareceres, catraca); `bateria` e `catraca` esperam parecer.
- Acessibilidade: n/a (sem UI).
