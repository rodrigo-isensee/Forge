---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-sobre-s1
commit: ef7853a4e9df704111a58525ccbeccda2b471372
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (PR 1440, revalidação no ef7853a4, E1.1939)

Gatilhos: `bin/forge-check` PROTEGIDO, `bin/forge-testes` sensível; selo do brief.

Volta por delta (`R-REVIEW`): li `forge-check parecer delta` de `dee9a66b..cdb7c66a`. No domínio aparecem `bin/forge-check` e `bin/forge-testes`. O hunk de `bin/forge-check` (X3, o par brief e selo em `uniao_de_briefs` e `sondas_no_corpus`) veio inteiro da develop 20f18744: `git diff 20f18744 ef7853a4 -- bin/forge-check` é igual ao diff aprovado `506a8c88..dee9a66b`. Contagem por severidade: crítica 0, alta 0, média 0, baixa 0.

- ci: ef7853a4e9df704111a58525ccbeccda2b471372 verde

## Achados

## Sondas

## Detalhe dos achados
Delta lido:
- Merge ef7853a4 (pais 53736035 e 20f18744), sem rebase. O diff do PR contra a develop tem 9 arquivos: os 6 aprovados e os 3 pareceres em `docs/`. O conteúdo é igual ao aprovado, salvo a tupla abaixo.
- Única resolução à mão: `bin/forge-testes:181`, tupla `FORGE_CHECK`. Ela mantém a linha da develop, incluindo `test_entrega_brief_nao_selado` (o teste do X3, que continua no conjunto rodado), e só acrescenta `test_brief_sobre` depois de `test_publicar_sonda_s1`. Só acrescenta, não tira nenhum teste do conjunto. Os 4 módulos citados existem em `tests/`. Não há marcador de conflito em `bin/` nem em `tests/`.
- `ef7853a4..cdb7c66a`: só `docs/qa/` e `docs/reviews/`, fora do domínio.

Achados anteriores: nenhum no bloco. I1 a I3 seguem informativos, sem mudança de estado (são do S-2 ao S-5).

Suíte: o CI no ef7853a4 está verde (10 partes da suíte, a bateria, a instalação, o teto de pulados e a catraca de conferência). No head cdb7c66a só esperam `bateria (espera parecer)` e a catraca. Rodei localmente `tests.test_brief_sobre`: 13 testes, OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas ausentes no PATH (lacuna, nada instalado): gitleaks, semgrep, osv-scanner, zizmor, actionlint. O delta não toca dependência, workflow nem segredo.
