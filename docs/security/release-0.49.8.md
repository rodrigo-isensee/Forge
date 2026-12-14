---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.8
branch: melhoria/v049-release-0498c
commit: c5e93e88d725d684c525dd7fcc104a82a2c4f5e2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: release-0.49.8 (E2.9, revalidação por delta)

Revalida o parecer da leva (E2.4, `commit: cd68a8f9`, branch `melhoria/v049-release-0498b`, commit `42f6ea05`; a rodada anterior está no git) no head novo da marca, `c5e93e88` (PR 1482), para a promoção refeita a partir da develop atual.

Gatilhos: workflow do CI (`ci.yml`, passo Publicações), controle de portão (forge-abrir-pr diante da catraca, forge-fechar --dry-run, forge-mutante --conferir --todas), afrouxamento rotulado (PR 1454).

- ci: c5e93e88d725d684c525dd7fcc104a82a2c4f5e2 verde

## Delta lido
- `forge-check parecer delta docs/security/release-0.49.8.md`: intervalo `cd68a8f9..c5e93e88`, sem o que veio da develop; "nenhum arquivo do domínio mudou · revalida: não". O commit próprio da marca (`c5e93e88`) só toca `CHANGELOG.md`.
- Como a leva da promoção inclui os 24 PRs que entraram na develop desde `cd68a8f9` (#1450 a #1479), li também o código do domínio deles no diff `cd68a8f9..c5e93e88`: `.github/workflows/ci.yml`, `bin/forge-abrir-pr`, `bin/forge-fechar`, `bin/forge-mutante`, `bin/forge-testes`, `bin/forge-contador`, `bin/forge-ritmo`, `bin/forge_erros.py`, `bin/forge_tamanho.py`. Nada em `hooks/`, `.githooks/`, `scripts/`, `tests/catraca.py`, `tests/config.json`, `docs/regras/` nem `.claude-plugin/`.
- `ci.yml:704-710` (PR 1454, rótulo `afrouxa-regra` por tocar arquivo protegido): com 250 commits ou mais, a lista vem de `HEAD^1..HEAD^2` do checkout, com o segundo pai igual ao `HEAD_SHA` do evento, forma de 40 hex e faixa 250 a 1000; fora disso, falha fechada. Evento `pull_request`, sem escrita; o consumidor (`conferir_publicacao`) não mudou. Revisado no parecer próprio (`docs/security/v049-pareceres-250-commits.md`, aprovado, "afrouxa: não"); confirmo: troca uma recusa por uma lista conferida, sem abrir caminho para parecer forjado.
- `bin/forge-abrir-pr:83` (`so_falta_o_rotulo`): teste apagado ou renomeado, e a queda de contagem que ele explica, passam a abrir o PR em rascunho com aviso. Só local: a catraca do CI segue exigindo o rótulo do dono antes do merge; a mensagem é refeita pelo `_msg_afrouxado` da catraca, não casada solta.
- `bin/forge-fechar:2149` (`avisar_controle`): o aviso de caminho protegido virou função e passou a rodar também no `--promover --dry-run`; só aviso, argumentos por argv ao `python3 -I`, catraca carregada conferida pelo blob. Não muda código de saída nem alcança `homolog`/`main` (`R-MAIN`).
- `bin/forge-mutante:1206` (teste declarado que não resolve) e prazo estourado: lê a AST sem importar; só aperta a conferência (mais motivos de `sem veredito`/desencontro).
- `bin/forge-testes:436` (`varreduras`): acrescenta classes ao plano local; subprocesso por lista, sem shell; o CI segue rodando a suíte inteira.
- `forge-contador` (junção do GitLab no `--por-dia`, assunto passa por `visivel`), `forge-ritmo` (id vazio), `forge_erros.py` (aviso em stderr), `forge_tamanho.py` (pontuação do fim): só leitura e contagem, sem fronteira nova.
- Segredos: diff do intervalo varrido pelas formas de token de forja, chave de nuvem, chave privada e token de chat; nenhuma ocorrência.

## Achados anteriores
O parecer E2.4 não tinha achados; nada a carregar.

## Riscos aceitos e ferramentas
Sem risco aceito novo; os afrouxamentos do E2.4 seguem com a decisão do dono, e o rótulo do PR 1454 cobre só o arquivo protegido. Ferramentas: git e gh (leitura). A ferramenta de segredos, a de dependências, o SAST e os linters de workflow não estão no PATH (lacuna; os passos do CI cobrem). Suíte inteira: CI do PR 1482 no `c5e93e88` (run 49300553260), verde fora do check que espera este parecer.

## Parecer
Aprovado: o delta da marca está fora do domínio, e os PRs da develop que entram na leva não abrem regressão de segurança nem afrouxam portão além do que o dono já decidiu.
