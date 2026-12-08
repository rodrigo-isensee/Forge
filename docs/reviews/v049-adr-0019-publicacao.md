---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-adr-0019-publicacao
commit: 4703ce8d35b61cd229f6c88d937d29b1ad2a8c80
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.1038), PR 1335, emenda CA da ADR 0019

Base `45603a33`, head `4703ce8d`. Diff: `docs/adr/0019-parecer-como-status.md` (+30 -1, só texto) e `changelog.d/v049-adr-0019-publicacao.md` (+2). Classe T, sem guarda nem mutante, nada em `docs/regras/` nem em `tests/config.json`.

## Achados
- A1 (recomendado) docs/adr/0019-parecer-como-status.md:149 · CA1 diz "o status mais novo do contexto ... nestas condições: gravado pela conta dona"; o desenho (A5, M1.2) filtra o `creator` antes de escolher o mais novo. Escreva "o mais novo da dona no contexto" para o PR-1 não ler o mais novo de qualquer conta.

## Fidelidade ao desenho
Conferida contra `docs/arquitetura/catraca-aprovado-forjado.md` (pasta de controle), item a item:
- CA1: status da dona da base (lista positiva, nunca `HEAD_REPO` nem o bot), sha do `commit:`, `target_url` no comentário deste PR, frontmatter igual ao arquivo e ao ramo, sha256 da descrição = comentário relido = arquivo normalizado, `commit:` ancestral do head e fora da base efetiva, contexto pela lista `CONTEXTOS`, autor do commit não lido: ataques A1 a A6 do desenho cobertos. Só a ordem filtro e "mais novo" ficou ambígua (A1 acima).
- CA2: espera (rc 3), defeito (rc 1) para `failure` mais novo (A7) e divergências, leitura falha em rc 1 nunca espera nem verde (A8); o reprovado fora da conferência, como no desenho.
- CA3: ordem do portão (gravar, `publicar` do plugin carregado, só então commitar e enviar), sem comando novo: igual à seção "No envio do parecer".
- CA4: script sem token, JSON por `--publicacoes`, `env -u TOKEN_DE_LEITURA` mantido: igual.
- CA5 e CA6: não antecipa a virada (lista fechada fora, P8 tira o modo, P12 reaproveita) e transição com no máximo 2 PRs abertos, sem lista de exceção: igual.
- Limites, critério de reversão e `reabre se` da D-1: iguais ao desenho e à DECISÃO DO DONO de 08/12 15:36 (D-1 = a).
- Vigência: a emenda só passa a vigente com o parecer aprovado do `security-engineer` neste PR, e cada ponto só a partir do PR do corte com código (PR-1 a PR-4): nada muda no CI até lá.

## Afrouxa?
Não. A emenda acrescenta uma condição ao job `pareceres` e um passo ao portão; não tira texto de regra, de invariante nem de controle. O cabeçalho só ganha uma frase que situa a Emenda CA depois da S1, sem mexer no que a S1 prevalece.

## Referências conferidas no head
`bin/forge-check:3789` (o texto "Sem `registros` (o CI), a autoria não se confere"), `tests/catraca.py:1448` (`parecer_publicado_nao_afrouxa`), `bin/forge_pareceres.py:12` e `:32` (`CONTEXTOS`, `normalizar`), ADR 0019 linha 31 ("Código confiável", seção 3) e linha 77 ("a mesma conta"): todas existem como citadas.

## Verificação
- ci: 4703ce8d35b61cd229f6c88d937d29b1ad2a8c80 verde
- Leitura do `gh pr checks 1335` no head: tudo `pass`, só `bateria (espera parecer)` pendente, que espera este parecer.
- Testes que o delta toca, um por vez, `FORGE_SUITE_PROCS=1`: `tests.test_changelog` (102 OK), `tests.test_forge.NotaSquashNaDevelop` (lê a ADR 0019, OK), `tests.test_forge.Neutralidade` (OK), `tests.test_clareza` (OK). A suíte inteira fica no CI.

## Parecer
Aprovado no head `4703ce8d`. A emenda segue o desenho CA1 a CA6, com os limites, o critério de reversão e o `reabre se`, e não afrouxa. O A1 é recomendado: ajuste de redação que o PR-1 pode absorver (o teste A5 do desenho já fixa a ordem certa), sem rodada nova.
