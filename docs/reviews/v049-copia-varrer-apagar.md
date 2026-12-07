---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-apagar
commit: 0ec42a60b44c671fa9b281aace97700c22055bbb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 E1.829 (PR 1294, `forge-copia varrer --apagar`, PR-4 do desenho limpeza-clones-velhos)

## Escopo lido
Diff `f56da2dc..0ec42a60`: `bin/forge-copia` (+132/-9, 141 linhas, dentro do H1), `tests/test_forge_copia_varrer.py` (classe `Apagar`, 10 testes), `tests/mutantes/v049-copia-varrer-apagar{,-2,-3,-4}.json` (25 mutantes), `tests/mutantes/v049-copia-varrer-seco-3.json` (a guarda do `varrer` sem flag) e `changelog.d/v049-copia-varrer-apagar.md`. Confrontado com as condições 1 a 5, "Como sai" e A1, A4, A5, A9 de `docs/arquitetura/limpeza-clones-velhos.md`.

- ci: 0ec42a60b44c671fa9b281aace97700c22055bbb verde
- checks lidos (`gh pr checks 1294`): suíte 1/10 a 10/10, instalação, bateria passos/verificações longas/python 3.14, teto de pulados, catraca conferência todos `pass`; só `bateria (espera parecer)` pendente, à espera deste parecer
- teste do item: `python3 -m unittest tests.test_forge_copia_varrer` · Ran 24 tests, OK
- mutantes: `bin/forge-mutante --processos 1` nas 4 specs do item · os 25 `morreu`; a guarda realinhada de `v049-copia-varrer-seco-3.json` (`bin/forge-copia:648`) e a de `v0476-stack-deps.json` (`bin/forge-copia:266`) · `morreu`; `--cobertura --base f56da2dc` · nenhuma linha sem mutante

## Julgamento dos pontos pedidos
- **Condição 5 no `--seco`:** correta. O desenho põe "fora de uso agora" no critério de quem sai, e o `--seco` só serve se prevê o `--apagar`; sem ela, o `--seco` marcaria `sairia` cópias que o `--apagar` deixa. A mudança só desloca casos de `sairia` para `fica` (lado seguro), e os testes do `--seco` passaram a envelhecer a cópia, sem afrouxar nenhuma asserção.
- **Specs realinhadas:** a de `v049-copia-varrer-seco-3.json` troca só o trecho para a linha nova do `main`, e o teste que mata é o mesmo (recusa do `varrer` sem flag); a de `v0476-stack-deps.json` (comando ausente sai 1) segue única porque a variável nova virou `erro`. As duas morrem no head. O texto da guarda do `varrer` ainda diz "o --apagar é a PR-4", sem efeito no veredito.
- **Desenho:** flock com `O_NOFOLLOW` e `LOCK_NB`; `.lixo` aberto com `O_DIRECTORY|O_NOFOLLOW` e `rmtree` por `dir_fd`; segunda `sujeira()` depois do gh e terceira depois do rename, com volta ao nome; worktree por `git worktree remove` sem `--force` (o teste com a conferência neutralizada prova a recusa do git); todo git na cópia pelo `BLINDADO`. A dúvida (`agentes.json` ilegível, HEAD não lido, `lstat` que falha) segura a cópia. Cada ataque tem teste de comportamento, sem teste que lê a fonte.

## Achados
- A1 (recomendado) bin/forge-copia:463 · O agentes.json é lido por read_text (segue link, sem teto, FIFO bloqueia a varredura) e o arquivo None vira set(); o vigia lê pelo agentes.ler_estado e trata None como dúvida. Usar ler_estado e devolver None sem arquivo daria a mesma leitura do desenho.
- A2 (recomendado) bin/forge-copia:581 · Cópia que sujou e não voltou ao nome fica em .lixo/ com rc 0, e a próxima varredura a apaga pelo terminar_lixo sem sujeira(): trabalho não enviado sai. Raro (dois renames falham), mas contar como falha (rc 1) e conferir no terminar_lixo fecha o caminho.
- A3 (recomendado) bin/forge-copia:556 · Link dentro de .lixo/ nunca sai (rmtree recusa link) e toda varredura seguinte sai 1 para sempre; os.unlink(nome, dir_fd=lixo) no link é seguro (não segue) e encerra a sobra.

## Parecer
Aprovado no head 0ec42a60. Faz o que a PR-4 pede, sem PR-5 a PR-7 misturadas; guardas com mutante e teste do ramo de falha; CI do head verde. Os três achados são recomendados (nenhum tem gatilho alcançável hoje fora de erro do sistema de arquivos ou escrita no estado protegido) e viram cartões depois do merge.
