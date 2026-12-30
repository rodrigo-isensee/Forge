---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-patchid
commit: de9c7003a8d1c7b11907dec2e270d795046676db
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052 E900.922 (comparação do patch no passo 2b conta espaço e recuo)

- ci: de9c7003a8d1c7b11907dec2e270d795046676db verde

Lido no `gh pr checks 1981` com o head em de9c7003a: suíte nas 10 partes, `catraca`, instalação e `mutação (specs do diff)` passaram; só `bateria (espera parecer)` estava pendente.

afrouxamento real: não. O `--verbatim` compara um texto mais fino que o `--stable` (nada de espaço é descartado): há casos em que o head para e a develop juntava, e nenhum caso sondado em que o head junte e a develop parasse. Git sem a opção para sem enviar, em vez de comparar dois ids vazios.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: recuo mudado no contexto para | CT-01, CT-02 | uma diferença só de espaço | passou |
| CA-2: merge limpo continua juntando | CT-03 | mudança da base fora do patch | passou |
| CA-3: git sem a opção para sem enviar | CT-04 | git anterior ao 2.39 | passou |
| CA-4: nenhum outro passo mudou de resposta | CT-05 | chamadas de `patch_de` | passou |

## Cenários e resultado real

Sondas lado a lado (script do fechamento da develop e o do head), cada cenário em repositório descartável com remoto local e `gh` falso.

- CT-01, recuo no contexto (módulo `tests/test_fechar_2b_head_rotulo.py`): o head para no 2b sem enviar, abrir nem juntar.
- CT-02, contexto com tabulação, espaço no meio da linha, espaço no fim, CRLF ou nova linha final retirada: a develop junta, o head para com "o merge de origin/develop muda o patch". Nada é enviado.
- CT-03, head e develop juntam igual: outro arquivo; mesmo arquivo longe do patch; recuo longe do patch; linhas deslocadas acima; título do trecho mudado; patch binário; só o modo do arquivo; patch de linha em branco; patch que tira a nova linha final; patch com CRLF.
- CT-04, `git` falso que recusa `patch-id --verbatim` com 129 (com base em outro arquivo e com recuo no contexto): o head para com "não consegui comparar o patch ... antes do merge", sem enviar. A develop, que não usa a opção, junta.
- CT-05, o diff em `bin/forge-fechar` é só `patch_de` e o comentário dela; `patch_de` só é chamada em `trazer_a_base` (antes e depois do merge). `--dry-run` responde igual nas duas versões (saída 0, nada enviado, nas duas bases sondadas). Os testes do rótulo no 2b, do mesmo módulo, passam no head.

Nota sem achado: a parada do git antigo não cita a versão 2.39; o `usage` do `patch-id` sai no stderr. A frase fica fora do diff.

## Vermelho antes do verde

`bin/forge-testes --vermelho c21712d9345f7c7fbe82cdf48d26b31984b73ab2 --modulos test_fechar_2b_head_rotulo`, rc=0:

```
vermelho: base=c21712d9345f head=de9c7003a8d1 módulos=test_fechar_2b_head_rotulo (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v052-fechar-patchid.md
mantidos no HEAD: tests/mutantes/v052-fechar-patchid.json, tests/test_fechar_2b_head_rotulo.py
tests.test_fechar_2b_head_rotulo.HeadNovoNo2b.test_base_que_so_muda_o_recuo_do_contexto_para_sem_enviar · H=ok · B=falha · prova (asserção)
tests.test_fechar_2b_head_rotulo.HeadNovoNo2b.test_git_sem_a_opcao_verbatim_para_sem_enviar · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=8; prova (asserção)=2
```

Os 8 que passam na base são os de comportamento mantido; a lista acima mostra só as duas linhas que provam e a contagem.

## Mutação

Não rodada aqui, por restrição do brief: vale o check `mutação (specs do diff)` de `tests/mutantes/v052-fechar-patchid.json`, verde no head (li o resultado do check, não o log). Conferi a lista contra o diff: a única linha de guarda mudada é o `patch-id` de `patch_de`, com um mutante para a opção trocada e outro para a falha engolida.

## Limites

As sondas do git antigo usam `git` falso; o git local é o 2.53.0. A suíte inteira não foi rodada aqui.
