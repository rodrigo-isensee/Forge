---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-rotulo
commit: 44463f2af2933b33a69c4b189a5e7b3059320063
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-29
---
# QA: v052 E900.789 (PR 1956, linha Rótulo na abertura do PR)

Aprovado. O PR nasce com a linha `Rótulo:` dizendo o que a catraca acusou na mesma rodada, e nenhum texto de decisão do dono é escrito. Com a catraca em falta, o `gh` não é chamado. Há dois casos de borda abaixo, ambos só com corpo montado à mão (`--corpo`).

afrouxamento real: não. O diff não muda arquivo protegido nem nenhuma condição de recusa: as faltas dos dois modos da catraca continuam somadas, e a catraca do CI segue exigindo o rótulo do dono. A única folga medida é a do achado A1, num formato que o modelo do PR não produz e que o autor já podia obter escrevendo o texto à mão.

- ci: 44463f2af2933b33a69c4b189a5e7b3059320063 verde

## O que este head soma ao código testado

Os ensaios abaixo rodaram em `ce2769fbb8da64fec126579dff462ebbc2337857` (E900.787) e não foram repetidos: o código é o mesmo. De lá até `44463f2af2933b33a69c4b189a5e7b3059320063` entraram três commits (`a675d070d`, `66e1738d2` e a junção `44463f2af`), e `git diff --stat` entre os dois pontos lista só estes documentos, 82 linhas novas:

- `docs/reviews/v052-abrir-pr-rotulo.md`
- `docs/security/v052-abrir-pr-rotulo.md`

## Achados

- A1 (recomendado) bin/forge-abrir-pr:129 · Com o marcador dentro de `## Sem teste` num `--corpo` à mão, a linha gerada cita o arquivo protegido e vale como justificativa do T1: o PR abre, e a mesma seção com uma linha sem caminho é recusada. Não preencher a linha dentro dessa seção.
- A2 (recomendado) bin/forge-abrir-pr:141 · `Rótulo:` dentro de comentário HTML conta como segunda linha: o PR nasce com o marcador e um aviso de duas linhas. A catraca tira os comentários antes de ler; a abertura pode fazer o mesmo nessa contagem.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nada acusado sai na forma do modelo | `test_nada_acusado_pelo_modelo_e_pelo_corpo_pronto`; CT-01 | modelo real e `--corpo` | passou |
| Arquivo protegido é nomeado e espera o dono | `test_arquivo_protegido_acusado_espera_o_dono`; CT-02 | 1 e 40 arquivos | passou |
| Teste apagado sai com as quedas | `test_teste_apagado_sai_com_as_quedas`; CT-03 | um teste; o arquivo inteiro | passou |
| Não inventa decisão do dono | `test_nome_hostil_nao_esconde_o_corpo_nem_vira_decisao` | nome com crase, `<!--` e menção | passou |
| Linha preenchida e corpo ambíguo não mudam | `test_linha_do_autor_e_corpo_ambiguo_ficam_como_vieram`; CT-05, CT-06 | marcador alterado, duas linhas | passou (A2) |
| Catraca em falta não vira "sem afrouxamento" | `test_falha_da_catraca_nao_vira_sem_afrouxamento`; CT-04, CT-07 | queda de contagem, custo, fora do UTF-8 | passou |

## Cenários e resultado real

O comando rodou em repositório descartável, com git e catraca reais e `gh` falso. Nenhum PR foi aberto.

| CT | Cenário | Saída | `gh` | Corpo final |
|---|---|---|---|---|
| 01 | nada acusado | 0 | 1 | `Rótulo: sem afrouxamento real (catraca)` |
| 02 | hook do git mudado (e outra vez com 40 arquivos novos na pasta) | 0 | 1 | `Rótulo: espera o rótulo` do dono, com cada nome em código |
| 03 | arquivo de teste apagado inteiro | 1 | 0 | nada criado (caem também os módulos vistos pela suíte) |
| 04 | asserção removida, sem teste apagado | 1 | 0 | nada criado |
| 05 | linha já preenchida, com arquivo protegido | 0 | 1 | igual ao que veio |
| 06 | duas linhas `Rótulo:` | 0 | 1 | igual ao que veio, com o marcador e o aviso |
| 07 | catraca acusa custo junto de arquivo protegido; conteúdo fora do UTF-8 | 1 | 0 | nada criado |
| 08 | `Rótulo:` em comentário HTML antes do marcador | 0 | 1 | marcador como veio (A2) |
| 09 | corpo com CRLF | 0 | 1 | linha preenchida |

O caso de teste apagado que abre em rascunho (um teste retirado, com as quedas) é o do teste novo, que passou.

## Execução em ce2769fbb (reaproveitada)

- `python3 -m unittest -q tests.test_abrir_pr_rotulo_do_modelo`: 10 testes, OK.
- `python3 -m unittest -q tests.test_forge_abrir_pr`: 77 testes, OK.
- `bin/forge-mutante --cobertura --base ec310651ee0971145502711511a7781c49158944`: rc=0, sete linhas de guarda cobertas, nenhuma sem mutante. `--conferir`: rc=0.
- Vermelho (`bin/forge-testes --vermelho ec310651ee09 --modulos test_abrir_pr_rotulo_do_modelo`, rc=0):

```
vermelho: base=ec310651ee09 head=ce2769fbb8da módulos=test_abrir_pr_rotulo_do_modelo (restrito por --modulos)
revertidos à base: bin/forge-abrir-pr, changelog.d/v052-abrir-pr-rotulo.md
mantidos no HEAD: tests/mutantes/v052-abrir-pr-rotulo.json, tests/test_abrir_pr_rotulo_do_modelo.py
contagem: não prova (passa na base)=1; prova (API ausente)=4; prova (asserção)=5
```

O que passa na base é o que guarda o corpo que não deve mudar, como se espera.

## CI do head 44463f2af

As dez partes da suíte, o teto de pulados, a instalação, a catraca e o job `mutação (specs do diff)` passaram. Só o status de espera do parecer seguia pendente.

O job de mutação roda `forge-mutante` com `--base` no primeiro pai do merge. Como a spec é nova, os 12 mutantes entram. O job só fica verde com saída 0: todos morreram (a spec não declara equivalente), o controle passou e nenhum ficou inválido ou sem veredito. Ele não mostra se cada morte foi por asserção ou por erro (o erro também conta). O registro do job não foi lido: o host do log não está liberado. A mutação não rodou à mão, por ordem do brief.

A dúvida que a E900.787 deixou (se as specs antigas que apontam para o comando mudado ainda acham o trecho declarado) é coberta pela suíte do CI: `test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes`, em `tests/test_forge_mutante.py`, confere todas as specs contra a fonte.

## Não verificado

- A suíte inteira à mão: só a do CI.
