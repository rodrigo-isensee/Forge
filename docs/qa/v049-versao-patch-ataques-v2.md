---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-patch-ataques-v2
commit: 424b7498ade3d0753d3556e9a8494090ee53a65b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049-versao-patch-ataques-v2 (E1.3247)

- ci: 424b7498ade3d0753d3556e9a8494090ee53a65b verde
`gh pr checks 1643` no head: suíte 1 a 10, passos, pareceres, python 3.14, instalação, teto de pulados, mutação (lista e specs do diff), catraca (conferência), árvore provada: pass. Pendente só `bateria (espera parecer)`, que espera este parecer.

## Escopo
Diff da entrega (2 arquivos, só documento): `docs/security/ameacas/v049-versao-patch-v2.md` (lista v2 de ataques, V1.1a a V1.3e, mutantes a pedir, D1 a D5) e o fragmento de changelog. Não há código de produção: o "código do PR-1" ainda não existe. A conferência pedida (cada ataque dá um caso de teste verificável) foi feita em dois eixos: (1) cada linha tem sonda, esperado, legítimo, teste e corte, e o teste aponta um módulo que existe (`tests/test_doutor.py`, `tests/test_ci_workflow.py`); (2) as âncoras `arquivo:linha` da lista batem com a `develop` 5ab147a0f.

## Âncoras conferidas na cópia (head 424b7498a)
`bin/forge-changelog:41-61` (`ler_fragmento`), `bin/forge_versoes.py:31` (`versao_de`), `hooks/doutor.py:30-31` e `:121-126`, `templates/projeto/.claude/settings.json:38-43` (`denyWrite`), `bin/forge-check:13549-13550` e `:13532-13533`, `hooks/parecer.py:891`, `hooks/_comum.py:2520, 2579, 2699, 2755-2757`, `hooks/conformidade.json:39`, `.github/workflows/release.yml:66, 73`: todas existem onde a lista diz (deslocamento de no máximo 1 linha em `release.yml:65-66`, que é a 66).

## Sondas reproduzidas
- V1.1a: `ler_fragmento("### Adicionado\n- item\n  Guarda: não\n")` devolve `{'Adicionado': ['- item\n  Guarda: não']}` e `- Guarda: não` também passa: o furo existe hoje, e o teste pedido (rc ≠ 0) cairia sem o PR-1c.
- V1.1b: `versao_de('v0.50.02')` devolve `(0, 50, 2)` (zero à esquerda aceito), logo a comparação por texto idêntico é de fato necessária.
- Não reproduzidas por mim: S1 a S5 e V1.2/V1.3 (dependem de projeto sintético e hook; ficam como evidência do autor). O desenho (`desenho-versao-patch-2012.md`), a base `staging/seg-versao-nao-trava/ataques.md` e `docs/pedidos/v049.md:472` estão na pasta de controle, fora desta cópia: a coerência com eles não foi conferida.

## Critério → teste → resultado
O pedido não traz `CA-n` para este documento; a obrigação é "cada ataque vira caso verificável".
| Ataque | Teste previsto | Fronteira protegida | Resultado |
|---|---|---|---|
| V1.1a | `test_ci_workflow` (passo com `gh` fingido, 5 formas) e `forge-changelog` rc ≠ 0 | posição fixa, espaço, acento, indentação | verificável; sonda reproduzida |
| V1.1b | `test_doutor`, tabela de nomes | zero à esquerda, sufixo, `^{}`, cauda | verificável; sonda reproduzida |
| V1.1c, V1.1d, V1.1e, V1.1f | `test_doutor` | sha igual, `(atual, ultima]`, `ultima` sem marca, cache velho | verificável |
| V1.1g | `test_ci_workflow` com versão hostil | validação da versão, `POST` sem força | verificável |
| V1.1h, V1.2g | sem teste (permissão do GitHub; cartão) | n/a | declarado, fora do teste |
| V1.1i | teste do PR-1e, condicionado ao dono | Z-1 com marca | verificável após D5 |
| V1.2a a V1.2f | `test_doutor` e teste do PR-1e/modelo | link, 0 byte, 4 KiB, trava, relógio | verificável |
| V1.3a a V1.3e | `test_doutor` e teste do PR-1e | relógio do sistema, datas fora da forma, gravação única | verificável |

## Cenários e resultado real
- `forge-check docs --base develop` e `forge-check pr v049 --previo --base develop`: ver Provas no relatório (rodados depois do commit do parecer).
- Vermelho antes do verde e mutação: n/a neste head (nenhum código nem teste no diff); a lista dá os mutantes a pedir por PR.
- E2E, acessibilidade, janela de carga: n/a (documento).

## Achados
- A1 (recomendado) docs/security/ameacas/v049-versao-patch-v2.md:53 · A seção "Mutantes a pedir" não cobre V1.2f (sinal por variável), V1.2e-b (apagar `abertura` ao falhar a gravação), V1.3d (fuso) nem V1.1i. Peça um mutante por ataque com corte, senão o teste do PR-1 pode passar sem prová-los.
- A2 (recomendado) docs/security/ameacas/v049-versao-patch-v2.md:3 · A lista cita o desenho `desenho-versao-patch-2012.md` e a base `staging/seg-versao-nao-trava/ataques.md`, que não estão na árvore da branch. Quem escreve os testes do PR-1 precisa deles no repositório ou os trechos usados copiados, para o teste ser verificável.
