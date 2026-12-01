---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-erros-p2
commit: a9e9a98c21b8caa900430eb78698f69e8374f66f
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1102, P2 do aprendizado com os erros), revalidação da volta 1 (E14.1105)

Escopo: só o delta. Pelo `forge-check parecer delta docs/security/v048-erros-p2.md`, de 6832664e a a9e9a98c, só `bin/forge_erros.py` está no domínio: `ao_anotar` (numeração por `chave_do_cartao`, quadro gravado antes do histórico), `armadilhas` (`git grep --text`) e `conserto_sem_vermelho` (`git diff --text --no-textconv`). Os testes ficam fora do domínio e entram só como prova.
- ci: a9e9a98c21b8caa900430eb78698f69e8374f66f verde

CI: `gh pr checks 1102`, run 46672968024 com headSha a9e9a98c: suíte 1/10 a 10/10, baterias, instalação, catraca e teto de pulados em pass. Fica pendente só a `bateria (espera parecer)`, que aguarda este parecer. Rodei aqui `python3 -m unittest tests.test_forge_erros` (48 OK), a S1 de novo e a S2.

Gatilhos: controles-do-forge (portão do conserto com vermelho), entrada-nao-confiavel (diff e histórico lidos), escrita do quadro sob trava

## Achados
- A1 (bloqueante) bin/forge_erros.py:269 · resolvido: com `--text --no-textconv` no `git diff` e `--text` no `git grep` (:251), a marca sob `-diff`, `binary`, NUL ou textconv volta a ser vista e o portão recusa (S1 rodada de novo no head).
- A2 (bloqueante) bin/forge_erros.py:275 · explorável: S2. O `text=True` do `_git` (:173) e o `splitlines` partem a linha `+` em CR, FF, U+2028 ou U+0085, e a marca depois deles sai do portão, que devolve []. O `git grep` de :251 vê a marca: é a mesma burla de A1.

## Sondas
- S2 · repo temporário: develop com `ERRO-PROVA-1` no KANBAN.md; a branch feat acrescenta `tests/evals/x.py` com `x = 1\r# conserta: ERRO-PROVA-1` (ou com FF, U+2028 ou U+0085 no lugar do CR); `conserto_sem_vermelho(r,'develop','feat',None)` · espera: motivo `falta no parecer de QA` · obtido: []

## Detalhe dos achados
**A1 (resolvido).** Rodei a S1 de novo no head a9e9a98c. A marca de conserto ficou sob `.gitattributes` com `-diff`, sob `binary`, num arquivo com NUL no início e sob `diff=<filtro>` com `diff.<filtro>.textconv` que devolve vazio. Nos quatro casos o portão devolve `falta no parecer de QA ... recuso`, e o `git grep --text -o` vê a mesma marca na ref. Os testes de abuso são `test_marca_em_arquivo_binario_pelo_atributo_ou_pelo_nul_recusa`, `test_textconv_do_repositorio_nao_esconde_a_marca` e `test_marca_em_arquivo_binario_na_develop_conta` (`tests/test_forge_erros.py`). O `--end-of-options` passou a vir depois das opções fixas (`:270`), e `base` e `ref` continuam depois dele.

**A2 (novo, fora do delta, da família de A1).** Evidência: `bin/forge_erros.py:173` captura a saída do git com `text=True`, o que traduz CR solto em quebra de linha. Depois, `:275` itera `diff.stdout.splitlines()`, que também quebra em FF, VT, U+001C a U+001E, U+0085, U+2028 e U+2029. Para o git, `+x = 1\r# conserta: ERRO-PROVA-1` é uma linha só, acrescentada. O portão a parte em duas, e o pedaço com a marca não começa com `+`, então `:282` não o conta. O `git grep -o` de `:251` lê pela quebra do git e vê a marca. A S2 prova os quatro separadores. O controle da S2 é a mesma branch com `# conserta: ERRO-PROVA-1` sozinho na linha, e ali o portão recusa. Um CR solto é quebra de linha válida para o interpretador da stack, então o arquivo de teste continua rodando.
Caminho de ataque: o mesmo de A1, com um passo a menos. Quem quer tirar o cartão de erro do caminho sem o teste vermelho põe a marca depois de um CR, passa no portão do `cmd_pr` sem a linha `conserto:` do QA, e, depois do merge, `armadilhas` (e o `git grep -l` previsto para o `--sincronizar` do P3) vê a marca na develop e tira o cartão. Não é preciso um 2º PR.
Severidade: média (burla de controle de processo, sem dado nem segredo). Correção mínima: em `conserto_sem_vermelho`, ler a saída do `git diff` em bytes, sem `text=True` (por exemplo, um parâmetro do `_git` que desligue o modo texto), decodificar com `errors="replace"` e separar só em `"\n"`, nunca com `splitlines` nem com a tradução de quebra do modo texto. Assim a linha `+` fica inteira, com CR, FF, VT, U+001C a U+001E, U+0085, U+2028 e U+2029 dentro dela. Teste de abuso: os quatro casos da S2 (CR, FF, U+2028, U+0085) têm de recusar com o motivo `falta no parecer de QA`. Esforço: P. Dono: o autor do P2 (`tech-lead`, E14.1057). A1 só foi corrigido no `diff`, por isso este achado volta como bloqueante (G1.2: `explorável: S2`), e não como cartão.

Conferido no delta, sem achado:
- **Histórico depois da troca do quadro (`:234-237`):** a trava continua segura até o `os.close`, e `is_symlink` do `historico.md` é checado antes da troca. Se o append falhar, o cartão fica no quadro e o aviso diz `<ID> no quadro, fora do historico.md` (`test_historico_que_falha_depois_da_troca_avisa_o_cartao_no_quadro`). A numeração seguinte lê o quadro, então o ID não se repete. Não abre caminho novo: quem consegue fazer o append falhar já escreve na pasta do quadro.
- **Numeração por `chave_do_cartao` (`:218`):** casefold mais caixa alta só pode aumentar o maior número usado, nunca reaproveitar um ID. É o mesmo casamento do `linha_movida` (`test_id_em_minusculas_ou_com_ligadura_conta_como_usado`).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum.
Ferramentas: a varredura de segredos e o SAST não estão no PATH desta estação (lacuna registrada). O delta não traz credencial nem configuração.
