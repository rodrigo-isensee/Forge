---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-hook-furos-link
commit: 66349a65bfb04d805900835f848709c5ff9a844c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049-hook-furos-link (E1.881, PR 1278, volta 1)

- ci: 66349a65bfb04d805900835f848709c5ff9a844c verde (CI run 47906439030 e Catraca run 47906438844 do head concluídos em success; `gh pr checks 1278` mostra o run 47909173904 do descendente 81491fd5, diff só em docs/security/, tudo verde fora `bateria (espera parecer)`, que espera este parecer)

Revalidação só do delta 1b75dc9b..66349a65 (`forge-check parecer delta`): três fixtures novas e a spec `v048-git-objetos-vazios-2.json`; `hooks/` não muda. A rodada 1 (1b75dc9b, reprovada com A1 e A2) fica como estava; os dois achados foram refeitos.

## Resolução dos achados da rodada 1
- A1 (G20, G21 e G27 da v046 sem fixture que os mate): resolvido. As fixtures `gitcomum-v3-link-simbolico-sufixo-bloqueia` e `gitcomum-v3-link-simbolico-destino-rev-parse-bloqueia` (link simbólico, rc=2) matam G20, G21 (v046-caminho-git-4) e G27 (v046-caminho-git-5); a terceira, `gitcomum-v3-fora-do-git-fisico-bloqueia`, é o par físico do cwd fora do git (rc=2).
- A2 (OV-M10 e OV-M11 sem controle vermelho): resolvido. Os dois passam a `equivalente`; a justificativa confere com o código (hooks/conformidade.py:2351, `generico` é tupla de um item, então `in generico` e `== generico[0]` coincidem) e os testes ligados existem e passam (`test_link_para_objeto_pelo_rev_parse_recusa`, `test_copia_e_link_fora_dos_objetos_seguem_livres`, 25/25 em test_doutor_objetos_vazios).
- G25 da v046-4 (hooks/conformidade.py:2856, `no_git`): sobrevive também na base 6783ca1b, herdado e fora do diff; vai às ideias, não barra (ordem do pedido).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Link simbólico com opção de sufixo a HEAD recusa (guarda da linha 2409) | fixture gitcomum-v3-link-simbolico-sufixo-bloqueia, via test_hook_git_comum | opção do comando | passou; G20 e G21 morrem |
| Link simbólico com destino em HEAD pelo rev-parse recusa (linha 2411) | fixture gitcomum-v3-link-simbolico-destino-rev-parse-bloqueia | destino fora da origem | passou; G27 morre |
| Link físico com cwd fora do git recusa (falha fechada) | fixture gitcomum-v3-fora-do-git-fisico-bloqueia | sem diretório comum, curinga `HEA?` | passou (conta nas 87 `gitcomum-*`, mínimo 72) |
| Mutantes OV-M10 e OV-M11 equivalentes com teste vivo | test_doutor_objetos_vazios | tupla de um item | passou |

## Execução (um por vez, FORGE_SUITE_PROCS=1, cópia própria no head 66349a65)
- `python3 -m unittest tests.test_hook_git_comum`: 1 teste, OK (7 s).
- `python3 -m unittest tests.test_doutor_objetos_vazios`: 25 testes, OK.
- `bin/forge-mutante tests/mutantes/v046-conformidade-caminho-git-4.json` (rc=1 só por G25 herdado): G20 morreu (2409), G21 morreu (2409), G22 morreu (2413), G23 e G24 morreram (2356), G25 sobreviveu (2856), G26 morreu (2351).
- `bin/forge-mutante tests/mutantes/v046-conformidade-caminho-git-5.json` rc=0: G27 a G33 morreram.
- `bin/forge-mutante tests/mutantes/v048-git-objetos-vazios-2.json` rc=0: OV-M9, OV-M12, OV-M13, OV-M14 morreram; OV-M10 e OV-M11 equivalente.
- Vermelho antes do verde: as três fixtures são teste novo de regra; a prova de que caem sem a guarda são os mutantes G20, G21 e G27 morrendo (na rodada 1, sem elas, os três sobreviviam). Nenhum teste de código novo no delta.

Fora do que rodei: suíte inteira, no CI do head.
