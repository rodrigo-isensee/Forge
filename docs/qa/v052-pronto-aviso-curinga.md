---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-pronto-aviso-curinga
commit: 11b283f808e788365edde4fe4b117de1309b0466
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-01
---
# QA: v052, aviso do curinga no pronto rápido (PR 2077, E900.1610)

Aprovado. Quem põe o comando próprio em outra linha, no fim do `.githooks/pre-push.local` ou logo depois da linha `rapido`, fica com a conferência funcionando nas stacks `python` e `node-react`: defeito reprova e árvore certa passa. O aviso não diz em qual linha, e há posições em que o defeito passa (A1, recomendado).

Afrouxamento real: não. O diff muda só texto e o fragmento do changelog; as linhas `Pronto rápido` e `Comando sugerido` das duas stacks são iguais às da base.

- ci: 11b283f808e788365edde4fe4b117de1309b0466 verde

Lido em `gh pr checks`, com o head do PR no mesmo sha: 24 aprovados, 5 pulados e 2 pendentes, que são `bateria (espera parecer)` e `pareceres` (faltam os pareceres de QA e de segurança).

## Achados
- A1 (recomendado) stacks/python/pronto.md:11 · o aviso não diz onde pôr a linha (igual no node-react): antes de set -euo pipefail o defeito passa; no fim do arquivo não roda sem arquivo de detecção. Dizer: logo depois da linha rapido.

## Plano
Entrega só de texto: não há teste novo, vermelho antes do verde nem mutante (nenhuma linha de guarda muda). O teste é seguir o aviso com ferramentas falsas e conferir que o comando entregue não mudou. Acessibilidade e permissões: não se aplicam.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 quem segue o aviso fica com a conferência funcionando | S1, S2 | defeito e árvore certa | passou, com a ressalva do A1 |
| CA-2 o risco descrito existe na linha `rapido` | S3 | laço com curinga juntado | passou |
| CA-3 comando entregue igual ao da base | `cmp` das linhas de comando nas 2 stacks | n/a | passou |
| CA-4 o texto não promete mais que os testes | busca nos testes do pronto rápido por aspa, barra invertida e tabulação | nome citado pelo git | passou: sem teste, como o texto diz |

## Sondas
- S1 · laço sobre scripts com um script quebrado, no fim ou logo depois da linha rapido, 2 stacks · espera: reprova · obtido: rc 2 nos dois lugares; com os scripts certos, rc 0
- S2 · dois comandos próprios em linhas separadas, o primeiro falha, no fim ou depois da linha rapido · espera: reprova · obtido: rc 2
- S3 · laço com guarda de arquivo inexistente juntado à linha rapido, script quebrado · espera: passa sem conferir · obtido: rc 0; sem a guarda, rc 1 (falha à vista)
- S4 · comando próprio antes de set -euo pipefail, script quebrado · espera: reprova · obtido: rc 0, o defeito passa (A1)
- S5 · projeto sem arquivo de detecção, comando próprio no fim do arquivo · espera: reprova · obtido: rc 0, não roda; logo depois da linha rapido, rc 2

## Cenários e resultado real
- Sondas: o `pre-push.local` foi montado a partir do modelo com o comando de cada `pronto.md` e executado direto, sem passar pelo pre-push. S5 não é regressão: juntado à linha `rapido`, o comando também não rodava sem arquivo de detecção.
- `python3 -m unittest -q` em `test_stack_python`, `test_comando_pronto`, `test_stacks_entrega`, `test_stack_prereq_sistema`, `test_brief_prova_possivel`, `test_dependabot_modelo` e `test_modelos_projeto`: 97 testes, OK.
- `python3 -m unittest -q tests.test_forge -k Stack -k pronto -k Neutralidade`: 24 testes, OK.

## Não verificado
As ferramentas reais das stacks não rodaram. A suíte inteira não rodou à mão (vale o CI do head).
