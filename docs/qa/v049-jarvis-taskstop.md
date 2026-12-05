---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-taskstop
commit: 5c6180eff9ee35422f91b965733dde361203304c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 TaskStop do Jarvis (PR 1193, E1.274)

Diff testado (4 arquivos): `agents/jarvis.md` (TaskStop na linha `tools:`; a remoção de "detalhe em `fluxo-do-pedido`" no passo 4 e de um trecho no parágrafo da regra do dono, para caber no teto de texto), `skills/trabalho-em-paralelo/ritmo-e-corte.md` (item Encerrar), `tests/config.json` (2 invariantes e 1 motivo `R-TETO`), fragmento do changelog.

CI do head anterior `a67849be` (rodada 1): NÃO verde. `suíte (python 3.12, parte 2/10)` falhou e, por consequência, `bateria`. O teste de tempo `test_hooks.py:4397` está fora da área do diff (nenhum arquivo de hook ou de teste de hook mudou). Por isso este parecer não grava a linha `- ci: <sha40> verde`: o conteúdo está aprovado, o CI do head não. Um head novo trará CI novo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Jarvis tem TaskStop na linha `tools:` | `RegrasInviolaveis.test_trechos_obrigatorios` (regex `\ntools: [^\n]*\bTaskStop\b`) | ferramenta sumir da linha de ferramentas | passou no head; falha sem a ferramenta |
| Frase "nunca o encerre nesse caso" (não encerrar no meio de commit, envio ou junção) | mesmo teste, trecho em `ritmo-e-corte.md` | frase da proteção sumir | passou no head; falha sem a frase |
| Invariante traz regra e porquê | `test_invariante_traz_regra_e_porque_e_o_legado_so_encolhe` (R-TETO) | invariante sem motivo | passou |
| Tamanho de texto não estoura | `test_forge.Orcamento`, `test_jarvis_nucleo`, `test_orcamento_instrucao`, `test_governanca.OrcamentoDeTokens` | teto de caracteres do Jarvis e das skills | passou |

## Cenários e resultado real
- Verde no head (cópia própria, 5 módulos/classes afetados, nada de suíte inteira): `python3 -m unittest tests.test_forge.RegrasInviolaveis tests.test_forge.Orcamento tests.test_orcamento_instrucao tests.test_jarvis_nucleo tests.test_governanca.OrcamentoDeTokens` -> `Ran 67 tests ... OK`, rc=0.
- Vermelho sem a implementação (à mão, cópia descartável com `TaskStop,` tirado de `agents/jarvis.md` e a frase trocada em `ritmo-e-corte.md`; `forge-testes --vermelho` não foi usado porque o teste novo é dado em `tests/config.json`, lido por teste existente): `python3 -m unittest tests.test_forge.RegrasInviolaveis` -> `FAILED (failures=2)`: `agents/jarvis.md` trecho `\ntools: [^\n]*\bTaskStop\b` e `skills/trabalho-em-paralelo/ritmo-e-corte.md` trecho `nunca o encerre nesse caso`. Os dois invariantes caem cada um pela sua causa.
- Mutação: sem código Python no diff; os dois cortes acima fazem o papel dos mutantes.
- Observação não bloqueante: o texto de `jarvis.md` perdeu "detalhe em `fluxo-do-pedido`" no passo 4; nenhum invariante o guarda e a skill continua apontada no passo 1 ("leia `fluxo-do-pedido` e `produto-criterios`").

## Revalidação incremental (E1.274, head 5c6180ef)
Delta a67849be..5c6180ef (forge-check parecer delta): só tests/config.json e changelog.d/v049-jarvis-taskstop.md. A volta E1.276 soma dois invariantes (com motivo R-TETO): a leitura do ritmo-e-corte antes de encerrar tarefa, em agents/jarvis.md, e "não está no meio de commit, envio ou junção", em skills/trabalho-em-paralelo/ritmo-e-corte.md; o motivo do ritmo-e-corte.md ganhou a guarda do TaskStop. Entre 5c6180ef e f63fe2f9 só há o parecer de segurança.
- ci: 5c6180eff9ee35422f91b965733dde361203304c verde
- evidência do CI: check-runs do sha, fora bateria (pareceres), bateria e catraca: suíte 1 a 10/10, python 3.14, teto de pulados, instalação, verificações longas, passos, todos success.
- Verde no head, um módulo por vez (ordem do dono de 04/12): RegrasInviolaveis 3 OK; test_forge.Orcamento 2 OK; test_orcamento_instrucao 11 OK; test_jarvis_nucleo 47 OK; test_governanca.OrcamentoDeTokens 4 OK.
- Vermelho à mão (cópia descartável em TMPDIR): trocar a frase "não está no meio de commit, envio ou junção" no ritmo-e-corte.md derruba RegrasInviolaveis (failures=1, nesse trecho); tirar "encerrar tarefa ou" da leitura do ritmo-e-corte no agents/jarvis.md derruba RegrasInviolaveis (failures=1, nesse trecho). Cada invariante cai pela sua causa; os da rodada 1 seguem no config.
- Mutação: sem código Python no delta; os dois cortes fazem o papel dos mutantes. Nenhum bug novo; a observação da rodada 1 segue não bloqueante.
