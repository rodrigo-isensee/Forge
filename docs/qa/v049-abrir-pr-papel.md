---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-papel
commit: cd829776e39f47be4c862a6e9cfdbbe69fd6e823
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-28
---
# QA: v049, etapa E1.4259 (PR 1898, papel na chamada do forge-abrir-pr)

- ci: cd829776e39f47be4c862a6e9cfdbbe69fd6e823 verde

Lido em `gh pr checks 1898`: suíte, mutação, instalação e catraca verdes; fora disso só a `bateria`, que espera o parecer.

afrouxamento real: não. O diff só acrescenta linhas (nenhuma recusa saiu). O rótulo pedido pela catraca vem da mudança em arquivo protegido (`hooks/conformidade.py`) e já consta no PR, aplicado pela conta do dono.

## Achados
- A1 (recomendado) hooks/conformidade.py:3180 · curinga que abrevia a palavra abrir no nome do arquivo passa sem o papel (o filtro pelo texto corta antes do casamento, também na linha 4207), embora o curinga conste como coberto. Fica dentro do limite declarado de grafia; vira cartão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem o papel, a chamada é recusada no projeto e na sessão do Forge | `test_projeto_recusa_cada_grafia...` e `test_sessao_do_forge_recusa_cada_grafia...` | nome, caminho, interpretador, lançador, variável, substituição | passou |
| Todo papel fora da política é recusado | `test_todo_papel_fora_da_politica...` | sessão principal, papel de desenvolvimento, QA | passou |
| O tech-lead segue abrindo | `test_o_tech_lead_segue_abrindo_nos_dois_modos` | as mesmas grafias | passou |
| Ler, procurar e citar o nome passa | `test_ler_procurar_ou_citar_passa_nos_dois_modos` | grep, cat, which, command -v, citação | passou |
| A mensagem diz quem pode e o que fazer | texto esperado nos testes de recusa | `é de tech-lead (papel: <papel>). Corrigir: peça ao tech-lead` | passou |
| Nenhum PR real é aberto | os testes entregam só a linha ao hook | n/a | conferido |

## Cenários e resultado real

Vermelho antes do verde, com `bin/forge-testes --vermelho 28756934c2ee1297a40d05eae43ea6ee6d75dcc9 --modulos test_conformidade_abrir_pr_papel`:

```
vermelho: base=28756934c2ee head=cd829776e39f módulos=test_conformidade_abrir_pr_papel (restrito por --modulos)
revertidos à base: changelog.d/v049-abrir-pr-papel.md, hooks/conformidade.py
test_ler_procurar_ou_citar_passa_nos_dois_modos · H=ok · B=ok · não prova (passa na base)
test_o_que_roda_sem_comando_ou_sem_arquivo_e_vazio · H=ok · B=erro · prova (API ausente)
test_o_tech_lead_segue_abrindo_nos_dois_modos · H=ok · B=ok · não prova (passa na base)
test_projeto_recusa_cada_grafia_de_quem_nao_tem_o_papel · H=ok · B=falha · prova (asserção)
test_sessao_do_forge_recusa_cada_grafia_de_quem_nao_tem_o_papel · H=ok · B=falha · prova (asserção)
test_todo_papel_fora_da_politica_e_recusado_nos_dois_modos · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=2; prova (API ausente)=1; prova (asserção)=3
```

Os dois que passam na base são os dos aceitos, como se espera.

Mutação: não rodada aqui, por ordem do brief; os quatro jobs de `tests/mutantes/v049-abrir-pr-papel*.json` passaram no CI do head. `bin/forge-mutante --cobertura --base 28756934c2ee1297a40d05eae43ea6ee6d75dcc9` saiu com 0, todas as condições mudadas com mutante declarado.

Sonda própria, só com a decisão do hook, sessão principal em projeto:

- Passam, como devem: mensagem de commit em heredoc que cita o nome, `test -x`, `find -name`, `git add`, `git diff`, `cat` sob `timeout`, `grep` com pipe, leitura por variável usada como argumento e em laço.
- Recusadas, como devem: programa vindo de variável e `python3 --` antes do arquivo.
- Recusadas por decisão declarada no PR: linha que cita o nome e roda outro programa vindo de variável (`"$EDITOR" docs/a.md; grep -n ...`). É a exceção ao "citar passa"; quem for recusado escreve o programa por extenso ou separa a linha.
- Passam sem o papel: o curinga do A1.
