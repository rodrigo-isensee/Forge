---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-contador-conta-cartoes
commit: 7f42e85e39c7726bed863c933337026ea6b9bcec
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, o contador da versão conta cartões (PR 2012)

- ci: 7f42e85e39c7726bed863c933337026ea6b9bcec verde

No `gh pr checks 2012`, tudo passou (suíte nas 10 partes, mutação das 2 specs, catraca) menos `bateria (espera parecer)`, que aguarda este parecer; os `skipping` são os trabalhos de push na develop.

afrouxamento real: não. O contador dispara o corte, não libera nada: pareceres, CI e o merge da main seguem iguais, e sem quadro o `--corte` não fecha. Mudou a fonte do número, da história do git para o quadro, um arquivo fora do repositório; o corte só abre PR em rascunho.

## Achados

- A1 (recomendado) bin/forge_estado.py:206 · o `forge-check status` roda o contador sem `--quadro` e conta PRs: `0.51.4: 10 de 20`, contra `0 de 20` com o quadro; o hook de estado repete esse número quando perguntam o andamento. O PR deixa para a etapa seguinte; o arquivo não muda neste diff.

## Critério → teste → resultado

Critérios tirados da ordem de 30/12 (o contador é de entrega, não de PRs) e do brief. O módulo é `tests/test_contador_conta_cartoes.py` (14 testes, `OK`, no head).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cartão que chegou a Pronto depois da marca conta | `test_conta_so_os_cartoes_fechados_depois_da_marca`; sonda | instante igual ao da marca não conta | passou |
| PR sem cartão fechado não conta | `test_prs_sem_cartao_fechado_dao_zero`; `test_prs_no_teto_e_cartoes_abaixo_nao_fecham` (CI) | PRs no teto, cartões abaixo | passou |
| Fechado sem entrega não conta | o primeiro teste; sonda | n/a | passou |
| Sem data legível fica fora e é dito | `test_sem_data_legivel_fica_fora_e_o_stderr_diz_quantos`; só o dia; célula a mais | vazio, travessão, só o dia igual ao da marca | passou |
| Fuso diferente compara o instante | `test_compara_o_instante_e_nao_o_texto_da_hora`; sonda | +09:00, +00:00, Z, marca em UTC | passou |
| Marca é a entrada da versão na develop | merge da marca; tag posterior | tag depois da marca | passou |
| Projeto sem `plugin.json` e sem marca | dois testes `test_projeto_sem_plugin_json_*`; sonda | sem tag conta todos os datados | passou |
| Sem quadro, o corte não fecha | `test_contador_que_falha_ou_sem_contagem` (CI); sonda | 2 PRs no teto sem `KANBAN.md` | passou |

## Cenários e resultado real

### Cópia do quadro real
`forge-contador --quadro <cópia>` no head; o original não foi escrito:

```
forge-contador: aviso: 15 cartão(ões) em Pronto sem data legível em "Na coluna desde" (ou só com o dia, igual ao da marca) ficaram fora da contagem
0.51.4: 0 de 20 (develop do origin em 7c396915357f)
```

- Marca: `1e35fd51d 2026-12-30T09:20:23-03:00`, o merge da release 0.51.3 na develop.
- As 15 linhas fora da conta têm travessão na data, 7 células como o cabeçalho, e citam releases de 0.20 a 0.26 e PRs de outubro. Nenhuma é entrega posterior à marca.
- Em 857 linhas de Pronto, só uma é de 30/12, com 07:52:18, antes da marca. O histórico do quadro em 30/12 tem só essa entrada em Pronto. O 0 confere.

### Quadro de mentira (sonda no scratchpad, fora do repositório)

```
entregue: rc=0 out=['0.1.2: 1 de 20']
fechado sem entrega: rc=0 out=['0.1.2: 0 de 20']
sem data: rc=0 out=['0.1.2: 0 de 20'] (stderr: 2 fora)
fuso +09:00 antes da marca: rc=0 out=['0.1.2: 0 de 20']
fuso +09:00 depois da marca: rc=0 out=['0.1.2: 1 de 20']
Z depois da marca: rc=0 out=['0.1.2: 1 de 20']
CRLF: rc=0 out=['0.1.2: 1 de 20']
quadro inexistente: rc=2, sem linha no stdout, "No such file or directory"
marca em UTC: rc=0 out=['0.1.2: 1 de 20']
projeto sem marca: rc=0 out=['0.0.1: 1 de 20'] (stderr: 1 fora)
projeto sem quadro: rc=0 out=['0.0.1: sem contagem de 20']
```

### Vermelho antes do verde
`forge-testes --vermelho 5aaf8f115f4a89cade139088033f58fe03ecf8c1 --modulos test_contador_conta_cartoes`:

```
vermelho: base=5aaf8f115f4a head=7f42e85e39c7 módulos=test_contador_conta_cartoes (restrito por --modulos)
revertidos à base: bin/forge-contador, bin/forge-fechar, changelog.d/v052-contador-conta-cartoes.md, docs/fechamento-integrador.md
contagem: não prova (passa na base)=4; prova (asserção)=10
```

Os 4 que passam na base são guardas de variantes da solução nova (instante, marca por merge, tag posterior, texto solto em Pronto).

### Mutação
- CI no head: `mutação (specs do diff)` passou em `tests/mutantes/v052-contador-conta-cartoes.json` e `-2.json`. Localmente não rodei, pela carga.
- `bin/forge-mutante --cobertura --base 5aaf8f115f4a89cade139088033f58fe03ecf8c1`: `base=5aaf8f115f4a89cade139088033f58fe03ecf8c1`, todas as linhas de guarda listadas saíram `coberta` (em `bin/forge-contador` e `bin/forge-fechar`), nenhuma sem mutante.

### Testes alterados
Os de `test_fechar_corte`, `test_fechar_corte_pedido` e `test_hook_recibo` trocam a fonte do número de PRs para cartões, sem perder asserção de recusa. Em `test_hook_recibo` a forma `sem contagem` passa a ser montada pelo teste, porque o contador com quadro não a produz mais. Rodaram só no CI.

### Permissões e acessibilidade
Sem tela e sem papel de usuário: não se aplicam.
