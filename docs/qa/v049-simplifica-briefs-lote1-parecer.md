---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-simplifica-briefs-lote1-parecer
commit: 1f6fae5402704d213f962518cdb7ec1978ccd037
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049

## Achados
- A1 (recomendado) skills/checagem-do-brief/por-tema.md:9 · "Revalidação antes da conferência" não faz o `pr --previo` falhar: o G3-ENTREGA-PELO-CI o rebaixa a aviso (rc=0 medido). Trocar nesse caso é inócuo e perde autoria e blob; o texto diz que o PQ antigo não passaria.
- A2 (recomendado) skills/briefs-e-conferencia/envio-de-parecer.md:17 · "linha `ci:` lida na hora" é vaga nos casos sem PR ou com CI pendente: não há `- ci: verde` a gravar. Diga que vale o estado lido (pendente ou sem PR), citado no relatório.

## Critério → teste → resultado
Critérios do pedido (E1.2501): o PQ do parecer tem prova cumprível nos 4 casos e o aprovado segue com `pr --previo`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Caso aprovado segue com `pr --previo` | parecer aprovado com `- ci:` no head, commitado localmente; `forge-check pr v049 --previo --base develop` | n/a | rc=0 |
| Caso reprovado: `pr --previo` não pode passar, `docs` passa | mesmo parecer com `parecer: reprovado` | veredito reprovado | `pr --previo` rc diferente de 0 ("o último parecer não é aprovado"); `docs --base develop` rc=0 |
| Caso CI pendente (e proposta sem PR): aprovado sem linha `ci:` | parecer aprovado sem a linha | linha `ci:` ausente | `pr --previo` recusa ("ci: o parecer aprovado traz a linha"); `docs --base develop` rc=0 |
| Caso revalidação antes da conferência | parecer aprovado, sem entrega conferida no Histórico | conferência ausente | `pr --previo` rc=0 com aviso (A1): a troca é cumprível, mas não necessária |
| Texto protegido segue | `bin/forge-testes tests/test_modelos_projeto.py tests/test_modelos_parecer_avisos_2.py` | frase exigida por teste | 31 testes OK |

Provas medidas em commits locais descartados (nada disso foi enviado) na minha cópia. Proposta em patch sem PR não se mede sem PR: vale o mesmo raciocínio do CI pendente (sem `gh pr checks`, sem linha `ci:`), e a prova `docs` fica cumprível; ver A2.

## Cenários e resultado real
Diff do PR: 2 linhas de skill e 1 fragmento de changelog; nada em `bin/` nem em `tests/catraca.py`. Sem teste novo nem regra de código: vermelho antes do verde e mutantes não se aplicam. CI do head (`gh pr checks 1559`): todos concluídos e verdes fora `bateria (espera parecer)` (pendente, espera o parecer), que o brief exclui.
- ci: 1f6fae5402704d213f962518cdb7ec1978ccd037 verde
