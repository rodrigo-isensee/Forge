---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-parecer-qa-autor-da-volta
commit: 9db4a429f9792d2f856fb07f45389ece2ce98513
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: v049-entrega-parecer-qa-autor-da-volta (E1.2660, PR 1578)

- ci: 9db4a429f9792d2f856fb07f45389ece2ce98513 verde

`gh pr checks 1578` no head: suíte 1/10 a 10/10, instalação, teto de pulados, mutação das duas specs do diff e as demais baterias concluídas e verdes; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam este parecer e o rótulo. O `catraca (conferência)` do 1.º run falhou no texto do PR ("Como medir"); o run seguinte da mesma conferência passou, e o corpo atual do PR traz a seção preenchida.

afrouxamento real: sim. O rótulo `afrouxa-regra` que a catraca pede por tocar `bin/forge-check` é real: o guarda `veredito_trocado` de `parecer_publicado_na_volta` passa a olhar só do último `parecer conferido` P em diante quando o parecer é o trazido (antes, desde o Base-sha), então a entrega aceita um caso que antes recusava. O afrouxamento é estreito: exige o blob do head igual ao de P, P ancestral, registro de publicação com o sha256 e o contexto do papel, e a troca depois de P segue contando.

## Critério → teste → resultado
O pedido não traz `CA-n` de UX; as obrigações vêm do cartão ENTREGA-PARECER-QA-DO-AUTOR-DA-VOLTA e do brief.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Com o parecer trazido, a janela da troca começa em P (QA autor da volta reprova e aprova o mesmo commit, Jarvis conferiu o aprovado) | `VoltaComPortaoRetomado.test_pr_1561_autor_qa_reprova_e_aprova_o_mesmo_commit_conferido` | troca anterior a P | passou (cai na base: prova por asserção) |
| Sem a linha `parecer conferido`, continua desde o Base-sha | `test_pr_1561_sem_a_linha_conferida_segue_fora` | sem P | passou (guarda de regressão, passa na base) |
| Conferido de outra versão (o reprovado) não traz | `test_pr_1561_conferido_do_reprovado_segue_fora` | blob do head diferente do de P | passou (guarda) |
| Sem registro de publicação do aprovado | `test_pr_1561_sem_registro_do_aprovado_segue_fora` | registro ausente | passou (guarda) |
| Registro de outro papel | `test_pr_1561_registro_de_outro_papel_segue_fora` | contexto errado | passou (guarda) |
| Texto mudado depois da publicação | `test_pr_1561_texto_mudado_depois_da_publicacao_segue_fora` | sha256 diferente | passou (guarda) |
| Troca de veredito depois de P conta | `test_pr_1561_troca_depois_da_conferida_segue_fora` | troca depois de P | passou (guarda; mata o mutante M2) |

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_check_entrega`: 59 testes, OK.
- Vermelho (`bin/forge-testes --vermelho 86a14f290ec32b351b430580d22555d4e192a4bf --modulos tests.test_forge_check_entrega`): `vermelho: base=86a14f290ec3 head=9db4a429f979 módulos=test_forge_check_entrega (restrito por --modulos)`; `contagem: não prova (passa na base)=58; prova (asserção)=1`. O único que prova é o positivo (H=ok, B=falha); os 6 negativos guardam recusas que a base já tinha e que a correção não pode afrouxar, por isso passam na base; nenhum cai no head.
- Mutação (`bin/forge-mutante tests/mutantes/v049-entrega-parecer-qa-autor-da-volta.json`): M1 morreu (bin/forge-check:3759), M2 morreu (bin/forge-check:3759); nenhum sobrevivente. A spec `v049-entrega-volta-pareceres-2.json` (EV13, alinhada à linha nova) passou no CI do head (`mutação (specs do diff)`).
- Cobertura (`bin/forge-mutante --cobertura --base 86a14f29`): a única linha de guarda mudada (bin/forge-check:3759) tem M1, M2 e EV13 declarados; as demais mudanças do diff são docstring e comentário.
- Borda lida no código: `veredito_trocado` com `de=P` ainda inclui a árvore de P entre as versões, então um parecer reprovado do mesmo commit que siga num outro arquivo da pasta até P continua recusando; só a troca já removida antes de P (lida na conferência de P) deixa de contar, como na regra da remoção S4.
- Janela de carga: não há E2E nem medição de velocidade neste pedido; o teste do módulo (67 s) e a mutação rodaram com `load1/nproc 0.00` lido pelo `forge-mutante`, sem teto atingido.

## Achados
- A1 (recomendado) tests/test_forge_check_entrega.py:560 · sem teste do caso "reprovado em outro arquivo ainda presente em P": a árvore de P entra nas versões e recusa; só a leitura do código garante, nenhum mutante guarda
