---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-hook-arquivar-historico
commit: 26d868bc1d62a9c2e5e48557bdbb59840d320fed
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, E900.910 (PR 1979)

## Parecer
**Aprovado.** Com o hook do head, arquivar o histórico de um pedido recebe a mesma resposta que as outras gravações no pedido: o jarvis e a sessão principal passam, os outros papéis são recusados. A leitura do pedido segue como antes. Nenhum outro subcomando mudou de resposta. Sem achados.

afrouxamento real: não. O diff de código é uma entrada a mais em `FORGE_CHECK_ESCRITAS`. Na comparação entre o hook da base e o do head, toda mudança de código de saída foi de livre para recusado (86 casos), todas em `arquivar-historico` de quem não é o jarvis; nenhum caso passou de recusado para livre.

- ci: 26d868bc1d62a9c2e5e48557bdbb59840d320fed verde

Lido nos check-runs do próprio commit: suíte nas 10 partes, `bateria (python 3.14)`, verificações longas, instalação, `mutação (specs do diff)` da spec do item e a conferência da catraca com sucesso. O rótulo do dono não foi pedido nem posto por este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: o jarvis segue arquivando | CT-01 | permissão: sessão sem tipo de agente e `forge:jarvis` | passou |
| CA-2: os outros papéis são recusados | CT-02 | permissão: papel desconhecido, raiz dada, cópia, sessão do Forge | passou |
| CA-3: a leitura do pedido segue livre | CT-03 | leitura que só cita o nome do subcomando | passou |
| CA-4: nenhum outro subcomando mudou de resposta | CT-04 | lista inteira de subcomandos | passou |

## Cenários e resultado real
Sonda descartável: árvores da base `c21712d9345f` e do head `26d868bc1d62` extraídas em pasta temporária, cada caso com o `conformidade` daquela árvore sobre um repositório e um pedido falsos. 544 casos por árvore, as mesmas chaves nas duas.

- **CT-01:** nenhum `arquivar-historico` do jarvis foi recusado no head, nas formas testadas, no projeto, numa cópia e na sessão do Forge.
- **CT-02:** recusados no head, e livres na base, os pedidos de arquivamento de `forge:tech-lead`, `forge:node-backend`, `forge:qa-engineer` e de papel desconhecido: forma direta, com `--raiz` e `--raiz-pedidos` (com `=`, abreviada, antes ou depois), por caminho, por interpretador, atrás de lançador, encadeada e com `--help`. O `conferente` já era recusado na base pela lista de só leitura. Em cópia e na sessão do Forge, a resposta do `arquivar-historico` é igual à do `anotar` para cada papel.
- **CT-03:** `cat`, `grep`, `head` e `ls` no pedido e na pasta de arquivo, `git log --grep`, `echo` e os subcomandos de consulta responderam igual na base e no head. As recusas do `conferente` a subcomandos fora da lista dele já existiam.
- **CT-04:** 44 subcomandos (58 formas com os aninhados), mais as variantes que gravam, por quatro papéis. Fora do `arquivar-historico`, nenhum código de saída nem mensagem mudou. As 2 diferenças de texto com o mesmo código são só o nome da pasta temporária citado na recusa.

Não rodado: a suíte inteira e a mutação à mão (são do CI, acima) e a própria ferramenta de arquivamento, que o diff não muda. Grafias que o hook não lê ficam como antes, fora do diff.

## Teste novo
`python3 -m unittest -q tests.test_hook_arquivar_historico` na cópia de revisão: 4 testes, `OK`.

Vermelho antes do verde (`bin/forge-testes --vermelho c21712d9345f7c7fbe82cdf48d26b31984b73ab2 --modulos test_hook_arquivar_historico`):

```
vermelho: base=c21712d9345f head=26d868bc1d62 módulos=test_hook_arquivar_historico (restrito por --modulos)
revertidos à base: changelog.d/v052-hook-arquivar-historico.md, docs/hooks.md, hooks/conformidade.py
mantidos no HEAD: tests/mutantes/v052-hook-arquivar-historico.json, tests/test_hook_arquivar_historico.py
test_a_raiz_dada_nao_muda_a_recusa · H=ok · B=falha · prova (asserção)
test_de_dentro_de_uma_copia_e_por_caminho · H=ok · B=falha · prova (asserção)
test_jarvis_arquiva_e_a_leitura_segue_livre · H=ok · B=ok · não prova (passa na base)
test_so_o_jarvis_arquiva · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=3
```

O teste que passa na base é o do uso livre, como esperado. Os nomes acima estão sem o prefixo do módulo e da classe.

Mutação: o diff muda uma linha de guarda, e a spec `tests/mutantes/v052-hook-arquivar-historico.json` cobre a retirada da entrada e a troca do destino. Job do CI neste commit com sucesso.
