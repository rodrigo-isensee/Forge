---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-i186-selar-wt
commit: 93003026fd70fc667532dd511040d92b12635ed3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 E1.279 (PR 1194, I-186)

## Gatilhos
Gatilhos: teste que cria pasta em `~/.forge-contrib` (escrita fora do TMPDIR) ao lado de controle do Forge (guarda EJ 34 do `brief selar`)

## Resumo
Diff 7a1469ee..93003026: só `tests/test_forge_dono.py` (+21/-1) e o fragmento do changelog; nenhum arquivo em `bin/`, `skills/`, `agents/` ou `.github/`.

- **Permissão:** `pasta_temporaria_fora_das_copias` (tests/test_forge_dono.py:586-594) cria `.forge-contrib/tmp-testes` com `mkdir(mode=0o700)`; o modo passa pela umask, então nunca abre mais que 0700. Na máquina, `drwx------+`; a ACL padrão herdada de `~/.forge-contrib` fica com `mask::---` (o modo do mkdir zera o grupo), logo o usuário nomeado da ACL não tem acesso efetivo. Cada teste ainda nasce em `mkdtemp` (0700, nome aleatório) dentro dela, apagado por `addCleanup(shutil.rmtree)` (tests/test_selo_e_entrega.py:54-55).
- **Vazamento:** a pasta só recebe os repositórios-fixture do teste (pedido de exemplo, `HOME` falso, `GIT_CONFIG_GLOBAL=/dev/null`); nenhum segredo nem token. O `TMPDIR` passado ao subprocesso (linhas 601 e 679) aponta para ela, nada mais do ambiente muda. Resíduo de execução morta (uma `forge-selo-*` de 15:34, da queda do container) fica 0700 do dono, sem conteúdo sensível.
- **Link de outro usuário:** `mkdir(exist_ok=True)` seguiria um link já plantado em `~/.forge-contrib/tmp-testes`, mas plantá-lo exige escrita em `~/.forge-contrib`, que só o dono tem (criada com a umask, `other::r-x` aqui, dentro de `/root` 0700). Sem atacante com essa escrita, não há caminho; não é achado.
- **Fora de wt/ (CI):** o laço só casa o par de componentes `.forge-contrib`/`wt` no caminho resolvido; em `/tmp` devolve o próprio `gettempdir()`, sem escrita nova. O patch de `tempfile.tempdir` vale só durante o `super().setUp()`.
- **Guarda EJ 34 intacta:** `travas_dos_evals` (bin/forge-check:10305-10325) não foi tocada; o teste só tira a raiz da fixture de dentro de `wt/`, para que o brief gerado não cite uma worktree que não existe. A guarda segue reprovando worktree de outra branch citada no brief (casos em `tests/evals/test_regressao_forma.py`, inalterado).

## Riscos aceitos e ferramentas
Sem risco aceito. Ordem do dono do dia (sem teste pesado): rodei só `tests.test_forge_dono.SelarConfere` na minha cópia em `~/.forge-contrib/wt/` (6 testes, OK); a suíte inteira é a do CI do PR 1194: no head d56a224b (93003026 mais os pareceres de QA e de review, só `docs/qa/` e `docs/reviews/`), as 10 partes da suíte, as baterias, a instalação, o teto de pulados, a `catraca` e a `catraca (conferência)` em pass. Sem gitleaks/semgrep nesta revisão: o diff é um teste sem segredo nem dependência nova.
