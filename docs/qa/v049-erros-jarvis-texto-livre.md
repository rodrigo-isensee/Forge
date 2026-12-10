---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-erros-jarvis-texto-livre
commit: 53e0cbeb7293116ae1946e66471ee650327fff09
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 (E1.1098, ERROS-HISTORICO-LIDO-COMO-ERRO, resto do defeito)

- ci: 53e0cbeb7293116ae1946e66471ee650327fff09 verde

Diff testado: `bin/forge_erros.py:27` (alternativa `(?<![-\w'"])ERRO-[A-Z]+: ` na `MARCA_DE_ERRO`), `tests/test_forge_erros.py` (2 testes), `tests/mutantes/v049-erros-jarvis-texto-livre.json` (3 mutantes), fragmento do changelog. Cópia própria, `FORGE_SUITE_PROCS=1`, só o módulo do delta; a suíte inteira ficou no CI (run do head, todos os checks verdes salvo `bateria (espera parecer)`, que espera este parecer).

## Achados
- A1 (recomendado) bin/forge_erros.py:27 · narração com a marca e dois-pontos seguidos de texto (`a marca ERRO-JARVIS: , as outras`) ainda conta como erro, pois a regra não distingue citação de anotação; limite aceito do desenho, sem caso real na pasta de controle.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| marca + `: ` no meio da linha conta | `test_erro_jarvis_com_dois_pontos_no_meio_do_texto_livre_conta` (após vírgula, hora sem `:`, data) | meio da linha | passou; vermelho na base |
| `0 ERRO-JARVIS)` e `ERRO-JARVIS:,` não contam | `test_narracao_que_cita_erro_jarvis_sem_texto_depois_dos_dois_pontos_nao_conta` | narração sem `: `; aspa, letra, hífen colados | passou; guardado por M2 e M3 |
| entre crases não conta | `test_marca_entre_crases_ou_colada_em_hifen_ou_letra_nao_conta` (existente) e sonda própria | crase | passou |
| pasta de controle 336 a 344, nenhuma sai | sonda própria (abaixo) | falso positivo e regressão | passou |

## Cenários e resultado real
- Vermelho: `bin/forge-testes --vermelho origin/develop --modulos test_forge_erros`: `vermelho: base=9fb03eb394eb head=53e0cbeb7293 módulos=test_forge_erros (restrito por --modulos)`; `test_erro_jarvis_com_dois_pontos_no_meio_do_texto_livre_conta · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=55; prova (asserção)=1`. O teste da narração passa na base por natureza (barra o que a alternativa nova poderia pegar a mais); a prova dele é a mutação M2 e M3.
- Módulo: `python3 -m unittest tests.test_forge_erros`: `Ran 56 tests ... OK`.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-erros-jarvis-texto-livre.json`: M1, M2 e M3 `morreu · bin/forge_erros.py:27` (rc=0, sem sobrevivente). A primeira tentativa foi recusada pela carga da máquina (rc=2, nada executado); a segunda rodou com folga, sem contornar a trava.
- Cobertura: `bin/forge-mutante --cobertura --base 9fb03eb3...`: nenhuma condição mudada sem mutante.
- Ataques por sonda (`MARCA_DE_ERRO` com `CITADO`): contam `x, ERRO-JARVIS: t`, `13:08 ERRO-JARVIS: t`; não contam `` `ERRO-JARVIS: x` ``, `-ERRO-JARVIS: x`, `x-ERRO-JARVIS: y`, `_ERRO-JARVIS: y`, `(0 ERRO-JARVIS); 1`, `ERRO-JARVIS - x`, `ERRO-JARVIS:x`, `ERRO-JARVIS:\tx`, `ERRO-JARVIS-x: y`, aspas e letra coladas.
- Pasta de controle real (605 pedidos): chaves base 336, head 344, 8 novas, 0 que saem, 0 pedidos ilegíveis. As 8 novas são anotações reais de ERRO-JARVIS no texto livre (v0456 08:44, v046 14:44, v047 13:08, 05:57 e 22:54, e a mesma linha de 07/11 nos três pedidos versao-037, -038 e -041); nenhum falso positivo.
- Retros: `falta_na_retro` em base e head para as 9 versões com retro (0.48.6 a 0.49.4): nenhuma muda; a retro da 0.49.4 (`0 ERRO-JARVIS)`) segue passando.
- Oráculo: pedido sem oráculo declarado; n/a.
