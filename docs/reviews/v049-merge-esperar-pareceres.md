---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-merge-esperar-pareceres
commit: 0deee7c382f17aa63ea09a192b3bd9bb01634aa8
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1897), PR 1446, forge-fechar --esperar-pareceres

## Rodada 1 (E1.1897, head 0deee7c3)
Escopo: diff `77207233..0deee7c3`, 2 commits (`7599f2fd`, `0deee7c3`), 9 arquivos: `bin/forge-fechar` (+81/-3, 64 linhas de código fora comentários, dentro do teto H1), `tests/test_fechar_esperar_pareceres.py` (novo, 20 testes), `tests/test_fechar.py` (o `gh` falso recusa `--admin`), 4 specs de mutantes (31 mutantes) mais a M1 de `v049-fechar-trava-orfa.json`, e o fragmento do changelog. Depois de `0deee7c3` a branch tem só `71269cc2`, commit só do parecer de segurança. Desenho de referência: `staging/architect-1887/desenho.md` revisto (E1.1892).

- ci: 0deee7c382f17aa63ea09a192b3bd9bb01634aa8 verde
  - Run 49166254313 (CI, head 0deee7c3) `success`: suíte 1 a 10, verificações longas, passos, pareceres, instalação, python 3.14, teto de pulados, árvore provada e `bateria (suíte verde, falta parecer)` `pass`; catraca 49166356150 `success`.
- Contagem por severidade: 1 bloqueante, 2 recomendados.
- Ferramentas (citadas, sem refazer a leitura): `forge-mutante --conferir --base 77207233` rc 0 (trechos no lugar); `--cobertura --base 77207233` rc 0 (só as linhas 215 e 228, texto sem guarda); `shellcheck bin/forge-fechar` limpo. O `forge-mutante` com SPEC recusou por carga (load1/nproc 1.00, rc 2); rodei à mão, com `PYTHONDONTWRITEBYTECODE=1`, os 24 não equivalentes (E1 a E15, E20 a E24, E26, E27, E30, E31) e a M1: todos mortos pelo teste declarado, com a linha de base verde no mesmo modo. Os 7 equivalentes (E16 a E19, E25, E28, E29) trazem motivo plausível (leitura inalcançável ou corrida que o passo seguinte pega).
- Leitura:
  - Desvio do desenho §2.1: o `--previo` saiu (o teste PREVIO-vaza o proíbe no forge-fechar) e virou leitura da saída do `forge-check pr` por `so_parecer_ausente`. A troca é fechada: só linhas de ausente do pedido exato esperam; qualquer outra linha, ou rc 1 sem linha, para. Aceito; o PR deve dizê-lo (A3).
  - O avanço do head segue o §2.3 (ancestralidade, um pai por commit, lista fechada A/M 100644) nos 3 modos do 2b, com compare-and-swap no `update-ref`; testes de comportamento para A1 (i) a (vi), A2, A3, A4 e A5, e cada guarda tem mutante.
  - Defeito (A1): a lista fechada do §2.3 c usa `docs/<pasta>/<pedido>.md`, mas o parecer real deste fluxo vive em `docs/<pasta>/<branch-sem-prefixo>.md` com `pedido: v049` no frontmatter (`docs/reviews/v049-pq-sem-variavel-skills.md`, e o próprio `71269cc2` desta branch: `A 100644 docs/security/v049-merge-esperar-pareceres.md`). O `forge-check pr` acha o parecer pelo frontmatter, não pelo nome. Logo o primeiro parecer real para a espera com código 1 e a junção nunca sai: o comportamento pedido não acontece. O `forge-check` falso do teste (linha 32) e o `parecer()` (linha 56) gravam e leem `docs/<pasta>/p1.md`, o mesmo erro do script, e por isso o teste fica verde com o defeito (checklist 12). A segurança achou o mesmo (E1.1899, A1); aqui com sonda própria.
  - Itens do Entregar do E1.1888 e da volta E1.1902 batem com os commits.

## Achados
- A1 (bloqueante) bin/forge-fechar:2397 · a lista aceita só docs/<pasta>/<pedido>.md; o parecer real é docs/<pasta>/<branch-sem-prefixo>.md (pedido no frontmatter): o 1.º parecer para a espera (S1). Aceite também o nome tirado do --ref e teste com esse nome (o falso em tests/...:32 e :56 repete o erro).
- A2 (recomendado) tests/test_fechar_esperar_pareceres.py:32 · o forge-check falso escolhe o parecer pelo nome do arquivo; o real o escolhe pelo `pedido:` do frontmatter; ler o frontmatter no falso pega a próxima divergência de nome.
- A3 (recomendado) bin/forge-fechar:2482 · o corpo do PR 1446 está velho: cita 20 mutantes em 3 specs (são 31 em 4, 7 equivalentes) e a "prévia reprovada"; registre também o desvio do §2.1 (sem --previo, por PREVIO-vaza).

## Sondas
- S1 · teste com acao(1) gravando docs/reviews/x.md (`pedido: p1`, aprovado) na branch melhoria/x, forge-fechar p1 --ref melhoria/x --esperar-pareceres --espera 20 · espera: avança e segue esperando · obtido: rc=1, "fora de parecer do pedido (A 100644 docs/reviews/x.md)", merges=[]

## Parecer
Reprovado no head 0deee7c3: 1 bloqueante (A1, defeito provado pela S1: com o nome real do parecer a espera para no primeiro parecer e o merge nunca sai) e 2 recomendados (A2 e A3, viram cartão depois do merge). CI do head verde. A correção volta ao autor; na revalidação leio só o delta.
