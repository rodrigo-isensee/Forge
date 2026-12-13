---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-repo-no-parecer-delta
commit: d196dde9606373b82245b9add243c3b76b449a0a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (resolver_repo, F-2 parte 1, PR 1437)

Etapa E1.1890, brief v049-tech-lead-1013, head d196dde9, revalidação. A rodada anterior (E1.1859) aprovou o head 4b6c68d5. Esta rodada vê só o delta f883c8a0..d196dde9, que é a volta E1.1869 do autor.

- ci: d196dde9606373b82245b9add243c3b76b449a0a verde
- delta lido: `forge-check parecer delta` mostrou 4b6c68d5..d196dde9. De 4b6c68d5 a f883c8a0 há só os três pareceres. O domínio do código são estes 5 arquivos: `bin/forge_repo_codigo.py`, `changelog.d/v049-repo-no-parecer-delta.md`, `tests/mutantes/v049-repo-codigo-3.json`, `tests/mutantes/v049-repo-codigo.json` e `tests/test_forge_repo_codigo.py`.

Contagem: 0 bloqueantes, 0 recomendados.

## Parecer
Aprovado.

- Antes de começar, `gh pr view 1437 --json headRefOid` deu d196dde9, que é o Revisar-sha. Não há código depois dele.
- A1 da segurança, a linha dentro de bloco de código: corrigido. `fora_de_cerca` pula o bloco cercado por ``` ou ~~~. A cerca só fecha com o mesmo sinal, tamanho igual ou maior e nada depois dela, e a cerca sem fechamento vai até o fim. Com `^ {0,3}`, a linha com 4 espaços de recuo deixa de contar. Recuo a mais e cerca ambígua dão `não medido`, que é o lado seguro: o código nunca adivinha o repositório. As sondas S1 e S2 da segurança viraram testes. Também há testes para a cerca de til sem fechamento, a cerca menor, a cerca com texto depois, a linha depois da cerca fechada e o recuo de 3 espaços.
- A1 do review anterior, o repositório bare: corrigido por `test_repositorio_bare_da_rc_3`. O teste confere o rc 3 e a mensagem, e o repositório bare é criado com a manutenção desligada.
- Guardas: as 7 linhas de guarda novas ou mudadas têm um mutante cada, RC14 a RC20 em `v049-repo-codigo-3.json`. O `de` do RC1 foi atualizado para o regex novo. O `forge-mutante` não rodou aqui, porque o semáforo da máquina recusou com rc 3 no sandbox. Apliquei à mão cada mutante das specs `v049-repo-codigo.json` e `-3.json`, sem cache de bytecode, e rodei os testes declarados: os 15 morreram (RC1 a RC8 e RC14 a RC20). `python3 -m unittest tests.test_forge_repo_codigo` passou os 28 testes.
- Tamanho: cerca de 20 linhas de código no delta, um comportamento só. A docstring e o fragmento do changelog acompanham a mudança.
- CI do head d196dde9 (run 49157498185): as 10 partes da suíte estão verdes, e também `bateria (python 3.14)`, as verificações longas, os passos, a instalação, o teto de pulados, a catraca e a conferência. Não rodei a suíte local: a prova é o CI, pela decisão do dono de 13/12 15:56.
- Regras de leitura que alcançam o delta: nada a apontar. Só biblioteca padrão, nomes claros e commits em Conventional Commits.
