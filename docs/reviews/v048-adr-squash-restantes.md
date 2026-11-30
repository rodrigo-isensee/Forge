---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-adr-squash-restantes
commit: 2e966c196b4da62eafacef53b0d8947ef143fe6e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.458, PR 1021, 1ª rodada, ADR-SQUASH-RESTANTES da E14.447)

- ci: 2e966c196b4da62eafacef53b0d8947ef143fe6e verde

Base 1e2ac34505f7679905c3bcd92c5c69095bc10f79, head 2e966c19 (1 commit, docs). CI lido por `gh pr checks 1021` (rc 0), run 46282792548 com `headSha` igual ao Revisar-sha e conclusão `success`; os `skipping` são só os jobs de push na develop e a cobertura informativa.

## O que foi conferido
- ADR 0008: a seção `## Atualização (2026-11-29, E14.447 do v048)` aponta os dois trechos que perdem efeito, e os dois existem: o "`develop` só squash" do item 2 da seção 2 (linha 21) e o limite do S-16 sobre o PR mesclado por squash na `develop` (linha 48). O texto antigo fica intacto. A frase sobre a cobertura do rótulo na promoção `develop` → `homolog` bate com a condição do S-16 (head rotulado ancestral do merge), que o merge commit satisfaz.
- ADR 0019: a nota aponta a seção 1 item 3 (`--squash` no `gh pr merge`, linha 19), o "commit de squash" da seção 4 (linha 43), as Consequências (linha 76) e o Critério de reversão (linha 96), todos presentes. "Leia o merge commit que o `forge-fechar` faz hoje; as linhas `Parecer:` vão no corpo desse commit" bate com `bin/forge-fechar:224` (`metodo=--merge` para a `develop`) e `:1953-1963` (as linhas `Parecer:` fecham a mensagem do merge).
- `docs/governanca.md:28` e `docs/melhoria-continua.md:10`: nota datada anexada à frase do limite do squash, sem apagá-la, restringindo-a aos itens integrados antes de 29/11.
- As quatro notas citam a DECISÃO DO DONO de 2026-11-29 09:05 (`docs/pedidos/v048.md:193`) e a nota de 29/11 da ADR 0012 por referência, e `R-FLUXO` pelo ID, sem copiar a regra; o critério de reversão das ADRs remete ao da ADR 0012, sem criar outro.
- Escopo: as demais menções a squash como método (`docs/fechamento-integrador.md`, `docs/hooks.md`) já saíram na `develop` pelo #1016 (E14.403); as que restam em ADR 0009, propostas, retrospectivas e kanban são registro histórico ou a `main` anterior à ADR 0012, fora deste item.
- Teste `NotaSquashNaDevelop` (`tests/test_forge.py`): afirma o mínimo de 4 arquivos e exatamente uma nota por arquivo com os quatro trechos. Rodado à mão: 1 teste OK. Mutante manual, revertido depois: tirar a citação da decisão da nota de `docs/melhoria-continua.md` faz o teste falhar (1 falha), morto.
- Sem guarda mudada (só docs e um teste), portanto sem mutante declarado; tamanho por item (H1) sem linha de código. Fragmento `changelog.d/v048-adr-squash-restantes.md` presente; `CHANGELOG.md` e versão intocados. Commit em Conventional Commits.

## Parecer
Aprovado. As notas datadas apontam os trechos certos que perdem efeito nas ADRs 0008 e 0019 e nos dois docs, citam a decisão do dono e `R-FLUXO` pelo ID e preservam a história; as afirmações sobre o `forge-fechar` batem com o script.
