---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-sem-marca
commit: 728039d7ae70c04c84621640429df7c28f1ebd82
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (PR 1641, VERSAO-NOVA-FORJADA-DERRUBA-VD3, VD3-SEM-MARCA)

Etapa E1.3226. Base `develop` em 7c1ae84bbe291c7336ecc1bfc82e6422d63d309d; head revisado 728039d7ae70c04c84621640429df7c28f1ebd82 (10 commits: a entrega E1.3209 e a volta do CI E1.3215).

## Achados
- A1 (recomendado) docs/hooks.md:21 · O texto da guarda de versão segue falando só do "cache `.forge/run/versao-nova` do doutor": falta dizer que a prova se procura nas cópias de estado (principal e, no clone da área, a de `<P>`), que vale o mais grave e que cache que não é arquivo vira `versão não conferida`.
- A2 (recomendado) bin/forge-check:13549 · No clone de contribuição (`~/.forge-contrib/wt/<x>`, fora do `denyWrite` de `.forge/`) um `versao-nova` não vazio tira o `e_o_forge`, e com ele a catraca da classe e os checks exigidos; o mesmo já valia com um `.forge/versao` ali, então não é superfície nova. Cartão para a segurança.

## Sondas

## Parecer
Aprovado. A mudança aperta a VD-3: a prova de atraso deixa de depender do marcador `.forge/versao`, que o agente pode tirar, trocar ou mover, e passa a ser lida onde o doutor a grava (`copias_de_estado`). Nenhuma regra protegida sai; o rótulo que a catraca pede é por tocar `bin/forge-check`, decisão do dono.

Checklist (skill `engineering-practices`):
- Escopo: faz o que o cartão pede (A1-A8, P1, P2, P10, P11 dos ataques E1.3196 e E1.3200), e o PR-0b e o L11 ficam fora, como o corpo declara. A volta E1.3215 (`cache_vazio`) corrige a causa do vermelho da parte 4/10: o `{}` de `preparar_controle` e o placeholder vazio do sandbox no clone do Forge não podem tirar o `e_o_forge`.
- Correção: conferi os ramos de `comparar_com_o_cache_do_projeto`. Sem cache, o comportamento antigo se mantém (com marcador: `ok`, ou `versão não conferida` com a verificação desligada; sem marcador: `ok`). Com cache, `max` por `GRAVIDADE_DO_CACHE` (`ok` < `erro` < `correcao` < `atrasada`), e o `{}` do próprio clone não cala a prova de `<P>` (teste `test_p10_clone_com_placeholder_proprio_vale_o_mais_grave`). Numa subpasta, o `git rev-parse --git-common-dir` devolve `../.git` e `raiz_principal` resolve para a raiz da cópia (teste L8). O doutor só grava o cache em sessão de projeto (`hook.projeto` sem `clone_do_forge`), então o clone do Forge normalmente não tem cache, e o que o sandbox ou o `preparar_controle` deixam é vazio, coberto por `cache_vazio`.
- Arquitetura e regras: `R-MAIN`, `R-VERIFY`, `R-NEUTRO` e `R-CUSTO` respeitados. Fragmento em `changelog.d/`; `CHANGELOG.md` e versão sem mudança. Critério de reversão no corpo do PR.
- Legibilidade: `ler_o_cache` é a leitura antiga extraída sem mudança, fora o ramo "não é arquivo". O laço no lugar do `any` está comentado pelo teto do corpus.
- Segurança: a avaliação de fundo é do `security-engineer` (`R-SEGURANCA`). A A2 registra o que vi na leitura e não bloqueia, porque não abre superfície nova.
- Performance: os subprocessos do corpus dos hooks não mudam (6816); o interpretador sobe 2592 passos (+0,498% sobre 7150166), dentro da alçada de +0,5% do dono, com prova em `tests/provas/v0479-corpus-custo.md`.
- Testes: 35 testes cobrem os ataques, os casos legítimos (também no clone) e os ramos de falha: pasta, link, link para `{}`, ilegível, JSON quebrado, lista, objeto e FIFO, este por subprocesso com `-I` e ambiente limpo. O git roda com ambiente limpo. Há 26 mutantes em 4 specs, um por operando nas guardas novas, e os dois mutantes de `autorias` em `tests/mutantes/v049-e1819-3b-4.json` foram realinhados à linha nova.
- Tamanho (H1): `bin/forge-check` com 54 inserções e 13 remoções, mais 1 linha em `bin/forge-testes`, dentro do teto. É um comportamento só: onde a prova da VD-3 é procurada, e o `e_o_forge` e as `autorias` leem as mesmas cópias.
- Commits: Conventional Commits em português, um por mudança, com as voltas identificadas pela etapa.

Verificado por mim, sem rerrodar o SHA:
- `python3 -m unittest tests.test_vd3_sem_marca` no head: 35 testes, OK.
- `bin/forge-mutante` das 4 specs: não rodou localmente (semáforo da máquina em load1/nproc 1.00, acima do teto de 0.75; rc=2, nada executado). Valem os jobs `mutação (specs do diff)` das 5 specs, verdes no CI do head.
- `gh pr checks 1641`: run 50890787040 no headSha 728039d7a, conclusão success. Estão verdes a suíte 3.12 (partes 1 a 10), a instalação, a `bateria (python 3.14)`, as verificações longas, a mutação e o teto de pulados. Ficam pendentes ou vermelhos só `bateria (espera parecer)` e `catraca`, que esperam o parecer ou o rótulo.

- ci: 728039d7ae70c04c84621640429df7c28f1ebd82 verde
