---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-dono-fifo
commit: abc64651f30e37e3a126e67375acd61e8437565d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.498, PR 1224, só arquivo regular lido em docs/pedidos e no quadro)

Instância diferente do autor (entrega E1.491). Review em paralelo com QA e segurança no mesmo head. Ataques de referência: E1.490 (`docs/arquitetura/v049-dono-fifo-ataques.md`).

## Escopo lido
- Diff `5a46ed6f..b3425323`, um commit (Conventional Commits em português, um comportamento): `bin/forge_dono.py` (+7 −2: `import stat`; `_ler_com_teto` abre com `os.open(O_RDONLY|O_NOFOLLOW|O_NONBLOCK)` e confere `fstat`/`S_ISREG` antes do `read`), `tests/test_forge_dono.py` (classe `FifoEmPedidos`, 2 testes; mock do `test_quadro_ilegivel_vira_aviso` trocado de `Path.open` para `os.open`), `tests/mutantes/v049-dono-fifo.json` (M1 a M3), `changelog.d/v049-dono-fifo.md`. Tamanho: 7 linhas de produção, bem abaixo do teto H1.
- Guardas mudadas: `bin/forge_dono.py:613` (`O_NONBLOCK`, M2), `:615` (`S_ISREG`, M1), `:616` (o `raise` do não regular, M3). Um mutante por linha.

## Checklist
1. Pedido (E1.491): só arquivo regular é lido em docs/pedidos pelo `decisoes --abertas` e pela busca nos outros pedidos; teste com prazo; mutante por guarda; PR em rascunho. Nem mais, nem menos. Ataques conferidos no código:
   - B (FIFO trava, S1 e S2): o `O_NONBLOCK` faz o `open` do FIFO sem escritor voltar na hora e o `S_ISREG` recusa antes do `read`; os dois testes de `FifoEmPedidos` provam nos dois sítios.
   - A1 (não regular avisa, nunca calado): o `OSError` sobe aos chamadores, que já o tratam como "ilegível" com rc 0 (`:637-638` e `:750-751`); não há `continue` novo. Diretório `x.md` segue avisando (agora `OSError` no lugar de `IsADirectoryError`).
   - A2 (guarda nos 4 pontos): `_ler_com_teto` é a única leitura dos 4 sítios (`:636`, `:642`, `:743`, `:749`); o `grep` não acha outra leitura de pedido ou quadro nesses caminhos. O `O_NOFOLLOW` fecha a troca por link depois do `is_symlink()`.
   - O `is_symlink()` segue antes da leitura nos 4 sítios (`:633`, `:640`, `:742`, `:748`) e nas pastas (`:630`), como o ataque 4 pede.
   - Descritor: `os.open` que falha não deixa descritor; depois dele, o `os.fdopen` dono do descritor fecha no `with` em todo caminho (o `raise` do não regular, o `fstat` que falha e o `read`).
2. Regras: `R-NEUTRO` ok; `R-CUSTO` sem custo; fragmento em `changelog.d/`, versão e `CHANGELOG.md` intocados. Mesmo padrão de `hooks/ordens.py` (`ler_ordens`), sem mecanismo novo.
3. Legível: docstring diz o contrato novo (não regular levanta) e o porquê (sem janela).
4. Erros: o tipo do aviso no FIFO fica `OSError`, coberto pelos `except` existentes.
5. Segurança: parecer do `security-engineer` (`R-SEGURANCA`).
7. Testes: subprocesso com `timeout=10` (AR-2), ambiente limpo e Python com `-I`; o prazo vira falha, não trava da suíte. O mock em `os.open` compara pelo nome e repassa o resto ao `os.open` real.
11/12. Sem teste de ausência nem falso de `git`/`gh` novo.
13. Sem flag.

## Verificações
- Testes afetados: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_forge_dono` → `Ran 116 tests in 49.471s` `OK`.
- Mutantes: não rodados nesta máquina (brief); o autor registrou M1 a M3 mortos na entrega E1.491, e a catraca do CI confere a spec.
- ci (1.ª rodada): b3425323dda9a6a861f500112b29fe738f353aad verde
- `gh pr checks 1224` no head b3425323: suíte 10/10, instalação, verificações longas, passos, pareceres, teto de pulados, catraca e conferência verdes; só `bateria (espera parecer)` pendente.
- Regras "ferramenta" (`docs/engineering/praticas.md`): testes, catraca (mutante declarado) e neutralidade pelo CI verde acima; shellcheck não se aplica (Python).

## Revalidação (volta 1 do autor, head abc64651)
- Delta lido: `forge-check parecer delta docs/reviews/v049-dono-fifo.md`, intervalo `b3425323..abc64651`, no domínio `bin/forge_dono.py`, `tests/mutantes/v049-dono-fifo.json`, `tests/test_forge_dono.py`; fora dele, só os pareceres (não relidos).
- Correção do item "Descritor" da 1.ª rodada: a afirmação de que o `with` fechava o fd em todo caminho estava errada para o diretório (o `os.fdopen` recusa o diretório sem fechar o fd recebido; A1 da segurança). Agora `bin/forge_dono.py:614-620` confere `S_ISREG` por `os.fstat(fd)` antes do `fdopen` e fecha o fd com `os.close` em toda falha (`except BaseException` com `raise`); depois do `fdopen`, o `with f` dono do fd fecha no `read`. Sem fechamento duplo: o `fdopen` que falha não fecha o fd.
- B e A1 dos ataques: FIFO segue recusado antes do `read` (`O_NONBLOCK` mais `S_ISREG`); o não regular segue levantando `OSError`, que os chamadores tratam como "ilegível" com rc 0. A2 e o `is_symlink()`: o delta só toca `_ler_com_teto`, a leitura única dos 4 pontos; nada muda neles.
- Testes: `DiretorioEmPedidos` herda os 2 testes de `FifoEmPedidos` com `x.md` diretório (avisa nos dois sítios) e conta `/proc/self/fd` em 50 chamadas (falha com o vazamento; a sonda S1 da segurança vira teste). Spec: M1 com a linha nova; M4 (`os.close(fd)` para `pass`) morto pela contagem. O teste herdado do diretório listado no M1 não mata o M1 (o diretório levanta no `fdopen`); os de FIFO matam.
- Tamanho: o delta soma 6 linhas de produção; o item segue muito abaixo do teto H1.
- Testes afetados: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_forge_dono` → `Ran 119 tests in 34.090s` `OK`. Mutantes não rodados nesta máquina (brief).
- ci: abc64651f30e37e3a126e67375acd61e8437565d verde
- `gh pr checks 1224` no head abc64651 (rascunho): suíte 10/10, instalação, verificações longas, passos, pareceres, teto de pulados, catraca e conferência verdes; só `bateria (espera parecer)` pendente.

## Achados
- A1 (recomendado) bin/forge_dono.py:640 · KANBAN.md FIFO (ou outro não regular) cai no is_file() falso e é pulado calado nos 2 sítios do quadro (:640, :742), ao contrário do A1 dos ataques para os pedidos; anterior ao PR e sem gatilho pelo git; tirar o is_file() e deixar só o exists() mais a guarda de _ler_com_teto.

## Parecer
Aprovado na revalidação (head abc64651): o descritor agora fecha em todo caminho, com teste que conta os fds. Da 1.ª rodada: Uma guarda só em `_ler_com_teto` fecha o FIFO e a troca entre checagem e leitura nos 4 pontos de leitura; o não regular vira o aviso "ilegível" com rc 0; o descritor fecha em todo caminho; testes com prazo nos dois sítios de docs/pedidos e um mutante por guarda. O A1 é o mesmo silêncio para o quadro, anterior ao PR: vira cartão depois do merge.
