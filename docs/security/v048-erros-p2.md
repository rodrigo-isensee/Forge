---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-erros-p2
commit: 5868ab882f2763bf6562326b10016b71f3d737a6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1102, P2 do aprendizado com os erros), revalidação da volta 2 (E14.1154)

Escopo: só o delta. Pelo `forge-check parecer delta docs/security/v048-erros-p2.md`, de a9e9a98c a 5868ab88, só `bin/forge_erros.py` está no domínio. O `_git` (`:173-174`) passou a ler a saída em bytes e a decodificar com `errors="replace"`, sem o modo texto. O laço de `conserto_sem_vermelho` (`:276`) separa só em `"\n"`. Os testes ficam fora do domínio e entram só como prova.
- ci: 5868ab882f2763bf6562326b10016b71f3d737a6 verde

CI: `gh pr checks 1102`, run 46701779385 com headSha 5868ab88, concluído com sucesso: suíte 1/10 a 10/10, baterias, instalação e teto de pulados em pass. A catraca (run 46701877381) também passou. Fica pendente só a `bateria (espera parecer)`, que aguarda este parecer. Rodei aqui `python3 -m unittest tests.test_forge_erros` (49 OK) e a S2 com as variações.

Gatilhos: controles-do-forge (portão do conserto com vermelho), entrada-nao-confiavel (diff e histórico lidos), escrita do quadro sob trava

## Achados
- A1 (bloqueante) bin/forge_erros.py:271 · resolvido na volta 1 (S1); o delta não o toca.
- A2 (bloqueante) bin/forge_erros.py:276 · resolvido: com a saída em bytes (`:173-174`) e a separação só em `"\n"`, a linha `+` fica inteira, e a S2 recusa em CR, FF, U+2028 e U+0085 e nas variações (abaixo).

## Sondas
- S2 · bin/forge_erros.py:276: branch feat acrescenta `tests/evals/x.py` com `x = 1<sep># conserta: ERRO-PROVA-1` (sep: CR, FF, U+2028, U+0085), cartão no KANBAN.md; `conserto_sem_vermelho(r,'develop','feat',None)` · espera: `falta no parecer de QA` · obtido: o mesmo nos quatro

## Detalhe dos achados
**A2 (resolvido).** Rodei a S2 no head 5868ab88 e, como controle, no `bin/forge_erros.py` de a9e9a98c. Também testei estas variações:
- CRLF no meio da linha e no fim dela;
- VT, U+001C, U+001D, U+001E e U+2029;
- NUL antes da marca;
- byte 0x85 solto (Latin-1) e UTF-8 truncado ou inválido antes da marca, para ver se o `errors="replace"` engole a marca.

No head, todos os casos recusam com `falta no parecer de QA`. No a9e9a98c, os separadores passavam (`[]`). O NUL e os bytes inválidos já recusavam lá. O decodificador troca só a sequência inválida por U+FFFD e mantém os bytes ASCII seguintes, então a marca continua inteira. Um 0x85 solto vira U+FFFD, não U+0085, e não corta a linha porque a separação é só em `"\n"`. O teste de abuso é `test_marca_depois_de_cr_ff_ou_separador_unicode_na_mesma_linha_recusa` (`tests/test_forge_erros.py:530`), com os quatro separadores da S2.

Conferido no delta, sem achado:
- **Outros chamadores do `_git`:** são três, em `:252`, `:267` e `:271`. Nenhum lê o `.stderr`, que agora sai em bytes.
- **`armadilhas` (`:252`):** passa a receber o texto decodificado do mesmo jeito. O `findall` não depende da quebra de linha.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum.
Ferramentas: a varredura de segredos e o SAST não estão no PATH desta estação (lacuna registrada). O delta não traz credencial nem configuração.
