---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-rede-do-forge-check
commit: 35f9e2363935a76f464d23892fe5a53f8c535485
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052, rede do git do forge-check pela configuração do usuário (E900.61, PR 1743), 2.ª rodada

- ci: 35f9e2363935a76f464d23892fe5a53f8c535485 verde

## Parecer
Aprovado. Os quatro achados da rodada anterior fecharam e não há achado novo.

afrouxamento real: não. Nenhuma guarda sai e nenhum teste perde caso ou asserção: o `ls-remote` e o `fetch` aceitam menos da config da cópia e menos protocolos do que na base. O mapa de `bin/forge-testes` só ganha testes.

**Delta lido:** `9ec3012202f1bac08e017c5f3ea83c501211e186..35f9e2363935a76f464d23892fe5a53f8c535485`, inteiro. O autor diz que mudou só teste, mapa, comentários e fragmento, e o diff confirma: em `bin/forge-check` só a docstring do `git()`; em `bin/forge_pareceres.py` só o comentário de `OPCOES_DE_REDE`; em `bin/forge-testes` uma entrada do mapa; no teste, um arquivo a mais na cópia; no fragmento, uma frase. O resto do intervalo são os dois pareceres anteriores.

**Achados anteriores:**
- A1, fechado: `tests/test_brief_forma_aceita.py:159` copia também o `forge_pareceres.py`. O caso 7 passa aqui e no CI.
- A2, fechado: `bin/forge-testes:236` traz o `test_brief_forma_aceita` na linha do módulo, e o `--listar` o aponta.
- A3, fechado: a docstring do `git()` diz que, sem o módulo ao lado, o processo sai com 2, e não com 128. Confere com o `modulo_do_bin`.
- A4, fechado: o comentário de `OPCOES_DE_REDE` diz que a ordem importa e por quê. Confere com o corte por posição do `rede_do_usuario`.

**O que vale da rodada anterior:** o código que executa a rede é o mesmo, então a leitura feita no `9ec3012202f1bac08e017c5f3ea83c501211e186` vale para este commit e não foi refeita:
- a função está no lugar certo, ao lado do `git_lido`, e é a única via de rede do `git()`;
- o código que lê e devolve as chaves do usuário está claro para quem mantém, agora também com a ordem das opções escrita;
- a terceira spec cabe na entrega: 22 mutantes, todos de linhas deste item, em três arquivos por causa do teto de 8 por arquivo.

**Testes rodados aqui:** `tests.test_brief_forma_aceita` e `tests.test_conferente_estavel`, os dois que montam cópia parcial do `forge-check`: 25 testes, OK. Nenhum mutante rodou aqui.

**CI do commit revisado:** as dez partes da suíte, a mutação das três specs, a instalação e a bateria verdes. Pendentes só as esperas do parecer e do rótulo.
