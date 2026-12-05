---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r3-post-pela-tupla
commit: 66d207291d6e186b069b7b04079670bd5f3456de
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.338, PR 1205, corte R3 do G2)

Sou uma instância diferente da autora (a entrega foi a E1.336). Este review corre em paralelo com o QA e a segurança, no mesmo head.

## Escopo lido
- Diff `32df55bf..66d20729`, dois commits em Conventional Commits, em português:
  - `ad6f65af`: `bin/forge_pareceres.py` (+17 -12), `bin/forge-check:4589` (1 linha), `tests/test_forge_pareceres.py`, a spec `tests/mutantes/v049-g2-r3-post-pela-tupla.json` (M1 a M6) e o fragmento.
  - `66d20729`: realinha o M29 de `v0481-g2-1-publicar-5.json` e o M51 de `v0481-g2-mitigacoes.json` (AR-12).
- Tamanho: cerca de 18 linhas de código, dentro do teto H1. É um comportamento só: os POST vão à tupla conferida, com `--hostname`.
- Contexto: `docs/arquitetura/v049-g2-estado.md`, seção 4, linha R3, e o critério de parada `post-desviado`.

## Checklist
1. **Pedido.** O `pr_aberto` lê `repositorio_do_remoto` uma vez, confere a URL do PR contra a tupla lida e a devolve em `repositorio` (`bin/forge_pareceres.py:154-157`). O `gravar_status` passa a receber essa tupla (`:160-165`). Os POST do `publicar` e a releitura do comentário usam a mesma tupla (`:368-386`). O `cmd_parecer_agregar` passa a tupla do PR que já conferiu. Entre a conferência e a escrita, ninguém relê o `origin`. O `grep "{{owner}}" bin/forge_pareceres.py` sai vazio. O diff não faz nem mais nem menos do que a linha R3 pede.
2. **Regras.** A mudança aperta e não afrouxa: fixa o destino da escrita e não tira nenhuma recusa. Os dois arquivos estão em `PROTEGIDOS`, então vale o `afrouxa: não` do parecer de segurança (`R-CONFORMIDADE`). O texto do PR traz o critério de reversão. Versão e `CHANGELOG.md` ficaram intocados, com o fragmento em `changelog.d/` (`R-CONTRIB`). `R-NEUTRO` está ok: o host de exemplo é fictício.
3. **Legibilidade.** As docstrings do `pr_aberto` e do `gravar_status` dizem de onde vem a tupla. O comentário na linha `repo = pr["repositorio"]` cita a M18.1 A2.
4. **Erros.** A chave `repositorio` só existe no PR que passou pela conferência, e o `None` do `nenhum=True` não chega ao `gravar_status`. Uma falha na escrita continua caindo no `Recusa(... já gravado: ...)`.
7. **Testes.** O teste novo `test_c23_post_vai_ao_repositorio_do_origin` (`tests/test_forge_pareceres.py:308`) usa um `origin` GHE em caixa mista e `GH_REPO` apontando para outro repositório. Ele confere a lista exata das 5 chamadas de escrita: o comentário, a releitura e os 3 status. O teste do agregar passa a conferir a chamada inteira do status. A comparação é por igualdade de lista, não por substring, então o falso é tão estrito quanto o script (item 12).
9. **Commits e guardas.** Os commits estão limpos. A guarda mudada (`:155`) tem mutante (M1, e também o M51 realinhado) e teste do ramo de falha por comportamento.
11. **Testes de ausência.** O `test_falha_antes_do_status_diz_o_que_ficou` foi relido. O texto que ele procura (`repos/dono/repo/issues/comments/501`) é o caminho novo, e o teste segue verde.

## Verificações
- ci: 66d207291d6e186b069b7b04079670bd5f3456de verde

`gh pr checks 1205` no head `66d20729` (run 47474582245): todos os checks em `pass` (instalação, suíte 1 a 10, verificações longas, passos, python 3.14, teto de pulados, árvore provada, catraca (conferência)). Ficam de fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo. Não rerrodei o SHA.
- Testes afetados: `python3 -m unittest tests.test_forge_pareceres`, 178 testes, OK.
- Mutantes da spec, um por vez, à mão (troca do `de` pelo `para`, só os testes declarados, arquivo restaurado depois): M1, M2, M3, M4, M5 e M6 morreram. O M29 de `v0481-g2-1-publicar-5.json` e o M51 de `v0481-g2-mitigacoes.json` também morreram. Na branch, o `de` de cada um casa exatamente uma vez.
- Nenhuma outra spec de `bin/forge_pareceres.py` ou `bin/forge-check` mudou de contagem de `de` entre a base e o head. As contagens diferentes de 1 que existem já estavam assim na base `32df55bf` e estão fora deste diff.

## Achados
- A1 (recomendado) tests/mutantes/v049-g2-r3-post-pela-tupla.json:6 · O M1 repete o M51 realinhado de v0481-g2-mitigacoes.json: mesmo de, para e teste. Mutante duplicado custa um run da mutação sem provar nada novo; basta um dos dois.
- A2 (recomendado) bin/forge_pareceres.py:369 · O `gh api user` (M1.4) e o `gh pr list` (:143) seguem sem `--hostname`/`--repo` da tupla. Com origin GHE ou GH_REPO desviado, a recusa ainda sai fechada (login ou URL não casam), mas a mensagem engana; cartão para alinhar as leituras à tupla.

## Parecer
Aprovado. O diff faz um comportamento só, dentro do teto, e cumpre a linha R3. O teste novo confere os argumentos exatos e falha antes, como mostram os mutantes M2 a M6 mortos. O CI do Revisar-sha está verde. A1 e A2 são recomendados e viram cartão depois do merge.
