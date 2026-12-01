---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-aviso-segredo
commit: c8501e289d93bf2fcacd8400c218a749c5d7d18c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 aviso_segredo (E14.889, PR 1078)

- ci: c8501e289d93bf2fcacd8400c218a749c5d7d18c verde

`gh pr checks 1078` no head: bateria (passos, pareceres, python 3.14, verificações longas), suíte 1/5 a 5/5, catraca, catraca (conferência), instalação, teto de pulados e árvore já provada, todos `pass`. Só `bateria (espera parecer)` está pendente, esperando este parecer.

## Critério → teste → resultado
Obrigação: o hook aviso_segredo (UserPromptSubmit) avisa ao usuário com o tipo e sem o valor, nunca bloqueia, cala fora de projeto e nos falsos positivos, não grava o valor, e custa menos de 100 ms (ADR 0003).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Avisa só por `systemMessage`, tipo sim, valor não | test_chave_github_avisa_com_o_tipo_e_sem_o_valor | saída com um único campo, até 200 caracteres | passou |
| 9 formas de chave avisam | test_corpus_que_avisa | prefixo e tamanho mínimo | passou |
| 8 formas que não avisam (hash, sha256, uuid, prefixo curto, `desk-`, chave pública, prosa) | test_corpus_que_cala, test_hash_de_commit_cala | hexa solto, tamanho logo abaixo do mínimo | passou |
| Outro evento e prompt que não é texto calam | test_outro_evento_cala, test_prompt_que_nao_e_texto_cala_sem_erro, test_prompt_que_nao_e_texto_nao_busca | tipo inválido | passou |
| Fora de projeto do Forge: silêncio | test_fora_de_projeto_do_forge_cala | escopo | passou |
| Erro interno não leva o valor ao erros.log | test_erro_interno_nao_grava_o_valor_no_erros_log | texto do erro suprimido | passou |
| Dois tipos, ordem fixa, sem repetir | test_dois_tipos_saem_na_ordem_sem_repetir | repetição | passou |
| Leitura limitada a 100 000 caracteres | test_chave_depois_do_teto_da_leitura_nao_e_lida | máximo e um além | passou |
| Custo abaixo de 100 ms no teto | test_custo_no_teto_da_leitura_fica_abaixo_de_100_ms | pior caso de quase-chaves | passou |
| Registro no hooks.json | test_hooks (suíte do CI), mutante M11 | entrada presente | passou (CI) |

## Execução local
`python3 -m unittest tests.test_hook_aviso_segredo` deu `Ran 12 tests ... OK`. A suíte inteira, com test_hooks, é a do CI, citada acima.

## Vermelho antes do verde
`bin/forge-testes --vermelho origin/develop --modulos test_hook_aviso_segredo`:
```
vermelho: base=e83f64032cd9 head=c8501e289d93 módulos=test_hook_aviso_segredo (restrito por --modulos)
contagem: prova (API ausente)=6; prova (asserção)=6
```
Os 12 testes caem na base e nenhum cai no head.

## Mutantes declarados
`bin/forge-mutante --cobertura --base e83f64032cd9abe99dbdc84648a92a3b41ecf99a`: as linhas 32, 37, 39, 45 e 49 de hooks/aviso_segredo.py têm mutante declarado; hooks/hooks.json tem o M11. Nenhuma linha de guarda sem mutante.

`bin/forge-mutante tests/mutantes/v048-aviso-segredo.json tests/mutantes/v048-aviso-segredo-2.json --processos 4`:
```
forge-mutante: pedido=v048-aviso-segredo rev=c8501e289d93 spec=028b411cf5fc spec=689a75bb87915f1b
M1 morreu · hooks/aviso_segredo.py:37
M2 morreu · hooks/aviso_segredo.py:37
M3 morreu · hooks/aviso_segredo.py:39
M4 morreu · hooks/aviso_segredo.py:45
M5 morreu · hooks/aviso_segredo.py:31
M6 morreu · hooks/aviso_segredo.py:17
M7 morreu · hooks/aviso_segredo.py:22
M8 morreu · hooks/aviso_segredo.py:32
M9 morreu · hooks/aviso_segredo.py:49
M10 morreu · hooks/aviso_segredo.py:44
M11 morreu · hooks/hooks.json:378
```
11 de 11 mortos, nenhum sobrevivente.

## Acessibilidade
n/a (hook sem interface).
