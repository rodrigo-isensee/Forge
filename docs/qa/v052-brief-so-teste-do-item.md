---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-brief-so-teste-do-item
commit: d4986c1c11ca11377f0570595ebee255623edcae
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: o brief manda o autor rodar só o teste do próprio item (v052, E900.1517)

PR 2058. Base 97dde4b573df412c7276378ef0d5b76af6a52b9c.

- ci: a85c0cb4b30018ed78eb8cd9233170b742190f6e verde
Lido com `gh pr checks` no head do PR: ficam pendentes só a espera do parecer e a do rótulo.

afrouxamento real: sim, só na máquina do autor. Saem do brief três provas locais (testes afetados, tamanho de texto, achados recorrentes), e o defeito que elas pegavam passa a aparecer no CI do PR. Nenhum portão de junção fica mais fraco: a suíte inteira continua no CI e a entrega continua exigindo o CI verde. Coberto pela decisão do dono de 31/12 10:44.

## Rodada 1 (head a85c0cb4b): o que reprovou
- A1 (bloqueante) bin/forge-check:6379 · a volta (`brief gerar --volta`) copia o `## Pronto quando` do brief anterior: o selado antes desta branch devolve ao autor afetados, tamanho de texto e achados recorrentes. Tirar essas três provas da cópia, com teste vermelho antes e mutante.
- A2 (recomendado) skills/briefs-e-conferencia/autor-ate-o-merge.md:15 · a regra ainda cita `ConferirTodas` e os testes de tamanho de texto como autoverificação do autor; alinhar à decisão de 31/12 10:44.
- A3 (recomendado) skills/briefs-e-conferencia/conferencia-da-entrega.md:11 · ainda diz que o autor roda os testes afetados; trocar por só o teste do próprio item.
- A4 (recomendado) bin/forge-testes:137 · o comentário diz que o `brief gerar` cobra a lista `TESTES_DE_TEXTO` do forge-check, que saiu nesta branch.

## A1: o que prova
- Leitura do código: `gerar_volta` monta o bloco com `acrescentar(copiado("Pronto quando"), pronto)`. A cópia é literal, só ganha as provas da conferência no fim, e não passa por `pqs_de_pre_envio`.
- Caso real já selado: `v052-tech-lead-529.md` é volta de `v052-tech-lead-521.md` e traz as mesmas três provas do anterior.
- Alcance: todo item com brief selado pela ferramenta antiga, e as voltas seguintes dele. As linhas copiadas não têm `PREENCHER`, então nada avisa quem completa o brief.
- Não gerei volta nova: gerar e selar instrução é da sessão principal. A prova é a leitura do código mais o caso real.

## Os três textos que ainda citam a prova retirada
- O brief de código novo não pede mais essas provas e diz, na prova do CI, que só o teste do item roda na máquina. É ele a instrução que o autor executa.
- A regra de "autor até o merge" condiciona a autoverificação ao que "o brief de código pede", e o brief não pede mais. A frase da conferência da entrega descreve a regra antiga. O comentário do `forge-testes` não instrui ninguém.
- Contradizem a decisão no texto, mas não bloqueiam sozinhos (A2, A3, A4). Se houver volta pelo A1, o conserto cabe no mesmo envio.

## Briefs gerados e selados
A selagem foi feita pela sessão principal, com o `bin/forge-check` do head. Eu não gerei nem selei nada. Conferi só lendo:
- o `forge-check` usado é igual, byte a byte, ao do head; o de comparação é igual ao da base;
- o sha256 dos três briefs bate com as linhas de brief selado do pedido de teste;
- `forge-check brief` nos três saiu `resultado: aprovado` (código novo, código antigo com as três provas, revisão de QA);
- o brief de código novo traz só a descrição do PR, a conferência da entrega e os checks do PR como provas do autor; o de revisão não pede teste ao autor;
- o de junção, montado com a API simulada pelo QA anterior, traz do pré-envio só a descrição do PR; nenhum brief de junção foi selado;
- `forge-check entrega ... --so-leitura` sobre o caso antigo leu o brief como selado e listou as provas. Saiu `não cumpriu` porque o repositório de teste não é o do projeto: sem CI verificável e com arquivo fora do escopo declarado.

## Critério -> teste -> resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Brief de código não pede teste além do item | `Gerar.test_codigo_traz_a_descricao_e_so_o_teste_do_item`, `test_so_texto_fica_sem_os_testes_afetados` | Entregar com e sem código | passou; vermelho na base |
| Brief de junção idem | `Gerar.test_juncao_fica_sem_os_testes_afetados` | etapa `pr` | passou; vermelho na base |
| Brief de revisão idem | brief selado pela sessão principal; `Gerar.test_parecer_nao_leva_o_pre_envio_do_autor` | parecer | passou (caso já certo na base) |
| Volta de código idem | leitura do código e caso real | brief anterior antigo | **falhou (A1)** |
| Todos seguem selando | três briefs selados e conferidos | novo e antigo | passou |
| Brief antigo, com a prova retirada, sela e confere | `exemplo-tech-lead-2.md` | formato anterior | passou |
| Entrega continua exigindo o CI verde | `entrega --so-leitura` sobre o caso antigo; a função da prova do CI está fora do diff | CI não verificável | passou (reprova) |
| Fora do Forge nada muda | `Gerar.test_fora_do_forge_nao_cobra_o_pre_envio_da_fabrica` | projeto | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 97dde4b573df412c7276378ef0d5b76af6a52b9c --modulos test_pre_envio_brief,test_brief_gerar_pq_literal`, saída 0:

```
vermelho: base=97dde4b573df head=a85c0cb4b300 módulos=test_pre_envio_brief,test_brief_gerar_pq_literal (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-brief-so-teste-do-item.md
ProvasLiterais.test_branch_fora_da_forma_fica_com_o_marcador · H=ok · B=falha · prova (asserção)
Gerar.test_codigo_do_forge_prova_pelo_ci_sem_o_d2_e_fora_do_forge_nao · H=ok · B=falha · prova (asserção)
Gerar.test_codigo_traz_a_descricao_e_so_o_teste_do_item · H=ok · B=falha · prova (asserção)
Gerar.test_juncao_fica_sem_os_testes_afetados · H=ok · B=falha · prova (asserção)
Gerar.test_so_texto_fica_sem_os_testes_afetados · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=42; prova (asserção)=5
```

A lista acima traz só as linhas que provam, sem o prefixo do módulo. Os 42 restantes passam na base e no head. A rodada foi como root.

## Mutação
- Os checks `mutação (specs do diff)` das cinco specs tocadas estão verdes no head.
- `bin/forge-mutante --cobertura --base 97dde4b573df412c7276378ef0d5b76af6a52b9c`: nenhuma condição sem mutante. As duas isenções são de condições que saíram do código, e o motivo confere com o diff.
- Os mutantes e os dois testes removidos guardavam só o comportamento retirado.

## Acessibilidade, permissões e E2E
`n/a`: a mudança é o texto de um brief gerado por linha de comando.

# Rodada 2: revalidação do delta a85c0cb4b..97269684f

CI do head 97269684fe79a82ce6fc88e6d244de52f4abd0f6: concluído e **vermelho**. Falham `suíte (python 3.12, parte 2/10)`, o agregador `bateria`, `catraca (conferência)` e `catraca`. No head anterior, a suíte e a conferência da catraca estavam verdes.

afrouxamento real: sim, só na máquina do autor, como na rodada 1, e agora também na volta, que tira as três provas da cópia. Nenhum portão de junção fica mais fraco: a suíte inteira continua no CI e a entrega continua exigindo o CI verde. O mutante retirado PL-M2 guardava a linha das refs que o gerador deixou de escrever. Coberto pela decisão do dono de 31/12 10:44.

## Achados da rodada 2 (fechados na rodada 3)
- A5 (bloqueante) bin/forge-check:6237 · `PROVAS_RETIRADAS` escreve `forge-testes` no forge-check e derruba `NaoEPortao.test_nenhum_portao_cita_o_script` (CI vermelho, parte 2/10). Manter a forma casada sem quebrar a regra de o portão não citar o script, e sem afrouxar o teste.
- A6 (bloqueante) bin/forge-check:6239 · a constante repõe no código o trecho do mutante retirado PL-M2: a catraca passa a exigir `R-QA`, que o título não declara, e o rótulo não o libera. Não repetir o trecho, ou declarar mutante no mesmo ponto, ou declarar `R-QA` no título.

## Achados da rodada 1
| Achado | Situação | Como conferi |
|---|---|---|
| A1 volta copiava as três provas | fechado no comportamento | testes, vermelho, briefs reais (abaixo) |
| A2 `autor-ate-o-merge.md` | fechado | leitura do diff |
| A3 `conferencia-da-entrega.md` | fechado | leitura do diff |
| A4 comentário do `forge-testes` | fechado | leitura do diff |

O conserto trouxe os dois defeitos novos acima (A5 e A6).

## Os dois lados da retirada
- **Formas:** extraí do código de 694 commits de `bin/forge-check` as linhas de prova `do autor` que o gerador escrevia: 8 formas avaliadas, todas casam. A nona, a do `for-each-ref`, não avalia nessa extração (usa variável local; as falhas de avaliação que li são dela); renderizada à parte, com branch válida e com `<branch>`, casa. Não achei décima forma.
- **Briefs reais:** em 17563 arquivos de brief, 2755 linhas casam, em 1660 arquivos. Das que citam os mesmos comandos e ficam, as formas mais frequentes, que li, são escritas à mão (sem `do autor`, com outro texto ou com prefixo no comando).
- **Escrita à mão:** fica, mesmo com o mesmo comando (`test_fica_a_prova_escrita_a_mao`). Uma linha à mão idêntica à do gerador, com `do autor`, sai: não há como distinguir.
- **Caso real:** aplicada ao `v052-tech-lead-521.md`, a função tira três provas e mantém as outras, sem renumerar.
- **Selo da volta:** o `## Pronto quando` não está em `SECOES_COPIADAS`, então a conferência da volta não cobra cópia idêntica dele (leitura do código).
- **Resto conhecido:** a frase dos testes afetados dentro da prova do CI, copiada de brief antigo, não bloqueia. Concordo: é orientação dentro da prova, não prova exigida.

## A5 e A6: evidência
- A5: `python3 -m unittest tests.test_testes_tocados.NaoEPortao` na minha cópia, 8 testes, 1 falha: `'forge-testes' unexpectedly found` em `bin/forge-check`. O texto não aparece no arquivo na base nem no head anterior. A anotação do job da parte 2/10 aponta o mesmo teste. Não é prazo. O log bruto do job não baixou (destino de rede não liberado).
- A6: o log da `catraca (conferência)` diz `R-QA: mutante retirado com o trecho ainda no código: tests/mutantes/v052-brief-pq-literal.json PL-M2` e `o título do PR não declara R-QA`. O trecho tem 0 ocorrências em a85c0cb4b e 1 em 97269684f, a da constante nova. Não é a espera do rótulo.

## Testes, vermelho e mutação
`python3 -m unittest tests.test_pre_envio_brief tests.test_brief_gerar_pq_literal tests.test_volta_por_delta`: 168 testes, OK.

`bin/forge-testes --vermelho a85c0cb4b30018ed78eb8cd9233170b742190f6e --modulos test_pre_envio_brief`, saída 0 (o head da rodada é o commit do parecer anterior sobre 97269684f; rodada como root):

```
vermelho: base=a85c0cb4b300 head=3cd81ae28f8e módulos=test_pre_envio_brief (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, changelog.d/v052-brief-so-teste-do-item.md, docs/qa/v052-brief-so-teste-do-item.md, skills/briefs-e-conferencia/autor-ate-o-merge.md, skills/briefs-e-conferencia/conferencia-da-entrega.md
mantidos no HEAD: tests/mutantes/v052-brief-so-teste-do-item.json, tests/test_pre_envio_brief.py
tests.test_pre_envio_brief.VoltaSemAsProvasRetiradas.test_a_volta_gerada_sai_sem_as_tres_e_com_todo_o_resto · H=ok · B=falha · prova (asserção)
tests.test_pre_envio_brief.VoltaSemAsProvasRetiradas.test_fica_a_prova_escrita_a_mao · H=ok · B=erro · prova (API ausente)
tests.test_pre_envio_brief.VoltaSemAsProvasRetiradas.test_sai_cada_forma_que_o_gerador_escrevia · H=ok · B=erro · prova (API ausente)
```

A lista traz só as linhas que provam. Mutação: os checks `mutação (specs do diff)` do head estão verdes. `bin/forge-mutante --cobertura --base a85c0cb4b30018ed78eb8cd9233170b742190f6e` não apontou condição sem mutante (`coberta · bin/forge-check:6252 · ST-M6`).

Quem consertar A5 ou A6 mexendo na constante precisa conferir de novo as âncoras `de` dos mutantes ST-M6 a ST-M9.

# Rodada 3: revalidação do delta 97269684f..d4986c1c1

- ci: d4986c1c11ca11377f0570595ebee255623edcae verde
Lido com `gh pr checks 2058` no head do PR: passam as 10 partes da suíte, `catraca (conferência)` e a mutação das cinco specs. Ficam pendentes a espera do parecer, a do rótulo e o status `pareceres` (faltam QA e segurança).

afrouxamento real: sim, só na máquina do autor e na conferência da entrega, que deixam de rodar os testes afetados, o tamanho de texto e os achados recorrentes pedidos pelo brief. Nenhum portão de junção fica mais fraco: a suíte inteira continua no CI e a entrega continua exigindo o CI verde. O delta desta rodada não muda quais linhas saem dos briefs guardados. Coberto pela decisão do dono de 31/12 10:44.

Nenhum achado novo. Só mudei o título do bloco de achados da rodada 2, para que A5 e A6 não sejam lidos como abertos.

## Situação de A5 e A6
| Achado | Situação | Como conferi |
|---|---|---|
| A5 o forge-check citava o script | fechado | `forge-testes` tem 0 ocorrências em `bin/forge-check`; `tests/test_testes_tocados.py` sem diff; o teste passa no head e falha com o forge-check de 97269684f |
| A6 o trecho do mutante PL-M2 voltou ao código | fechado | o trecho tem 0 ocorrências no head (era 1 em 97269684f); `catraca (conferência)` verde |

## O curinga no nome do script e no formato das refs
- **As 9 formas:** `test_sai_cada_forma_que_o_gerador_escrevia` passa, com as formas por extenso, com número e com `PQ-N`.
- **A prova escrita à mão:** `test_fica_a_prova_escrita_a_mao` passa, agora com quatro casos sobre os dois comandos com curinga (outro texto no fim, prefixo no comando, opção a mais depois do formato).
- **Briefs guardados:** apliquei o filtro de 97269684f e o do head, só lendo, a 88146 arquivos `.md` de pastas de briefs (as cópias contam de novo): 10068 linhas saem, em 6034 arquivos, e nenhuma linha sai em um filtro e fica no outro.
- **Limite declarado:** a linha do gerador com outro nome no lugar do script também sai (conferido); sem `do autor`, fica. O corpo do PR diz que o nome do script e o formato das refs não entram no reconhecimento.

## Testes, vermelho e mutação
`python3 -m unittest tests.test_testes_tocados.NaoEPortao tests.test_pre_envio_brief tests.test_brief_gerar_pq_literal tests.test_volta_por_delta`: 176 testes, OK (rodada como root).

`bin/forge-testes --vermelho 97269684fe79a82ce6fc88e6d244de52f4abd0f6 --modulos test_testes_tocados,test_pre_envio_brief`, saída 0 (o head da rodada é o commit do parecer anterior levado sobre d4986c1c1):

```
vermelho: base=97269684fe79 head=a7f29fff74f2 módulos=test_testes_tocados,test_pre_envio_brief (restrito por --modulos)
revertidos à base: bin/forge-check, docs/qa/v052-brief-so-teste-do-item.md
mantidos no HEAD: tests/mutantes/v052-brief-so-teste-do-item.json, tests/test_pre_envio_brief.py
tests.test_testes_tocados.NaoEPortao.test_nenhum_portao_cita_o_script · H=ok · B=falha · prova (asserção)
```

Os casos novos escritos à mão passam também contra 97269684f, como esperado, porque o filtro anterior era mais estrito. Quem os guarda são os mutantes ST-M10 a ST-M12.

Mutação: os checks `mutação (specs do diff)` do head estão verdes. As âncoras de ST-M1 a ST-M12 têm uma ocorrência cada no head. `bin/forge-mutante --cobertura --base 97269684fe79a82ce6fc88e6d244de52f4abd0f6` não apontou condição sem mutante.
