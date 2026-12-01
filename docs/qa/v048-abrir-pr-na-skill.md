---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-na-skill
commit: 9b4db9fe1fa7b156c5427ea9f97995c0b43d93f2
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 (E14.1007), a skill de briefs aponta o forge-abrir-pr (PR 1094)

Diff contra a develop (`139e8663`): `skills/briefs-e-conferencia/SKILL.md`, `tests/config.json`, `tests/test_forge.py`, fragmento de changelog.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O2-ABRIR-PR-UNICO (skill aponta `forge-abrir-pr`, opções existem no `--help`) | `test_forge.AbrirPrApontadoNaSkill` | trecho ausente da skill; opção citada e não aceita pelo comando; mínimo de 2 opções | passou no head; falha na base |
| Invariante do trecho | `RegrasInviolaveis`, `RegrasComId` | trecho some da skill | passou (6 testes) |
| Mutantes que citam a skill | `bin/forge-mutante tests/mutantes/checagem-do-brief.json` | M5 mexe na skill de briefs | M1 a M5 morreram |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho 139e8663e17ed955b9e8cc41a4e7627e88de3cb7 --modulos test_forge.AbrirPrApontadoNaSkill`: `vermelho: base=139e8663e17e head=085cbf0e0c8e módulos=test_forge.AbrirPrApontadoNaSkill`; revertidos à base: SKILL.md e changelog; `H=ok · B=falha · prova (asserção)`; `contagem: prova (asserção)=1`.
- Mutantes: M1 a M5 morreram; M5 (`skills/briefs-e-conferencia/SKILL.md:12`, a frase da `checagem-do-brief`) segue casando, pois a frase foi mantida no passo 2.
- Nenhuma regra sumiu: o diff da skill reescreve a redação e tira o trecho "Brief editado pede selo novo" do passo 4, mas a regra segue na fonte `docs/regras/R-BRIEF.md:13`; `docs/regras/` sem mudança; em `tests/config.json` só entra um invariante, nenhum sai.
- Suíte inteira: não rodada aqui; vale o CI do mesmo sha.

## Revalidação da volta 1 (head 9b4db9fe, delta desde 085cbf0e)
Delta no domínio do QA: `skills/briefs-e-conferencia/SKILL.md`, `tests/config.json`, `tests/test_forge.py`, fragmento de changelog. O `Provas:` à mão do autor no `forge-check entrega --pronto` não foi usado; tudo abaixo foi rodado por mim no head.
- Classe `AbrirPrApontadoNaSkill` agora com 4 testes: opções citadas no `--help` (mínimo 3), toda opção obrigatória do `usage:` citada na skill (inclui `--titulo`), sonda do review (forma sem `--titulo` sai 2) e sonda da segurança (`pr_criar` só do `tech-lead`, ponteiro fora de "Antes de delegar").
- `python3 -m unittest tests.test_forge.AbrirPrApontadoNaSkill tests.test_forge.RegrasInviolaveis tests.test_forge.RegrasComId`: `Ran 10 tests ... OK`.
- Vermelho: `bin/forge-testes --vermelho 139e8663e17ed955b9e8cc41a4e7627e88de3cb7 --modulos test_forge.AbrirPrApontadoNaSkill`: `vermelho: base=139e8663e17e head=9b4db9fe1fa7`; os 4 testes `H=ok · B=falha · prova (asserção)`; `contagem: prova (asserção)=4`.
- Mutantes: `bin/forge-mutante tests/mutantes/checagem-do-brief.json`: `rev=9b4db9fe1fa7`; M1 a M5 morreram. O diff não muda linha de guarda de código, só texto da skill e teste; sem mutante novo exigido.
- Invariante de `tests/config.json` troca o trecho para a forma com `--titulo` e o `tech-lead`; nenhum item sai.
- Suíte inteira: não rodada aqui; vale o CI do mesmo sha.

- ci: 9b4db9fe1fa7b156c5427ea9f97995c0b43d93f2 verde
