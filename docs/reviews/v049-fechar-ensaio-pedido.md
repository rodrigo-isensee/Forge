---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-ensaio-pedido
commit: fe2856343fdff33883f947719f64c66b404e3c81
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, o ensaio do fechamento confere o pedido (PR 1906, E1.4315)

Revalidação do parecer dado sobre `126f4b82` (E1.4292). Delta lido: `126f4b8..fe28563`, pelo `forge-check parecer delta`: `bin/forge-fechar`, `bin/forge-testes`, o fragmento, as duas specs de mutantes e `tests/test_fechar_dryrun_pedido.py`. O resto do intervalo são os três pareceres.

## Parecer

**Aprovado.** Os dois recomendados da rodada anterior fecharam e o delta não traz achado novo.

**A1 fechou.** `bin/forge-testes` voltou ao texto da base, e o módulo declara `COBRE = ("bin/forge-fechar",)`. O `bin/forge-testes --listar` aponta o módulo tanto para `bin/forge-fechar` quanto para `bin/forge-check`.

**A2 fechou.** A decisão usa o código de saída e a linha `criterios: pedido ...`, lida do começo, no lugar da busca na saída inteira. O caso que provava o defeito (critério que cita a frase do erro) agora sai com 0, e virou teste.

**O código 2 aceito só sem item `C-n` corresponde à rodada real.**
- `cmd_criterios` devolve 2 em dois casos: o arquivo não abre ou o pedido abre e não tem item `C-n`. A linha de resposta separa os dois, e só o segundo é aceito. A recusa do `--raiz-pedidos` não traz essa linha.
- A rodada real (`forge-check pr`, por `pedido_da_conferencia`) só abre o arquivo; ela não lê os critérios `C-n`, usados apenas pelo `criterios`. Pedido sem item `C-n` não é motivo de parada nela.
- Executado em repositório temporário, com o `forge-check` real: a rodada real de um pedido sem item `C-n` parou no passo 1 porque o cenário não tem pareceres, sem citar critério.

**Sondas do delta, no mesmo ambiente:**

| Entrada | Ensaio |
|---|---|
| pedido sem item `C-n`, sem a seção de critérios, com `id:` no cabeçalho ou vazio | 0 |
| critério que cita a frase do erro; critério repetido | 0 |
| pedido com bytes que não se leem | 1, com o motivo |
| pasta recusada cujo nome traz uma quebra de linha e a frase da resposta aceita | 1, com o motivo |

**Soma de linhas:** no PR, 483 adicionadas e 3 removidas em dez arquivos, igual no `git diff --numstat` e no GitHub. Sem os três pareceres (154), são 329 e 3. Código: 22 adicionadas e 1 removida, só em `bin/forge-fechar`, abaixo do teto de 150. O resto é teste (152 e 1), specs de mutantes (152), documentação (1 e 1) e fragmento (2). O delta do autor soma 98 e 12.

**Testes.** `python3 -m unittest tests.test_fechar_dryrun_pedido`: 17 testes, OK. As linhas de decisão mudadas têm mutante declarado, e a mutação das duas specs está verde no CI. Nenhuma asserção saiu no delta.

- afrouxamento real: não

Motivo: a leitura ficou mais estrita. O único caso que passou a ser aceito é o pedido que existe e era recusado por engano; a rodada real, a catraca e o merge não mudam.

- ci: fe2856343fdff33883f947719f64c66b404e3c81 verde

Pelo `gh pr checks 1906`: tudo concluído e verde; os pulados são os de push na develop e a cobertura informativa.
