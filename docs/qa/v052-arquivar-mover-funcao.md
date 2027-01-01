---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-mover-funcao
commit: a1d4a00f75a2cdc37521606e98153fb6a98c5ae7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: o `arquivar-historico` muda de arquivo (v052, PR 2051)

- ci: a1d4a00f75a2cdc37521606e98153fb6a98c5ae7 verde

Na primeira tentativa, a parte 1/10 da suíte caiu pelo prazo de 720 s da parte (em curso: `test_testes_tocados`), sem teste reprovado nas anotações; repeti uma vez só o que falhou, por isso, e passou.

afrouxamento real: não · o corpo do comando é o mesmo (árvore sintática igual à da base, tirado o prefixo `fc.`), o hook continua lido da mesma pasta, e os três ajustes de teste não diminuem o que é cobrado

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| base e head dão a mesma saída, o mesmo código e os mesmos arquivos | comparação lado a lado em pedido fictício; 60 testes do módulo | caso bom e cada recusa | passou, com a ressalva abaixo |
| nenhum pedido de verdade é arquivado | toda execução usou pedido criado no teste, em pasta temporária; o diff não toca `docs/pedidos/` | n/a | passou |
| o teste novo falha quando a guarda do hook some | mutantes de `bin/forge_check_provas.py:113` e `:116` no CI | hook que não carrega | passou |
| controle não fica mais fraco | leitura do diff e das specs | guardas movidas | passou |

## Cenários e resultado real

### Comparação lado a lado
Base `5f60e66e79c07aea58cabb32b087ead044cbdf11` contra o head, pela linha de comando, comparando código de saída, stdout, stderr e a árvore do projeto fictício (caminho, modo e conteúdo).

Iguais em 15 casos de 16: mover, parte 1 já existente, `--ate` sem hora e com sobra, pedido ausente, por caminho, com caractere de controle e link, hook ausente, sem `## Histórico`, nada a mover, acima do teto, pasta do arquivo como link e como arquivo comum, falha ao gravar a parte.

Ressalva: no 16.º (falha ao regravar o pedido depois de gravada a parte), os dois lados saem com 1 e o mesmo `OSError: [Errno 27]`, mas o traceback muda de caminho e de linha. A rodada que separaria essa diferença e conferiria a árvore desse caso foi recusada pelo hook (`R-CONFORMIDADE`) e não a repeti: para ele, a igualdade dos arquivos não está provada. Fica coberto só pela leitura do código, igual nos dois lados.

### Testes e mutação
- `python3 -m unittest -q tests.test_arquivar_historico tests.test_provas_arquivadas tests.test_forge.SaidaSanitizada`: 60 testes, OK.
- `python3 -m unittest -q tests.test_testes_tocados`: 256 testes, OK, 1 pulado pelo sandbox.
- `bin/forge-mutante --cobertura --base 5f60e66e79c07aea58cabb32b087ead044cbdf11`: rc=0; as duas condições isentas têm a mesma condição, com `fc.`, sob mutante no arquivo novo.
- Mutação: os checks `mutação (specs do diff)` das quatro specs passaram no CI deste head. O `bin/forge-mutante` local foi recusado por carga, na única tentativa.

### Vermelho
`bin/forge-testes --vermelho 5f60e66e79c07aea58cabb32b087ead044cbdf11 --modulos test_arquivar_historico`, resumo:

```
vermelho: base=5f60e66e79c0 head=a1d4a00f75a2 módulos=test_arquivar_historico (restrito por --modulos)
tests.test_arquivar_historico.ArquivarHistorico.test_hook_ilegivel_recusa · H=ok · B=erro · prova (API ausente)
tests.test_arquivar_historico.ArquivarHistorico.test_hook_que_nao_carrega_da_none_e_nada_muda · H=ok · B=erro · prova (API ausente)
tests.test_arquivar_historico.ArquivarHistorico.test_protegidas_pelo_hook_seguem_no_pedido · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=14; prova (API ausente)=3
```

Na mudança de lugar, o vermelho só mostra que o módulo novo não existia na base; a prova da guarda é a mutação.

### Ajustes de teste no diff
- `tests/test_forge.py`: a varredura de nome cru passa a ler os dois arquivos, com mínimo de `caminho_impresso(` por arquivo (8 e 4).
- `tests/test_provas_arquivadas.py`: troca de uma entrada pela mesma função no arquivo novo.
- `tests/mutantes/v051-2.json`, `v051-3.json` e `v051-4.json`: mesmas guardas, apontadas para o arquivo novo.

Permissões e acessibilidade: n/a (linha de comando, sem tela; a rodada local foi como root, e o CI roda sem root).
