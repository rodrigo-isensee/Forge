---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-abertura-cobertura
commit: 08030e40bf2e2471abb282fb83d3c53a78bd5c2e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 brief-abertura-cobertura (E1.3062, PR 1617)

Escopo: o diff `b9d8ba9a..08030e40`, só texto: um item novo em `skills/checagem-do-brief/por-tema.md`, um em `docs/engineering/brief-checklist.md` e o fragmento `changelog.d/v049-brief-abertura-cobertura.md`. Nenhum código, nenhuma mudança em `tests/config.json`.

- ci: 08030e40bf2e2471abb282fb83d3c53a78bd5c2e verde

## Critério → teste → resultado
| Critério (pedido E1.3056) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| a skill neutra traz o item "Abertura de PR" com `forge-mutante --cobertura --base <Base-sha>` | `tests.test_modelos_projeto` (25 testes) e a leitura do diff | neutralidade: sem "catraca" na skill (`R-NEUTRO`) | passou |
| a parte da catraca fica na lista local do Forge | leitura do diff do `brief-checklist.md`; `python3 tests/catraca.py --modo regras` | formato do item (quando + cartão) | passou, saída vazia |
| as ferramentas citadas existem e fazem o que o texto diz | `bin/forge-mutante --cobertura --base b9d8ba9a` (sem pendência); `--help` lista a opção; `--modo regras` existe em `tests/catraca.py` | n/a | passou |
| fragmento de changelog, sem tocar `CHANGELOG.md` | `git diff --numstat` | versão intocada | passou |

## Cenários e resultado real
- `python3 -m unittest tests.test_modelos_projeto tests.test_forge_mutante.ConferirTodas`: `Ran 25 tests ... OK` e `Ran 12 tests ... OK` (cópia no head 08030e40).
- Vermelho antes do verde e mutação: não se aplicam, pois não há teste novo nem linha de guarda de código mudada (`--cobertura` não lista nada).
- CI do head (`gh pr checks 1617`): suíte 1 a 10, mutação (2 checks), instalação 3.14, `bateria (pareceres|passos|python 3.14|verificações longas|suíte verde, falta parecer)`, `catraca`, `catraca (conferência)` e teto de pulados verdes; só `bateria (espera parecer)` pendente (falta este parecer).

## O afrouxamento é real?
Não. O diff só acrescenta exigência (duas linhas que pedem prova a mais ao autor); nada sai de `invariantes`, de `tests/config.json`, de regra com ID nem de teste. O corpo do PR diz "sem afrouxamento real" e o PR não tem rótulo `afrouxa-regra`, de acordo com o diff.
