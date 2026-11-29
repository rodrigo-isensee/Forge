---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-modulos-controle
commit: 2981084066abc589914b99b6443700970358eca4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 · MODULOS-DE-CONTROLE-FORA-DA-CATRACA (E14.452)

- ci: 2981084066abc589914b99b6443700970358eca4 verde

Run 46281867101 do head: todos os jobs `success` (suíte 1 a 5, bateria pareceres/passos/verificações longas/python 3.14, instalação, teto de pulados, árvore já provada) ou `skipped` (os de push na develop); Catraca e Obsoletas também verdes. O run seguinte (a1a672b6) é só o parecer de segurança (diff só em docs/security/).

## Achados

## Critério → teste → resultado
O pedido não tem `CA-n` de UX; a obrigação é a regra MODULOS-DE-CONTROLE-FORA-DA-CATRACA (E14.429): `bin/forge_autorizacao.py` e `bin/forge_tamanho.py` pedem rótulo quando mudam.
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| bin/forge_autorizacao.py protegido | `PoliticaDeConformidade.test_modulos_do_resultado_e_da_autorizacao_do_forge_check_sao_protegidos` (subTest 1) | permissão: mudança sem rótulo vira violação `R-CONFORMIDADE` | passou no head, falhou na base |
| bin/forge_tamanho.py protegido | mesmo teste (subTest 2) | idem | passou no head, falhou na base |
| M1 (tira autorizacao de PROTEGIDOS) | mesmo teste | n/a | morreu |
| M2 (tira tamanho de PROTEGIDOS) | mesmo teste | n/a | morreu |
| test_catraca e test_catraca_promocao | suíte no CI | n/a | verdes no run do head |

## Cenários e resultado real
Conferi o diff contra a lista: `tests/catraca.py` muda uma linha de guarda (dois caminhos novos em `PROTEGIDOS`), e a spec tem um mutante por caminho. O `bin/forge-check` não é tocado (fica para a faixa dele, conforme o brief).

Vermelho antes do verde. `bin/forge-testes --vermelho 1e2ac34505f7679905c3bcd92c5c69095bc10f79 --modulos test_catraca`, saída:
```
vermelho: base=1e2ac34505f7 head=2981084066ab módulos=test_catraca (restrito por --modulos)
revertidos à base: changelog.d/v048-catraca-modulos-controle.md, tests/catraca.py
mantidos no HEAD: tests/mutantes/v048-catraca-modulos-controle.json, tests/test_catraca.py
test_catraca · sem veredito (prazo, sinal ou executor sem registro em H,B)
sem veredito: volta ao autor; não vale como vermelho nem como já falhava.
```
H 600,1 s e B 600,0 s: o módulo inteiro estoura o prazo de 600 s, então a ferramenta não deu veredito (limite da ferramenta, não do PR). Substituí pela prova manual do teste novo, no head e com o `tests/catraca.py` da base restaurado na cópia:
- head: `python3 -m unittest tests.test_catraca.PoliticaDeConformidade.test_modulos_do_resultado_e_da_autorizacao_do_forge_check_sao_protegidos` → `Ran 1 test ... OK`.
- base de `tests/catraca.py`: mesmo comando → `AssertionError: False is not true : []`, `FAILED (failures=2)` (os dois subTests caem).

Mutação, `bin/forge-mutante tests/mutantes/v048-catraca-modulos-controle.json`:
```
forge-mutante: pedido=v048-catraca-modulos-controle rev=2981084066ab spec=77c9b33b5bcbc8daca2a4b151af324d29c61d319602ddc7e5c81f8f0a4761eaa
M1 · morreu · tests/catraca.py:50
M2 · morreu · tests/catraca.py:50
```
Cobertura, `bin/forge-mutante --cobertura --base 1e2ac34505f7679905c3bcd92c5c69095bc10f79`: nenhuma condição sem mutante (só a linha `base=… mb=… rev=2981084066ab`).
