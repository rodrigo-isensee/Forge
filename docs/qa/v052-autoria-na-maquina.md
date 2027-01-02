---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-autoria-na-maquina
commit: 1bc7484413ab36684a9ef65377d938a0525a5d9a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, PR 2089 (registro de autoria na pasta da máquina)

## Rodada 2: E900.1777, delta 3995e39678..1bc7484413, aprovado

Os três bloqueantes da volta estão resolvidos e não há achado novo. O CI do head está verde fora `catraca`, `bateria` e `bateria (pareceres)`, que esperam o rótulo do dono ou o parecer.

- ci: 1bc7484413ab36684a9ef65377d938a0525a5d9a verde

## Bloqueantes anteriores

| Item | Situação | Prova |
|---|---|---|
| A1: o teste de origin aceitava um registro só | resolvido | `tests/test_origin_com_e_sem_git.py` aceita só os dois arquivos certos, exige na máquina o mesmo número da pasta de controle e no máximo 1 em cada; suíte 10/10 do CI verde |
| A2: seleção de testes do `bin/forge-testes` | resolvido | `test_autoria_maquina` entrou na lista; `test_todo_arquivo_lido_por_um_modulo_roda_esse_modulo` OK localmente e parte 2/10 do CI verde |
| Prazo do hook vencido antes do registro (A3 do review, terceiro bloqueante da volta) | resolvido | `test_prazo_vencido_antes_de_gravar_recusa_com_a_causa` (hook em subprocesso, prazo de produção, `git` lento) e `test_prazo_vencido_em_cada_passo_antes_de_gravar`: verdes no head e vermelhos em 3995e39678 por asserção |
| A3 da rodada 1 (recomendado): vermelho contra a base sem veredito | nada a mudar no PR | não remedido contra a base; o vermelho deste delta teve veredito |

## Sondas

- S7 · trava da máquina ocupada, hook em subprocesso com o prazo de produção, parecer reprovado · espera: grava nos dois registros a tempo · obtido: rc=0 em 1,2 s, 2 registros em cada; o texto aprovado anterior não publica
- S8 · as duas travas ocupadas, mesmo hook · espera: registro na máquina a tempo · obtido: rc=0 em 3,0 s, reprovado na máquina e não no arquivo antigo; o texto aprovado anterior não publica

## Critério → teste → resultado (delta)

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| um registro em cada lugar, no máximo | `OriginComESemGit` (4 testes) | pasta de controle e máquina | passou |
| módulo novo roda quando o hook muda | `test_todo_arquivo_lido_por_um_modulo_roda_esse_modulo` | lista do `bin/forge-testes` | passou |
| prazo vencido recusa com a causa | os dois testes de prazo; `test_so_o_parecer_que_existe_entra_no_registro` | cada passo antes de gravar; caminho que não é parecer | passou |
| trava ocupada é esperada por 1 s e o registro sai | `test_trava_presa_nao_impede_o_registro`, `test_trava_da_maquina_presa_nao_impede_o_registro`, `test_a_gravacao_espera_a_trava`; S7, S8 | espera vencida, trava solta a tempo | passou |
| escrita única e inteira | `test_gravacoes_ao_mesmo_tempo_sem_a_trava_ficam_inteiras`, `test_escrita_pela_metade_nao_vale_nem_estraga_a_seguinte` | 8 gravadores, escrita cortada no meio da linha | passou |

Testes locais dos quatro módulos do item (`test_autoria_maquina`, `test_autoria_na_maquina`, `test_origin_com_e_sem_git`, `test_autoria_clone`): 83, OK.

## Delta lido

Seis commits, 12 arquivos, todos ligados à volta; nenhuma mudança que ela não pediu. Nas specs antigas, os dois mutantes editados (`v0481-g2-autoria` M5 e `v052-autoria-modulo` M5) só acompanham o trecho que mudou de forma. Em `tests/test_autoria_na_maquina.py` e `tests/test_autoria_maquina.py`, os testes de espera passaram a fixar a espera da trava em 30 s para continuar alcançando o prazo; em produção a trava ocupada grava em vez de recusar, como diz `docs/hooks.md`.

A edição guardada no stash da cópia do autor não faz falta: o vigia próprio do arquivo antigo, `gravar_no_antigo`, a leitura estrita em UTF-8 e o não repetir depois da primeira falha estão no head; a redação da mensagem é a que difere.

Merge simulado com `origin/develop` em 300d911c7: sem conflito.

## Afrouxamento

A `catraca` do head aponta 5 reprovações e só elas: os testes `test_autoria_clone_parecer_nao_utf8_nao_grava` e `test_nenhum_outro_arquivo_usa_o_modulo`, e os arquivos protegidos `bin/forge-check`, `hooks/_autoria.py` e `hooks/conformidade.py`. `hooks/_autoria.py` é o que entrou desde a rodada 1. Ela também pede conferir no parecer os três testes de `test_origin_com_e_sem_git.py` com valor esperado trocado, sem barrar. O job `catraca (conferência)` falha pelas mesmas reprovações.

- afrouxamento real: não. Motivo: os dois testes trocados seguem como na rodada 1; o de origin passa a aceitar o segundo registro só no arquivo da máquina daquela base, e continua limitando a um por lugar; nenhuma recusa que a base fazia saiu.

## CI e mutação

`gh pr checks 2089` em 1bc7484413: suíte 10/10, os 12 jobs de mutação, instalação, passos, verificações longas, python 3.14, teto de pulados, `parecer-review` e `parecer-seguranca` verdes.

Pelos registros dos 12 jobs (sem rodada local): 95 mutantes declarados, 95 `morreu`, nenhum sobrevivente e nenhum sem veredito. `bin/forge-mutante --cobertura` local, que só lista as condições: rc=0 contra aafe24463c e contra 3995e39678, condições Python mudadas `coberta`.

## Vermelho antes do verde

`bin/forge-testes --vermelho 3995e39678f4f9062dc70c9a371877c7ae768e9e --modulos test_autoria_maquina,test_autoria_na_maquina,test_origin_com_e_sem_git --prazo 600`, rc=0 (linhas dos testes novos, mais cabeçalho e contagem):

```
vermelho: base=3995e39678f4 head=1bc7484413ab módulos=test_autoria_maquina,test_autoria_na_maquina,test_origin_com_e_sem_git (restrito por --modulos)
tests.test_autoria_maquina.Autoria.test_escrita_pela_metade_nao_vale_nem_estraga_a_seguinte · H=ok · B=falha · prova (asserção)
tests.test_autoria_maquina.Autoria.test_gravacoes_ao_mesmo_tempo_sem_a_trava_ficam_inteiras · H=ok · B=erro · prova (API ausente)
tests.test_autoria_maquina.Autoria.test_trava_presa_nao_impede_o_registro · H=ok · B=erro · prova (API ausente)
tests.test_autoria_na_maquina.AutoriaNaMaquina.test_prazo_vencido_antes_de_gravar_recusa_com_a_causa · H=ok · B=falha · prova (asserção)
tests.test_autoria_na_maquina.AutoriaNaMaquina.test_prazo_vencido_em_cada_passo_antes_de_gravar · H=ok · B=falha · prova (asserção)
tests.test_autoria_na_maquina.AutoriaNaMaquina.test_so_o_parecer_que_existe_entra_no_registro · H=ok · B=ok · não prova (passa na base)
tests.test_autoria_na_maquina.AutoriaNaMaquina.test_trava_da_maquina_presa_nao_impede_o_registro · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=41; prova (API ausente)=8; prova (asserção)=4
```

`test_so_o_parecer_que_existe_entra_no_registro` passa na base: prende comportamento que já existia, para os mutantes ANM-M49 e ANM-M50.

## Rodada 1: E900.1703, head 3995e39678, reprovado

Reprovado: a suíte do CI no head está vermelha em duas partes (10 e 2). O comportamento pedido passou nas sondas.

### Rodada 1: achados

- A1 (bloqueante) tests/test_origin_com_e_sem_git.py:31 · CI, parte 10/10: 8 falhas, "2 not less than or equal to 1". O auxiliar `gravados_em_algum_lugar` passou a contar o registro da máquina e este módulo, que o herda, não acompanhou.
- A2 (bloqueante) tests/test_autoria_maquina.py:244 · CI, parte 2/10: `test_todo_arquivo_lido_por_um_modulo_roda_esse_modulo` falha: o teste novo lê `hooks/conformidade.py` e a seleção de testes afetados por esse arquivo não roda `test_autoria_maquina`.
- A3 (recomendado) tests/test_autoria_na_maquina.py:166 · `forge-testes --vermelho` fica sem veredito: contra a produção da base o módulo passa de 1200 s (provável espera no FIFO do hook em subprocesso). O vermelho foi tirado por teste, à mão.

### Rodada 1: sondas

- S1 · gravação pelo Write e publicação, clone da área e cópia principal · espera: publica · obtido: publica (módulo novo, 21 testes verdes)
- S2 · arquivo da máquina aberto, com lixo, ou trocado por pasta ou FIFO · espera: recusa com a correção · obtido: rc=1, nada publicado, correção na mensagem; com o registro reposto, publica
- S3 · trava da máquina presa, hook em subprocesso com o prazo de produção · espera: rc=2 antes de 10 s · obtido: rc=2 em 3,1 s, com causa e correção
- S4 · aprovado antigo de volta ao disco depois dessa falha · espera: recusa · obtido: rc=1, nada publicado
- S5 · as duas travas presas, hook em subprocesso · espera: rc=2 antes de 10 s · obtido: rc=2 em 3,5 s, com a causa
- S6 · linha partida no arquivo da máquina, depois um reprovado, e o aprovado antigo de volta · espera: recusa · obtido: rc=1; regravado pelo hook, publica

### Rodada 1: critério → teste → resultado

Sem especificação com `CA-n`: os critérios são as obrigações do brief. Módulo novo: `tests/test_autoria_na_maquina.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| gravação pelo caminho normal publica | `test_cada_papel_publica_o_parecer_que_gravou`, `test_o_hook_grava_nos_dois_registros_a_mesma_linha`; S1 | 4 papéis, 2 lugares | passou |
| falha na máquina recusa com causa e correção | `test_a_pasta_da_maquina_recusada_recusa_com_a_causa`, `test_trava_da_maquina_presa_recusa_no_prazo`; S3, S5 | pasta aberta, trava presa | passou |
| reprovado novo não deixa publicar o aprovado antigo | `test_falha_na_maquina_nao_traz_de_volta_o_aprovado`, `test_falha_no_arquivo_antigo_nao_perde_o_reprovado`, `test_reprovado_com_byte_invalido_supera_o_aprovado`; S4, S6 | falha de cada lado, texto ilegível | passou |
| registro ilegível recusa | `test_arquivo_antigo_que_nao_se_le_recusa`, `test_sem_a_pasta_da_maquina_recusa`; S2 | arquivo antigo e da máquina | passou |
| parecer anterior à troca recusado e, regravado, publica | `test_parecer_em_curso_na_troca_diz_a_correcao_e_publica_regravado` | registro só no arquivo antigo | passou |
| suíte do CI no head verde | `gh pr checks 2089` | suíte inteira | não passou (A1, A2) |

### Rodada 1: afrouxamento nos dois testes trocados

- `test_nenhum_outro_arquivo_usa_o_modulo`, hoje `test_so_o_hook_grava_e_so_o_forge_check_le`: nos demais arquivos de `hooks/` e `bin/` qualquer menção ao módulo segue reprovando, e a contagem por pasta é nova. Nos dois arquivos autorizados só a forma `_autoria.<nome>` é vista; importação por nome ou apelido passaria.
- `test_autoria_clone_parecer_nao_utf8_nao_grava`, hoje `test_autoria_clone_parecer_nao_utf8_registra_sem_texto`: o registro sem texto não casa com hash nenhum e supera o aprovado anterior; `test_aprovado_com_byte_invalido_nao_publica` confere que não publica. Deixa de conferir que nada é gravado, que é o comportamento trocado.
- afrouxamento real: não. Motivo: o antigo `test_nenhum_outro_arquivo_usa_o_modulo` proibia o primeiro uso e previa ser trocado pelo teste do uso, e o controle dos demais arquivos não mudou.
- afrouxamento real: não. Motivo: o antigo `test_autoria_clone_parecer_nao_utf8_nao_grava` trocava "nada gravado" por proteção mais forte, pois antes o aprovado anterior seguia como último registro.

A correção de A1 mexe em asserção existente: deve continuar reprovando `autoria.jsonl` gravado fora da pasta de controle.

### Rodada 1: CI no head

`gh pr checks 2089` em 3995e39678: suíte com as partes 1, 3 a 9 verdes e as partes 2 e 10 vermelhas; mutação (lista e 8 specs), instalação, passos, verificações longas e python 3.14 verdes. `catraca` vermelha com 4 reprovações e só elas: os dois testes trocados, `bin/forge-check` e `hooks/conformidade.py`.

### Rodada 1: mutação

Pelo log dos 8 jobs de mutação do CI (sem rodada local): 62 mutantes declarados, 62 `morreu`, nenhum sobrevivente e nenhum sem veredito (por spec: 6, 9, 14 e 5 nas quatro novas; 5, 8, 7 e 8 nas quatro editadas).

`bin/forge-mutante --cobertura --base aafe24463c` no head: rc=0, toda condição Python mudada consta como `coberta`.

### Rodada 1: vermelho antes do verde

`forge-testes --vermelho aafe24463c --modulos test_autoria_na_maquina --prazo 1200`, em cópia limpa:

```
vermelho: [1/1] test_autoria_na_maquina H 83.1 s, B 1200.1 s; 1290 s no total
vermelho: base=aafe24463cf1 head=3995e39678f4 módulos=test_autoria_na_maquina (restrito por --modulos)
test_autoria_na_maquina · sem veredito (prazo, sinal ou executor sem registro em B)
contagem: sem veredito=1
rc=2
```

A ferramenta não dá a prova. Por teste, com `bin/forge-check` e `hooks/conformidade.py` de volta à base numa cópia descartável (8 testes, 36 s, `FAILED (failures=7, errors=8)`, contando subtestes), caíram os 8:

- gravação normal: `test_linha_a_mao_no_arquivo_antigo_nao_publica`, `test_o_hook_grava_nos_dois_registros_a_mesma_linha`, `test_cada_papel_publica_o_parecer_que_gravou`;
- falha na máquina: `test_a_pasta_da_maquina_recusada_recusa_com_a_causa`;
- reprovado novo: `test_falha_na_maquina_nao_traz_de_volta_o_aprovado`, `test_reprovado_com_byte_invalido_supera_o_aprovado`;
- registro ilegível ou ausente: `test_sem_a_pasta_da_maquina_recusa`;
- troca: `test_parecer_em_curso_na_troca_diz_a_correcao_e_publica_regravado`.

Nos casos de gravação, o vermelho vem de a base não gravar nem ler o registro da máquina; publicar pelo caminho normal já funcionava na base.

### Rodada 1: isolamento

Testes e sondas usam casa, pasta da máquina, sessão e clones temporários. Nenhum registro de verdade foi lido nem gravado por eles.
