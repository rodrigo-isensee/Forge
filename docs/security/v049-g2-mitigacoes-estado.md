---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-mitigacoes-estado
commit: 952b4122bbe3d41f3858c9d91163be44dd540fcc
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 G2-MITIGACOES-ESTADO (PR 1222, E1.473)

- ci: 952b4122bbe3d41f3858c9d91163be44dd540fcc verde
- detalhe: `gh run list` da branch: CI, Catraca e Obsoletas com sucesso no 952b4122, no e00642f3 e no 4934eb05 (os dois últimos só trazem os pareceres de review e QA).

Escopo: só documentação, diff `181afe19..952b4122` (seção 10 nova e linha de estado na seção 9 de `docs/security/ameacas/g2-parecer-status.md`, 3 marcadores trocados, fragmento `changelog.d/v049-g2-mitigacoes-estado.md`). Sem código, hook, workflow nem regra tocados.

## Gatilhos
Gatilhos: modelo de ameaças de controle de portão (estado de mitigação do G2, ADR 0019).

## Veredito
Afrouxa: não. Nenhuma mitigação das seções 2, 3 e 9 teve o texto, a severidade ou a lacuna mudados; os 3 marcadores trocados (T9, matriz M9.2 e M9.3) só acrescentam "feita, seção 10". Nenhuma é dada como feita sem estar, e nenhum risco aceito é proposto.

Conferido na `develop` 181afe19 (Base-sha), por mitigação dada como feita:
- M4.1: `bin/forge_pareceres.py:22`, `:87` e `:107` (leitura e gravação com `O_NOFOLLOW`); `tests/test_forge_pareceres.py:436`. O resto [B] continua declarado (seção 8).
- M9.2: #1161 (55810d1c, ancestral da base); `tests/test_conformidade_pareceres.py:397`, `:301`, `:321`, `:432`.
- M9.3: #1170 (4193061f, ancestral); `tests/test_forge_pareceres.py:1048`, `:1058`, `:1065`, `:1480`.
- M18.1: #1202 (32df55bf) e #1205 (9fe4a1a1), ancestrais; `bin/forge_pareceres.py:18` sem `http://`; `tests/test_forge_pareceres.py:298` e `:308`.
- M4.2 (bloqueio do que o hook modela): `hooks/conformidade.py:188`; `tests/test_conformidade_pareceres.py:205`, `:219`, `:366`, `:383`; leitura `tests/test_forge_pareceres.py:443`. Só o aviso (AR-15) fica aberto, e o arquivo é PROTEGIDO (`tests/catraca.py:49`): correto pedir a decisão do dono.
- M10.1: `hooks/conformidade.py:3035` e `:3049`; `tests/test_conformidade_pareceres.py:271` e `:471`. Segue [B], como a linha T10 já dizia.
- M10.2: o fato descrito confere: `bin/forge_pareceres.py:341` e `:348` leem `refs/remotes/origin/develop` quando o `ls-remote` volta vazio, e `.github/pareceres-lista-fechada.json` não existe na base (dormente). Fica aberta, e não dada como feita.

O que segura o G2.2 (10.1) está completo: M10.2 (A2 do #947) e M20.2 (C14, D-1, D-2, #1209 aberto) seguram a virada; M9.2 e M9.3 cumprem a condição da seção 9; M4.2 e os [B] de M4.1 e M10.1 são as lacunas da seção 8, sem risco aceito novo. Nada é explorável hoje: a leitura do status dorme sem a lista fechada.

Os 24 testes de ligação citados rodaram nesta cópia: OK.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Duas notas, sem caminho de ataque: (1) o #1216 foi mesclado depois da base (12:20Z de 05/12); a seção 10 diz "aberto" com a data da conferência, o que é correto para a base, e a ordem "M10.2 depois do #1216" já está satisfeita. (2) M10.2 nasce na seção 10, sem linha própria nas seções 2 e 3; o rastreio vem da M10.1 (falha fechada sem o `ls-remote`), que o texto da T10 já exige.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `git show` da base, `git merge-base --is-ancestor`, `gh run list` e `gh pr view`, os testes de ligação citados. Varreduras de segredo não se aplicam (só texto de modelo, sem credencial).
