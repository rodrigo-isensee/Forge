---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-curinga
commit: 3a7baabc7b219de0bac5c78a247b71bbe42d281b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v049, etapa E1.4287 (PR 1904, curinga que abrevia o forge-abrir-pr)

- ci: 3a7baabc7b219de0bac5c78a247b71bbe42d281b verde

Lido em `gh pr checks 1904`: suíte (10 partes), mutação (lista e 3 specs), instalação, teto de pulados e catraca (conferência) verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

afrouxamento real: não. A condição que leva à conferência só ficou mais larga: a palavra com o nome por extenso segue conferida como antes, e o curinga passa a ser conferido também. A exceção do curinga sozinho vale só dentro do trecho novo. As mudanças nas specs de mutantes acompanham as linhas alteradas, com acréscimo de mutantes.

O texto do PR 1898 ("por caminho, também com curinga") passa a valer para o curinga que abrevia o nome, que era o achado do QA anterior.

## Achados

## Critério → teste → resultado
Em `tests/test_conformidade_abrir_pr_papel.py`, 6 testes, todos verdes no head.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem o papel, o curinga que abrevia o nome é recusado no projeto e na sessão do Forge | `test_projeto_recusa_cada_grafia_de_quem_nao_tem_o_papel` e `test_sessao_do_forge_recusa_cada_grafia_de_quem_nao_tem_o_papel` | `*`, `?`, colchete, interpretador, xargs, `bash -c`, substituição | passou |
| Papel fora da política é recusado | `test_todo_papel_fora_da_politica_e_recusado_nos_dois_modos` | sessão principal, desenvolvimento, QA (nome por extenso) | passou |
| O tech-lead segue abrindo | `test_o_tech_lead_segue_abrindo_nos_dois_modos` | todas as grafias recusadas aos outros | passou |
| Leituras seguem livres | `test_ler_procurar_ou_citar_passa_nos_dois_modos` | busca com curinga, teste do shell, `case`, lista de arquivos | passou |
| A mensagem diz quem pode e o próximo passo | texto esperado nos testes de recusa | `forge-abrir-pr é de tech-lead (papel: <papel>). Corrigir: peça ao tech-lead` | passou |
| Nenhum PR real é aberto | os testes entregam só a linha ao hook | n/a | conferido |

## Cenários e resultado real

Vermelho antes do verde, com `bin/forge-testes --vermelho e5c339df5cda547c5c02604cfbc779aa379dc99b --modulos test_conformidade_abrir_pr_papel`:

```
vermelho: base=e5c339df5cda head=3a7baabc7b21 módulos=test_conformidade_abrir_pr_papel (restrito por --modulos)
revertidos à base: changelog.d/v049-abrir-pr-curinga.md, hooks/conformidade.py
test_ler_procurar_ou_citar_passa_nos_dois_modos · H=ok · B=ok · não prova (passa na base)
test_o_que_roda_sem_comando_ou_sem_arquivo_e_vazio · H=ok · B=ok · não prova (passa na base)
test_o_tech_lead_segue_abrindo_nos_dois_modos · H=ok · B=ok · não prova (passa na base)
test_projeto_recusa_cada_grafia_de_quem_nao_tem_o_papel · H=ok · B=falha · prova (asserção)
test_sessao_do_forge_recusa_cada_grafia_de_quem_nao_tem_o_papel · H=ok · B=falha · prova (asserção)
test_todo_papel_fora_da_politica_e_recusado_nos_dois_modos · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=4; prova (asserção)=2
```

Os quatro que passam na base cobrem o que não devia mudar.

Mutação: não rodada aqui, por ordem do brief; os três jobs de specs do diff passaram no CI do head. `bin/forge-mutante --cobertura --base e5c339df5cda547c5c02604cfbc779aa379dc99b` saiu com 0: as duas condições mudadas têm mutante declarado.

Sonda própria, só com a decisão do hook, sessão principal, nos dois modos, comparando base e head:

- Seguem livres na base e no head: ramo final de `case` com curinga, interrogação ou colchete no corpo, `grep`, `find`, `sed`, teste `[[ ]]`, laço sobre arquivos e `python3` com curinga de outro script.
- Passavam na base e agora são recusadas: o nome abreviado com o curinga no fim, atrás de `env`, em `if`, em heredoc do shell, em crase, em substituição entre aspas e em `eval`.
- Passa nos dois: o nome abreviado sem argumento nenhum. A ferramenta exige o pedido e o título (`bin/forge-abrir-pr`, `argumentos`), então essa linha não abre PR.

A conferência continua com o limite declarado no PR: lê a grafia do comando e não substitui permissão no servidor.
