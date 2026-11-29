---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-conformidade
commit: 82868c68f774bd8dca26f59ee0c55a1d682dd0d1
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 HOOK-PROPRIA-COPIA (E14.354)

- ci: 82868c68f774bd8dca26f59ee0c55a1d682dd0d1 verde

Run de CI do head 82868c68 concluído com sucesso (suítes 1/5 a 5/5, bateria de passos, pareceres, verificações longas, python 3.14, instalação). A `catraca (espera rótulo)` espera o rótulo do dono (`hooks/conformidade.py` é protegido) e fica fora da conta.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Subagente recusado na raiz da sessão fora de cópia (Write, relativo com `..`) | `propria-copia-raiz-write-bloqueia`, `propria-copia-raiz-relativo-bloqueia` | caminho real | passou |
| Cópia de `wt/` de outro papel recusa (Write, Edit, NotebookEdit) | `propria-copia-alheia-write-bloqueia`, `-edit-`, `-notebook-` | permissão | passou |
| Própria cópia (inclusive numerada) libera | `propria-copia-propria-write-libera`, `propria-copia-propria-numerada-libera` | sufixo `-2` | passou |
| Sessão principal (sem `agent_id`) grava na raiz | `propria-copia-raiz-sessao-principal-libera` | n/a | passou |
| Fora da raiz e saída de `wt/` sem `.git` liberam | `propria-copia-fora-libera`, `propria-copia-saida-sem-git-libera` | pasta sem `.git` | passou |

## Cenários e resultado real
- Vermelho: `bin/forge-testes --vermelho 31ddb406955a --modulos tests.test_conformidade_pareceres` abre com `vermelho: base=31ddb406955a head=82868c68f774 módulos=test_conformidade_pareceres (restrito por --modulos)`; `PropriaCopia.test_fixtures_propria_copia · H=ok · B=falha · prova (asserção)`; contagem: não prova (passa na base)=52; prova (asserção)=1. As 5 recusas falham na base; as 5 liberações seguem liberando.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-faixa-conformidade.json` com `rev=82868c68f774`: M1 (4909), M6 (4910), M2 (4912), M3 (4944), M4 (4946), M5 (4950), todos `morreu`. Sobrevivente: nenhum.
- Cobertura: `bin/forge-mutante --cobertura --base 31ddb406955a`: as condições Python mudadas saem `coberta`; nenhuma sem mutante.
- Corpus de custo: dentro do teto (suítes do CI verdes).
- Limites declarados e aceitos: o Bash fica fora; dois agentes do mesmo papel compartilham a cópia pelo nome.
