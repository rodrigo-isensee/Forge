---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-limpar-corrida
commit: 4572465fc37bd7c46419bdcd4938849593acf77e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 2
data: 2026-12-29
---
# QA: v052, a limpeza do forge-fechar confere de novo antes de apagar (PR 1954)

Aprovado. O que foi escrito na cópia entre a primeira conferência e a segunda (arquivo ou commit) fica no nome dela. Três recomendados, nenhum bloqueante.

- ci: 4572465fc37bd7c46419bdcd4938849593acf77e verde
Lido no `gh pr checks 1954` com o head nesse sha: tudo verde (os pulados são de push na develop), fora o check que esperava o parecer.

afrouxamento real: não. A conferência antiga continua igual e roda uma segunda vez, já fora do nome, antes do `rm`; a falha em mover a cópia a deixa; o `.lixo/` sai da faxina. As specs de mutantes antigas só acompanham as linhas movidas (uma ganhou um teste) e a asserção mudada em `tests/test_forge_fechar.py` segue exigindo o comando com o caminho da sobra.

## Achados
- A1 (recomendado) bin/forge-fechar:1177 · TERM ou INT durante a segunda conferência sai 143 ou 130 sem dizer que a cópia ficou no .lixo; repetir o --limpar sai 0 com clone=nenhum. O trabalho fica lá e o varrer --apagar o devolve ao nome.
- A2 (recomendado) bin/forge-fechar:1179 · Quem está com o diretório corrente dentro da cópia e escreve depois da segunda conferência perde o arquivo, com código 0. O limite não está dito no texto da entrega.
- A3 (recomendado) bin/forge-fechar:1172 · Sem permissão para mover a cópia, o aviso manda conferir o .lixo, mesmo quando o problema é a própria cópia, e em seguida diz que o clone limpo tem trabalho fora da origem.

## Critério → teste → resultado
| Critério (E900.805) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cópia limpa sai | CT-01 | caminho feliz | passou |
| Arquivo novo durante a remoção | CT-02, CT-03, CT-04 | antes e depois da segunda conferência | passou; limite em A2 |
| Commit novo durante a remoção | CT-05 | HEAD mudado na janela | passou |
| Clone sem commit | CT-06 | HEAD sem commit | passou |
| Interrupção no meio | CT-07, CT-08 | antes e durante o `rm` | passou sem perda; mensagem em A1 |
| Pasta sem escrita | CT-09, CT-10 | pasta das cópias, `.lixo/`, a cópia, subpasta | passou; mensagem em A3 |
| Com a develop junta | CT-11 | versão nova do `forge-copia` | passou |

## Cenários e resultado real
Ensaio em pastas descartáveis, com o git, o find e o gh falsos dos testes vizinhos. Os casos de permissão rodaram com `setpriv`, sem a capacidade de ignorar permissões do usuário root.

| CT | Caso | Código | Mensagem | Onde ficou o trabalho |
|---|---|---|---|---|
| 01 | cópia limpa | 0 | `registro: apaguei o clone` | nada a guardar; `.lixo/` vazio |
| 02 | arquivo novo logo após a primeira conferência | 3 | `mudou entre a conferência e a remoção` | no nome da cópia |
| 03 | arquivo novo durante o `rm`, pelo caminho original | 0 | `apaguei o clone` | pasta nova no nome, com o arquivo |
| 04 | arquivo novo durante o `rm`, por quem está dentro da cópia | 0 | `apaguei o clone` | perdido (A2) |
| 05 | commit novo na janela | 3 | `mudou entre a conferência e a remoção` | commit no HEAD da cópia, no nome |
| 06 | clone sem commit, com e sem arquivos no índice | 3 | `tem trabalho fora da origem` | no nome |
| 07 | TERM e INT na segunda conferência | 143 e 130 | só `fim: código` | em `.lixo/<nome>-<época>`; o `varrer --apagar` devolveu |
| 08 | TERM e KILL durante o `rm` | 143 e -9 | só `fim:` no TERM | sobra `-ok`, já conferida; o `varrer --apagar` terminou |
| 09 | pasta das cópias, `.lixo/` ou a própria cópia sem escrita | 3 | `não levei ... ao .lixo` | cópia inteira no nome |
| 10 | subpasta do `.git` sem escrita | 3 | `não consegui apagar ...; a sobra, já conferida`, com o `rm -rf` dela | sobra `-ok` no `.lixo/` |

CT-11, com a develop `452dacc90991d94bc382e593d6355266ce1d77e5` junta só localmente (`git merge-tree`, árvore `d8ab675f272a708192b1d49bd09d7cb8d02cb711`, sem conflito, extraída em pasta temporária): CT-02, CT-05 e TERM do CT-07 repetidos com os mesmos códigos e lugares, e o `varrer --apagar` da develop devolveu a cópia; `tests/test_fechar_limpar_corrida.py` com 7 testes, OK. O `forge-fechar` não pega a trava da limpeza; o caso do `varrer --apagar` ao mesmo tempo está nesses 7.

## Testes e prova
- `tests/test_fechar_limpar_corrida.py`: 7 testes, OK. `tests/test_forge_fechar.py`: 73 testes, OK.
- Mutação: a do CI, as 8 specs do diff verdes no head. `bin/forge-mutante --cobertura --base ec310651ee0971145502711511a7781c49158944`: as linhas de condição têm mutante; as três `texto sem mutante` são duas declarações `local` e a linha do comando de pendência.
- Vermelho antes do verde (`bin/forge-testes --vermelho`):

```
vermelho: base=ec310651ee09 head=4572465fc37b módulos=test_fechar_limpar_corrida (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-limpar-corrida.md
test_clone_mudado_na_janela_fica_e_o_intocado_sai · H=ok · B=falha · prova (asserção)
test_faxina_nao_toma_o_lixo_velho_por_solta · H=ok · B=falha · prova (asserção)
test_leitura_da_origin_que_falha_depois_de_imprimir_nao_solta · H=ok · B=ok · não prova (passa na base)
test_lixo_que_e_link_nada_sai · H=ok · B=falha · prova (asserção)
test_morta_no_lixo_o_varrer_devolve_a_nao_conferida_e_termina_a_conferida · H=ok · B=falha · prova (asserção)
test_solta_mudada_na_janela_fica_e_o_nome_tomado_nao_e_sobrescrito · H=ok · B=falha · prova (asserção)
test_varrer_ao_mesmo_tempo_devolve_a_copia_e_o_aviso_diz_onde · H=ok · B=erro · prova (exceção)
contagem: não prova (passa na base)=1; prova (asserção)=5; prova (exceção)=1
```

O teste que passa na base guarda um comportamento que já existia (está na spec de mutantes da leitura da origin).
