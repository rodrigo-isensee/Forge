---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-diario-alerta-e-pacotes
commit: 947cacb2e4b784fce0d540b320732673980ea08c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: aviso e pacotes do teste diário (PR 2006, E900.1111)

Aprovado, sem achados. Quando o teste diário quebra, o aviso continua na issue aberta pelo próprio fluxo ou abre uma nova, e a falha de uma fonte de terceiros do runner não derruba mais a instalação de pacotes.

- ci: 947cacb2e4b784fce0d540b320732673980ea08c verde

Lido nos check-runs do sha: suítes, `bateria (python 3.14)`, instalação, catraca e a mutação da spec concluídos com sucesso.

## Achados

## Afrouxamento
afrouxamento real: não. A escolha da issue ficou mais estrita, o aviso segue sendo criado quando não há issue do fluxo aberta, e o passo de pacotes ainda reprova por falha nas fontes do Ubuntu ou por pacote ausente. Nenhum teste, asserção ou guarda saiu.

## Plano: critério, teste e resultado
| Critério (E900.1111 e E900.1094) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Aviso do fluxo aberto recebe o comentário | develop e head lado a lado; `test_entre_as_abertas_escolhe_a_do_proprio_fluxo` | duas abertas com o mesmo título | passou |
| Aviso de outra conta não recebe | develop e head; `test_issue_de_outro_autor_nao_recebe_o_aviso` | outra conta e outro app | passou |
| Nenhum aberto: abre um | develop e head; `test_a_do_proprio_fluxo_ja_fechada_abre_outra` | vazio e a do fluxo fechada | passou |
| Servidor externo fora do ar não derruba a instalação | develop e head; `test_servidor_externo_fora_do_ar_nao_derruba_a_instalacao`; `apt-get` real com fonte ausente | fonte fora da lista do Ubuntu | passou |
| O passo ainda reprova o que deve | develop e head; `test_falha_nas_fontes_do_ubuntu_reprova_o_passo` | falha no `update` e no `install` | passou |

## Cenários e resultado real

### Develop e head lado a lado
O `run` dos dois passos, tirado do `diario.yml` da develop (`5aaf8f115f4a89cade139088033f58fe03ecf8c1`) e do head, com `gh`, `sudo` e `apt-get` falsos, em pasta descartável. O fluxo não foi disparado e nenhuma issue foi aberta.

| Situação | develop | head |
|---|---|---|
| aviso do fluxo aberto (7) | comenta na 7 | comenta na 7 |
| aviso de outra conta aberto (9) | comenta na 9 | abre um |
| nenhum aberto | abre um | abre um |
| os dois abertos, o 9 mais novo | comenta na 9 | comenta na 7 |
| o do fluxo fechado | abre um | abre um |
| aberta por outro app (9) | comenta na 9 | abre um |
| a busca falha | rc=1, sem escrita | rc=1, sem escrita |
| servidor externo fora do ar | rc=100, para no `update` | rc=0, `update` e `install` |
| fontes do Ubuntu falham | rc=100 | rc=100 |
| pacote ausente no `install` | não chega ao `install` | rc=100 |

A linha do pacote ausente, na develop, usou o `apt-get` falso em que o `update` sem filtro falha; por isso ela para antes.

### Conferências fora dos falsos
- `gh` 2.106.0, só leitura: com `--app github-actions` e a mesma busca, voltam as issues 1548 (aberta), 1371 e 961; com outro app, lista vazia. O filtro é aplicado junto de `--search`, e o próximo aviso continua na 1548.
- `apt` 3.2.1, sem root, com fontes e estado em pasta temporária e uma fonte apontando para um caminho ausente: com todas as fontes, `update` sai com rc=100; só com a fonte nomeada, rc=0. O caminho ausente representa o servidor fora do ar; não houve acesso de rede.

### Testes e vermelho antes do verde
`python3 -m unittest tests.test_diario_alerta_e_pacotes -v`: 6 testes, OK.

```
vermelho: base=1e35fd51d909 head=ab6b26ffaee7 módulos=test_diario_alerta_e_pacotes (restrito por --modulos)
revertidos à base: .github/workflows/diario.yml, changelog.d/v052-diario-alerta-e-pacotes.md, docs/devops/v052-diario-alerta-e-pacotes.md, docs/reviews/v052-diario-alerta-e-pacotes.md, docs/security/v052-diario-alerta-e-pacotes.md
mantidos no HEAD: tests/mutantes/v052-diario-alerta-e-pacotes.json, tests/test_diario_alerta_e_pacotes.py
contagem: não prova (passa na base)=2; prova (asserção)=4
```

Os dois que passam na base guardam o que não muda (issue do fluxo fechada e falha nas fontes do Ubuntu).

### Mutação
Não rodei à mão (brief: vale a do CI). A spec `tests/mutantes/v052-diario-alerta-e-pacotes.json` tem quatro mutantes, que cobrem as duas linhas de comando mudadas em `.github/workflows/diario.yml`; o job `mutação (specs do diff)` dela concluiu com sucesso no sha revisado.

## Observação (já era assim na develop; não bloqueia)
Se a chamada de busca da issue falhar, o passo encerra sem comentar nem criar (`.github/workflows/diario.yml:184`, provado acima nos dois lados). A execução fica vermelha, mas o aviso em issue não sai.

## Não verificado
O fluxo não foi disparado. A mudança só vale na rodada agendada depois de chegar à branch padrão.
