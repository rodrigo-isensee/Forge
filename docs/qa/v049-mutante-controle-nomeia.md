---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-controle-nomeia
commit: 1744fb0e664ac7eefcc36c6a0fc774d7a2602063
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v049, o controle vermelho diz quais testes caíram (PR 1911, E1.4322)

- ci: 1744fb0e664ac7eefcc36c6a0fc774d7a2602063 verde

Lido em `gh pr checks 1911` e nos check-runs do sha: os que rodaram saíram `success` (suíte em 10 partes, mutação da spec do diff, catraca); os pulados são os de push na develop.

afrouxamento real: não. Nenhum controle fica mais fraco: todo estado de controle diferente de `ok` segue com saída 2, a lista só entra no texto da linha e a asserção exata de `tests/test_testes_tocados.py` segue por igualdade, com um módulo a mais.

## Plano e critério → teste → resultado
Critérios do brief e da etapa E1.4302. Comparação feita em cópia descartável, com o executor de verdade: a mesma entrada em `bin/forge-mutante` da base e do head, chamando a função que prova cada item da spec.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Controle com 1 teste caído | cenário local | mínimo | passou: um id |
| Controle com 5 caídos | cenário local | teto de quantidade | passou: cinco ids, sem contagem |
| Controle com 6 caídos | cenário local | teto mais um | passou: cinco ids e `(e mais 1)` |
| Muitos caídos (200) | cenário local | volume | passou: cinco ids e `(e mais 195)`, linha de 206 caracteres |
| Erro, subTest, ok e pulado juntos | cenário local | só falha e erro | passou: só os dois caídos |
| Controle reusado, em série e em duas linhas de execução | cenário local | sem rodar de novo | passou: mesma lista, uma rodada do controle |
| Não rodou: classe vazia e `setUpClass` pulado | cenário local | sem falha nem erro | passou: linha sem lista, igual à da base |
| Não rodou: teste ou módulo inexistente, `setUpClass` com erro | cenário local | erro de carga | passou: entram na lista |
| Prazo estourado e processo que morre depois de uma falha | cenário local | sem registro | passou: `sem veredito` sem lista, igual à da base |
| `expectedFailure` e controle verde | cenário local | outros estados | passou: linha igual à da base |
| Id com quebra de linha, ESC, U+2028 e substituto solto | cenário local | uma linha por item | passou: uma linha, caracteres trocados por `?` |
| Veredito e saída não mudam | os 16 cenários acima e abaixo | n/a | passou: mesmo código, mesmas rodadas e a linha da base como prefixo |

## Cenários e resultado real
- Módulo novo no head: `python3 -B -m unittest tests.test_mutante_controle_nomeia`, `Ran 10 tests`, `OK`.
- Comparação base × head, 16 cenários: `TODOS: veredito, codigo, rodadas e prefixo iguais aos da base: True`.
- No erro de carga o nome na lista é o curto que o `unittest` dá (o do teste ou o do módulo). Para teste ausente do commit, o nome inteiro já sai no aviso `teste fora do commit`, que não mudou.
- Quem lê a linha por programa (`scripts/placar-mutacao.py` e `scripts/anotar-motivo.py`) casa o começo dela; o texto novo vem depois. Verificado por leitura.
- Lista de mutantes conferida contra o diff por leitura; a mutação é a do CI. Nada de mutação nem de suíte rodou aqui.

## Vermelho antes do verde
`bin/forge-testes --vermelho 6430cd18101d921b9ab09cd61565849a8c3fcd59 --modulos test_mutante_controle_nomeia` (head `e61e7008`: o revisado mais os pareceres de review e segurança). As primeiras tentativas ficaram na fila de `R-TETO`; a última rodou.

```
vermelho: base=6430cd18101d head=e61e7008c990 módulos=test_mutante_controle_nomeia (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v049-mutante-controle-nomeia.md, docs/reviews/v049-mutante-controle-nomeia.md, docs/security/v049-mutante-controle-nomeia.md
mantidos no HEAD: tests/mutantes/v049-mutante-controle-nomeia.json, tests/test_mutante_controle_nomeia.py, tests/test_testes_tocados.py
tests.test_mutante_controle_nomeia.CaidosDe.test_id_sai_sem_caractere_de_controle · H=ok · B=erro · prova (API ausente)
tests.test_mutante_controle_nomeia.CaidosDe.test_sem_nenhum_caido_a_linha_fica_como_era · H=ok · B=erro · prova (API ausente)
tests.test_mutante_controle_nomeia.CaidosDe.test_so_falha_e_erro_entram_na_ordem_em_que_rodaram · H=ok · B=erro · prova (API ausente)
tests.test_mutante_controle_nomeia.CaidosDe.test_teto_de_largura_guarda_o_fim_do_id · H=ok · B=erro · prova (API ausente)
tests.test_mutante_controle_nomeia.CaidosDe.test_teto_de_quantidade_diz_quantos_ficaram_de_fora · H=ok · B=erro · prova (API ausente)
tests.test_mutante_controle_nomeia.LinhaDoControle.test_controle_reusado_mostra_a_mesma_lista_sem_rodar_de_novo · H=ok · B=falha · prova (asserção)
tests.test_mutante_controle_nomeia.LinhaDoControle.test_controle_verde_nao_traz_a_lista · H=ok · B=ok · não prova (passa na base)
tests.test_mutante_controle_nomeia.LinhaDoControle.test_controle_vermelho_nomeia_os_caidos_e_segue_com_saida_2 · H=ok · B=falha · prova (asserção)
tests.test_mutante_controle_nomeia.LinhaDoControle.test_lista_vem_depois_do_aviso_de_teste_fora_do_commit · H=ok · B=falha · prova (asserção)
tests.test_mutante_controle_nomeia.LinhaDoControle.test_prazo_e_executor_sem_registro_ficam_como_eram · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=2; prova (API ausente)=5; prova (asserção)=3
```

Os dois que passam na base guardam o que não devia mudar.
