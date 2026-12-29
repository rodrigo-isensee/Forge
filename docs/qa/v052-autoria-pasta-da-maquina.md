---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-autoria-pasta-da-maquina
commit: 973cb34c258e230724871ec56d8fc3730c76a55f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, pasta de estado da máquina (E900.622, PR 1931)

Aprovado. A pasta de estado da máquina tem a mesma proteção do estado dos hooks, e a leitura e os documentos seguem livres.

- ci: 973cb34c258e230724871ec56d8fc3730c76a55f verde

No `gh pr checks 1931`, os concluídos estão verdes; os pendentes são os que esperam o parecer e o rótulo.

afrouxamento real: não

Motivo: as duas linhas mudadas em `hooks/conformidade.py` só acrescentam uma entrada à lista do estado dos hooks e uma alternativa ao padrão de texto; as duas listas só geram recusa. A spec de mutantes já existente foi ajustada ao novo texto da linha e segue removendo a mesma guarda.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: as quatro ferramentas e o link recusam nos três papéis | CT-1 | pasta, subpasta e link para a pasta | passou |
| CA-2: a leitura e os documentos seguem livres | CT-2 e CT-4 | pastas vizinhas de nome parecido | passou |
| CA-3: erro interno com o alvo na pasta recusa | CT-3 | caminho sem leitura completa | passou |
| CA-4: os testes novos caem na base | CT-5 | n/a | passou |
| CA-5: mutação do diff | CT-6 | uma guarda por linha mudada | passou no CI |

## Cenários e resultado real
Tudo em casa, pasta da máquina e repositório fictícios. Localmente rodaram só o módulo `tests/test_autoria_pasta_da_maquina.py` e uma sonda própria; a suíte e a mutação são as do CI.

- CT-1 a CT-3: os três testes do módulo passam no head (coluna `H=ok` abaixo).
- CT-4 (sonda própria, hook chamado sem executar o comando): a escrita, a remoção, a movimentação e o link por linha de comando sobre a pasta saíram com código 2; as leituras, a escrita nos documentos e a escrita em caminhos vizinhos saíram com código 0.
- CT-5, `bin/forge-testes --vermelho 7c686d06b8458fd1480598afc40cdfcee0819d7c --modulos test_autoria_pasta_da_maquina`. O teste de leitura livre guarda contra excesso de recusa, e passar na base é o esperado dele.

```
vermelho: base=7c686d06b845 head=973cb34c258e módulos=test_autoria_pasta_da_maquina (restrito por --modulos)
revertidos à base: changelog.d/v052-autoria-pasta-da-maquina.md, hooks/conformidade.py
mantidos no HEAD: tests/mutantes/v0478-guardas-conformidade-2.json, tests/mutantes/v052-autoria-pasta-da-maquina.json, tests/test_autoria_pasta_da_maquina.py
tests.test_autoria_pasta_da_maquina.PastaDaMaquina.test_a_escrita_na_pasta_e_recusada_para_todo_papel · H=ok · B=falha · prova (asserção)
tests.test_autoria_pasta_da_maquina.PastaDaMaquina.test_a_leitura_e_os_docs_seguem_livres · H=ok · B=ok · não prova (passa na base)
tests.test_autoria_pasta_da_maquina.PastaDaMaquina.test_o_erro_interno_com_o_alvo_na_pasta_recusa · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=1; prova (asserção)=2
```

- CT-6: no CI do mesmo sha, passaram os jobs `mutação (specs do diff)` das duas specs, `tests/mutantes/v052-autoria-pasta-da-maquina.json` e `tests/mutantes/v0478-guardas-conformidade-2.json`. O log desses jobs não foi lido (o destino do log não é liberado neste sandbox); vale a conclusão do check. A mutação não rodou localmente.
- Lista de mutantes conferida contra o diff: as duas linhas de guarda mudadas têm mutante. `bin/forge-mutante --cobertura --base 7c686d06b8458fd1480598afc40cdfcee0819d7c`:

```
base=7c686d06b8458fd1480598afc40cdfcee0819d7c mb=7c686d06b8458fd1480598afc40cdfcee0819d7c rev=973cb34c258e230724871ec56d8fc3730c76a55f
spec editada · tests/mutantes/v0478-guardas-conformidade-2.json
```

Acessibilidade e E2E: n/a (sem tela).
